# /// script
# requires-python = ">=3.10"
# dependencies = ["matplotlib"]
# ///
"""Step 9: noise-sensitivity figure, coverage figure and summary table (local processing only, no model calls).

    uv run plot.py [--version A]   ->  results/noise-A.png, results/coverage-A.png, results/noise-summary-A.csv

Primary analysis: all technically completed loops (including non-translation replies). Sensitivity analysis:
only loops whose three hops passed the structural translation checks (automated heuristic, may misclassify).
Missing observations are never replaced by zero and never interpolated.
"""
import argparse
import csv
import statistics as st
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
LEVELS = [0.0, 0.2, 0.4]
METRICS = [("cosine_sim", "Mean cosine similarity", "#1f77b4", "o"), ("levenshtein_sim", "Mean Levenshtein similarity", "#ff7f0e", "s"),
           ("judge_over_5", "Mean judge score / 5", "#2ca02c", "^")]
COV = [("valid", "Structurally valid translation", "#2a9d8f"), ("failed", "Completed, non-translation / language failure", "#e9a23b"),
       ("blocked", "Provider-blocked (not executed)", "#8d99ae")]


def load(version):
    status = {r["id"]: r for r in csv.DictReader((ROOT / "results" / f"{version}-condition-status.csv").open(encoding="utf-8", newline=""))}
    rows = []
    for r in csv.DictReader((ROOT / "results" / f"{version}.csv").open(encoding="utf-8", newline="")):
        s = status[r["id"]]
        rows.append({"id": r["id"], "noise": r["noise"], "level": float(r["level"]), "cosine_sim": float(r["cosine_sim"]),
                     "levenshtein_sim": float(r["levenshtein_sim"]), "judge_over_5": int(r["judge_score"]) / 5,
                     "rejected": r["meaning_preserved"] == "False", "valid": s["genuine_translation"] == "True"})
    return rows, list(status.values())


def group(rows, noise, level, only_valid):
    kind = "none" if level == 0 else noise
    return [r for r in rows if r["noise"] == kind and r["level"] == level and (r["valid"] or not only_valid)]


def mean(rs, k):
    return st.fmean(r[k] for r in rs) if rs else None


def summary(rows, only_valid):
    out = []
    for noise in ("none", "char", "word"):
        for level in ([0.0] if noise == "none" else LEVELS[1:]):
            rs = group(rows, noise, level, only_valid)
            out.append({"analysis": "B_structurally_valid_only" if only_valid else "A_all_technically_completed", "noise": noise, "level": level,
                        "n_planned": 4, "n_observed": len(rs), **{k: (round(mean(rs, k), 6) if rs else "N/A") for k, *_ in METRICS},
                        "n_cosine_ge_0.85_and_judge_rejects": sum(r["cosine_sim"] >= 0.85 and r["rejected"] for r in rs) if rs else "N/A"})
    return out


def noise_figure(rows, version):
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.6), sharey=True)
    for ax, noise, title in zip(axes, ("char", "word"), ("Character noise", "Word noise")):
        ns = [len(group(rows, noise, lv, False)) for lv in LEVELS]
        for key, label, color, marker in METRICS:
            ys = [mean(group(rows, noise, lv, False), key) for lv in LEVELS]
            ax.plot([lv * 100 for lv in LEVELS], ys, color=color, marker=marker, markersize=8, linewidth=2, label=label)
        ax.set_xticks([0, 20, 40], [f"{int(lv * 100)}%\nn = {n}/4" for lv, n in zip(LEVELS, ns)])
        ax.set_title(f"{title} (seed 42)", fontsize=13)
        ax.set_xlabel("Noise level (observed loops / planned)")
        ax.set_ylim(0, 1.05)
        ax.grid(alpha=0.3)
        if ns[2] == 1:
            ax.annotate("Single completed loop (n = 1),\nnon-translation response:\nnot generalizable", xy=(40, mean(group(rows, noise, 0.4, False), "cosine_sim")),
                        xytext=(22.5, 0.86), fontsize=9, arrowprops=dict(arrowstyle="->", color="0.3"), bbox=dict(boxstyle="round", fc="white", ec="0.5"))
    axes[0].set_ylabel("Score (0-1)")
    axes[0].legend(loc="lower left", fontsize=9, framealpha=0.95)
    fig.suptitle(f"Version {version}: noise sensitivity, all technically completed loops (incl. non-translation replies)", fontsize=14)
    fig.text(0.5, 0.005, "Shared clean baseline (0%) in both panels. Missing conditions are not plotted as zero; the 40% levels are provider-blocked in part (selection bias). "
             "Means of n = 1-4 loops: descriptive only.", ha="center", fontsize=8.5)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    fig.savefig(ROOT / "results" / f"noise-{version}.png", dpi=300, facecolor="white")
    plt.close(fig)


