package main

import (
	"context"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"log"
	"net/http"
	"net/url"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"sync"
	"time"
)

// updateURL is the address of versiya.json, set by build.sh. Empty: this copy has no update source.
// {"surum":"2.3.0","fayl":"OdlarYurdu.exe","sha256":"…","olcu":41000000,"qeyd":["…"]}
// "fayl" is relative to the address of versiya.json; it must stay on the same host and folder.
var updateURL = ""

const maxUpdate = 300 << 20

type release struct {
	Version string   `json:"surum"`
	File    string   `json:"fayl"`
	SHA256  string   `json:"sha256"`
	Size    int64    `json:"olcu"`
	Notes   []string `json:"qeyd"`
}

type updater struct {
	mu      sync.Mutex
	src     string // address of versiya.json
	exe     string // the file to replace
	state   string // "", yoxlanir, yeni, son, endirilir, hazir, xeta
	msg     string
	rel     *release
	got     int64
	client  *http.Client
	restart func(exe string) error
}

func newUpdater(src string) *updater {
	exe, err := os.Executable()
	if err == nil {
		if r, err := filepath.EvalSymlinks(exe); err == nil {
			exe = r
		}
	}
	u := &updater{src: src, exe: exe, restart: restartInto}
	u.client = &http.Client{CheckRedirect: func(r *http.Request, via []*http.Request) error {
		if len(via) > 5 {
			return errors.New("çox yönləndirmə")
		}
		if via[0].URL.Scheme == "https" && r.URL.Scheme != "https" {
			return errors.New("təhlükəsiz olmayan yönləndirmə")
		}
		return nil
	}}
	if exe != "" {
		_ = os.Remove(exe + ".kohne") // left by the previous update
		_ = os.Remove(exe + ".yeni")
	}
	return u
}

func plainVersion(v string) string { v, _, _ = strings.Cut(v, "-"); return v }

// newer compares 2.10.0 with 2.9.1 number by number.
func newer(a, b string) bool {
	x, y := strings.Split(plainVersion(a), "."), strings.Split(plainVersion(b), ".")
	for i := range max(len(x), len(y)) {
		var p, q int
		if i < len(x) {
			p, _ = strconv.Atoi(x[i])
		}
		if i < len(y) {
			q, _ = strconv.Atoi(y[i])
		}
		if p != q {
			return p > q
		}
	}
	return false
}

func (u *updater) info() map[string]any {
	u.mu.Lock()
	defer u.mu.Unlock()
	m := map[string]any{"var": u.src != "", "cari": plainVersion(version), "hal": u.state, "mesaj": u.msg}
	if u.rel != nil {
		m["yeni"], m["qeyd"], m["olcu"], m["endi"] = u.rel.Version, u.rel.Notes, u.rel.Size, u.got
	}
	return m
}

func (u *updater) set(state, msg string) {
	u.mu.Lock()
	u.state, u.msg = state, msg
	u.mu.Unlock()
	log.Print("update: ", state, " ", msg)
}

func (u *updater) get(ctx context.Context, addr string) (*http.Response, error) {
	r, err := http.NewRequestWithContext(ctx, http.MethodGet, addr, nil)
	if err != nil {
		return nil, err
	}
	r.Header.Set("User-Agent", "OdlarYurdu")
	r.Header.Set("Cache-Control", "no-cache")
	res, err := u.client.Do(r)
	if err != nil {
		return nil, errors.New("serverə çatmaq olmadı, interneti yoxla")
	}
	if res.StatusCode != http.StatusOK {
		res.Body.Close()
		if res.StatusCode == http.StatusNotFound {
			return nil, errNoRelease
		}
		return nil, fmt.Errorf("server cavabı %d", res.StatusCode)
	}
	return res, nil
}

var errNoRelease = errors.New("hələ yayımlanmış yeniləmə yoxdur")

// begin moves to a working state; false when another check or download is running.
func (u *updater) begin(state string) bool {
	u.mu.Lock()
	defer u.mu.Unlock()
	if u.state == "yoxlanir" || u.state == "endirilir" || u.state == "hazir" {
		return false
	}
	u.state, u.msg = state, ""
	return true
}

