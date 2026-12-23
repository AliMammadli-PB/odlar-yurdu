package main

import (
	"encoding/json"
	"fmt"
	"log"
	"os"
	"path/filepath"
	"strings"
	"sync/atomic"
	"syscall"
	"time"
	"unsafe"

	"github.com/wailsapp/go-webview2/pkg/edge"
	"github.com/wailsapp/go-webview2/webviewloader"
	"golang.org/x/sys/windows"
)

const windowClass = "OdlarYurduPencere"

var (
	user32   = windows.NewLazySystemDLL("user32.dll")
	kernel32 = windows.NewLazySystemDLL("kernel32.dll")
	gdi32    = windows.NewLazySystemDLL("gdi32.dll")
	dwmapi   = windows.NewLazySystemDLL("dwmapi.dll")

	pRegisterClassEx    = user32.NewProc("RegisterClassExW")
	pCreateWindowEx     = user32.NewProc("CreateWindowExW")
	pDefWindowProc      = user32.NewProc("DefWindowProcW")
	pDestroyWindow      = user32.NewProc("DestroyWindow")
	pShowWindow         = user32.NewProc("ShowWindow")
	pUpdateWindow       = user32.NewProc("UpdateWindow")
	pGetMessage         = user32.NewProc("GetMessageW")
	pTranslateMessage   = user32.NewProc("TranslateMessage")
	pDispatchMessage    = user32.NewProc("DispatchMessageW")
	pPostQuitMessage    = user32.NewProc("PostQuitMessage")
	pPostMessage        = user32.NewProc("PostMessageW")
	pLoadImage          = user32.NewProc("LoadImageW")
	pLoadCursor         = user32.NewProc("LoadCursorW")
	pGetWindowLong      = user32.NewProc("GetWindowLongPtrW")
	pSetWindowLong      = user32.NewProc("SetWindowLongPtrW")
	pSetWindowPos       = user32.NewProc("SetWindowPos")
	pGetWindowPlacement = user32.NewProc("GetWindowPlacement")
	pSetWindowPlacement = user32.NewProc("SetWindowPlacement")
	pMonitorFromWindow  = user32.NewProc("MonitorFromWindow")
	pGetMonitorInfo     = user32.NewProc("GetMonitorInfoW")
	pGetSystemMetrics   = user32.NewProc("GetSystemMetrics")
	pFindWindow         = user32.NewProc("FindWindowW")
	pIsIconic           = user32.NewProc("IsIconic")
	pSetForeground      = user32.NewProc("SetForegroundWindow")
	pGetKeyState        = user32.NewProc("GetKeyState")
	pSetTimer           = user32.NewProc("SetTimer")
	pKillTimer          = user32.NewProc("KillTimer")
	pGetDpiForWindow    = user32.NewProc("GetDpiForWindow")
	pEnumWindows        = user32.NewProc("EnumWindows")
	pGetWindowText      = user32.NewProc("GetWindowTextW")
	pGetClassName       = user32.NewProc("GetClassNameW")
	pIsWindowVisible    = user32.NewProc("IsWindowVisible")
	pGetClientRect      = user32.NewProc("GetClientRect")
	pGetModuleHandle    = kernel32.NewProc("GetModuleHandleW")
	pSetExecutionState  = kernel32.NewProc("SetThreadExecutionState")
	pCreateSolidBrush   = gdi32.NewProc("CreateSolidBrush")
	pDwmSetAttribute    = dwmapi.NewProc("DwmSetWindowAttribute")
)

const (
	wmDestroy, wmMove, wmSize, wmActivate, wmSetFocus = 0x02, 0x03, 0x05, 0x06, 0x07
	wmClose, wmGetMinMaxInfo, wmSysCommand, wmTimer   = 0x10, 0x24, 0x112, 0x113
	wmMoving, wmDpiChanged, wmApp                     = 0x216, 0x2E0, 0x8000
	msgFullscreen, msgQuit, msgFocus                  = wmApp + 1, wmApp + 2, wmApp + 3

	wsOverlappedWindow, wsMaximize, wsClipChildren = 0x00CF0000, 0x01000000, 0x02000000
	swHide, swShowMaximized, swRestore             = 0, 3, 9
	swpNoSize, swpNoMove, swpNoZOrder              = 1, 2, 4
	swpNoActivate, swpFrameChanged, swpNoOwnerZ    = 0x10, 0x20, 0x200
	vkReturn, vkMenu, vkF11                        = 0x0D, 0x12, 0x7A
	timerClose, timerWatch                         = 1, 2
)

