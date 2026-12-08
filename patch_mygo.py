import sys
path = sys.argv[1]
s = open(path).read()

old1 = """\t\tif prof, err = pickProfile(c, c.IOS.Distribution, ""); err != nil {
\t\t\treturn nil, err
\t\t}"""
new1 = """\t\tif prof, err = pickProfile(c, c.IOS.Distribution, ""); err != nil {
\t\t\tprof = &profile{name: "unsigned", kind: "development", team: "UNSIGNED00", appID: "UNSIGNED00." + c.Identifier, identity: "-", identityName: "ad hoc", entitlements: map[string]any{"get-task-allow": true}}
\t\t\terr = nil
\t\t}"""
assert old1 in s, "patch1 anchor not found"
s = s.replace(old1, new1, 1)

old2 = """\tdata, err := os.ReadFile(p.path)
\tif err != nil {
\t\treturn err
\t}
\tif err := os.WriteFile(filepath.Join(bundle, "embedded.mobileprovision"), data, 0o644); err != nil {
\t\treturn err
\t}"""
new2 = """\tif p.path != "" {
\t\tdata, err := os.ReadFile(p.path)
\t\tif err != nil {
\t\t\treturn err
\t\t}
\t\tif err := os.WriteFile(filepath.Join(bundle, "embedded.mobileprovision"), data, 0o644); err != nil {
\t\t\treturn err
\t\t}
\t}"""
assert old2 in s, "patch2 anchor not found"
s = s.replace(old2, new2, 1)

open(path, "w").write(s)
print("patched ok")

# --- patch MyDouyin app source (cwd is the app clone) for iOS/LiveContainer ---
import os
app_go = os.path.join("internal", "app", "app.go")
s = open(app_go).read()
old = "\tif !mygo.App.RequestSingleInstanceLock() {"
new = "\tif runtime.GOOS != \"ios\" && !mygo.App.RequestSingleInstanceLock() {"
assert old in s, "app lock anchor not found"
s = s.replace(old, new, 1)
open(app_go, "w").write(s)

ui_go = os.path.join("internal", "app", "ui.go")
s = open(ui_go).read()
old = "var uiScales = []float32{0.9, 1, 1.1, 1.25, 1.5}"
new = "var uiScales = []float32{0.5, 0.65, 0.8, 0.9, 1, 1.1, 1.25, 1.5}"
assert old in s, "uiScales anchor not found"
s = s.replace(old, new, 1)
old = "func (a *app) zoomScale() float32 { return onOff(a.uiScale > 0, a.uiScale, 1) }"
new = "func (a *app) zoomScale() float32 { return onOff(a.uiScale > 0, a.uiScale, onOff(runtime.GOOS == \"ios\", float32(0.8), 1)) }"
assert old in s, "zoomScale anchor not found"
s = s.replace(old, new, 1)
open(ui_go, "w").write(s)
print("app patched ok")

# HOME fallback: in LiveContainer the guest may have no HOME, which makes
# os.UserConfigDir fail and the app exit at startup.
main_go = "main.go"
s = open(main_go).read()
old = 'import (\n\t"log"'
new = 'import (\n\t"log"\n\t"os"'
assert old in s, "main import anchor not found"
s = s.replace(old, new, 1)
old = "\tdebug.SetGCPercent(25)"
new = "\tdebug.SetGCPercent(25)\n\tif _, err := os.UserConfigDir(); err != nil {\n\t\tos.Setenv(\"HOME\", os.TempDir())\n\t}"
assert old in s, "main body anchor not found"
s = s.replace(old, new, 1)
open(main_go, "w").write(s)
print("main patched ok")

