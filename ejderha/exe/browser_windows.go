package main

import (
	"log"
	"os"
	"os/exec"
	"path/filepath"
	"time"

	"golang.org/x/sys/windows"
	"golang.org/x/sys/windows/registry"
)

func appPath(exe string, places ...string) string {
	for _, k := range []registry.Key{registry.CURRENT_USER, registry.LOCAL_MACHINE} {
		if key, err := registry.OpenKey(k, `SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\`+exe, registry.QUERY_VALUE); err == nil {
			p, _, err := key.GetStringValue("")
			key.Close()
			if err == nil {
				places = append([]string{p}, places...)
			}
		}
	}
	for _, p := range places {
		if st, err := os.Stat(p); err == nil && !st.IsDir() {
			return p
		}
	}
	return ""
}

// runBrowser: Edge as an app window, then Chrome, then the default browser. Returns when the game was closed.
func runBrowser(s *server, data, only string) {
	pf, pf86, local := os.Getenv("ProgramFiles"), os.Getenv("ProgramFiles(x86)"), os.Getenv("LOCALAPPDATA")
	for _, b := range []struct{ name, path string }{
		{"edge", appPath("msedge.exe", filepath.Join(pf86, `Microsoft\Edge\Application\msedge.exe`), filepath.Join(pf, `Microsoft\Edge\Application\msedge.exe`))},
		{"chrome", appPath("chrome.exe", filepath.Join(pf, `Google\Chrome\Application\chrome.exe`), filepath.Join(pf86, `Google\Chrome\Application\chrome.exe`), filepath.Join(local, `Google\Chrome\Application\chrome.exe`))},
	} {
		if b.path == "" || (only != "" && only != b.name) {
			continue
		}
		s.mode = b.name
		args := append([]string{"--app=" + s.origin + "/", "--user-data-dir=" + filepath.Join(data, b.name), "--no-first-run", "--no-default-browser-check",
			"--disable-background-mode", "--start-fullscreen"}, browserFlags()...)
		cmd := exec.Command(b.path, args...)
		start := time.Now()
		if err := cmd.Start(); err != nil {
			log.Print(b.name, ": ", err)
			continue
		}
		log.Print("opened in ", b.name)
		_ = cmd.Wait()
		log.Print(b.name, " ended after ", time.Since(start).Round(time.Second))
		s.waitPages(8*time.Second, 2*time.Second) // the window may belong to another process of the browser
		s.liveMu.Lock()
		seen := s.seenLive
		s.liveMu.Unlock()
		if seen {
			return
		}
	}
	s.mode = "sistem"
	if err := windows.ShellExecute(0, u16("open"), u16(s.origin+"/"), nil, nil, windows.SW_SHOWNORMAL); err != nil {
		log.Print("default browser: ", err)
		fatalBox("Oyunu göstərmək üçün Microsoft Edge və ya Chrome lazımdır.\n\nÜnvan: " + s.origin)
		return
	}
	log.Print("opened in the default browser")
	s.waitPages(2*time.Minute, 15*time.Second)
}