type point struct{ X, Y int32 }
type rect struct{ L, T, R, B int32 }
type winMsg struct {
	Hwnd    uintptr
	Message uint32
	WParam  uintptr
	LParam  uintptr
	Time    uint32
	Pt      point
	_       uint32
}
type wndClassEx struct {
	Size, Style         uint32
	WndProc             uintptr
	ClsExtra, WndExtra  int32
	Instance, Icon      uintptr
	Cursor, Background  uintptr
	MenuName, ClassName *uint16
	IconSm              uintptr
}
type windowPlacement struct {
	Length, Flags, ShowCmd uint32
	Min, Max               point
	Normal                 rect
}
type monitorInfo struct {
	Size          uint32
	Monitor, Work rect
	Flags         uint32
}
type minMaxInfo struct{ Reserved, MaxSize, MaxPos, MinTrack, MaxTrack point }

// game window; everything here runs on the main thread (locked by the edge package)
type window struct {
	s          *server
	data       string
	hwnd       uintptr
	wv         *edge.Chromium
	ready      bool
	full       bool
	pageFull   bool // the page itself asked for fullscreen
	closing    bool
	style      uintptr
	place      windowPlacement
	settings   string
	crashes    int
	fellBack   atomic.Bool
	navHandler *navStarting
}

var win *window

func u16(s string) *uint16 { p, _ := windows.UTF16PtrFromString(s); return p }

func browserFlags() []string {
	return []string{
		"--force_high_performance_gpu", "--ignore-gpu-blocklist", "--enable-gpu-rasterization",
		"--autoplay-policy=no-user-gesture-required",
		// real local addresses instead of .local names: without this two PCs in one LAN often cannot find each other
		"--disable-features=WebRtcHideLocalIpsWithMdns,msWebOOUI,msPdfOOUI",
		"--disable-background-timer-throttling", "--disable-renderer-backgrounding", "--disable-backgrounding-occluded-windows",
		"--block-new-web-contents",
	}
}

func runWindow(s *server, data string, windowed bool, browser string) {
	if browser != "" {
		runBrowser(s, data, browser)
		return
	}
	if emptyWindow {
		testWindow(s, data, windowed)
		return
	}
	v, err := webviewloader.GetAvailableCoreWebView2BrowserVersionString("")
	log.Printf("webview2 runtime %q %v", v, err)
	if err != nil || v == "" {
		runBrowser(s, data, "")
		return
	}
	w := &window{s: s, data: data, settings: filepath.Join(data, "ayar.json")}
	win = w
	s.mode = "webview2"
	if err := w.create(); err != nil {
		log.Print("window: ", err)
		runBrowser(s, data, "")
		return
	}
	pSetExecutionState.Call(0x80000003) // no screen saver or sleep while the game runs
	if !windowed && w.wantFull() {
		w.setFull(true)
	}
	s.onFullscreen = func() { pPostMessage.Call(w.hwnd, msgFullscreen, 0, 0) }
	s.onQuit = func() { pPostMessage.Call(w.hwnd, msgQuit, 0, 0) }
	s.onFocus = func() { pPostMessage.Call(w.hwnd, msgFocus, 0, 0) }

	// If WebView2 never answers, a timer switches to a normal browser.
	pSetTimer.Call(w.hwnd, timerWatch, 45000, 0)
	w.embed()
	if w.fellBack.Load() || w.closing {
		return
	}
	pKillTimer.Call(w.hwnd, timerWatch)
	w.ready = true
	w.scale()
	w.resize()
	w.wv.Navigate(s.origin + "/")
	w.focus()
	loop()
}

var emptyWindow bool // only in builds with -tags sinaq

func testWindow(s *server, data string, windowed bool) {
	w := &window{s: s, data: data, settings: filepath.Join(data, "ayar.json")}
	win = w
	log.Print("empty window: ", w.create())
	if !windowed && w.wantFull() {
		w.setFull(true)
	}
	s.onFullscreen = func() { pPostMessage.Call(w.hwnd, msgFullscreen, 0, 0) }
	s.onQuit = func() { pPostMessage.Call(w.hwnd, wmDestroy, 0, 0) }
	loop()
}

func loop() {
	var m winMsg
	for {
		r, _, _ := pGetMessage.Call(uintptr(unsafe.Pointer(&m)), 0, 0, 0)
		if int32(r) <= 0 {
			return
		}
		pTranslateMessage.Call(uintptr(unsafe.Pointer(&m)))
		pDispatchMessage.Call(uintptr(unsafe.Pointer(&m)))
	}
}

