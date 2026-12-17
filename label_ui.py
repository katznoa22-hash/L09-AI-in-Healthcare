"""Blind human labeling interface (Step 10A). Tkinter, Hebrew UI, English texts. Shows anonymous numbers only.
    py label_ui.py [--csv results/human.csv]
Every click is saved immediately to the CSV (column human_kept = yes/no); reopening resumes where you stopped."""
import argparse, csv, os, tempfile, time
import tkinter as tk
from tkinter import messagebox
from pathlib import Path

FIELDS = ["id", "original", "final", "human_kept"]
Q = "האם המשמעות של הטקסט המקורי נשמרה בטקסט הסופי?"


class Store:
    def __init__(self, path):
        self.path = Path(path); self.rows = list(csv.DictReader(self.path.open(encoding="utf-8", newline="")))
    def set(self, i, v):
        self.rows[i]["human_kept"] = v; self.save()
    def save(self):
        tmp = self.path.with_suffix(".tmp")
        with tmp.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, FIELDS, lineterminator="\n"); w.writeheader(); w.writerows(self.rows)
        for _ in range(5):
            try: os.replace(tmp, self.path); return
            except PermissionError: time.sleep(0.3)
        raise PermissionError("cannot save")
    def done(self): return sum(r["human_kept"] in ("yes", "no") for r in self.rows)
    def first_open(self): return next((i for i, r in enumerate(self.rows) if r["human_kept"] not in ("yes", "no")), len(self.rows) - 1)


class App:
    def __init__(self, root, store):
        self.s, self.root, self.i = store, root, store.first_open()
        root.title("תיוג אנושי עיוור"); root.geometry("1100x780"); root.configure(bg="#f5f6f8")
        F = "Segoe UI"
        self.head = tk.Label(root, font=(F, 15, "bold"), bg="#f5f6f8"); self.head.pack(pady=(14, 2))
        tk.Label(root, text=Q, font=(F, 16), bg="#f5f6f8", fg="#1a3d6d").pack(pady=(0, 8))
        self.t = {}
        for key, title in (("original", "הטקסט המקורי (English)"), ("final", "הטקסט הסופי (English)")):
            tk.Label(root, text=title, font=(F, 12, "bold"), bg="#f5f6f8", anchor="e").pack(fill="x", padx=30)
            box = tk.Text(root, height=8, wrap="word", font=("Georgia", 13), padx=14, pady=10, bg="white", relief="solid", bd=1, spacing2=4)
            box.tag_configure("ltr", justify="left"); box.pack(fill="both", expand=True, padx=30, pady=(2, 10)); self.t[key] = box
        bf = tk.Frame(root, bg="#f5f6f8"); bf.pack(pady=6)
        self.yes = tk.Button(bf, text="כן – המשמעות נשמרה", font=(F, 14, "bold"), width=22, height=2, bd=0, command=lambda: self.answer("yes"))
        self.no = tk.Button(bf, text="לא – המשמעות השתנתה", font=(F, 14, "bold"), width=22, height=2, bd=0, command=lambda: self.answer("no"))
        self.yes.grid(row=0, column=0, padx=12); self.no.grid(row=0, column=1, padx=12)
        nf = tk.Frame(root, bg="#f5f6f8"); nf.pack(pady=6)
        self.prev = tk.Button(nf, text="◀ השאלה הקודמת", font=(F, 11), width=18, command=lambda: self.go(-1))
        self.next = tk.Button(nf, text="השאלה הבאה ▶", font=(F, 11), width=18, command=lambda: self.go(1))
        self.fin = tk.Button(nf, text="סיום ושליחה", font=(F, 11, "bold"), width=18, command=self.finish)
        self.prev.grid(row=0, column=0, padx=8); self.next.grid(row=0, column=1, padx=8); self.fin.grid(row=0, column=2, padx=8)
        self.status = tk.Label(root, font=(F, 11), bg="#f5f6f8", fg="#555"); self.status.pack(pady=(4, 12))
        self.show()

    def show(self):
        r = self.s.rows[self.i]
        self.head.config(text=f"שאלה {self.i + 1}/{len(self.s.rows)}")
        for k, box in self.t.items():
            box.config(state="normal"); box.delete("1.0", "end"); box.insert("1.0", r[k], "ltr"); box.config(state="disabled")
        v = r["human_kept"]
        self.yes.config(bg="#2e9e5b" if v == "yes" else "#cfe8d8", fg="white" if v == "yes" else "black")
        self.no.config(bg="#c94a4a" if v == "no" else "#f0d2d2", fg="white" if v == "no" else "black")
        self.prev.config(state="normal" if self.i else "disabled"); self.next.config(state="normal" if self.i < len(self.s.rows) - 1 else "disabled")
        self.status.config(text=f"נענו {self.s.done()} מתוך {len(self.s.rows)} · התשובות נשמרות אוטומטית ואפשר לשנות אותן בכל שלב")

    def answer(self, v):
        self.s.set(self.i, v)
        if self.i < len(self.s.rows) - 1: self.i += 1
        self.show()

    def go(self, d): self.i = max(0, min(len(self.s.rows) - 1, self.i + d)); self.show()

    def finish(self):
        miss = [i + 1 for i, r in enumerate(self.s.rows) if r["human_kept"] not in ("yes", "no")]
        if miss: return messagebox.showwarning("חסרות תשובות", "עדיין לא נענו שאלות: " + ", ".join(map(str, miss)))
        if messagebox.askyesno("אישור סופי", "לשלוח את כל 10 התשובות? אפשר עדיין לחזור ולשנות לפני האישור."):
            self.s.path.with_name("human-submitted.txt").write_text("submitted " + time.strftime("%Y-%m-%dT%H:%M:%S") + "\n", encoding="utf-8")
            messagebox.showinfo("תודה", "התשובות נשמרו. אפשר לסגור את החלון."); self.root.destroy()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--csv", default=str(Path(__file__).parent / "results" / "human.csv"))
    root = tk.Tk(); App(root, Store(ap.parse_args().csv)); root.mainloop()