# iOS: start in theater mode so the video fills the phone screen.
s = open(app_go).read()
old = "\t\tfeed: &page{title: \"推荐\", next: c.Feed}, tabPages: map[int]*page{}}"
new = "\t\tfeed: &page{title: \"推荐\", next: c.Feed}, tabPages: map[int]*page{}, theater: runtime.GOOS == \"ios\"}"
assert old in s, "theater anchor not found"
s = s.replace(old, new, 1)
open(app_go, "w").write(s)
print("theater patched ok")

# iOS status bar: push stage top overlays below it.
s = open(ui_go).read()
old = "func (a *app) zoomScale() float32 {"
new = "func stageTopPad() float32 { return onOff(runtime.GOOS == \"ios\", float32(74), 14) }\n\nfunc (a *app) zoomScale() float32 {"
assert old in s, "stageTopPad anchor not found"
s = s.replace(old, new, 1)
open(ui_go, "w").write(s)
for fname in ["hg_player.go", "bili_player.go", "rr_player.go", "bili_live.go"]:
    p = os.path.join("internal", "app", fname)
    s = open(p).read()
    old = "Padding(14, padR, 28, padL)"
    assert old in s, fname + " top overlay anchor not found"
    s = s.replace(old, "Padding(stageTopPad(), padR, 28, padL)", 1)
    open(p, "w").write(s)
p = os.path.join("internal", "app", "tv_player.go")
s = open(p).read()
old = "Padding(12, padR, 12, padL)"
assert old in s, "tv top overlay anchor not found"
s = s.replace(old, "Padding(stageTopPad(), padR, 12, padL)", 1)
open(p, "w").write(s)
print("status bar patched ok")

# iOS white bands: black root background, bars hidden by default.
swift = os.path.join("..", "mygo-patched", "internal", "mobile", "ios", "Sources", "MyGoHost", "App.swift")
s = open(swift).read()
old = "view.backgroundColor = .systemBackground"
assert old in s, "swift bg anchor not found"
s = s.replace(old, "view.backgroundColor = .black", 1)
old = "var barsHidden = false"
assert old in s, "barsHidden anchor not found"
s = s.replace(old, "var barsHidden = true", 1)
open(swift, "w").write(s)
print("white bands patched ok")

# iOS: force dark palette so safe-area bands are black, not light.
s = open(ui_go).read()
old = "pal = paletteFor(a.orbitIsDark(), a.mode)"
assert old in s, "palette anchor not found"
s = s.replace(old, "pal = paletteFor(runtime.GOOS == \"ios\" || a.orbitIsDark(), a.mode)", 1)
open(ui_go, "w").write(s)
print("dark palette patched ok")

# iOS immersive: report zero safe-area insets so content fills the screen.
s = open(swift).read()
old = "var s = holder == nil ? safeAreaInsets : .zero"
assert old in s, "safeArea report anchor not found"
s = s.replace(old, "var s = UIEdgeInsets.zero", 1)
old = "if holder == nil, let top = (superview?.next as? ScreenController)?.topInset { s.top = max(s.top, top) }"
assert old in s, "topInset anchor not found"
s = s.replace(old, "", 1)
open(swift, "w").write(s)
print("immersive patched ok")

# iOS: top bars below Dynamic Island while content stays immersive.
s = open(ui_go).read()
old = "func stageTopPad() float32"
assert old in s, "stageTopPad anchor not found"
s = s.replace(old, "func topPad() float32 { return onOff(runtime.GOOS == \"ios\", float32(74), 0) }\n\nfunc stageTopPad() float32", 1)
open(ui_go, "w").write(s)
for fname in ["ui.go", "hg_ui.go", "bili_ui.go", "fq_ui.go", "rr_ui.go", "tv_ui.go", "yt_ui.go", "fq_reader.go"]:
    p = os.path.join("internal", "app", fname)
    s = open(p).read()
    old = "Height(topBarHeight).Padding(0,"
    assert old in s, fname + " topbar anchor not found"
    s = s.replace(old, "Height(topBarHeight+topPad()).Padding(topPad(),", 1)
    open(p, "w").write(s)
print("island patched ok")
