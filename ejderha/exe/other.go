//go:build !windows

package main

import (
	"fmt"
	"os"
)

func focusRunning() bool    { return false }
func openFolder(dir string) { fmt.Println("folder:", dir) }
func fatalBox(text string)  { fmt.Fprintln(os.Stderr, text) }
func runWindow(s *server, data string, windowed bool, browser string) {
	fmt.Println("no window on this system, serving", s.origin)
	select {}
}
