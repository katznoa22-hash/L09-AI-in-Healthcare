# Final project audit (Step 12) — strict-evaluator self-review

Generated checks: `tools/verify_final.py` (numbers), `tools/audit_repo.py` (files, links, secrets), `tools/token_audit.py`. Severity: **Critical** (invalidates a result), **Major** (a required item not met), **Minor** (presentation or limited-scope issue), **Resolved**.

| Requirement | Evidence | Status | Remaining issue |
|---|---|---|---|
| 1 Setup, local embedding model (384-d) | `screenshots/setup-embedding-model-check.png` | Resolved | — |
| 2 Four texts, 60–100 words, four genres | `tools/validate_texts.py`, `texts/` | Resolved | t4 is 85 words by whitespace split, 88 by `\w+` (documented) |
| 3 Three Haiku sub-agents (A) | `.claude/agents/`, `versions/A/`, registration check | Resolved | — |
| 4 First loop + context leakage 📸 | real agent transcripts report, five versions, comparison | Minor | n = 1 comparison, descriptive only; five-version and comparison images are rendered views of saved results (labeled); same-session translation tokens not recorded |
| 5 Noise, seed 42, 5 conditions | `noise.py`, `tools/validate_noise.py` | Resolved | — |
| 6 Levenshtein + cosine self-test 📸 | `step06-similarity-selftest.png` matches instructor values | Resolved | — |
| 7 Independent judge, rubric | `.claude/agents/judge.md`, one required test | Minor | judge test went through a headless session with a Haiku orchestrator; one test only |
| 8 20 loops, Version A | `results/A.csv`, status CSV, run logs | **Major** | 16/20 technically completed, 11 structurally valid; 4 provider-blocked (cannot be fixed without bypassing the safety filter, which is not allowed) |
| 9 Noise graph + analysis 📸 | `results/noise-A.png`, README Step 9 | Minor | n ≤ 4 per point, depressed baseline from non-translations, 40% biased |
| 10 Blind human labels, confusion matrices 📸 | `human.csv`, `confusion.md/png`, verified | **Major** | manual labels by the student without judge scores or metrics, but AI assistance was consulted for comparison (not fully independent); only 10 samples, 2 positives |
| 11 Version B, paired permutation test 📸 | `B.csv`, `ab.md`, verified independently | **Major** | B completed 15/20; 15 pairs (10 valid in both); improvement not demonstrated; dependent observations |
| 12 evals.md one page | rendered to PDF with a browser print engine: 1 page (not committed) | Resolved | — |
| 10/90 token audit | `results/token-audit.md`, README | Minor | CLI estimates, not billing; unrecorded: Step 4 same-session translation, Step 7 orchestrator, failed calls, main coding conversation |
| Five mandatory screenshots | `screenshots/`, README table | Minor | live-run capture of Version B was a lock screen and was deleted; progress shown from saved raw log (labeled); title bars show faint translucency of the app behind (no personal data) |
| Repository hygiene | `tools/audit_repo.py` | Resolved | no secrets, PDFs, caches or temp files tracked |
| Reproducibility without paid runs | documented commands re-executed; outputs byte-identical | Resolved | model-run outputs themselves are non-deterministic and were run once |
| Instructor access | `gh api` collaborators/invitations | **Major** | repository is private; only the owner has access and no invitation is pending (not changed at this stage by instruction) |
| Personal PDF on instructor template | — | Pending | not created yet (outside Git, by instruction) |
| Process incidents | disclosed in conversation | Minor | Step 4: a Notepad window was possibly closed by an automation cleanup; Step 6: `uv cache clean` (uv cache only) — both disclosed, rules added afterwards |

**Issues found and corrected in Step 12:** (1) the usage of one successful hop inside a blocked Version B loop (`t1-word40`) was missing from the usage summary and from `ab.md` — now included and noted (total B cost $0.1575 incl. partial, $0.1561 for completed loops); (2) the dry-run "no leakage" check assumed no real outputs existed and failed once real Version B files existed — it now compares file fingerprints before and after; (3) obsolete "Pending" placeholders and a duplicated checkpoint section in the README were removed; two unreferenced screenshots were embedded; (4) PRD acceptance criteria were annotated with measured status (original wording kept); (5) the per-step tracker was archived to `results/evals-tracker.md` so that `evals.md` is the required one-page report.

## Recommended self-grade: about 80 / 100 (range 75–86)
This is my own estimate, **not** an official rubric score. The instructor's rubric may weight items differently.

- **Strengths (most of the grade):** a complete, tested pipeline for all 12 stages; real screenshots for all five checkpoints; independent recomputation of every number; careful honesty about missing data and statistics (no significance claimed, no imputation); resumable, resource-aware execution; a one-page report with a measured 10/90 audit.
- **Deductions:** the two 20-loop requirements were not met (16/20 and 15/20, about −6); the human labels were made while AI assistance was consulted and only 10 (about −5); the key hypothesis result is non-significant on a small, dependent sample (a legitimate finding, but limits the conclusions, about −3); some evidence is saved-log or rendered views and one live capture was lost (about −2); judge test via an orchestrator, estimates instead of billing data, and two process incidents (about −2); instructor access and the personal PDF are still open (not graded here, but required before submission).
