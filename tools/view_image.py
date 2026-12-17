# /// script
# dependencies = ["pillow"]
# ///
"""Show an image in its own titled tkinter window, capture only that window (same grab() as shot.py), then close itself.
    uv run tools/view_image.py IMAGE --out screenshots/NAME.png --title "L09 ..." [--width 1500]"""
import argparse, sys, time
from pathlib import Path
import tkinter as tk
from PIL import Image, ImageTk
sys.path.insert(0, str(Path(__file__).resolve().parent)); import shot
ap = argparse.ArgumentParser(); ap.add_argument("image"); ap.add_argument("--out", required=True); ap.add_argument("--title", required=True); ap.add_argument("--width", type=int, default=1500)
a = ap.parse_args()
im = Image.open(a.image); im = im.resize((a.width, round(im.height * a.width / im.width)), Image.LANCZOS)
root = tk.Tk(); root.title(a.title); root.geometry(f"{im.width}x{im.height + 40}+20+20"); root.resizable(False, False)
ph = ImageTk.PhotoImage(im); tk.Label(root, image=ph, borderwidth=0, bg="white").pack(); root.configure(bg="white"); root.attributes("-topmost", True)
def capture():
    h = shot.find_window(a.title)
    print("captured", a.out, shot.grab(h, a.out) if h else "window not found"); root.destroy()
root.after(1500, capture); root.mainloop()
