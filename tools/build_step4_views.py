"""Step 4: single source for the comparison table -> results/step4_comparison.md and a view page for the screenshot."""
import html
from pathlib import Path
R = Path(__file__).resolve().parent.parent / "results"
H = ["Original", "Blind Translation", "Same Session", "Type of Difference", "Impact on Meaning"]
ROWS = [
 ("Background:", "Context:", "Background:", "Wording (heading)", "Minor; label changed in blind only"),
 ("timely image interpretation", "rapid interpretation of the images", "rapid interpretation of the images", "Wording (timely → rapid), originates at the French hop", "Potential semantic shift (impact uncertain): speed vs. timeliness; shared by both"),
 ("1,240 fundus photographs; five board-certified ophthalmologists", "identical", "identical", "None", "None; numbers and terms preserved"),
 ("94.1% sensitivity and 89.7% specificity", "sensitivity of 94.1% and a specificity of 89.7%", "same as blind", "Word order only", "None; all values preserved"),
 ("physicians reached 90.3% and 92.5%, respectively (p = 0.03)", "physicians achieved 90.3% and 92.5%, respectively (p = 0.03)", "same as blind", "Verb change", "None; statistics intact"),
 ("Performance declined markedly in images of poor quality", "Performance drops markedly on poor-quality images", "Performance declines markedly in poor-quality images", "Tense (past → present)", "Possible shift: may read as a general claim rather than a past finding"),
 ("intervals overlapped for mild disease", "overlap in mild cases of the disease", "overlap in the mild form of the disease", "Wording + tense", "Possible shift: 'cases' may refer to patients rather than disease severity (blind)"),
 ("ambiguous cases", "unclear cases", "unclear cases", "Synonym", "Minor"),
 ("suggests that", "shows that", "indicates that", "Strength of conclusion", "Potential semantic shift (impact uncertain): 'shows' may state the conclusion more strongly than 'suggests'; 'indicates' is closer"),
 ("physician oversight", "medical supervision", "medical supervision", "Terminology", "Potential semantic shift (impact uncertain): 'supervision' may be broader than 'oversight'; both outputs"),
 ("essential before clinical deployment", "essential before any clinical deployment", "same as blind", "Added word 'any'", "Minor emphasis"),
 ("may reduce missed diagnoses", "identical", "identical", "None", "None; hedge ('may') and 'missed' preserved"),
]
md = "| " + " | ".join(H) + " |\n|" + "---|" * len(H) + "\n" + "\n".join("| " + " | ".join(r) + " |" for r in ROWS) + "\n"
(R / "step4_comparison.md").write_text(md, encoding="utf-8")
page = ('<!doctype html><meta charset="utf-8"><title>Step 4 comparison (saved results)</title><style>body{font:13px/1.35 Segoe UI,Arial;margin:8px}'
        'table{border-collapse:collapse;width:100%}th,td{border:1px solid #bbb;padding:3px 6px;vertical-align:top}th{background:#e8eef7}</style>'
        '<h3 style="margin:0 0 6px">Step 4 comparison: original vs blind vs same-session (from results/step4_comparison.md)</h3><table><tr>'
        + "".join(f"<th>{h}</th>" for h in H) + "</tr>" + "".join("<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in r) + "</tr>" for r in ROWS) + "</table>")
(R / "step4_comparison_view.html").write_text(page, encoding="utf-8")
print("ok", len(ROWS), "rows")
