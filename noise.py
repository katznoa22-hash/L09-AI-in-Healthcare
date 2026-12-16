"""Controlled, reproducible noise injection (standard library only).

Noise rate: the number of modified units is n = int(level * N + 0.5), where N is the number
of eligible units (ASCII letters for character noise, word tokens for word noise).
n distinct positions are drawn with random.Random(seed).sample, so no unit is modified twice.

    uv run noise.py FILE --type char --level 0.2 --seed 42
    uv run noise.py FILE --type word --level 0.4 --seed 42
"""
import argparse
import random
import re
import sys

DEFAULT_SEED = 42
_ROWS = ["qwertyuiop", "asdfghjkl", "zxcvbnm"]
NEIGHBORS = {}  # letter -> adjacent keys on a QWERTY keyboard (same row, left/right, and rows above/below)
for r, row in enumerate(_ROWS):
    for c, ch in enumerate(row):
        near = {row[c - 1] if c > 0 else "", row[c + 1] if c + 1 < len(row) else ""}
        for dr in (-1, 1):
            if 0 <= r + dr < 3:
                other = _ROWS[r + dr]
                near |= {other[i] for i in (c - 1, c) if 0 <= i < len(other)} if dr == 1 else \
                        {other[i] for i in (c, c + 1) if 0 <= i < len(other)}
        NEIGHBORS[ch] = sorted(near - {""})

RANDOM_WORDS = ["banana", "spaceship", "violin", "umbrella", "bicycle", "mountain", "pineapple",
                "telescope", "lantern", "volcano", "sandwich", "penguin", "compass", "trumpet",
                "kangaroo", "pyramid", "marble", "harbor", "cactus", "guitar", "jungle", "rocket",
                "pillow", "diamond", "tornado", "blanket", "dolphin", "castle", "orchestra", "teapot"]
WORD_RE = re.compile(r"\w+")  # a word = a run of letters/digits; punctuation and whitespace stay untouched


def _check(level):
    if not 0.0 <= level <= 1.0:
        raise ValueError(f"noise level must be between 0 and 1, got {level}")


def count_for(level, total):
    """Number of units to modify: int(level * total + 0.5)."""
    return int(level * total + 0.5)


def char_noise(text, level, seed=DEFAULT_SEED):
    """Modify `level` of the ASCII letters: neighbor-key replacement, deletion, or swap with the next letter."""
    _check(level)
    rng = random.Random(seed)
    letters = [i for i, ch in enumerate(text) if ch.isascii() and ch.isalpha()]
    chosen = sorted(rng.sample(letters, count_for(level, len(letters))))
    chosen_set, out = set(chosen), list(text)
    for i in chosen:
        op = rng.choice(["replace", "delete", "swap"])
        nxt = i + 1
        if op == "swap" and not (nxt < len(text) and text[nxt].isascii() and text[nxt].isalpha()
                                 and nxt not in chosen_set):
            op = "replace"  # swap partner must be an unselected letter, so no position is modified twice
        if op == "swap":
            out[i], out[nxt] = text[nxt], text[i]
        elif op == "delete":
            out[i] = ""
        else:
            new = rng.choice(NEIGHBORS[text[i].lower()])
            out[i] = new.upper() if text[i].isupper() else new
    return "".join(out)


def word_noise(text, level, seed=DEFAULT_SEED):
    """Replace `level` of the words with random unrelated English words."""
    _check(level)
    rng = random.Random(seed)
    words = list(WORD_RE.finditer(text))
    chosen = sorted(rng.sample(range(len(words)), count_for(level, len(words))))
    out, last = [], 0
    for k in chosen:
        m = words[k]
        new = rng.choice([w for w in RANDOM_WORDS if w != m.group().lower()])
        out += [text[last:m.start()], new.capitalize() if m.group()[0].isupper() else new]
        last = m.end()
    return "".join(out) + text[last:]


def main(argv=None):
    ap = argparse.ArgumentParser(description="Inject controlled noise into a text file (original is never modified).")
    ap.add_argument("file")
    ap.add_argument("--type", choices=["char", "word"], required=True)
    ap.add_argument("--level", type=float, required=True, help="fraction between 0 and 1")
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED)
    a = ap.parse_args(argv)
    with open(a.file, encoding="utf-8") as f:
        text = f.read()
    try:
        fn = char_noise if a.type == "char" else word_noise
        result = fn(text, a.level, a.seed)
    except ValueError as e:
        sys.exit(f"error: {e}")
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    sys.stdout.write(result)


if __name__ == "__main__":
    main()
