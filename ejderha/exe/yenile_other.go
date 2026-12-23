//go:build !windows

package main

import (
	"os"
	"syscall"
	"time"
)

func programHead(b []byte) bool { return string(b) == "\x7fELF" }

func restartInto(exe string) error {
	go func() {
		time.Sleep(600 * time.Millisecond)
		_ = syscall.Exec(exe, os.Args, os.Environ())
	}()
	return nil
}

func waitProcess(int) {}