func (w *window) create() error {
	inst, _, _ := pGetModuleHandle.Call(0)
	icon := func(size uintptr) uintptr {
		h, _, _ := pLoadImage.Call(inst, uintptr(unsafe.Pointer(u16("APP"))), 1, size, size, 0)
		return h
	}
	big, _, _ := pGetSystemMetrics.Call(11)
	small, _, _ := pGetSystemMetrics.Call(49)
	cursor, _, _ := pLoadCursor.Call(0, 32512)
	brush, _, _ := pCreateSolidBrush.Call(0x0D0A0B) // #0b0a0d, the background of the game
	c := wndClassEx{WndProc: windows.NewCallback(wndProc), Instance: inst, Icon: icon(big), IconSm: icon(small), Cursor: cursor, Background: brush, ClassName: u16(windowClass)}
	c.Size = uint32(unsafe.Sizeof(c))
	if r, _, err := pRegisterClassEx.Call(uintptr(unsafe.Pointer(&c))); r == 0 {
		return fmt.Errorf("RegisterClassEx: %w", err)
	}
	sw, _, _ := pGetSystemMetrics.Call(0)
	sh, _, _ := pGetSystemMetrics.Call(1)
	ww, wh := sw*4/5, sh*4/5
	h, _, err := pCreateWindowEx.Call(0, uintptr(unsafe.Pointer(c.ClassName)), uintptr(unsafe.Pointer(u16(title))),
		wsOverlappedWindow|wsClipChildren, (sw-ww)/2, (sh-wh)/2, ww, wh, 0, 0, inst, 0)
	if h == 0 {
		return fmt.Errorf("CreateWindowEx: %w", err)
	}
	w.hwnd = h
	dark := uint32(1)
	if pDwmSetAttribute.Find() == nil {
		pDwmSetAttribute.Call(h, 20, uintptr(unsafe.Pointer(&dark)), 4)
	}
	pShowWindow.Call(h, swShowMaximized)
	pUpdateWindow.Call(h)
	pSetForeground.Call(h)
	return nil
}

