package main

import (
	"io"
	"log"
	"net/http"
	"os"
	"path/filepath"
	"slices"
	"strings"
)

const musicNote = "Bu qovluğa öz mahnılarını qoy: .mp3, .ogg, .m4a və ya .wav faylları.\r\n" +
	"Oyun açılanda onları tapıb arxa fonda çalacaq.\r\n\r\n" +
	"Yeni mahnı əlavə edəndən sonra oyunu yenidən aç.\r\n"

var musicExt = []string{".mp3", ".ogg", ".m4a", ".wav"}

type musicStore struct{ dir string }

func newMusicStore(dir string) *musicStore { return &musicStore{dir} }

// musicDir makes the folder next to the exe, or in the data folder if that place is read-only.
func musicDir(data string) string {
	var tries []string
	if exe, err := os.Executable(); err == nil {
		if real, err := filepath.EvalSymlinks(exe); err == nil {
			exe = real
		}
		tries = append(tries, filepath.Join(filepath.Dir(exe), "musiqi"))
	}
	tries = append(tries, filepath.Join(data, "musiqi"))
	for _, d := range tries {
		if st, err := os.Stat(d); err == nil && st.IsDir() {
			return d
		}
		if os.MkdirAll(d, 0o755) != nil {
			continue
		}
		if err := os.WriteFile(filepath.Join(d, "oxu.txt"), []byte("\ufeff"+musicNote), 0o644); err != nil {
			log.Print("musiqi: ", err)
		}
		return d
	}
	return tries[len(tries)-1]
}

func isMusic(name string) bool {
	return slices.Contains(musicExt, strings.ToLower(filepath.Ext(name))) && !strings.HasPrefix(name, ".") && !strings.ContainsAny(name, "/\\:\x00")
}

func (m *musicStore) list() []string {
	out := []string{}
	es, _ := os.ReadDir(m.dir) // sorted by name
	for _, e := range es {
		if e.Type().IsRegular() && isMusic(e.Name()) {
			out = append(out, e.Name())
		}
	}
	return out
}

func (m *musicStore) serve(w http.ResponseWriter, r *http.Request, name string) {
	if !isMusic(name) {
		http.NotFound(w, r)
		return
	}
	root, err := os.OpenRoot(m.dir) // the system itself refuses anything outside this folder, links included
	if err != nil {
		http.NotFound(w, r)
		return
	}
	defer root.Close()
	f, err := root.Open(name)
	if err != nil {
		http.NotFound(w, r)
		return
	}
	defer f.Close()
	st, err := f.Stat()
	if err != nil || !st.Mode().IsRegular() {
		http.NotFound(w, r)
		return
	}
	w.Header().Set("Content-Type", mimeOf(name))
	w.Header().Set("Cache-Control", "no-cache")
	http.ServeContent(w, r, "", st.ModTime(), io.ReadSeeker(f))
}