func (u *updater) check() {
	if u.src == "" || !u.begin("yoxlanir") {
		return
	}
	ctx, stop := context.WithTimeout(context.Background(), 20*time.Second)
	defer stop()
	res, err := u.get(ctx, u.src)
	if err == errNoRelease {
		u.set("son", err.Error())
		return
	}
	if err != nil {
		u.set("xeta", err.Error())
		return
	}
	defer res.Body.Close()
	var rel release
	if err := json.NewDecoder(io.LimitReader(res.Body, 1<<18)).Decode(&rel); err != nil {
		u.set("xeta", "yeniləmə məlumatı oxunmadı")
		return
	}
	if _, err := rel.address(u.src); err != nil || len(rel.SHA256) != 64 || rel.Size < 1 || rel.Size > maxUpdate {
		u.set("xeta", "yeniləmə məlumatı düzgün deyil")
		return
	}
	u.mu.Lock()
	u.rel, u.got = &rel, 0
	u.mu.Unlock()
	if newer(rel.Version, version) {
		u.set("yeni", "")
	} else {
		u.set("son", "ən son versiyadasan")
	}
}

// address resolves the file next to versiya.json and refuses any other place.
func (r *release) address(src string) (string, error) {
	if r.File == "" || strings.ContainsAny(r.File, "/\\:?#%") || strings.HasPrefix(r.File, ".") {
		return "", errors.New("fayl adı")
	}
	b, err := url.Parse(src)
	if err != nil {
		return "", err
	}
	return b.ResolveReference(&url.URL{Path: r.File}).String(), nil
}

func (u *updater) install() {
	u.mu.Lock()
	ok, rel := u.state == "yeni" || (u.state == "xeta" && u.rel != nil), u.rel
	if ok && newer(rel.Version, version) {
		u.state, u.msg, u.got = "endirilir", "", 0
	} else {
		ok = false
	}
	u.mu.Unlock()
	if !ok {
		return
	}
	if err := u.download(rel); err != nil {
		u.set("xeta", err.Error())
		return
	}
	if err := u.swap(); err != nil {
		u.set("xeta", err.Error())
		return
	}
	u.set("hazir", "")
	if err := u.restart(u.exe); err != nil {
		log.Print("restart: ", err)
		u.set("hazir", "yeniləndi: oyunu bağlayıb yenidən aç")
	}
}

func (u *updater) download(rel *release) error {
	addr, err := rel.address(u.src)
	if err != nil {
		return err
	}
	f, err := os.OpenFile(u.exe+".yeni", os.O_CREATE|os.O_TRUNC|os.O_WRONLY, 0o755)
	if err != nil {
		return errors.New("oyunun qovluğuna yazmaq olmur: exe-ni masaüstünə və ya sənədlərə köçür")
	}
	good := false
	defer func() {
		f.Close()
		if !good {
			os.Remove(u.exe + ".yeni")
		}
	}()
	ctx, stop := context.WithTimeout(context.Background(), 30*time.Minute)
	defer stop()
	res, err := u.get(ctx, addr)
	if err != nil {
		return err
	}
	defer res.Body.Close()
	h, buf := sha256.New(), make([]byte, 256<<10)
	var n int64
	head := []byte{}
	for {
		k, err := res.Body.Read(buf)
		if k > 0 {
			if n += int64(k); n > rel.Size {
				return errors.New("faylın ölçüsü uyğun gəlmir")
			}
			if len(head) < 4 {
				head = append(head, buf[:min(k, 4)]...)
			}
			h.Write(buf[:k])
			if _, err := f.Write(buf[:k]); err != nil {
				return errors.New("diskdə yer çatmadı")
			}
			u.mu.Lock()
			u.got = n
			u.mu.Unlock()
		}
		if err == io.EOF {
			break
		}
		if err != nil {
			return errors.New("endirmə yarımçıq qaldı, yenidən yoxla")
		}
	}
	if n != rel.Size || !strings.EqualFold(hex.EncodeToString(h.Sum(nil)), rel.SHA256) {
		return errors.New("endirilən fayl zədəlidir, yenidən yoxla")
	}
	if !programHead(head) {
		return errors.New("endirilən fayl oyun deyil")
	}
	if err := f.Sync(); err != nil {
		return errors.New("fayl yazılmadı")
	}
	good = true
	return nil
}

// swap puts the new file in place. A running program can be renamed on Windows, but not overwritten.
func (u *updater) swap() error {
	_ = os.Remove(u.exe + ".kohne")
	if err := os.Rename(u.exe, u.exe+".kohne"); err != nil {
		os.Remove(u.exe + ".yeni")
		return errors.New("köhnə faylı əvəz etmək olmadı")
	}
	if err := os.Rename(u.exe+".yeni", u.exe); err != nil {
		_ = os.Rename(u.exe+".kohne", u.exe) // back to the working copy
		return errors.New("yeni faylı yerinə qoymaq olmadı")
	}
	return nil
}