func (w *window) embed() {
	c := edge.NewChromium()
	w.wv = c
	c.DataPath = filepath.Join(w.data, "WebView2")
	c.AdditionalBrowserArgs = browserFlags()
	// The library ends the process after this callback returns, so before the window works a browser takes over here.
	c.SetErrorCallback(func(err error) {
		log.Print("webview2: ", err)
		if !w.ready && !w.closing {
			w.fallback()
			log.Print("closed")
			os.Exit(0)
		}
		if !w.closing {
			fatalBox("Oyunun pəncərəsi dayandı. Oyunu yenidən aç.\n\n" + err.Error())
		}
	})
	// The microphone needs no question. Nothing but our own address can be opened in this window (see navStarting).
	c.SetPermission(edge.CoreWebView2PermissionKindMicrophone, edge.CoreWebView2PermissionStateAllow)
	c.SetPermission(edge.CoreWebView2PermissionKindClipboardRead, edge.CoreWebView2PermissionStateAllow)
	for _, k := range []edge.CoreWebView2PermissionKind{edge.CoreWebView2PermissionKindUnknownPermission, edge.CoreWebView2PermissionKindCamera,
		edge.CoreWebView2PermissionKindGeolocation, edge.CoreWebView2PermissionKindNotifications, edge.CoreWebView2PermissionKindOtherSensors} {
		c.SetPermission(k, edge.CoreWebView2PermissionStateDeny)
	}
	c.AcceleratorKeyCallback = func(vk uint) bool {
		alt, _, _ := pGetKeyState.Call(vkMenu)
		if vk == vkF11 || (vk == vkReturn && alt&0x8000 != 0) {
			pPostMessage.Call(w.hwnd, msgFullscreen, 0, 0)
			return true
		}
		return false
	}
	c.ContainsFullScreenElementChangedCallback = func(sender *edge.ICoreWebView2, _ *edge.ICoreWebView2ContainsFullScreenElementChangedEventArgs) {
		on, err := sender.GetContainsFullScreenElement()
		if err != nil {
			return
		}
		if on && !w.full {
			w.pageFull = true
			w.setFull(true)
		} else if !on && w.pageFull {
			w.pageFull = false
			w.setFull(false)
		}
	}
	c.ProcessFailedCallback = func(_ *edge.ICoreWebView2, args *edge.ICoreWebView2ProcessFailedEventArgs) {
		kind, _ := args.GetProcessFailedKind()
		log.Print("process failed, kind ", kind)
		switch kind {
		case edge.COREWEBVIEW2_PROCESS_FAILED_KIND_RENDER_PROCESS_EXITED:
			if w.crashes++; w.crashes <= 3 {
				w.wv.Navigate(w.s.origin + "/")
				return
			}
			w.closing = true
			fatalBox("Oyun dayandı (qrafika yaddaşı çatmaya bilər). Yenidən aç və keyfiyyəti azalt.")
			pDestroyWindow.Call(w.hwnd)
		case edge.COREWEBVIEW2_PROCESS_FAILED_KIND_BROWSER_PROCESS_EXITED:
			if !w.closing {
				fatalBox("Oyunun pəncərəsi dayandı. Oyunu yenidən aç.")
				os.Exit(1)
			}
		}
	}
	c.NavigationCompletedCallback = func(sender *edge.ICoreWebView2, _ *edge.ICoreWebView2NavigationCompletedEventArgs) {
		src, _ := sender.GetSource()
		log.Print("page ", src)
	}
	c.Embed(w.hwnd)
	if w.fellBack.Load() || c.GetController() == nil {
		if !w.closing {
			w.fallback()
		}
		return
	}
	c.SetBackgroundColour(0x0b, 0x0a, 0x0d, 255)
	if st, err := c.GetSettings(); err == nil {
		try := func(name string, err error) {
			if err != nil {
				log.Print("setting ", name, ": ", err)
			}
		}
		try("context menu", st.PutAreDefaultContextMenusEnabled(false))
		try("devtools", st.PutAreDevToolsEnabled(false))
		try("status bar", st.PutIsStatusBarEnabled(false))
		try("zoom", st.PutIsZoomControlEnabled(false))
		if c.HasCapability(edge.SwipeNavigation) {
			try("browser keys", st.PutAreBrowserAcceleratorKeysEnabled(false))
			try("pinch", st.PutIsPinchZoomEnabled(false))
			try("swipe", st.PutIsSwipeNavigationEnabled(false))
		}
	}
	w.guardNavigation()
}

// fallback shows the game in Edge, Chrome or the default browser and waits until it is closed.
func (w *window) fallback() {
	if w.fellBack.Swap(true) {
		return
	}
	w.closing = true
	pShowWindow.Call(w.hwnd, swHide)
	w.s.onFullscreen, w.s.onQuit, w.s.onFocus = nil, nil, nil
	runBrowser(w.s, w.data, "")
}

func (w *window) resize() {
	if w.wv == nil || w.wv.GetController() == nil {
		return
	}
	var r edge.Rect
	pGetClientRect.Call(w.hwnd, uintptr(unsafe.Pointer(&r)))
	if r.Right > r.Left && r.Bottom > r.Top {
		if err := w.wv.GetController().PutBounds(r); err != nil {
			log.Print("bounds: ", err)
		}
	}
}

func (w *window) focus() {
	if w.ready && !w.closing {
		_ = w.wv.GetController().MoveFocus(edge.COREWEBVIEW2_MOVE_FOCUS_REASON_PROGRAMMATIC)
	}
}

// shutdown closes WebView2 properly, so that localStorage is written to the disk.
func (w *window) shutdown() {
	if w.wv == nil {
		return
	}
	w.ready = false
	w.wv.ShuttingDown()
	if c := w.wv.GetController(); c != nil {
		comCall(unsafe.Pointer(c), 24) // Close
	}
}

func (w *window) scale() {
	dpi := uintptr(96)
	if pGetDpiForWindow.Find() == nil { // Windows 10 1607 and later
		dpi, _, _ = pGetDpiForWindow.Call(w.hwnd)
	}
	if c3 := w.wv.GetController().GetICoreWebView2Controller3(); c3 != nil && dpi >= 96 {
		if err := c3.PutRasterizationScale(float64(dpi) / 96); err != nil {
			log.Print("scale: ", err)
		}
	}
}