def coverage_figure(status, version):
    cat = lambda r: "blocked" if r["provider_blocked"] == "True" else "valid" if r["genuine_translation"] == "True" else "failed"
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 5.2), gridspec_kw={"width_ratios": [1, 2]})
    total = {k: sum(cat(r) == k for r in status) for k, *_ in COV}
    bottom = 0
    for k, label, color in COV:
        pct = 100 * total[k] / len(status)
        a1.bar(0, pct, bottom=bottom, color=color, width=0.5, label=f"{label}: {total[k]}/{len(status)}")
        a1.text(0, bottom + pct / 2, f"{pct:.0f}%", ha="center", va="center", fontsize=11, color="white" if k != "failed" else "black")
        bottom += pct
    tech = total["valid"] + total["failed"]
    a1.annotate("", xy=(0.36, 0), xytext=(0.36, 100 * tech / len(status)), arrowprops=dict(arrowstyle="<->"))
    a1.text(0.4, 50 * tech / len(status), f"Technically completed\n{tech}/{len(status)} = {100 * tech / len(status):.0f}%", va="center", fontsize=9)
    a1.set_xlim(-0.4, 1.0); a1.set_xticks([0], [f"All 20 planned"]); a1.set_ylim(0, 100); a1.set_ylabel("% of planned conditions")
    a1.set_title("Overall coverage", fontsize=12)
    conds = [("none", 0.0), ("char", 0.2), ("char", 0.4), ("word", 0.2), ("word", 0.4)]
    for i, (noise, lv) in enumerate(conds):
        rs = [r for r in status if r["noise"] == noise and float(r["level"]) == lv]
        bottom = 0
        for k, _label, color in COV:
            n = sum(cat(r) == k for r in rs)
            a2.bar(i, 100 * n / 4, bottom=bottom, color=color, width=0.6)
            if n: a2.text(i, bottom + 50 * n / 4, f"{n}/4", ha="center", va="center", fontsize=10, color="white" if k != "failed" else "black")
            bottom += 100 * n / 4
    a2.set_xticks(range(5), ["No noise", "Char 20%", "Char 40%", "Word 20%", "Word 40%"]); a2.set_ylim(0, 100)
    a2.set_title("Coverage by condition (4 texts each)", fontsize=12)
    for a in (a1, a2): a.grid(axis="y", alpha=0.3); a.set_axisbelow(True)
    h, l = a1.get_legend_handles_labels()
    fig.legend(h, [x.split(":")[0] for x in l], loc="lower center", ncol=3, fontsize=9, frameon=False)
    fig.suptitle(f"Version {version}: coverage of the 20 planned conditions (mutually exclusive categories)", fontsize=14)
    fig.tight_layout(rect=(0, 0.08, 1, 0.95))
    fig.savefig(ROOT / "results" / f"coverage-{version}.png", dpi=300, facecolor="white")
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="A")
    v = ap.parse_args().version
    rows, status = load(v)
    expected = {("none", 0.0): 4, ("char", 0.2): 4, ("char", 0.4): 3, ("word", 0.2): 4, ("word", 0.4): 1}
    for (k, lv), n in expected.items():
        assert len(group(rows, k, lv, False)) == n, f"coverage mismatch for {k} {lv}"
    noise_figure(rows, v)
    coverage_figure(status, v)
    table = summary(rows, False) + summary(rows, True)
    with (ROOT / "results" / f"noise-summary-{v}.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(table[0]), lineterminator="\n"); w.writeheader(); w.writerows(table)
    print(f"Version {v}: coverage verified against the files (technically completed per condition: 4/4, 4/4, 3/4, 4/4, 1/4)")
    print("Console output masks metric values for groups with n < 2 (blind human evaluation); full values: results/noise-summary-A.csv\n")
    print(f"{'analysis':<30}{'noise':<6}{'lvl':>5}{'n':>4}{'cosine':>9}{'lev':>8}{'judge/5':>9}{'cos>=.85 & rejected':>21}")
    for r in table:
        n, hide = r["n_observed"], r["n_observed"] < 2
        cell = lambda k: "N/A" if r[k] == "N/A" else "masked" if hide else f"{r[k]:.3f}"
        print(f"{r['analysis'][:29]:<30}{r['noise']:<6}{int(r['level'] * 100):>4}%{n:>4}{cell('cosine_sim'):>9}{cell('levenshtein_sim'):>8}{cell('judge_over_5'):>9}"
              f"{'N/A' if n == 0 else 'masked' if hide else r['n_cosine_ge_0.85_and_judge_rejects']:>21}")
    print("\nFiles: results/noise-%s.png, results/coverage-%s.png, results/noise-summary-%s.csv" % (v, v, v))


if __name__ == "__main__":
    main()
