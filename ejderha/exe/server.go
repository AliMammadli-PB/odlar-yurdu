package main

import (
	"encoding/json"
	"errors"
	"fmt"
	"hash/fnv"
	"io"
	"io/fs"
	"log"
	"net"
	"net/http"
	"path"
	"strings"
	"sync"
	"time"
)

// The first port is always tried first, so that the page keeps the same origin and its localStorage.
// The others are far apart, because Windows (Hyper-V, WSL) reserves whole blocks of ports.
var gamePorts = []int{28471, 17843, 41207, 8471, 33571}

// Own table: on Windows the mime package reads the registry, where .js is sometimes text/plain.
var mimeTypes = map[string]string{
	".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".mjs": "text/javascript; charset=utf-8",
	".css": "text/css; charset=utf-8", ".json": "application/json; charset=utf-8", ".txt": "text/plain; charset=utf-8",
	".wasm": "application/wasm", ".bin": "application/octet-stream", ".glb": "model/gltf-binary", ".gltf": "model/gltf+json",
	".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp", ".avif": "image/avif",
	".svg": "image/svg+xml", ".ico": "image/x-icon", ".hdr": "image/vnd.radiance", ".exr": "image/x-exr",
	".ktx2": "image/ktx2", ".basis": "application/octet-stream", ".dds": "image/vnd-ms.dds",
	".mp3": "audio/mpeg", ".ogg": "audio/ogg", ".m4a": "audio/mp4", ".wav": "audio/wav", ".opus": "audio/ogg", ".flac": "audio/flac",
	".mp4": "video/mp4", ".webm": "video/webm", ".woff2": "font/woff2", ".woff": "font/woff", ".ttf": "font/ttf",
	// pre-compressed files go out as they are, without Content-Encoding: the game unpacks them itself
	".gz": "application/gzip", ".br": "application/octet-stream", ".zst": "application/zstd",
}

func mimeOf(name string) string {
	if t := mimeTypes[strings.ToLower(path.Ext(name))]; t != "" {
		return t
	}
	return "application/octet-stream"
}

type server struct {
	files  fs.FS
	music  *musicStore
	up     *updater
	origin string // http://127.0.0.1:28471
	host   string
	mode   string // how the page is shown: webview2, edge, chrome, sistem, server
	tag    string

	// set by the window code; nil when there is no window of ours
	onFullscreen, onQuit, onFocus func()

	lanMu sync.Mutex
	lan   *lanRelay

	liveMu   sync.Mutex
	live     int
	seenLive bool
	idleFrom time.Time
}

func newServer(files fs.FS, musicPath string) *server {
	h := fnv.New32a()
	io.WriteString(h, version)
	return &server{files: files, music: newMusicStore(musicPath), mode: "server", tag: fmt.Sprintf("%x", h.Sum32())}
}

func (s *server) listen(port int) error {
	ports := gamePorts
	if port != 0 {
		ports = []int{port}
	}
	var errs []error
	for _, p := range ports {
		l, err := net.Listen("tcp4", fmt.Sprintf("127.0.0.1:%d", p))
		if err != nil {
			errs = append(errs, err)
			continue
		}
		s.host = fmt.Sprintf("127.0.0.1:%d", p)
		s.origin = "http://" + s.host
		srv := &http.Server{Handler: s, ReadHeaderTimeout: 10 * time.Second, ErrorLog: log.New(io.Discard, "", 0)}
		go func() { log.Print("http: ", srv.Serve(l)) }()
		return nil
	}
	return errors.Join(errs...)
}

func (s *server) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	h := w.Header()
	h.Set("X-Content-Type-Options", "nosniff")
	h.Set("Cross-Origin-Resource-Policy", "same-origin")
	h.Set("Content-Security-Policy", "frame-src 'none'; frame-ancestors 'none'; object-src 'none'; base-uri 'self'")
	h.Set("Permissions-Policy", "microphone=(self), camera=(), geolocation=()")
	h.Set("Referrer-Policy", "no-referrer")
	// Only our own address: this stops other sites that point a name of theirs at 127.0.0.1 (DNS rebinding).
	if r.Host != s.host {
		http.Error(w, "wrong host", http.StatusForbidden)
		return
	}
	if strings.HasPrefix(r.URL.Path, "/api/") {
		s.api(w, r)
		return
	}
	if r.Method != http.MethodGet && r.Method != http.MethodHead {
		http.Error(w, "method", http.StatusMethodNotAllowed)
		return
	}
	if !sameSite(r, s.origin, true) {
		http.Error(w, "other origin", http.StatusForbidden)
		return
	}
	if name, ok := strings.CutPrefix(r.URL.Path, "/musiqi/"); ok {
		s.music.serve(w, r, name)
		return
	}
	s.file(w, r)
}

