//go:build sinaq

package main

// Test build: an empty window without WebView2, to check the window code in wine.
func init() { emptyWindow = true }
