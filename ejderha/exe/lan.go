package main

import (
	"context"
	"encoding/json"
	"fmt"
	"io"
	"log"
	"net"
	"net/http"
	"net/url"
	"slices"
	"strings"
	"sync"
	"time"

	"github.com/coder/websocket"
)

// The LAN relay only introduces two players to each other: it passes small text messages between
// WebSocket clients that listen to the same topic. The game itself then runs directly between the PCs.
// Messages: ["s",topic] listen, ["u",topic] stop, ["p",topic,text] send to the others; out: ["m",topic,text].

var lanPorts = []int{28470, 17842, 41206}

const (
	lanClients = 6
	lanTopics  = 16
	lanMsg     = 160 << 10
	lanRate    = 60 // messages a second for one client
)

type lanClient struct {
	topics map[string]bool
	out    chan []byte
	kill   context.CancelFunc
}

type lanRelay struct {
	port int
	srv  *http.Server
	mu   sync.Mutex
	cl   map[*lanClient]bool
}

func (s *server) startLAN() error {
	s.lanMu.Lock()
	defer s.lanMu.Unlock()
	if s.lan != nil {
		return nil
	}
	var last error
	for _, p := range lanPorts {
		l, err := net.Listen("tcp4", fmt.Sprintf("0.0.0.0:%d", p))
		if err != nil {
			last = err
			continue
		}
		r := &lanRelay{port: p, cl: map[*lanClient]bool{}}
		r.srv = &http.Server{Handler: r, ReadHeaderTimeout: 5 * time.Second, MaxHeaderBytes: 16 << 10, ErrorLog: log.New(io.Discard, "", 0)}
		go r.srv.Serve(l)
		s.lan = r
		log.Print("lan relay on port ", p)
		return nil
	}
	return last
}

func (s *server) stopLAN() {
	s.lanMu.Lock()
	r := s.lan
	s.lan = nil
	s.lanMu.Unlock()
	if r == nil {
		return
	}
	r.srv.Close()
	r.mu.Lock()
	for c := range r.cl {
		c.kill()
	}
	r.mu.Unlock()
	log.Print("lan relay stopped")
}

func (s *server) lanInfo() map[string]any {
	s.lanMu.Lock()
	defer s.lanMu.Unlock()
	port := 0
	if s.lan != nil {
		port = s.lan.port
	}
	return map[string]any{"on": s.lan != nil, "port": port, "addresses": lanAddresses()}
}

// The page of the other player is served by their own exe, so its origin is always this PC-local form.
func localOrigin(o string) bool {
	u, err := url.Parse(o)
	return err == nil && u.Scheme == "http" && (u.Hostname() == "127.0.0.1" || u.Hostname() == "localhost")
}

func (l *lanRelay) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	if r.URL.Path != "/oda" || !strings.EqualFold(r.Header.Get("Upgrade"), "websocket") {
		http.NotFound(w, r)
		return
	}
	if !localOrigin(r.Header.Get("Origin")) {
		http.Error(w, "origin", http.StatusForbidden)
		return
	}
	ctx, cancel := context.WithCancel(context.Background())
	defer cancel()
	c := &lanClient{topics: map[string]bool{}, out: make(chan []byte, 64), kill: cancel}
	l.mu.Lock()
	full := len(l.cl) >= lanClients
	if !full {
		l.cl[c] = true
	}
	l.mu.Unlock()
	if full {
		http.Error(w, "full", http.StatusServiceUnavailable)
		return
	}
	defer func() { l.mu.Lock(); delete(l.cl, c); l.mu.Unlock() }()
	ws, err := websocket.Accept(w, r, &websocket.AcceptOptions{InsecureSkipVerify: true}) // the origin was checked above
	if err != nil {
		return
	}
	defer ws.CloseNow()
	ws.SetReadLimit(lanMsg)

	go func() {
		defer cancel()
		ping := time.NewTicker(15 * time.Second)
		defer ping.Stop()
		for {
			select {
			case <-ctx.Done():
				return
			case b := <-c.out:
				wc, stop := context.WithTimeout(ctx, 10*time.Second)
				err := ws.Write(wc, websocket.MessageText, b)
				stop()
				if err != nil {
					return
				}
			case <-ping.C:
				pc, stop := context.WithTimeout(ctx, 10*time.Second)
				err := ws.Ping(pc)
				stop()
				if err != nil {
					return
				}
			}
		}
	}()

	sec, n := time.Now(), 0
	for {
		_, b, err := ws.Read(ctx)
		if err != nil {
			return
		}
		if time.Since(sec) > time.Second {
			sec, n = time.Now(), 0
		}
		if n++; n > lanRate {
			return
		}
		var m []string
		if json.Unmarshal(b, &m) != nil || len(m) < 2 || len(m[1]) > 128 {
			continue
		}
		l.mu.Lock()
		switch {
		case m[0] == "s" && len(c.topics) < lanTopics:
			c.topics[m[1]] = true
		case m[0] == "u":
			delete(c.topics, m[1])
		case m[0] == "p" && len(m) == 3:
			out, _ := json.Marshal([]string{"m", m[1], m[2]})
			for o := range l.cl {
				if o != c && o.topics[m[1]] {
					select {
					case o.out <- out:
					default: // a client that does not read loses messages; Trystero repeats them
					}
				}
			}
		}
		l.mu.Unlock()
	}
}

// lanAddresses lists the IPv4 addresses a friend could type, the most likely one first.
func lanAddresses() []string {
	main := ""
	if c, err := net.Dial("udp4", "8.8.8.8:53"); err == nil { // only asks the routing table, sends nothing
		main = c.LocalAddr().(*net.UDPAddr).IP.String()
		c.Close()
	}
	type addr struct {
		ip    string
		score int
	}
	var all []addr
	ifs, _ := net.Interfaces()
	for _, i := range ifs {
		if i.Flags&net.FlagUp == 0 || i.Flags&net.FlagLoopback != 0 {
			continue
		}
		as, _ := i.Addrs()
		for _, a := range as {
			n, ok := a.(*net.IPNet)
			if !ok || n.IP.To4() == nil || !n.IP.IsGlobalUnicast() {
				continue
			}
			name, sc := strings.ToLower(i.Name), 1
			for _, v := range []string{"vethernet", "virtualbox", "vmware", "docker", "wsl", "hyper-v"} {
				if strings.Contains(name, v) {
					sc = 3 // networks inside this PC
				}
			}
			if sc == 1 && !n.IP.IsPrivate() {
				sc = 2 // Radmin VPN, Hamachi, Tailscale
			}
			if n.IP.String() == main {
				sc = 0
			}
			all = append(all, addr{n.IP.String(), sc})
		}
	}
	slices.SortStableFunc(all, func(a, b addr) int { return a.score - b.score })
	out := []string{}
	if main != "" && main != "127.0.0.1" {
		out = append(out, main)
	}
	for _, a := range all {
		if !slices.Contains(out, a.ip) {
			out = append(out, a.ip)
		}
	}
	return out
}