// sameSite reports whether a request comes from our own page. navigate allows opening the page itself.
func sameSite(r *http.Request, origin string, navigate bool) bool {
	if o := r.Header.Get("Origin"); o != "" && o != origin {
		return false
	}
	switch r.Header.Get("Sec-Fetch-Site") {
	case "", "same-origin", "none":
		return true
	}
	return navigate && r.Header.Get("Sec-Fetch-Mode") == "navigate"
}

func (s *server) file(w http.ResponseWriter, r *http.Request) {
	name := strings.TrimPrefix(r.URL.Path, "/")
	if name == "" {
		name = "index.html"
	}
	if !fs.ValidPath(name) || strings.ContainsAny(name, "\\:\x00") {
		http.NotFound(w, r)
		return
	}
	f, err := s.files.Open(name)
	if err != nil {
		http.NotFound(w, r)
		return
	}
	defer f.Close()
	st, err := f.Stat()
	rs, seek := f.(io.ReadSeeker)
	if err != nil || st.IsDir() || !seek {
		http.NotFound(w, r)
		return
	}
	h := w.Header()
	h.Set("Content-Type", mimeOf(name))
	h.Set("Cache-Control", "no-cache")
	if name == "index.html" && s.mode != "webview2" && s.mode != "server" {
		// In a normal browser nobody tells us that the window was closed: the page keeps this line open.
		b, _ := io.ReadAll(rs)
		page := strings.Replace(string(b), "</head>", "<script>new EventSource('/api/canli')</script></head>", 1)
		if !strings.Contains(page, "/api/canli") {
			page += "<script>new EventSource('/api/canli')</script>"
		}
		io.WriteString(w, page)
		return
	}
	mod := st.ModTime()
	if mod.IsZero() { // embedded files have no time; the version of the exe decides
		h.Set("ETag", fmt.Sprintf(`"%s-%x"`, s.tag, st.Size()))
	}
	http.ServeContent(w, r, "", mod, rs)
}

func reply(w http.ResponseWriter, v any) {
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.Header().Set("Cache-Control", "no-store")
	_ = json.NewEncoder(w).Encode(v)
}

func (s *server) api(w http.ResponseWriter, r *http.Request) {
	if !sameSite(r, s.origin, false) || (r.Method == http.MethodPost && r.Header.Get("Origin") != s.origin) {
		http.Error(w, "other origin", http.StatusForbidden)
		return
	}
	run := func(f func()) {
		if f != nil {
			f()
		}
		reply(w, map[string]bool{"ok": f != nil})
	}
	switch r.Method + " " + r.URL.Path {
	case "GET /api/salam":
		reply(w, map[string]any{"oyun": "odlar-yurdu", "surum": version, "pencere": s.mode})
	case "GET /api/canli":
		s.alive(w, r)
	case "GET /api/musiqi":
		reply(w, s.music.list())
	case "POST /api/musiqi/ac":
		run(func() { openFolder(s.music.dir) })
	case "GET /api/yenile":
		reply(w, s.up.info())
	case "POST /api/yenile/yoxla":
		go s.up.check()
		reply(w, map[string]bool{"ok": true})
	case "POST /api/yenile/qur":
		go s.up.install()
		reply(w, map[string]bool{"ok": true})
	case "GET /api/lan":
		reply(w, s.lanInfo())
	case "POST /api/lan/start":
		if err := s.startLAN(); err != nil {
			log.Print("lan: ", err)
			http.Error(w, err.Error(), http.StatusInternalServerError)
			return
		}
		reply(w, s.lanInfo())
	case "POST /api/lan/stop":
		s.stopLAN()
		reply(w, s.lanInfo())
	case "POST /api/tamekran":
		run(s.onFullscreen)
	case "POST /api/cix":
		run(s.onQuit)
	default:
		http.NotFound(w, r)
	}
}

func (s *server) alive(w http.ResponseWriter, r *http.Request) {
	w.Header().Set("Content-Type", "text/event-stream")
	w.Header().Set("Cache-Control", "no-store")
	fl, ok := w.(http.Flusher)
	if !ok {
		return
	}
	s.liveMu.Lock()
	s.live++
	s.seenLive = true
	s.liveMu.Unlock()
	defer func() {
		s.liveMu.Lock()
		s.live--
		s.idleFrom = time.Now()
		s.liveMu.Unlock()
	}()
	t := time.NewTicker(5 * time.Second)
	defer t.Stop()
	for {
		if _, err := io.WriteString(w, ": a\n\n"); err != nil {
			return
		}
		fl.Flush()
		select {
		case <-r.Context().Done():
			return
		case <-t.C:
		}
	}
}

// waitPages returns when every page that was opened has been closed for a while.
func (s *server) waitPages(first, gone time.Duration) {
	start := time.Now()
	for {
		time.Sleep(300 * time.Millisecond)
		s.liveMu.Lock()
		live, seen, idle := s.live, s.seenLive, time.Since(s.idleFrom)
		s.liveMu.Unlock()
		if live == 0 && ((seen && idle > gone) || (!seen && time.Since(start) > first)) {
			return
		}
	}
}
