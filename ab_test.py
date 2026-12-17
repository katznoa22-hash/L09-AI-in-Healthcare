"""Step 11: paired one-sided permutation test, Version B vs Version A (local only, no model calls).

    py ab_test.py          -> results/ab.md   (refuses to run until results/B.csv exists)

H0: Version B is not better than A.  H1: B is better (mean of B - A > 0).
Pairs: (text, noise, level). Primary = all technically completed pairs with scores in both versions (incl. non-translation outputs).
Sensitivity = pairs structurally valid in both versions (needs results/<V>-condition-status.csv from tools/audit_status.py).
Permutation: 10,000 random sign flips of the paired differences, random.Random(0).
p = (1 + #{flipped mean >= observed mean}) / (1 + 10,000); the plain proportion #/10,000 is reported too.
Effect size = mean(diff) / sample SD(diff, ddof=1); "undefined" when n < 2 or SD = 0. No missing value is ever imputed."""
import csv, hashlib, json, random, statistics as st, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
METRICS = ["judge_score", "cosine_sim"]
ALPHA, N_PERM, SEED = 0.05, 10_000, 0


def key(r): return (r["text"], r["noise"], float(r["level"]))


def perm_test(diffs, n_perm=N_PERM, seed=SEED):
    """One-sided paired sign-flip permutation test. Returns dict (p values None when there are no pairs)."""
    n = len(diffs)
    if n == 0: return dict(n=0, mean_diff=None, p=None, p_plain=None, effect=None, effect_note="no matched pairs")
    obs = sum(diffs) / n; rng = random.Random(seed); ge = 0
    for _ in range(n_perm):
        if sum(d if rng.random() < 0.5 else -d for d in diffs) / n >= obs - 1e-12: ge += 1
    sd = st.stdev(diffs) if n > 1 else None
    if sd is None: eff, note = None, "undefined (n < 2)"
    elif sd == 0: eff, note = None, "undefined (zero variance of differences)"
    else: eff, note = obs / sd, ""
    return dict(n=n, mean_diff=obs, p=(1 + ge) / (1 + n_perm), p_plain=ge / n_perm, effect=eff, effect_note=note)


def check_inputs(a_row, b_row, ckpt_a=None, ckpt_b=None):
    """Raise ValueError unless the pair describes the same condition and (when checkpoints are given) identical inputs."""
    if a_row["id"] != b_row["id"] or key(a_row) != key(b_row): raise ValueError(f"pair mismatch: {a_row['id']} vs {b_row['id']}")
    if ckpt_a is not None:
        h = lambda c: (hashlib.sha256(c["original"].encode()).hexdigest(), hashlib.sha256(c["noisy"].encode()).hexdigest())
        if h(ckpt_a) != h(ckpt_b): raise ValueError(f"input hash mismatch for {a_row['id']}")


def analyse(rows_a, rows_b, valid_a=None, valid_b=None, planned=None, ckpts=None):
    """rows_*: list of csv dicts. valid_*: set of ids structurally valid (or None). ckpts: (dirA, dirB) to hash-check inputs."""
    A, B = {key(r): r for r in rows_a}, {key(r): r for r in rows_b}
    assert len(A) == len(rows_a) and len(B) == len(rows_b), "duplicate conditions"
    pairs, excluded = [], []
    for k in sorted(set(A) | set(B) | set(planned or [])):
        if k in A and k in B:
            ca = cb = None
            if ckpts:
                ca, cb = (json.loads((d / f"{A[k]['id']}.json").read_text(encoding="utf-8")) for d in ckpts)
            check_inputs(A[k], B[k], ca, cb); pairs.append((A[k], B[k]))
        else:
            excluded.append((f"{k[0]}-{k[1]}{round(k[2] * 100):02d}", "missing in A and B" if k not in A and k not in B else "missing in A" if k not in A else "missing in B"))
    out = {"n_pairs": len(pairs), "excluded": excluded, "primary": {}, "sensitivity": {}}
    for m in METRICS:
        f = float if m == "cosine_sim" else int
        sets = {"primary": pairs, "sensitivity": [p for p in pairs if valid_a is not None and valid_b is not None and p[0]["id"] in valid_a and p[1]["id"] in valid_b]}
        for name, ps in sets.items():
            res = perm_test([f(b[m]) - f(a[m]) for a, b in ps])
            res.update(mean_a=st.fmean(f(a[m]) for a, _ in ps) if ps else None, mean_b=st.fmean(f(b[m]) for _, b in ps) if ps else None)
            out[name][m] = res
    return out


