# /// script
# requires-python = ">=3.10"
# dependencies = ["sentence-transformers", "rapidfuzz"]
# ///
"""Similarity tools for the translation-loop evals (Step 6).

    uv run judge_tools.py FILE_A FILE_B     -> JSON with levenshtein_sim, cosine_sim, cosine_dist
    uv run judge_tools.py --selftest        -> instructor self-test table (ORIG vs R1 / R3)

levenshtein_sim = 1 - Levenshtein(a, b) / max(len(a), len(b))        (1.0 for two empty strings)
cosine_sim      = dot(u, v) with u, v the L2-normalised sentence embeddings (384-dim)
cosine_dist     = 1 - cosine_sim
Only JSON goes to stdout; diagnostics and library logging go to stderr.
"""
import argparse
import json
import os
import sys
from functools import lru_cache
from pathlib import Path

os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"
SELFTEST_DIR = Path(__file__).resolve().parent / "tests" / "selftest"
REFERENCE = {  # instructor's approximate reference values (printed for comparison only, never used in calculations)
    "ORIG vs R1": (0.73, 0.98, 0.02),
    "ORIG vs R3": (0.76, 0.68, 0.32),
}


@lru_cache(maxsize=1)
def _model():
    """Load the local embedding model once per process (uses the default Hugging Face cache)."""
    import logging
    from sentence_transformers import SentenceTransformer
    logging.disable(logging.WARNING)
    return SentenceTransformer(MODEL_NAME)


def levenshtein_sim(a, b):
    from rapidfuzz.distance import Levenshtein
    longest = max(len(a), len(b))
    return 1.0 if longest == 0 else 1.0 - Levenshtein.distance(a, b) / longest


def cosine_sim(a, b):
    u, v = _model().encode([a, b], normalize_embeddings=True, show_progress_bar=False)
    return float(u @ v)  # both vectors are unit length, so the dot product is the cosine


def cosine_dist(a, b, sim=None):
    return 1.0 - (cosine_sim(a, b) if sim is None else sim)


def compare(a, b):
    """All three metrics at full precision; the cosine similarity is computed once and reused."""
    sim = cosine_sim(a, b)
    return {"levenshtein_sim": levenshtein_sim(a, b), "cosine_sim": sim, "cosine_dist": cosine_dist(a, b, sim)}


def read_text(path):
    text = Path(path).read_text(encoding="utf-8")
    return text[:-1] if text.endswith("\n") else text  # drop only the single trailing newline


def selftest():
    orig, r1, r3 = (read_text(SELFTEST_DIR / f"{n}.txt") for n in ("orig", "r1", "r3"))
    print(f"Model: {MODEL_NAME} (local cache), dimension {getattr(_model(), "get_embedding_dimension", _model().get_sentence_embedding_dimension)()}")
    print(f"ORIG: {orig}\nR1:   {r1}\nR3:   {r3}\n")
    header = f"{'Pair':<12}{'Levenshtein Similarity':>24}{'Cosine Similarity':>20}{'Cosine Distance':>18}"
    print(header + "\n" + "-" * len(header))
    for name, other in (("ORIG vs R1", r1), ("ORIG vs R3", r3)):
        m = compare(orig, other)
        print(f"{name:<12}{m['levenshtein_sim']:>24.4f}{m['cosine_sim']:>20.4f}{m['cosine_dist']:>18.4f}")
        ref = REFERENCE[name]
        print(f"{'  reference':<12}{ref[0]:>24.2f}{ref[1]:>20.2f}{ref[2]:>18.2f}   (instructor ref.)")
    print("\nValues above are computed live; rounding is for display only.")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Levenshtein and cosine similarity between two text files.")
    ap.add_argument("files", nargs="*", metavar="FILE", help="FILE_A FILE_B")
    ap.add_argument("--selftest", action="store_true", help="run the instructor self-test")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if len(a.files) != 2:
        ap.error("provide FILE_A and FILE_B, or use --selftest")
    json.dump(compare(read_text(a.files[0]), read_text(a.files[1])), sys.stdout, ensure_ascii=False)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
