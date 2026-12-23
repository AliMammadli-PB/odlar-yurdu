package main

import (
	"os"
	"os/exec"
	"path/filepath"
	"strconv"
	"time"

	"golang.org/x/sys/windows"
)

func programHead(b []byte) bool { return len(b) > 1 && b[0] == 'M' && b[1] == 'Z' }

// restartInto starts the new exe, which waits for this one to end, and closes this one.
func restartInto(exe string) error {
	c := exec.Command(exe, "-gozle", strconv.Itoa(os.Getpid()))
	c.Dir = filepath.Dir(exe)
	if err := c.Start(); err != nil {
		return err
	}
	go func() {
		time.Sleep(900 * time.Millisecond) // the page shows "yeniləndi" first
		if win != nil && win.s.onQuit != nil {
			win.s.onQuit()
			time.Sleep(6 * time.Second)
		}
		os.Exit(0)
	}()
	return nil
}

func waitProcess(pid int) {
	h, err := windows.OpenProcess(windows.SYNCHRONIZE, false, uint32(pid))
	if err != nil {
		return
	}
	defer windows.CloseHandle(h)
	windows.WaitForSingleObject(h, 20000)
}
