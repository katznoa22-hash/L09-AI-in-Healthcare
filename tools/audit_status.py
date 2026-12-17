"""Step 8 integrity audit (local only, no model calls, prints no scores or translations).
Classifies all 20 planned conditions from the saved records and writes results/A-condition-status.csv."""
import csv, glob, json, re, sys
from collections import defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT)); import loop_core as lc
V = sys.argv[1] if len(sys.argv) > 1 else "A"
META = re.compile(r"traduction|traduire|je ne (peux|vais)|texte anglais|can't help|cannot (help|translate)|I will not|I won't|I can'?t|unable to translate|new english text", re.I)
HEB = re.compile(r"[֐-׿]")
FR_WORDS = re.compile(r"\b(le|la|les|de|des|du|et|est|un|une|dans|pour|que|sur)\b", re.I)
EN_WORDS = re.compile(r"\b(the|of|and|is|in|to|was|with|for|that)\b", re.I)
ev = "\n".join(p.read_text(encoding="utf-8") for p in (ROOT / "results/evidence").glob("step08b-*run*.txt" if V == "A" else "step11b-*run*.txt"))
csv_ids = {r["id"] for r in csv.DictReader((ROOT / f"results/{V}.csv").open(encoding="utf-8", newline=""))}
jl_ids = {json.loads(l)["id"] for l in (ROOT / f"runs/log-{V}.jsonl").read_text(encoding="utf-8").splitlines()}
rows = []
for c in lc.conditions():
    p = ROOT / "runs" / f"ckpt-{V}" / f"{c['id']}.json"
    st = json.loads(p.read_text(encoding="utf-8")) if p.exists() else None
    done = bool(st and {"fr", "he", "en", "judge"} <= set(st["steps"]) and st["metrics"])
    row = dict(id=c["id"], text=c["text"], noise=c["noise"], level=c["level"], technically_completed=done, genuine_translation=False,
               provider_blocked=False, non_translation_response=False, hop_deviation=False, status="", note="")
    if not st or not st["steps"]:
        blocked = re.search(rf"{c['id']}: claude call failed[^\[]*?\[bio\]", ev, re.S) is not None
        row.update(provider_blocked=blocked, status="provider_blocked" if blocked else "not_run", note="refused at hop 1 (EN->FR) by provider safeguard [bio]; retried once, same result; no tokens recorded" if blocked else "no record")
    elif done:
        s = st["steps"]; flags = []
        fr, he, en = (s[h]["text"] for h in ("fr", "he", "en"))
        if META.search(fr): flags.append("hop fr: meta/refusal reply")
        elif HEB.search(fr) or len(fr) < 0.4 * len(st["noisy"]) or len(FR_WORDS.findall(fr)) < 3: flags.append("hop fr: not French")
        first_heb = HEB.search(he)
        if not first_heb: flags.append("hop he: output has no Hebrew (echo/wrong language)")
        if HEB.search(en) or META.search(en) or len(EN_WORDS.findall(en)) < 3: flags.append("hop en: not an English translation (wrong language or meta reply)")
        dev = bool(first_heb and first_heb.start() > 100) and not flags
        row.update(genuine_translation=not flags and not dev, non_translation_response=bool(flags), hop_deviation=dev,
                   status="completed_non_translation" if flags else "completed_hop_deviation" if dev else "completed_genuine",
                   note="; ".join(flags) + ("; later hops processed that output as-is" if flags else "") if flags else
                        ("hop he: long non-Hebrew (Latin) text before the Hebrew translation (mixed-language output)" if dev else "all three hops passed the structural language/meta checks"))
    else:
        blocked = re.search(rf"{c['id']}: claude call failed[^\[]*?\[bio\]", ev, re.S) is not None
        row.update(provider_blocked=blocked, status="provider_blocked_after_partial" if blocked else "partial",
                   note=f"refused by provider safeguard [bio] after {len(st['steps'])} successful hop(s); hop(s) done: {','.join(st['steps'])}; no complete loop, excluded" if blocked else "incomplete checkpoint")
    rows.append(row)
cols = list(rows[0])
with (ROOT / f"results/{V}-condition-status.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, cols, lineterminator="\n"); w.writeheader(); w.writerows(rows)
n = lambda k: sum(1 for r in rows if r[k])
print(f"Planned conditions: {len(rows)}")
print(f"Technically completed (4 calls ok + metrics): {n('technically_completed')}")
print(f"  of which genuine translations:            {n('genuine_translation')}")
print(f"  of which non-translation reply:           {n('non_translation_response')}  -> {' '.join(r['id'] for r in rows if r['non_translation_response'])}")
print(f"  of which mixed-language deviation:       {n('hop_deviation')}  -> {' '.join(r['id'] for r in rows if r['hop_deviation'])}")
print(f"Provider-blocked (any hop):                {n('provider_blocked')}  -> {' '.join(r['id'] for r in rows if r['provider_blocked'])}")
print(f"Not run / partial:                          {sum(r['status'] in ('not_run', 'partial') for r in rows)}")
assert n('genuine_translation') + n('non_translation_response') + n('hop_deviation') == n('technically_completed')
ok = len(rows) == 20 and n("technically_completed") + n("provider_blocked") == 20 and csv_ids == jl_ids == {r["id"] for r in rows if r["technically_completed"]}
print("\nCompletion by noise type and level (technical / genuine / blocked of 4 texts):")
print(f"  {'condition':<10}{'technical':>10}{'genuine':>9}{'blocked':>9}")
g = defaultdict(list)
for r in rows: g[(r["noise"], r["level"])].append(r)
for (k, lv), rs in g.items():
    print(f"  {k + ' ' + str(int(lv * 100)) + '%':<10}{sum(x['technically_completed'] for x in rs):>8}/4{sum(x['genuine_translation'] for x in rs):>7}/4{sum(x['provider_blocked'] for x in rs):>7}/4")
l40 = [r for r in rows if r["level"] == 0.4]
print(f"  40% overall (char+word): technical {sum(r['technically_completed'] for r in l40)}/8, genuine {sum(r['genuine_translation'] for r in l40)}/8, blocked {sum(r['provider_blocked'] for r in l40)}/8")
print("\nCross-checks: CSV ids == JSONL ids == completed checkpoints:", csv_ids == jl_ids == {r['id'] for r in rows if r['technically_completed']})
print("AUDIT CONSISTENT" if ok else "AUDIT INCONSISTENT"); sys.exit(0 if ok else 1)
