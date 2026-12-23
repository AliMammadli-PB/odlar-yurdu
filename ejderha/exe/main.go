// Odlar Yurdu: the game as a normal Windows program.
// Serves the embedded files (oyun/) on 127.0.0.1 and shows them in its own WebView2 window.
package main

import (
	"embed"
	"flag"
	"fmt"
	"io"
	"io/fs"
	"log"
	"os"
	"path/filepath"
	"runtime"
)

//go:embed all:oyun
var embedded embed.FS

var version = "dev" // set by build.sh

const title = "Odlar Yurdu"

func main() {
	runtime.GOMAXPROCS(min(runtime.NumCPU(), 4))
	serveOnly := flag.Bool("server", false, "yalnız server: pəncərə açma")
	dir := flag.String("dir", "", "fayllar üçün başqa qovluq (sınaq üçün, daxili fayllar əvəzinə)")
	port := flag.Int("port", 0, "başqa port")
	windowed := flag.Bool("pencere", false, "tam ekran yox, adi pəncərə")
	browser := flag.String("brauzer", "", "sınaq: edge, chrome və ya sistem — WebView2 əvəzinə")
	src := flag.String("yenile", updateURL, "sınaq: versiya.json üçün başqa ünvan")
	pid := flag.Int("gozle", 0, "yeniləmədən sonra: əvvəlki prosesin bitməsini gözlə")
	flag.Parse()
	if *pid > 0 {
		waitProcess(*pid)
	}

	data := dataDir()
	openLog(data, *serveOnly)
	log.Printf("%s %s %s/%s", title, version, runtime.GOOS, runtime.GOARCH)

	if !*serveOnly && focusRunning() {
		return
	}
	var files fs.FS
	files, _ = fs.Sub(embedded, "oyun")
	if *dir != "" {
		files = os.DirFS(*dir)
	}
	s := newServer(files, musicDir(data))
	s.up = newUpdater(*src)
	if err := s.listen(*port); err != nil {
		log.Print(err)
		if *serveOnly {
			fmt.Fprintln(os.Stderr, err)
			os.Exit(1)
		}
		fatalBox("Oyun açıla bilmədi: kompüterdə boş port tapılmadı.\n\n" + err.Error())
		os.Exit(1)
	}
	log.Print("address ", s.origin)
	if *serveOnly {
		fmt.Println(s.origin)
		select {}
	}
	runWindow(s, data, *windowed, *browser)
	s.stopLAN()
	log.Print("closed")
}

// dataDir holds the WebView2 profile (localStorage, shader cache), settings and the log.
func dataDir() string {
	base := os.Getenv("LOCALAPPDATA")
	if base == "" {
		base, _ = os.UserCacheDir()
	}
	if base == "" {
		base = os.TempDir()
	}
	d := filepath.Join(base, "OdlarYurdu")
	_ = os.MkdirAll(d, 0o755)
	return d
}

func openLog(data string, console bool) {
	log.SetFlags(log.LstdFlags | log.Lmicroseconds)
	p := filepath.Join(data, "log.txt")
	if st, err := os.Stat(p); err == nil && st.Size() > 1<<20 {
		_ = os.Remove(p)
	}
	f, err := os.OpenFile(p, os.O_CREATE|os.O_APPEND|os.O_WRONLY, 0o644)
	switch {
	case err != nil && !console:
		log.SetOutput(io.Discard)
	case err == nil && console:
		log.SetOutput(io.MultiWriter(os.Stderr, f))
	case err == nil:
		log.SetOutput(f)
	}
}
