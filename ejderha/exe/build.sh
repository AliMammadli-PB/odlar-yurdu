#!/bin/bash
# Builds dist/OdlarYurdu.exe (Windows) and dist/odlar-server (Linux, for tests: ./dist/odlar-server -server).
# Put the game into oyun/ first. Usage: ./build.sh [version, for example 2.1.0]
set -euo pipefail
cd "$(dirname "$0")"
V="${1:-$(date -u +%Y.%-m.%-d)}"
U="${YENILE_URL:-}"   # address of versiya.json; empty: no update source
STAMP="$V-$(find oyun -type f -print0 | sort -z | xargs -0 cat *.go | sha1sum | cut -c1-8)"   # changes with the content: the browser cache follows it
export GOFLAGS=-mod=mod CGO_ENABLED=0 GOMAXPROCS=2   # -mod=mod: vendor/ here holds the JavaScript library, not Go packages
[ -f oyun/index.html ] || { echo "oyun/index.html yoxdur"; exit 1; }
[ -f ikon.ico ] || python3 ikon.py
go run github.com/tc-hib/go-winres@v0.3.3 make --in winres/winres.json --arch amd64 --file-version "$V" --product-version "$V"
mkdir -p dist
GOOS=windows GOARCH=amd64 go build -p 2 -trimpath -ldflags "-H=windowsgui -s -w -X main.version=$STAMP -X main.updateURL=$U" -o dist/OdlarYurdu.exe .
go build -p 2 -trimpath -ldflags "-X main.version=$STAMP -X main.updateURL=$U" -o dist/odlar-server .
ls -la dist/OdlarYurdu.exe dist/odlar-server