def fmt(v, d=4): return "N/A" if v is None else f"{v:.{d}f}"


def render(res, n_valid_a, n_valid_b, comp):
    L = ["# A/B test: Version B vs Version A (paired one-sided permutation test)", "",
         "H0: Version B is not better than Version A. H1: Version B is better (mean of B - A > 0). Alpha = 0.05. 10,000 random sign flips, seed 0.",
         "p = (1 + #flips with mean >= observed) / (1 + 10,000); `p (plain)` = #/10,000. Effect size = mean difference / sample SD of differences.", "",
         "## Completion (reported separately from quality)", "", "| | Version A | Version B |", "|---|--:|--:|",
         f"| Technically completed (of 20) | {comp[0]} | {comp[1]} |", f"| Structurally valid translations | {n_valid_a} | {n_valid_b} |", "",
         f"Matched pairs with scores in both versions: **{res['n_pairs']}**. Excluded: {len(res['excluded'])}.", ""]
    if res["excluded"]:
        L += ["| Excluded pair | Reason |", "|---|---|"] + [f"| {i} | {r} |" for i, r in res["excluded"]] + [""]
    for name, title in (("primary", "Primary: all technically completed matched pairs (end-to-end, incl. non-translation outputs)"),
                        ("sensitivity", "Sensitivity: pairs structurally valid in both versions (automated heuristic)")):
        L += [f"## {title}", "", "| Metric | Pairs | Mean A | Mean B | Mean diff (B-A) | p (one-sided) | p (plain) | Effect size | p < 0.05 |", "|---|--:|--:|--:|--:|--:|--:|--:|---|"]
        for m in METRICS:
            r = res[name][m]; eff = fmt(r["effect"], 3) if r["effect"] is not None else (r["effect_note"] or "N/A")
            L.append(f"| {m} | {r['n']} | {fmt(r['mean_a'])} | {fmt(r['mean_b'])} | {fmt(r['mean_diff'])} | {fmt(r['p'])} | {fmt(r['p_plain'])} | {eff} | "
                     f"{'N/A' if r['p'] is None else 'yes' if r['p'] < ALPHA else 'no'} |")
        L.append("")
    L += ["Notes: descriptive small-sample analysis; with few pairs the number of distinct sign patterns (2^n) is limited, so p-values are coarse. "
          "Missing measurements are excluded, never imputed. Structural validity is an automated heuristic."]
    return "\n".join(L) + "\n"


def main():
    rd = lambda p: list(csv.DictReader((ROOT / p).open(encoding="utf-8", newline="")))
    if not (ROOT / "results/B.csv").exists(): sys.exit("results/B.csv does not exist yet: run Version B first (Step 11B). No ab.md written.")
    a, b = rd("results/A.csv"), rd("results/B.csv")
    stat = lambda v: {r["id"]: r for r in rd(f"results/{v}-condition-status.csv")} if (ROOT / f"results/{v}-condition-status.csv").exists() else None
    sa, sb = stat("A"), stat("B")
    valid = lambda s: None if s is None else {i for i, r in s.items() if r["genuine_translation"] == "True"}
    import loop_core as lc
    planned = [(c["text"], c["noise"], c["level"]) for c in lc.conditions()]
    res = analyse(a, b, valid(sa), valid(sb), planned, (ROOT / "runs/ckpt-A", ROOT / "runs/ckpt-B"))
    md = render(res, len(valid(sa) or []), len(valid(sb)) if sb else "N/A (run tools/audit_status.py B)", (len(a), len(b)))
    (ROOT / "results/ab.md").write_text(md, encoding="utf-8"); print(md)


if __name__ == "__main__":
    main()
