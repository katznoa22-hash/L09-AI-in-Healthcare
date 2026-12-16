"""Reusable real-screenshot utility (Windows). Captures ONLY a dedicated console window.

Usage:
  uv run --with pillow python tools/shot.py run --out screenshots/NAME.png --title "L09 step" -- <powershell command>
  uv run --with pillow python tools/shot.py file --out screenshots/NAME.png --title "L09 view" -- <path-to-text-or-image>

`run` opens a real classic console window, executes the command in it for real, tees the raw output
to results/evidence/<NAME>.txt (supporting evidence), captures the window rect, then closes it.
`file` opens an image (e.g. a generated graph) in a bordered viewer window and captures that window.
Nothing is rendered or reconstructed: the PNG is a screen grab of the real window.
"""
import argparse, ctypes, os, subprocess, sys, tempfile, time
from ctypes import wintypes
from pathlib import Path
from PIL import ImageGrab

ROOT = Path(__file__).resolve().parent.parent
import shutil
PWSH = shutil.which("pwsh.exe") or "powershell.exe"  # pwsh 7 does not render native stderr as red errors
u32 = ctypes.windll.user32
try: ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception: pass

def find_window(title):
    found = []
    cb = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def enum(h, _):
        n = u32.GetWindowTextLengthW(h)
        if n and u32.IsWindowVisible(h):
            b = ctypes.create_unicode_buffer(n + 1); u32.GetWindowTextW(h, b, n + 1)
            if title in b.value: found.append(h)
        return True
    u32.EnumWindows(cb(enum), 0)
    return found[0] if found else None

PXH = 560
def grab(hwnd, out):
    u32.ShowWindow(hwnd, 9); u32.MoveWindow(hwnd, 30, 30, 1150, PXH, True); time.sleep(0.5); u32.SetWindowPos(hwnd, -1, 0, 0, 0, 0, 0x0001 | 0x0002)  # topmost
    u32.SetForegroundWindow(hwnd); time.sleep(1.0)
    r = wintypes.RECT(); ctypes.windll.dwmapi.DwmGetWindowAttribute(hwnd, 9, ctypes.byref(r), ctypes.sizeof(r))  # visible frame, no shadow
    img = ImageGrab.grab(bbox=(max(r.left, 0), max(r.top, 0), r.right, r.bottom), all_screens=True)
    Path(out).parent.mkdir(parents=True, exist_ok=True); img.save(out)
    return img.size

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("mode", choices=["run", "file"])
    ap.add_argument("--out", required=True); ap.add_argument("--title", default="L09 capture")
    ap.add_argument("--cols", type=int, default=120); ap.add_argument("--lines", type=int, default=20); ap.add_argument("--px-height", type=int, default=560); ap.add_argument("--wait", type=int, default=450, help="max seconds to wait for the command")
    global PXH; argv = sys.argv[1:]; sep = argv.index("--"); a = ap.parse_args(argv[:sep]); PXH = a.px_height; cmd = " ".join(argv[sep + 1:])
    name = Path(a.out).stem; ev = ROOT / "results" / "evidence"; ev.mkdir(parents=True, exist_ok=True)
    log = ev / f"{name}.txt"; done = Path(tempfile.gettempdir()) / f"{name}.done"; done.unlink(missing_ok=True)
    if a.mode == "file":
        cmd = f"Start-Process -Wait -FilePath '{cmd}'"  # fallback viewer; prefer 'run' with a text summary
    ps = (f"$Host.UI.RawUI.WindowTitle='{a.title}'; [Console]::OutputEncoding=[Text.Encoding]::UTF8; "
          f"$env:PYTHONUTF8='1'; $env:NO_COLOR='1'; $PSStyle.OutputRendering='PlainText'; $env:PYTHONWARNINGS='ignore'; Set-Location -LiteralPath '{ROOT}'; function prompt {{'L09> '}}; "
          f"try{{$w=$Host.UI.RawUI.WindowSize;$w.Width={a.cols};$w.Height={a.lines};$b=$Host.UI.RawUI.BufferSize;$b.Width={a.cols};$Host.UI.RawUI.BufferSize=$b;$Host.UI.RawUI.WindowSize=$w}}catch{{}}; "
          f"Write-Host 'L09> {cmd.replace(chr(39), chr(34))}' -ForegroundColor Cyan; "
          f"& {{ {cmd} }} 2>&1 | Tee-Object -FilePath '{log}'; "
          f"Write-Host ('[exit ' + $LASTEXITCODE + '] ' + (Get-Date -Format s)) -ForegroundColor DarkGray; "
          f"New-Item -ItemType File -Force '{done}' | Out-Null; Start-Sleep 120")
    p = subprocess.Popen(["conhost.exe", PWSH, "-NoProfile", "-Command", ps])
    for _ in range(a.wait * 2):
        if done.exists(): break
        time.sleep(0.5)
    else: p.kill(); sys.exit("timeout: command did not finish")
    time.sleep(1.5); h = find_window(a.title)
    if not h: p.kill(); sys.exit("window not found")
    print("captured", a.out, grab(h, a.out), "evidence:", log)
    subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)

if __name__ == "__main__": main()