func (w *window) setFull(on bool) {
	if on == w.full {
		return
	}
	w.full = on
	const gwlStyle = ^uintptr(15) // -16
	if on {
		w.style, _, _ = pGetWindowLong.Call(w.hwnd, gwlStyle)
		w.place.Length = uint32(unsafe.Sizeof(w.place))
		pGetWindowPlacement.Call(w.hwnd, uintptr(unsafe.Pointer(&w.place)))
		mon, _, _ := pMonitorFromWindow.Call(w.hwnd, 2)
		mi := monitorInfo{}
		mi.Size = uint32(unsafe.Sizeof(mi))
		pGetMonitorInfo.Call(mon, uintptr(unsafe.Pointer(&mi)))
		pSetWindowLong.Call(w.hwnd, gwlStyle, w.style&^(wsOverlappedWindow|wsMaximize))
		m := mi.Monitor
		pSetWindowPos.Call(w.hwnd, 0, uintptr(m.L), uintptr(m.T), uintptr(m.R-m.L), uintptr(m.B-m.T), swpNoOwnerZ|swpFrameChanged)
	} else {
		pSetWindowLong.Call(w.hwnd, gwlStyle, w.style&^wsMaximize) // the placement below maximises it again if it was
		pSetWindowPlacement.Call(w.hwnd, uintptr(unsafe.Pointer(&w.place)))
		pSetWindowPos.Call(w.hwnd, 0, 0, 0, 0, 0, swpNoMove|swpNoSize|swpNoZOrder|swpNoOwnerZ|swpFrameChanged)
	}
	var c rect
	pGetClientRect.Call(w.hwnd, uintptr(unsafe.Pointer(&c)))
	log.Printf("fullscreen %v, client %dx%d", on, c.R, c.B)
	if !w.pageFull {
		b, _ := json.Marshal(map[string]bool{"tamekran": on})
		_ = os.WriteFile(w.settings, b, 0o644)
	}
	w.resize()
}

func (w *window) wantFull() bool {
	v := map[string]bool{"tamekran": true}
	if b, err := os.ReadFile(w.settings); err == nil {
		_ = json.Unmarshal(b, &v)
	}
	return v["tamekran"]
}

func wndProc(hwnd, msg, wp, lp uintptr) uintptr {
	w := win
	if w == nil || (w.hwnd != 0 && hwnd != w.hwnd) {
		r, _, _ := pDefWindowProc.Call(hwnd, msg, wp, lp)
		return r
	}
	switch msg {
	case wmSize:
		if w.ready {
			if c := w.wv.GetController(); wp == 1 { // minimised
				_ = c.PutIsVisible(false)
			} else {
				_ = c.PutIsVisible(true)
				w.resize()
			}
		}
	case wmMove, wmMoving:
		if w.ready {
			_ = w.wv.NotifyParentWindowPositionChanged()
		}
	case wmSetFocus:
		w.focus()
		return 0
	case wmActivate:
		if wp&0xffff != 0 {
			w.focus()
		}
	case wmGetMinMaxInfo:
		(*minMaxInfo)(ptr(lp)).MinTrack = point{640, 400}
		return 0
	case wmDpiChanged:
		r := (*rect)(ptr(lp))
		pSetWindowPos.Call(hwnd, 0, uintptr(r.L), uintptr(r.T), uintptr(r.R-r.L), uintptr(r.B-r.T), swpNoZOrder|swpNoActivate)
		if w.ready {
			w.scale()
			w.resize()
		}
		return 0
	case wmSysCommand:
		if wp&0xfff0 == 0xF100 && lp == 0 { // Alt alone would freeze the game in the window menu
			return 0
		}
	case msgFullscreen:
		w.pageFull = false
		w.setFull(!w.full)
		return 0
	case msgFocus:
		show(hwnd)
		return 0
	case msgQuit, wmClose:
		if w.ready && !w.closing { // let the page say goodbye to the other player first
			w.closing = true
			w.wv.Eval("dispatchEvent(new Event('odlar-bagla'))")
			pShowWindow.Call(hwnd, swHide)
			pSetTimer.Call(hwnd, timerClose, 250, 0)
			return 0
		}
		if !w.closing { // closed while WebView2 was still starting
			log.Print("closed before the page was ready")
			os.Exit(0)
		}
		return 0
	case wmTimer:
		pKillTimer.Call(hwnd, wp)
		if wp == timerClose {
			w.shutdown()
			pDestroyWindow.Call(hwnd)
		} else if wp == timerWatch && !w.ready {
			log.Print("webview2 did not answer in time")
			w.fallback()
			os.Exit(0)
		}
		return 0
	case wmDestroy:
		pPostQuitMessage.Call(0)
		return 0
	}
	r, _, _ := pDefWindowProc.Call(hwnd, msg, wp, lp)
	return r
}

// ptr turns an address from a window message into a pointer (the memory belongs to Windows).
func ptr(a uintptr) unsafe.Pointer { return *(*unsafe.Pointer)(unsafe.Pointer(&a)) }

func show(hwnd uintptr) {
	if r, _, _ := pIsIconic.Call(hwnd); r != 0 {
		pShowWindow.Call(hwnd, swRestore)
	}
	pSetForeground.Call(hwnd)
}

// focusRunning brings an already running game to the front; true means that this second start has nothing more to do.
func focusRunning() bool {
	_, err := windows.CreateMutex(nil, false, u16(`Local\OdlarYurduOyun`)) // held until the process ends
	if err != windows.ERROR_ALREADY_EXISTS {
		return false
	}
	for range 25 {
		if h, _, _ := pFindWindow.Call(uintptr(unsafe.Pointer(u16(windowClass))), 0); h != 0 {
			if v, _, _ := pIsWindowVisible.Call(h); v != 0 {
				show(h)
				return true
			}
		}
		if h := browserWindow(); h != 0 {
			show(h)
			return true
		}
		time.Sleep(200 * time.Millisecond)
	}
	return false
}

// browserWindow finds the game opened in Edge or Chrome.
func browserWindow() (found uintptr) {
	cb := windows.NewCallback(func(h, _ uintptr) uintptr {
		var b [256]uint16
		pGetClassName.Call(h, uintptr(unsafe.Pointer(&b[0])), 256)
		if v, _, _ := pIsWindowVisible.Call(h); v == 0 || !strings.HasPrefix(windows.UTF16ToString(b[:]), "Chrome_WidgetWin") {
			return 1
		}
		pGetWindowText.Call(h, uintptr(unsafe.Pointer(&b[0])), 256)
		if strings.HasPrefix(windows.UTF16ToString(b[:]), title) {
			found = h
			return 0
		}
		return 1
	})
	pEnumWindows.Call(cb, 0)
	return
}

func fatalBox(text string) {
	_, _ = windows.MessageBox(0, u16(text), u16(title), windows.MB_OK|windows.MB_ICONWARNING|windows.MB_SETFOREGROUND)
}

func openFolder(dir string) {
	_ = windows.ShellExecute(0, u16("open"), u16(dir), nil, nil, windows.SW_SHOWNORMAL)
}

// ---------- only our own address may be opened in the window ----------

type navVtbl struct{ query, addRef, release, invoke uintptr }
type navStarting struct {
	vtbl   *navVtbl
	origin string
}

// call runs method number i of a COM object.
func comCall(obj unsafe.Pointer, i uintptr, args ...uintptr) uintptr {
	table := *(*unsafe.Pointer)(obj)
	fn := *(*uintptr)(unsafe.Add(table, i*unsafe.Sizeof(uintptr(0))))
	r, _, _ := syscall.SyscallN(fn, append([]uintptr{uintptr(obj)}, args...)...)
	return r
}

func (w *window) guardNavigation() {
	h := &navStarting{origin: w.s.origin}
	h.vtbl = &navVtbl{
		query:   windows.NewCallback(func(this, iid, out uintptr) uintptr { *(*uintptr)(ptr(out)) = this; return 0 }),
		addRef:  windows.NewCallback(func(this uintptr) uintptr { return 1 }),
		release: windows.NewCallback(func(this uintptr) uintptr { return 1 }),
		invoke: windows.NewCallback(func(this, sender, args uintptr) uintptr {
			var p *uint16
			comCall(ptr(args), 3, uintptr(unsafe.Pointer(&p))) // get_Uri
			if p == nil {
				return 0
			}
			uri := windows.UTF16PtrToString(p)
			windows.CoTaskMemFree(unsafe.Pointer(p))
			if uri != h.origin && !strings.HasPrefix(uri, h.origin+"/") {
				log.Print("blocked navigation to ", uri)
				comCall(ptr(args), 8, 1) // put_Cancel
			}
			return 0
		}),
	}
	w.navHandler = h // keeps it alive
	wv, err := w.wv.GetController().GetCoreWebView2()
	if err != nil {
		log.Print("guard: ", err)
		return
	}
	var token int64
	if hr := comCall(unsafe.Pointer(wv), 7, uintptr(unsafe.Pointer(h)), uintptr(unsafe.Pointer(&token))); hr != 0 { // add_NavigationStarting
		log.Printf("guard: %08x", hr)
	}
}
