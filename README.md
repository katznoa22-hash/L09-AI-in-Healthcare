# 🩺 L09-AI-in-Healthcare

**Evaluating AI agents with the Translation Loop — does medical meaning survive English → French → Hebrew → English?**

> Lesson 09 (*Evals*) · individual assignment, Part B · classroom stages 1–12 · documents: [PRD.md](PRD.md) · [evals.md](evals.md) (one-page report) · [results/final-audit.md](results/final-audit.md)

## Executive summary
Three independent Haiku sub-agents translate four fictional healthcare texts through a three-hop loop; an independent Sonnet judge, Levenshtein and cosine similarity, ten human labels and a paired permutation test measure how much meaning survives. Everything below comes from saved run files and local Python.

- **Coverage is incomplete.** Version A completed 16 of 20 planned loops and Version B 15 of 20; the missing loops were refused by the provider's safety filter and are all 40%-noise conditions (selection bias).
- **Noise:** word noise at 20% lowered cosine and judge scores more than character noise at 20%, while Levenshtein barely moved (descriptive, n ≤ 4).
- **Metrics vs. human labels (n = 10; AI assistance was consulted while labeling, see Step 10):** judge accuracy 1.00; cosine ≥ 0.85 accuracy 0.70 with 2 false positives — a high cosine did not guarantee preserved meaning.
- **Version B vs. A:** on 15 matched pairs no statistically demonstrated improvement (judge p = 0.43, cosine p = 0.22); on the 10 pairs valid in both versions B was descriptively lower. B produced no structural failures (0/15 vs. 5/16 for A) but used ~51% more output tokens per loop.
- **Cost audit:** measured product/evaluation split of recorded tokens is 35% / 65% (CLI estimates, not billing); see below.

> **Data notice:** all source texts are synthetic and fictional (see [texts/README.md](texts/README.md)); no real patient information is used, and nothing here is medical advice.

## Research question
Does a structured prompt design (Version B) preserve medical meaning across the translation loop significantly better than simple prompts (Version A), and how do noise and context leakage affect it? (H0: B is not better than A; H1: B is better.)

## Motivation
AI-assisted diagnosis increasingly crosses language boundaries. A mistranslated dosage, symptom or negation can change a clinical meaning, so a translation pipeline must be evaluated on meaning, not only on surface similarity. All texts are fictional; no patient data is used.

## Technology stack
Python 3.13 · `uv` · sentence-transformers (`paraphrase-multilingual-MiniLM-L12-v2`, 384-d, local cache, never committed) · rapidfuzz · matplotlib · Claude Code sub-agents (Haiku translators, Sonnet judge) · Tkinter (labeling UI) · Git/GitHub.

## System architecture
```mermaid
flowchart LR
    T[Original EN text] --> N[Noise injector<br/>char/word, seed 42]
    N --> A1[Haiku EN to FR]
    A1 --> A2[Haiku FR to HE]
    A2 --> A3[Haiku HE to EN]
    A3 --> F[Final English text]
    T --> M[Metrics]
    F --> M
    M --> L[Levenshtein]
    M --> C[Cosine sim/dist]
    M --> J[Sonnet judge 1-5]
    F --> H[Human labels<br/>10 samples, seed 1]
    H --> CM[Confusion matrices<br/>judge and cosine >= 0.85]
    J --> CM
    C --> CM
    J --> S[Paired permutation test A vs B<br/>10,000 flips, seed 0]
    C --> S
```

## Installation and reproduction
Requirements: Windows, Python 3.13, [`uv`](https://docs.astral.sh/uv/), Git, Claude Code (only for the paid model runs). Model weights live in the default Hugging Face cache and are not committed.
```powershell
git clone https://github.com/katznoa22-hash/L09-AI-in-Healthcare.git ; cd L09-AI-in-Healthcare
uv run run_loop.py --version B --dry-run     # local fixtures only, no model calls
uv run plot.py                               # results/noise-A.png, coverage-A.png, noise-summary-A.csv
uv run confusion.py                          # results/confusion.md / .png from human.csv + A.csv
uv run ab_test.py                            # results/ab.md, ab-comparison.png (10,000 flips, seed 0)
py tools/verify_final.py                     # independent recomputation of all reported numbers
py tools/token_audit.py                      # results/token-audit.md
py tools/audit_repo.py                       # links, images, files, line limits, secrets scan
uv run judge_tools.py --selftest             # instructor self-test (loads the local embedding model)
```
None of these starts a paid model call. The experiments themselves were run once with `uv run run_loop.py --version A|B --workers 1` (resumable checkpoints under `runs/ckpt-*`; they need an authenticated Claude Code session and are **not** needed to reproduce the analysis, which reads the saved `runs/` and `results/` files). The labeling interface is `py label_ui.py`.

## Repository structure
```
.claude/agents/   translator-fr/he/en (Haiku) and judge (Sonnet) definitions
texts/            four fictional source texts (t1-t4)
versions/A, B/    prompt versions (A simple; B structured); versions/judge.md shared judge prompt
runs/             raw run logs, per-loop checkpoints (ckpt-A, ckpt-B), noisy inputs
results/          A.csv, B.csv, status tables, human.csv, confusion/ab reports, graphs, evidence, audits
screenshots/      real captures for the instructor checkpoints
noise.py judge_tools.py run_loop.py (+ loop_core.py, loop_dryrun.py)   core pipeline (each <= 150 lines for the first three)
plot.py confusion.py ab_test.py label_ui.py                             analysis and labeling
tools/            validators, screenshot automation, audits
PRD.md README.md evals.md CLAUDE.md
```

## The 12 classroom stages
- [x] 1 Project setup and local embedding model
- [x] 2 Four English evaluation texts
- [x] 3 Three translation sub-agents (Version A)
- [x] 4 First loop and context leakage experiment 📸
- [x] 5 Controlled character and word noise
- [x] 6 Semantic similarity and Levenshtein evaluation 📸
- [x] 7 Independent LLM judge with a structured rubric
- [~] 8 20 loops, Version A — **executed with incomplete coverage: 16/20** (4 provider-blocked)
- [x] 9 Noise sensitivity visualization and analysis 📸
- [x] 10 Human labels and confusion matrices 📸 (manual labels by the student; AI assistance consulted; n = 10)
- [~] 11 Version B and paired permutation test 📸 — **executed: B completed 15/20** (5 provider-blocked); 15 matched pairs
- [x] 12 Evaluation report, reflection and token cost audit ([evals.md](evals.md), [final audit](results/final-audit.md))

📸 = mandatory screenshot checkpoint. Still outside this repository: the personal PDF on the instructor template (not created yet) and the instructor-access check before submission.

## 🧪 Setup Evidence
Real capture (via `tools/shot.py`) of the embedding model check — raw output in [results/evidence](results/evidence/setup-embedding-model-check.txt):

![Embedding model verification](screenshots/setup-embedding-model-check.png)

The model loads from the local cache and produces 384-dimensional embeddings.

## 📚 Dataset (Step 2)
Four original English texts (60–100 words each), one per genre. **All people, institutions, medical scenarios and numerical findings are synthetic and fictional; no real patient data is used.** The texts are clean (no noise or deliberate errors); noise is added only in Step 5.

| File | Genre | Words | Names | Numbers | Dates | Negations | Translation challenges |
|------|-------|------:|------:|--------:|------:|----------:|------------------------|
| [t1.txt](texts/t1.txt) | Academic abstract | 86 | 0 | 7 | 0 | 0 | Technical terms, percentages, hedging |
| [t2.txt](texts/t2.txt) | Short news article | 84 | 2 | 4 | 2 | 0 | Proper nouns, quoted speech, counts, date |
| [t3.txt](texts/t3.txt) | Informal, idiom-rich | 93 | 0 | 0 | 0 | 1 | Idioms (heart skipped a beat, gut feeling, better safe than sorry, second opinion, weight off my shoulders, cloud nine) |
| [t4.txt](texts/t4.txt) | Factual medical report | 85 | 2 | 7 | 1 | 4 | Negations, confirmed vs. suspected findings, doses, units |

**Word-count note.** `t4.txt` has 85 words by whitespace splitting (Step 2 validation) but 88 by the regex `\w+` used by `noise.py` (Step 5): `142/91`, `mg/dL.` and `follow-up` each split into two tokens. Both counts are correct for their definition and lie within 60–100; the texts were not changed.

Counts come from [tools/validate_texts.py](tools/validate_texts.py) (names/numbers/dates are counted against a curated list of expected items).

![Step 2 dataset validation](screenshots/step02-dataset-validation.png)

**Why healthcare?** In medicine a dropped negation ("no signs of ischemia"), a changed number (500 mg vs. 50 mg) or a lost hedge ("suspected, not confirmed") changes the clinical meaning, so errors are consequential and easy to define. The four genres stress different failure modes: terminology and hedging (t1), named entities and statistics (t2), idioms and emotion (t3), and negations/numbers/dates (t4).

## 🤖 Translation Sub-Agents — Version A baseline (Step 3)
Three project-level Claude Code sub-agents, each with a single-line prompt and nothing else.

| Agent | Direction | Model | Tools | Agent file | Version A prompt |
|-------|-----------|-------|-------|-----------|------------------|
| `translator-fr` | English → French | Haiku | Read | [agent](.claude/agents/translator-fr.md) | [prompt](versions/A/translator-fr.md) |
| `translator-he` | French → Hebrew | Haiku | Read | [agent](.claude/agents/translator-he.md) | [prompt](versions/A/translator-he.md) |
| `translator-en` | Hebrew → English | Haiku | Read | [agent](.claude/agents/translator-en.md) | [prompt](versions/A/translator-en.md) |

Example prompt: `Translate the text you receive from English to French. Output only the translation.`

**Context isolation.** Each sub-agent runs in its own context window and sees only the text passed to it — not the original English, the other agents' outputs, or the conversation. Meaning can therefore be lost or distorted at each hop, which is exactly what the loop measures.

**Version A as baseline.** The prompts deliberately contain no medical expertise, quality checks, examples or reasoning instructions. Version B (Step 11) adds structure; any difference is then attributable to the prompts.

**Validation.** [tools/validate_agents.py](tools/validate_agents.py) checks front matter, model, tools, direction, single-line body and that `versions/A` matches the agent bodies exactly. Registration was verified with [tools/check_registration.py](tools/check_registration.py), which reads the agent list from a fresh Claude Code session's init event (no translation call was made).

![Agent registration](screenshots/step03-agents-registered.png)
![Agent validation](screenshots/step03-agent-validation.png)

Raw outputs: [registration](results/evidence/step03-agents-registered.txt), [validation](results/evidence/step03-agent-validation.txt).

## 🔁 Step 4 — First Translation Loop and Context Leakage Experiment 📸
**Objective.** Run `t1.txt` (academic abstract) through the Version A loop and test whether context leakage changes the final English: a *blind* chain of isolated sub-agents versus a *same-session* translation made by an assistant that still sees the original.

**Conditions.**
1. **Blind loop:** `translator-fr` (given the original) → `translator-he` (given only the French) → `translator-en` (given only the Hebrew). Three real Haiku sub-agent calls, one each, clean contexts, no file access.
2. **Same session:** the main-session assistant translated the Hebrew into English with the original English still in its context.

```mermaid
flowchart LR
    O[Original EN t1] --> FR[translator-fr<br/>Haiku]
    FR --> HE[translator-he<br/>Haiku]
    HE --> EN[translator-en<br/>Haiku]
    EN --> B[Blind final EN]
    HE --> S[Main session<br/>sees original]
    O -. leakage .-> S
    S --> SS[Same-session final EN]
```

All five versions are saved in [runs/t1-loop.md](runs/t1-loop.md) (outputs verbatim). Raw token usage: [results/step4_agent_runs.json](results/step4_agent_runs.json).

### Evidence
**Authentic execution records — the three actual agent invocations** (`translator-fr`, `translator-he`, `translator-en`, each called once). Read from the Claude Code transcripts of the real calls (model, isolation, tokens); this is a screenshot of a script reading those logs, not of a live agent UI:

![Three sub-agent invocations](screenshots/step04-agent-invocations.png)

**Screenshots of saved experiment results (not execution logs)** — the five text versions (rendered from `runs/t1-loop.md` in a browser page so Hebrew displays correctly):

![Five versions, part 1](screenshots/step04-translation-loop-1.jpg)
![Five versions, part 2](screenshots/step04-translation-loop-2.jpg)

**Screenshot of saved experiment results (not an execution log)** — comparison table (source: [results/step4_comparison.md](results/step4_comparison.md)):

![Context comparison](screenshots/step04-context-comparison.jpg)

### Comparison
| Original | Blind Translation | Same Session | Type of Difference | Impact on Meaning |
|---|---|---|---|---|
| Background: | Context: | Background: | Wording (heading) | Minor; label changed in blind only |
| timely image interpretation | rapid interpretation of the images | rapid interpretation of the images | Wording (timely → rapid), originates at the French hop | Potential semantic shift (impact uncertain): speed vs. timeliness; shared by both |
| 1,240 fundus photographs; five board-certified ophthalmologists | identical | identical | None | None; numbers and terms preserved |
| 94.1% sensitivity and 89.7% specificity | sensitivity of 94.1% and a specificity of 89.7% | same as blind | Word order only | None; all values preserved |
| physicians reached 90.3% and 92.5%, respectively (p = 0.03) | physicians achieved 90.3% and 92.5%, respectively (p = 0.03) | same as blind | Verb change | None; statistics intact |
| Performance declined markedly in images of poor quality | Performance drops markedly on poor-quality images | Performance declines markedly in poor-quality images | Tense (past → present) | Possible shift: may read as a general claim rather than a past finding |
| intervals overlapped for mild disease | overlap in mild cases of the disease | overlap in the mild form of the disease | Wording + tense | Possible shift: 'cases' may refer to patients rather than disease severity (blind) |
| ambiguous cases | unclear cases | unclear cases | Synonym | Minor |
| suggests that | shows that | indicates that | Strength of conclusion | Potential semantic shift (impact uncertain): 'shows' may state the conclusion more strongly than 'suggests'; 'indicates' is closer |
| physician oversight | medical supervision | medical supervision | Terminology | Potential semantic shift (impact uncertain): 'supervision' may be broader than 'oversight'; both outputs |
| essential before clinical deployment | essential before any clinical deployment | same as blind | Added word 'any' | Minor emphasis |
| may reduce missed diagnoses | identical | identical | None | None; hedge ('may') and 'missed' preserved |

### Findings
- **All numbers, percentages, the p-value and the hedge "may reduce" survived in both outputs.** No negation was involved in this text.
- **The two outputs are nearly identical** (9 of 12 compared items are the same). The differences are: heading ("Context" blind vs "Background"), "shows" (blind) vs "indicates" (same session) for the original "suggests", and "mild cases" vs "mild form".
- **Descriptively closer to the original: the same-session version, but only marginally (no causal claim).** Evidence: it kept the heading "Background" and used a weaker verb ("indicates") than the blind "shows", which may state the conclusion more strongly. Both lost "timely" (→ "rapid") and changed "oversight" to "supervision"; these are potential semantic shifts whose impact is uncertain.
- **Most drift came from the earlier hops** (French "rapide", Hebrew "מהיר", "השגחה"), which both versions inherited. The same-session version could not repair them because it translated from the Hebrew text.

### Context leakage and isolation
Context leakage means the evaluated component can see information it should not (here, the original text), so its output looks better or closer to the source for reasons unrelated to its real translation ability. Evaluating agents in isolated contexts ensures the score reflects what the agent itself preserved, and that errors accumulating across hops are measured rather than silently corrected.

### Limitations
One text, one run per condition, no formal metrics yet (Step 6). The comparison is also confounded: the blind chain used Haiku with the Version A prompt, while the same-session translation came from a different model with no such prompt, and it was deliberately made faithful to the Hebrew, which probably understates leakage. The observed differences were descriptively small. Statistical significance was not tested in this single-example experiment, and no causal claim is made about what produced the differences.

## 🔊 Step 5 — Controlled Noise Injection
**Purpose.** Measure how robust the translation loop is to corrupted input by adding *controlled, reproducible* noise to a clean text. In the main experiment, noise is injected **only into the original text, before the first translator**; the later hops and the references used for scoring stay clean.

[noise.py](noise.py) (102 lines, Python standard library only, UTF-8):
- **Character noise** `char_noise(text, level, seed)`: for the chosen ASCII letters, one random operation: replace with an adjacent QWERTY key, delete, or swap with the next letter. Case is kept; punctuation, digits and whitespace are never modified. A swap is used only when the next letter is not itself selected, so no position is modified twice.
- **Word noise** `word_noise(text, level, seed)`: the chosen words (runs of letters/digits) are replaced by random unrelated English words (banana, spaceship, violin, …); punctuation and whitespace stay identical.
- **Noise rate.** With N eligible units (letters or words), `n = int(level * N + 0.5)` distinct units are drawn with `random.Random(seed).sample`. For `t4.txt`: 414 letters → 83 (20%) / 166 (40%); 88 words → 18 (20%) / 35 (40%). Level 0 returns the text unchanged; levels outside 0–1 raise an error.
- **Reproducibility.** An independent `random.Random(seed)` is used (default seed **42**), so the same input, level and seed always give the same output, and seed 7 gives a different one.

```powershell
uv run noise.py texts/t4.txt --type char --level 0.2 --seed 42
uv run noise.py texts/t4.txt --type word --level 0.4 --seed 42
```
The original dataset files are never modified (verified by SHA-256).

### Examples from `t4.txt` (seed 42, truncated)
**Original**
> Patient: Daniel Cohen, age 58. Evaluation date: 12 January 2026, performed by Dr. Maria Alvarez. Blood pressure measured 142/91 mmHg, and fasting glucose was 126 mg/dL. The electrocardiogram showed no signs of …

**Character 20%**
> Patkent: Daniep Fon, age 58. Elauation date: 12 aJnuayr 2026, peffoemsd  Dr. Maeia Alvraez. Bloof pressurw mausred 142/91 mmHg, and fasinh glucode wwx 126 g/Ld. he lectrkcardiograk ahowrd on signz o acute ische…

**Character 40%**
> qtjwht: Daniep ogn, age 58. Egsulaton det: 12 Knuayr 2026, pefkdmd hh Dd. Mqdoa Alvsrez. Blor peessutw dzure 142/91 mmH, nd fasitny glucozd we 126 jg/eL. Yne slectrdadiogrqn agpwd o signw od ayte ischeia. Tye 2…

**Word 20%**
> Patient: Daniel Cohen, banana harbor. Evaluation date: 12 January 2026, performed pineapple Dr. Pillow Jungle. Blood pressure pillow 142/91 mmHg, and fasting glucose was 126 mg/harbor. Trumpet telescope showed…

**Word 40%**
> Sandwich: Daniel Cohen, umbrella violin. Evaluation date: 12 January compass, umbrella penguin Dr. Castle Penguin. Blood pressure guitar 142/91 mmHg, lantern fasting glucose was blanket mg/spaceship. Diamond ka…

### Validation
[tools/validate_noise.py](tools/validate_noise.py) passed all checks: seed 42 repeated gives identical output; seed 7 differs; level 0 preserves the text; punctuation (and whitespace for word noise) preserved; invalid levels rejected; all four CLI conditions run and match the API; `t1`–`t4` unchanged; `noise.py` ≤ 150 lines; standard library only. Raw output: [results/evidence](results/evidence/step05-noise-validation.txt).

![Character noise demo](screenshots/step05-char-noise-demo.png)
![Word noise demo](screenshots/step05-word-noise-demo.png)
![Noise validation](screenshots/step05-noise-validation.png)

These are genuine screenshots of real command executions. No translation agents, judge or paid model calls were used in this step.

## 📐 Step 6 — Semantic and Character Similarity 📸
[judge_tools.py](judge_tools.py) (95 lines, inline PEP 723 dependencies: `sentence-transformers`, `rapidfuzz`) provides `levenshtein_sim`, `cosine_sim` and `cosine_dist`; the embedding model `paraphrase-multilingual-MiniLM-L12-v2` (384-dim) is loaded once per process from the local cache.

| Metric | Formula | Measures |
|--------|---------|----------|
| Levenshtein similarity | 1 − Lev(a, b) / max(len(a), len(b)) | Surface/character overlap (edits needed) |
| Cosine similarity | u·v with u, v the L2-normalised embeddings | Closeness in embedding space |
| Cosine distance | 1 − cosine similarity | Same information, as a distance |

```powershell
uv run judge_tools.py FILE_A FILE_B     # JSON: levenshtein_sim, cosine_sim, cosine_dist
uv run judge_tools.py --selftest
```

### Instructor self-test (actual computed results)
| Pair | Levenshtein sim. | Cosine sim. | Cosine dist. | Instructor reference (L / cos / dist) |
|------|-----------------:|------------:|-------------:|----------------------------------------|
| ORIG vs R1 | 0.7342 | 0.9838 | 0.0162 | 0.73 / 0.98 / 0.02 |
| ORIG vs R3 | 0.7595 | 0.6845 | 0.3155 | 0.76 / 0.68 / 0.32 |

Sentences (from [tests/selftest](tests/selftest/)): ORIG = "Dr. Cohen did not approve the budget for 2025, because the report arrived late." R1 = "…did not approve the 2025 budget because the report came late." R3 = "Dr. Kahn approved the budget for 2025, although the report arrived late." All six values match the instructor's approximate references after rounding; nothing is hard-coded.

![Similarity self-test](screenshots/step06-similarity-selftest.png)

![judge_tools validation](screenshots/step06-validation.png)

Validation (95 lines ≤ 150; identical texts → sim ≈ 1, dist ≈ 0; dist = 1 − sim; order-independent; CLI returns valid JSON; local model, 384-dim) passed — [validation screenshot](screenshots/step06-validation.png), raw output in [results/evidence](results/evidence/step06-validation.txt).

### The measurement paradox
- **Levenshtein ranks the wrong sentence higher.** R3 scores 0.7595 vs R1's 0.7342 although R3 is the semantically wrong one. Levenshtein only counts character edits (19 for R3, 21 for R1): R1 reorders "the 2025 budget" and swaps "arrived" for "came", which costs many edits but keeps the meaning, while R3's meaning-changing edits are short ones.
- **R1 is semantically closer.** It keeps "not approve", "Cohen" and the causal "because"; it only rephrases. Cosine similarity reflects that (0.9838).
- **R3 changes the meaning in three ways.** Removing "not" reverses the decision (rejected → approved). Cohen → Kahn names a different person. "Because" (the lateness is the *reason* for the rejection) becomes "although" (the lateness is a *contrast*), so the logic flips.
- **Cosine distance 0.3155 is a geometric distance in embedding space, not "32% of the meaning lost".** It is only meaningful relative to other pairs (here: clearly larger than R1's 0.0162).
- **Cosine can still miss important changes.** Supplementary single-edit probe on ORIG ([tools/negation_probe.py](tools/negation_probe.py), local only):

| Variant of ORIG | Levenshtein | Cosine sim. | Cosine dist. |
|-----------------|------------:|------------:|-------------:|
| "not" removed | 0.8861 | 0.8312 | 0.1688 |
| Cohen → Kahn | 0.9620 | 0.8656 | 0.1344 |
| because → although | 0.9125 | 0.9828 | 0.0172 |
| 2025 → 2015 | 0.9873 | 0.8768 | 0.1232 |

Removing "not" (a full reversal) stays at 0.83 and "because → although" at 0.98, i.e. as similar as the harmless paraphrase R1. So neither metric alone is a reliable meaning check; Levenshtein can reward surface similarity, cosine can ignore logical/connective changes. This motivates the LLM judge (Step 7). These probes are 4 sentences on one model and illustrate, not prove, the limitation.

## ⚖️ Step 7 — Independent LLM Judge
**Why an independent judge?** Metrics alone mislead (Step 6: Levenshtein ranked the wrong sentence higher; cosine still gave 0.83 when "not" was removed). An LLM judge reads both texts and checks the facts that matter. It must be independent: it never translates, never sees intermediate translations, translator prompts or version labels, and runs in its own context. The same judge prompt is used for Version A and Version B.

| | Translators (Step 3) | Judge (Step 7) |
|--|---------------------|----------------|
| Model | Haiku (fast, cheap) | Sonnet (stronger reasoning) |
| Role | Translate one hop | Evaluate original vs. final |
| Tools | Read | Bash, Read (runs `judge_tools.py`) |
| Prompt | One line (Version A) | Structured rubric, [versions/judge.md](versions/judge.md) |

Files: [.claude/agents/judge.md](.claude/agents/judge.md) (agent) and [versions/judge.md](versions/judge.md) (identical body, verified). In the automated Step 8 run the same prompt may receive metrics precomputed by the orchestrator instead of running the tool.

**Five criteria:** meaning preserved · names preserved · numbers/dates preserved · negations preserved · nothing invented. **Rubric:** 5 = fully preserved; 4 = minor wording differences; 3 = partial, meaningful inaccuracies; 2 = major semantic/factual errors; 1 = reversed meaning or severely incorrect.

**JSON output:** `score` (int 1–5), `meaning_preserved`, `names_ok`, `numbers_ok`, `negation_ok`, `invented` (booleans), `cosine_sim`, `levenshtein_sim` (numbers, taken from `judge_tools.py`), `reason` (one sentence).

### Required test: ORIG vs R3 (one real Sonnet judge call)
The judge received only `ORIGINAL_FILE: tests/selftest/orig.txt` and `FINAL_FILE: tests/selftest/r3.txt` (no expected answer). It ran `judge_tools.py` through Bash and returned:
```json
{"score": 1, "meaning_preserved": false, "names_ok": false, "numbers_ok": true, "negation_ok": false, "invented": false, "cosine_sim": 0.684515655040741, "levenshtein_sim": 0.759493670886076, "reason": "The negation was dropped, so 'did not approve' became 'approved', which reverses the conclusion. 'because' also became 'although', and the name changed from Cohen to Kahn."}
```
**Interpretation.** The judge independently detected all three meaning changes — the lost negation ("did not approve" → "approved", a reversed decision), the changed name (Cohen → Kahn) and the changed connective (because → although) — and scored 1 ("reversed meaning"), while numbers (2025) were correctly marked intact. Its metrics equal the Step 6 values to within 1e-6 (cosine 0.6845, Levenshtein 0.7595). Cosine 0.68 alone says only "moderately similar"; it cannot say *why* or that the decision is reversed, which is why cosine similarity alone cannot guarantee semantic preservation. This is one example; it shows the judge works on this case, not that it is reliable in general.

**Evidence.** Registration, configuration checks and the call record (read from the real transcripts):

![Judge registered](screenshots/step07-judge-agent.png)
![Judge configuration validation](screenshots/step07-judge-validation.png)
![Judge invocation and JSON result](screenshots/step07-judge-result.png)

Summary data: [results/step7_judge_run.json](results/step7_judge_run.json); raw outputs in [results/evidence](results/evidence/).

**How the call was made (limitation).** Agents created during a session are not available to its Agent tool until the next turn, so the call was made from a separate headless Claude Code session in which a Haiku orchestrator relayed the fixed prompt to the registered `judge` sub-agent. The judge's own transcript confirms its input (only the two paths), Sonnet model, Bash/Read use and bare-JSON reply (a ```json fence seen in the orchestrator's relay was added by the orchestrator, not the judge). The Step 6 screenshots are of a live console; this evidence is a screenshot of a script reading those transcripts.

## 🏭 Step 8 — Automated Loops, Version A (executed, incomplete coverage)
**Status: 8A (preparation) done; 8B (real run) executed — 16 of 20 conditions complete, 4 incomplete (see below). Decision: no further runs; the 4 provider-blocked conditions stay excluded. A local audit (below) separates technical completion from genuine translations.**

[run_loop.py](run_loop.py) (127 lines) is a deterministic Python orchestrator; helpers live in [loop_core.py](loop_core.py) and the local validator in [loop_dryrun.py](loop_dryrun.py). No extra LLM orchestration is used.

```powershell
uv run run_loop.py --version A [--workers 4]   # real run, resumes automatically (executed in Step 8B)
uv run run_loop.py --version A --dry-run       # local validation, no model calls
```
**Grid.** 4 texts × {none, char 20%, char 40%, word 20%, word 40%} = **20 loops** (IDs such as `t1-none00`, `t3-char40`, stable across versions). Noise (seed 42) is applied only to the input of the first translator; the noisy texts are cached in `runs/noisy/` so Versions A and B receive identical inputs.

**Per loop (4 calls, 80 per version):** `claude -p --model haiku --system-prompt <versions/A prompt> --output-format json` for EN→FR, FR→HE, HE→EN (text via stdin), then a Sonnet judge using [versions/judge.md](versions/judge.md). Each call is a fresh process in a neutral working directory with no tools, no saved session and no project context. The judge receives only the clean original, the final English and the precomputed `cosine_sim`/`levenshtein_sim` — no intermediate translations, version labels or noise conditions.

**Memory design (low-RAM machine).** Phase 1 runs translations in parallel (no embedding model in memory); phase 2 loads **one** embedding model, computes all metrics and releases it; phase 3 runs the judge calls in parallel. `--workers` defaults to 4 and is auto-reduced from free RAM (≈0.35 GB per `claude -p` process + 0.8 GB headroom). Measured free RAM at precheck: ~1.6 GB → **2 workers** recommended.

**Checkpoints and resume.** After every successful call the loop's state is written atomically to `runs/ckpt-A/<id>.json` (translations, judge reply, tokens incl. cache creation/read, cost, seconds). Re-running skips finished calls. A checkpoint stores a fingerprint of the inputs, noisy text, prompts, models and seed; a mismatch stops the run instead of mixing results. Transient errors are retried up to 3 times with back-off; usage-limit/authentication errors stop the run immediately (progress kept). Outputs `runs/log-A.jsonl` and `results/A.csv` (columns `id,text,noise,level,cosine_sim,levenshtein_sim,judge_score,meaning_preserved,input_tokens,output_tokens,cost_usd,seconds`) are rebuilt from the checkpoints, so rows are never duplicated. CSV `input_tokens` = input + cache-creation + cache-read tokens; per-agent usage (for the Step 12 cost analysis) is kept in the JSONL. `cost_usd` is the CLI's own estimate, not subscription billing.

### Dry-run validation (local fixtures only, nothing written to `runs/` or `results/`)
Passed: 20 unique stable conditions · 80 planned calls (60 Haiku + 20 Sonnet) · language order and models · reproducible seed-42 noisy inputs · simulated usage-limit interruption after 33 calls, then resume made exactly the 47 missing calls (80 unique, none repeated) · valid CSV/JSONL with 20 unique rows · re-run makes 0 calls · changed prompt and tampered noisy input are refused · embedding model loaded once · `run_loop.py` ≤ 150 lines. `--version B` correctly reports that Version B prompts do not exist yet (Step 11).

![Dry run](screenshots/step08a-dry-run.png)
![Resource precheck](screenshots/step08a-precheck.png)

**Authentication and billing.** `claude auth status` reports a claude.ai login (no `ANTHROPIC_API_KEY`), so automated `claude -p` calls should use the subscription rather than separate API billing; whether subscription limits or extra usage apply cannot be verified locally. Rough estimate per version, no calls made: ≈140k input (cache-heavy) and ≈40k output tokens, uncertain by about ×2.

### 8B — Real Version A run
**Configuration.** `uv run run_loop.py --version A --workers 2` with the existing subscription login (no API key, no extra usage). Free RAM at start was ~1.1 GB, so the built-in memory protection **reduced the run to 1 worker** (the 2-worker request needs ≈1.5 GB free). One embedding model instance was loaded once (phase 2) and released. The first real call succeeded, so the CLI flags needed no changes; no successful call was repeated.

**Result: 16 of 20 conditions technically completed** (64 successful calls: 48 Haiku translations + 16 Sonnet judgments). **4 conditions could not start**: `t1-word40`, `t2-char40`, `t2-word40`, `t3-word40`. The Haiku API refused the very first call (EN→FR) with "API Error: Haiku 5.5 can't help with this … Details: `[bio]`" — a provider content safeguard, apparently a false positive on heavily garbled medical text. The refusal repeated on a second attempt (8 failed calls in total, no tokens recorded for them), so it is deterministic for these inputs. The prompts and noisy inputs were deliberately not altered to avoid the safeguard; the four conditions are **kept excluded (decision: stay at 16/20)** and all later analyses use the 16 completed loops (details in [results/A-incomplete.md](results/A-incomplete.md)); the 40% noise level is therefore under-represented (4 of 8 loops technically completed, only 2 of 8 genuine translations). Progress was logged per call; the staged pipeline reached 16/16 translated, measured and judged loops without interruption.

**Outputs:** [results/A.csv](results/A.csv) and [runs/log-A.jsonl](runs/log-A.jsonl) (16 rows each; checkpoints in [runs/ckpt-A](runs/ckpt-A/)), usage summary [results/A-usage-summary.json](results/A-usage-summary.json). Validation passed: required columns, no duplicates, valid metrics, judge scores 1–5, real Boolean fields, all intermediate translations, original and noisy texts preserved, tokens and times recorded.
*Individual judge scores and translations are intentionally not shown here: they are kept for the blind human evaluation (Step 10).*

**Resource and usage summary (completed loops; for the Step 12 10/90 analysis)**

| Agent | Model | Calls | Input | Cache write | Cache read | Output | Est. cost USD |
|-------|-------|------:|------:|------------:|-----------:|-------:|--------------:|
| fr | haiku | 16 | 36 | 19,717 | 1,171 | 17,068 | 0.0125 |
| he | haiku | 16 | 32 | 19,439 | 0 | 11,344 | 0.0096 |
| en | haiku | 16 | 32 | 20,240 | 0 | 9,433 | 0.0088 |
| judge | sonnet | 16 | 32 | 21,927 | 11,805 | 3,139 | 0.1203 |

Totals: 64 calls, 132 input + 81,323 cache-write + 12,976 cache-read tokens, 40,984 output tokens; summed call time 383 s (whole run ≈ 9 min wall-clock with 1 worker). Cost values are the CLI's own estimates (≈ $0.15 in total), **not** subscription billing.

### Coverage audit (local, no model calls)
[tools/audit_status.py](tools/audit_status.py) classifies all 20 planned conditions from the saved records into [results/A-condition-status.csv](results/A-condition-status.csv). "Technically completed" only means that the four calls succeeded and metrics exist; it does not mean the pipeline translated. Genuine = every hop passed structural checks (target-language script, no meta/refusal reply, no long untranslated prefix); these are rule-based checks, not a quality judgement, and no translation or score is shown.

| Status | Count | Conditions |
|--------|------:|-----------|
| Technically completed | 16 | |
| ↳ genuine translations | 11 | |
| ↳ non-translation reply (meta reply or wrong-language/echo hop) | 4 | `t4-none00`, `t4-char20`, `t4-char40`, `t4-word40` |
| ↳ mixed-language hop deviation | 1 | `t2-none00` |
| Provider-blocked at hop 1 (not executed) | 4 | `t1-word40`, `t2-char40`, `t2-word40`, `t3-word40` |

| Condition | Technically completed | Genuine | Provider-blocked |
|-----------|----------------------:|--------:|-----------------:|
| none 0% | 4/4 | 2/4 | 0/4 |
| char 20% | 4/4 | 3/4 | 0/4 |
| char 40% | 3/4 | 2/4 | 1/4 |
| word 20% | 4/4 | 4/4 | 0/4 |
| word 40% | 1/4 | 0/4 | 3/4 |
| **By noise type** | none 4/4 · char 7/8 · word 5/8 | none 2/4 · char 5/8 · word 4/8 | char 1/8 · word 3/8 |
| **By level** | 0%: 4/4 · 20%: 8/8 · 40%: **4/8** | 0%: 2/4 · 20%: 7/8 · 40%: **2/8** | 40%: **4/8** |

*Correction:* an earlier summary mentioned "3 of 8" loops at 40%; the saved records show **4/8 technically completed** and **2/8 genuine** (the non-translation replies at 40% are `t4-word40` and `t4-char40`). The audit also shows non-translation replies are not limited to heavy noise: all four loops of `t4` (factual medical report) except `t4-word20` returned a non-translation at some hop (including the noise-free one), and `t2-none00` had a mixed-language hop.

![Coverage audit](screenshots/step08-coverage-audit.png)

**Limitations and selection bias.** (1) All blocked conditions are 40%-noise loops (3 word, 1 char), i.e. the most corrupted inputs; they are missing *because* of the input, not at random, so 40% results describe a self-selected, probably easier subset and likely understate degradation (direction not certain). (2) Blocking hit `t1`–`t3` only and 3 of the 4 word-noise texts, so word-noise and text genre are confounded with missingness. (3) The 11 genuine loops are the only ones whose scores reflect translation quality; the 5 other completed loops contain real outputs (kept with their real judge scores, never zero-imputed or deleted) but measure pipeline failure. (4) The structural checks are heuristics and may misclassify borderline cases. (5) Missing values are not imputed anywhere.

**Impact on later steps.** *Step 9 graphs:* each point is plotted with its n (technical and genuine) and word-40% has n=1 technical, 0 genuine; no value is invented, and results at 40% are discussed only as descriptive and biased. *Step 10 human evaluation:* the 10 samples (seed 1) can only come from loops that have outputs (the 16 completed); the sampling pool (all 16 vs. the 11 genuine) must be decided and recorded before sampling — non-translation loops are legitimate negative cases but are not typical translation errors. *Step 11 paired permutation test:* pairs are matched by condition ID and only conditions completed in both versions are used (at most 16; fewer if Version B is also blocked on the same inputs — not verified), with a sensitivity analysis on genuine-only pairs; no zero scores are assigned, and low n limits power and generality.

**Inspection of a 40% word-noise loop.** Saved for the final report in `results/word40-inspection.md` and deliberately not linked or summarised here until the blind labeling is done.

![Progress log (saved log of the first attempt)](screenshots/step08b-run-progress-log.png)
![First attempt end state (live console)](screenshots/step08b-first-attempt.png)
![Resume attempt end state (live console)](screenshots/step08b-resume-run.png)
![Output validation](screenshots/step08b-validation.png)

![End state of the Version A run window (live console, bottom part)](screenshots/step08b-experiment-run.png)

The first and third images are live consoles at the end of each real run (showing the provider refusals); the progress log image is a view of the saved run log; the validation image is a live run of `tools/validate_run.py`.

## 📈 Step 9 — Noise Sensitivity Visualization 📸

**Objective.** Show how three metrics change with noise type and level for Version A, using only existing results (`results/A.csv`, `results/A-condition-status.csv`). No model calls, no embedding model loaded; local Python only ([plot.py](plot.py), matplotlib).

**Methodology.**
- *Primary analysis (A):* means over **all technically completed loops** with recorded metrics, including non-translation outputs (end-to-end evaluation of the pipeline). Three lines per panel: mean cosine similarity, mean Levenshtein similarity, mean judge score / 5. The clean baseline (0%) is shared by both panels; x-axis 0/20/40%, y-axis 0–1.
- *Sensitivity analysis (B):* only loops classified as structurally valid translations by the Step 8 audit (automated heuristic, may misclassify). Groups with no valid loop are reported as `N/A`.
- *Sample sizes* are printed under every x tick (observed/planned). Missing observations are never replaced by zero, never interpolated and never imputed; the Word-40% point is a **single completed loop whose response was a non-translation**, annotated as not generalizable.
- *Verification:* `plot.py` asserts the coverage counts from the files (4/4, 4/4, 3/4, 4/4, 1/4); [tools/validate_plot.py](tools/validate_plot.py) recomputes every summary row independently (10/10 match) and checks PNG resolution (300 dpi).

**Generated graphs** (produced by `plot.py`, 300 dpi):

![Noise sensitivity, Version A](results/noise-A.png)

![Coverage of the 20 planned conditions](results/coverage-A.png)

Aggregate table: [results/noise-summary-A.csv](results/noise-summary-A.csv) (analysis A = all technically completed; B = structurally valid only).

| Analysis | Condition | n | Cosine | Levenshtein | Judge/5 |
|---|---|---:|---:|---:|---:|
| A | none 0% | 4 | 0.852 | 0.579 | 0.650 |
| A | char 20% | 4 | 0.896 | 0.754 | 0.600 |
| A | char 40% | 3 | 0.782 | 0.601 | 0.400 |
| A | word 20% | 4 | 0.657 | 0.591 | 0.250 |
| A | word 40% | 1 | see figure/CSV; single non-translation loop, not interpreted | | |
| B | none 0% | 2 | 0.949 | 0.707 | 0.900 |
| B | char 20% | 3 | 0.887 | 0.744 | 0.667 |
| B | char 40% | 2 | 0.762 | 0.578 | 0.500 |
| B | word 20% | 4 | 0.657 | 0.591 | 0.250 |
| B | word 40% | 0 | N/A | N/A | N/A |

**Screenshots** (real captures, not generated graphs):

| Screenshot | What it shows |
|---|---|
| ![plot.py run](screenshots/step09-plot-run.png) | Real `uv run plot.py` execution and its aggregate console table (values for n < 2 masked) |
| ![Noise figure viewer](screenshots/step09-noise-figure.png) | The finished noise-sensitivity graph opened in a viewer window |
| ![Coverage figure viewer](screenshots/step09-coverage-figure.png) | The supplementary coverage graph opened in a viewer window |
| ![Validation](screenshots/step09-validation.png) | `tools/validate_plot.py`: aggregate validation, all checks PASS |

### Instructor summary (two sentences)
In this small Version A sample, word noise at 20% lowered the semantic measures (cosine and judge) clearly more than character noise at 20%, while Levenshtein barely moved, so the three metrics did not agree. Coverage at 40% is too incomplete (4 of 8 loops technically completed, the other 4 provider-blocked) to say anything reliable about stronger noise or whether deterioration is monotonic.

### Analysis (descriptive; no significance claimed)
- **Which noise is more damaging?** At 20%, word noise scores lower than character noise on cosine (0.657 vs 0.896) and judge (0.25 vs 0.60); both use the same four texts, so this is a paired-looking but n=4 comparison. At 40% no comparison is possible (word n=1, character n=3 with different texts).
- **Do the metrics agree?** Partly. Cosine and judge both fall for word 20%. Levenshtein hardly changes for word noise (0.579 → 0.591) and even *rises* for character 20% (0.754), because it measures surface overlap of the final English with the original and a different wording can be as far from the text as a corrupted one.
- **Where do they disagree?** (1) Levenshtein vs cosine/judge under word noise. (2) Character 20%: cosine and Levenshtein are above baseline while the judge is slightly below. (3) Loops with cosine ≥ 0.85 that the judge nevertheless marks as not preserving meaning: 1 of 4 at 0%, 2 of 4 at char 20%, 0 at char 40% (n=3) and 0 at word 20%. So a high cosine does **not** guarantee preserved meaning (consistent with the Step 6 negation probe), and this happened already at 0% and 20% character noise, not only at the highest noise.
- **Does more noise consistently reduce quality?** No consistent pattern can be claimed. The 0% baseline is itself depressed because 2 of its 4 loops are not genuine translations (genuine-only baseline in analysis B: cosine 0.949, judge 0.90), which is why character 20% looks *better* than 0% in analysis A. In B the character-noise means do decrease (0.949 → 0.887 → 0.762), but with n = 2–3 this is anecdotal, and non-monotonic behaviour cannot be excluded.
- **Impact of provider restrictions.** All four blocked loops are 40% noise (3 word, 1 character). The most corrupted condition is therefore almost unobserved (word 40%: one loop, no genuine translation), and the blocking itself is a form of outcome-related missingness.
- **Effect of incomplete coverage.** Selection bias: the surviving 40% loops are those the provider accepted, probably not representative, so the 40% points likely do not show the full degradation (direction not certain). Four texts per condition, one run each, no repeated measurements: means are very unstable (one loop moves a mean by 0.25 in the judge score). Genre (e.g. t4) and condition are confounded with missingness. The structural classification is an automated heuristic.
- **Limitations.** n ≤ 4 per point; no confidence intervals or significance tests (the formal test comes in Step 11); judge scores are a single LLM judge's ordinal ratings averaged as if interval-scaled; values from the Word-40% loop are not interpreted, and nothing is generalized from a single observation.

*Blind evaluation note:* individual loop scores, translations and judge decisions are not shown in this README; only group aggregates (n ≥ 2) are interpreted.

## 🧑‍⚕️ Step 10 — Human Labels and Confusion Matrices 📸

**Status.** Done: sampling (10A) and confusion analysis (10B) are complete. The 10 labels were entered by the student through the interface below.

**Sampling method** ([tools/sample_human.py](tools/sample_human.py)). 10 of the **16 technically completed** Version A loops, drawn with `random.Random(1).sample` over the sorted id list. Selection reads only the id list: no judge score, cosine/Levenshtein value, text quality or expected human decision is used. The random order is kept as presentation order, so position carries no information. The sample happens to cover all five noise conditions and all four texts (checked after sampling, not used for selection).

**Why all 16, not only the 11 structurally valid ones.** The study is an end-to-end evaluation of the whole pipeline, and a human should also see outputs where the pipeline failed (non-translations, language mix-ups): those are exactly the cases where a judge or cosine threshold might be wrong. Restricting to heuristically "valid" outputs would hide failure modes and depend on the automated classifier that is itself under test. The cost is that the sample mixes translation errors with pipeline failures; this is documented as a limitation. Blocked conditions have no outputs and cannot be sampled.

**Files.** [results/human.csv](results/human.csv) with exactly `id,original,final,human_kept` (original = clean source text, final = actual third-hop English output, uncorrected; `human_kept` empty until labeled, then `yes`/`no`). The `id` column is the join key to `results/A.csv`. Labeling is finished, so the ids can now be used for joining with `results/A.csv`.

**Interface** ([label_ui.py](label_ui.py), Tkinter, Hebrew UI, English texts left-to-right). One pair at a time with an anonymous counter (`שאלה 3/10`), the question "האם המשמעות של הטקסט המקורי נשמרה בטקסט הסופי?", yes/no buttons, previous/next, answer revision, automatic save on every click, resume after closing, and a final confirmation (writes `results/human-submitted.txt`). It shows no ids, scores, metrics, noise information, hints or highlighted differences.

**Validation** ([tools/validate_label_ui.py](tools/validate_label_ui.py), temporary fixtures only, real labels never written): 10 unique samples, all labels empty, exactly four columns, no score/ID terms in any widget, anonymous progress, immediate save, revision and resume all PASS.

### 10B — Results (10 submitted labels)
**Labeling process.** The labeling was performed manually by the student, without access to the LLM judge’s scores or similarity metrics. AI assistance was consulted during the labeling process for comparison. The final labels were selected and submitted by the student.

[results/human.csv](results/human.csv) was validated (10 unique ids, all `yes`/`no`, unmodified): **2 yes, 8 no**. The interface itself displayed no judge scores or similarity metrics. Because AI assistance was consulted for comparison, the labels are not fully independent of AI; in particular, agreement between the labels and the LLM judge may be influenced by that consultation.

**Method.** [confusion.py](confusion.py) joins `human.csv` with `results/A.csv` by id (local Python only). Positive = meaning preserved. Predictors: (A) judge `meaning_preserved`; (B) cosine similarity ≥ 0.85. Output: [results/confusion.md](results/confusion.md) (matrices, metrics and a per-sample table) and [results/confusion.png](results/confusion.png). Undefined metrics would be reported as undefined (none occurred).

| Method | TP | FP | TN | FN | Accuracy | Precision | Recall |
|---|--:|--:|--:|--:|--:|--:|--:|
| LLM judge | 2 | 0 | 8 | 0 | 1.000 | 1.000 | 1.000 |
| Cosine ≥ 0.85 | 1 | 2 | 6 | 1 | 0.700 | 0.333 | 0.500 |

**Generated graph** (rows = prediction, columns = human label):

![Confusion matrices](results/confusion.png)

**Screenshots** (real captures):

| Screenshot | What it shows |
|---|---|
| ![confusion.py run](screenshots/step10-confusion-run.png) | Real execution of `confusion.py` |
| ![Matrices viewer](screenshots/step10-confusion-matrices.png) | The finished matrices graph in a viewer window |
| ![Metrics table](screenshots/step10-metrics-table.png) | Classification metrics table (from `results/confusion.md`) |

**Analysis (descriptive; no significance claimed).**
- *Agreement:* the judge agrees with all 10 labels (accuracy 1.0); cosine ≥ 0.85 agrees with 7 of 10 (0.70). Because AI assistance was consulted during labeling, the judge's perfect score must not be read as independent confirmation.
- *False positives:* judge 0, cosine 2. *False negatives:* judge 0, cosine 1.
- *High cosine but meaning broken:* yes, two cases, both with character noise at 20%: `t2-char20` (cosine 0.909) and `t4-char20` (0.923), both labeled "meaning changed" (the judge also marked them as changed). The opposite error also occurs: `t3-char20` was labeled "kept" with cosine 0.772, below the threshold.
- *Healthcare implications of false positives:* a false positive means the system certifies a translation as faithful when its meaning changed. In medicine such changes (a dropped negation, a changed dose, value or name) can lead to wrong decisions without anyone noticing, so false positives are the costlier error, and a cosine threshold alone (2 FP here, precision 0.33) is not safe as a gate. A false negative merely sends a good translation to review.
- *Limitations:* only 10 samples; 8 of 10 labels are "no", so accuracy is dominated by the negative class and the positive class has only 2 examples (precision/recall rest on 2 and 3 predictions); one sample moves a metric by 0.1–0.5. The sample mixes real translation errors with pipeline failures (non-translation outputs), a single labeler who consulted AI assistance for comparison, one threshold (0.85) and one run per text. No confidence intervals or tests; conclusions are exploratory.

## 🧪 Step 11 — Version B and Paired Hypothesis Testing 📸

**Status.** Done. 11A (preparation, dry-run, synthetic validation) is described first, then the real Version B run and the statistical test (11B).

**Version A vs. Version B prompts** (only the translator prompt changes; [versions/B/](versions/B/)):

| | Version A (unchanged) | Version B |
|---|---|---|
| Prompt | one line: "Translate the text you receive from X to Y. Output only the translation." | structured, per direction: **ROLE** (professional translator from X to Y), **TASK** (identify every name, number, date and negation before translating; translate faithfully; check that every identified item is preserved), **FORMAT** (output only the final translation; no notes, lists or commentary) |
| Directions | EN→FR, FR→HE, HE→EN | same (files `translator-fr.md`, `translator-he.md`, `translator-en.md`) |

**Experimental controls** (verified by [tools/validate_versionB.py](tools/validate_versionB.py), all PASS): same four texts, five noise conditions, seed 42 and one shared noisy-input cache (hashes of the 20 recomputed inputs match the cache and the 16 Version A checkpoints); same hop order, Haiku translators, Sonnet judge with the identical judge prompt (same hash), same embedding model, metrics and rubric. Version A prompts and data are unchanged (git diff clean). Version B uses separate `runs/ckpt-B/`, `runs/log-B.jsonl`, `results/B.csv`; checkpoint fingerprints include the version and prompts, so A and B cannot overwrite or mix.

**Dry run** (`py run_loop.py --version B --dry-run`, local fixtures): 20 unique stable conditions, 80 planned calls (60 Haiku + 20 Sonnet), interrupted run resumes making only the 47 missing calls, no duplicates, changed prompt or tampered input detected, no fixture leaks into real folders: PASS. Memory protection unchanged: currently ~0.65 GB free RAM, so the recommended setting is **1 worker** (the same formula as Step 8).

**Hypotheses.** H0: Version B is not better than Version A. H1: Version B is better (mean of B − A > 0). α = 0.05.

**Planned statistical analysis** ([ab_test.py](ab_test.py), validated on synthetic fixtures only by [tools/validate_ab.py](tools/validate_ab.py): identical versions, improvement, deterioration, missing pairs, zero variance, condition matching, input-hash mismatch, seed-0 reproducibility — all PASS; `ab_test.py` refuses to run until `results/B.csv` exists).
- Pair A and B by (text, noise, level); the ids and the hashes of the original and noisy inputs must match, otherwise the run stops.
- For each complete pair: difference = B − A, separately for `judge_score` and `cosine_sim`.
- **One-sided paired permutation test:** under H0 the sign of each difference is arbitrary, so the observed mean difference is compared with the means obtained from 10,000 random sign flips (`random.Random(0)`). p = (1 + number of flips with mean ≥ observed) / (1 + 10,000); the plain proportion is also reported.
- **Effect size** = mean(difference) / sample standard deviation of the differences (ddof = 1). It is reported as *undefined* when fewer than 2 pairs exist or the differences have zero variance (e.g., identical versions, or a constant shift); p is still reported. With very few pairs the p-value is coarse (only 2^n sign patterns).
- Per metric: number of pairs, mean A, mean B, mean difference, p, effect size, decision at α = 0.05.

**Missing data and integrity.** Primary comparison: technically completed matched pairs with measured scores in **both** versions, including genuine non-translation outputs (end-to-end). Sensitivity: only pairs structurally valid in both versions (needs `results/B-condition-status.csv`, from `tools/audit_status.py B` after the run). Excluded pairs are listed with reasons (missing in A / missing in B). Missing measurements are never imputed or scored zero. Completion rates (technical and structural) are reported separately from quality. Prompts, seeds and inputs are never changed to get around provider blocks; A's four blocked conditions (`t1-word40`, `t2-char40`, `t2-word40`, `t3-word40`) therefore cannot be paired.

**Expected limitation.** At most 16 pairs; non-independent pairs from four texts, one run each; conclusions are exploratory.

### 11B — Real Version B run and results
**Execution.** `uv run run_loop.py --version B --workers 1` (1 worker, 1.4 GB RAM free at start, one embedding-model load; subscription authentication only, no API key, no extra usage). Outputs: [runs/log-B.jsonl](runs/log-B.jsonl), [results/B.csv](results/B.csv), [results/B-condition-status.csv](results/B-condition-status.csv), [results/B-usage-summary.json](results/B-usage-summary.json), separate checkpoints in `runs/ckpt-B/`. Version A files were not modified (git diff clean). Validation ([tools/validate_run.py](tools/validate_run.py) `B`): unique ids, complete intermediate translations, valid metrics and judge JSON, usage and times recorded — all PASS. The structural audit (`tools/audit_status.py B`, same criteria as A) was extended to classify a loop that is refused *after* some successful hops (`t1-word40`: hop 1 succeeded, hop 2 refused) as provider-blocked; the Version A table is unchanged.

**Coverage and cost, A vs. B** ([results/ab.md](results/ab.md)):

| | Version A | Version B |
|---|--:|--:|
| Planned loops | 20 | 20 |
| Technically completed | 16 (80%) | 15 (75%) |
| Structurally valid translations (heuristic) | 11 | 15 |
| Non-translation responses / mixed-language | 4 / 1 | 0 / 0 |
| Provider-blocked conditions | 4 | 5 |
| Tokens in / out (+cache write / read) | 132 / 40,984 (+81,323 / 12,976) | 120 / 58,157 (+80,507 / 11,018) |
| CLI cost estimate (not billing) | $0.1512 | $0.1561 |
| Summed call time | 383 s | 457 s |

Blocked conditions: A — `t1-word40`, `t2-char40`, `t2-word40`, `t3-word40` (refused at hop 1); B — the same four plus `t1-char40` (the provider safeguard `[bio]` refused it; `t1-char40` had completed in A). As in Step 8, prompts, inputs and seeds were not changed to get around the refusals. Completion is not translation quality: B's structural-validity rate among completed loops is 15/15 versus 11/16 for A, but this is an automated heuristic.

**Statistical test** ([ab_test.py](ab_test.py), [results/ab.md](results/ab.md)). H0: B is not better than A; H1: B is better. One-sided paired permutation test, 10,000 sign flips, seed 0, α = 0.05, pairs matched by (text, noise, level) with identical original/noisy-input hashes. Effect size = mean difference / SD of differences. Excluded: `t1-char40` (missing in B) and the four conditions missing in both versions; nothing imputed.

| Analysis | Metric | Pairs | Mean A | Mean B | Mean diff | p | Effect size |
|---|---|--:|--:|--:|--:|--:|--:|
| Primary (all technically completed pairs) | judge_score | 15 | 2.3333 | 2.4667 | +0.1333 | 0.4332 | 0.102 |
| Primary | cosine_sim | 15 | 0.7508 | 0.7913 | +0.0406 | 0.2192 | 0.228 |
| Sensitivity (structurally valid in both) | judge_score | 10 | 2.7000 | 2.4000 | −0.3000 | 1.0000 | −0.621 |
| Sensitivity | cosine_sim | 10 | 0.7999 | 0.7641 | −0.0358 | 0.9233 | −0.518 |

**Conclusion (one sentence).** On 15 matched pairs, Version B showed no statistically demonstrated improvement over Version A on judge_score (p = 0.43) or cosine_sim (p = 0.22) at α = 0.05; this means improvement was not statistically demonstrated, not that B is worse.

![A/B comparison](results/ab-comparison.png)

**Screenshots** (real captures; "saved log" views are labeled as such):

| Screenshot | What it shows |
|---|---|
| ![progress](screenshots/step11b-progress-log.png) | Version B execution progress (view of the saved raw log `results/evidence/step11b-run-first.txt`; the live run window could not be captured, see below) |
| ![summary](screenshots/step11b-run-summary.png) | Final run summary from the saved log: RAM/worker, 15/20 complete, five refused conditions |
| ![validation](screenshots/step11b-validation.png) | Live `validate_run.py B`: validation PASS and actual token usage |
| ![audit](screenshots/step11b-coverage-audit.png) | Live structural/coverage audit of Version B |
| ![ab test](screenshots/step11b-ab-test.png) | Live `ab_test.py`: A/B results table, p-values, effect sizes, conclusion |
| ![ab graph](screenshots/step11b-ab-graph.png) | The A/B comparison graph in a viewer window |

*Note on evidence:* the screenshot taken during the live run captured a Windows lock screen (the PC locked while the job ran) and was **deleted** as unrelated personal content; the raw tee log of the real run is kept and the screenshots above show it.

**Interpretation.**
- *Did B improve quality?* Descriptively, on the primary end-to-end comparison B's means are slightly higher (judge +0.13 on the 1–5 scale, cosine +0.04), but **not statistically demonstrated** (p = 0.43 and 0.22; small effect sizes 0.10 and 0.23).
- *Did the metrics agree?* Yes in direction in both analyses (primary slightly up, sensitivity down); neither reached significance.
- *Structural failures:* B had no non-translation or mixed-language outputs among its 15 completed loops, against 5 of 16 in A, so the improved prompt may reduce structural failures; this is descriptive, heuristic and rests on one run per condition. This reduction likely drives the primary difference: on the 10 pairs that are structurally valid in both versions B is descriptively *lower* (judge −0.30, cosine −0.036, p ≈ 1, which gives no evidence that B is better; it is not a test that B is worse).
- *Missing pairs:* 5 of 20 conditions are excluded, all with 40% noise, so the comparison says nothing about heavy noise, and the exclusions are outcome-related (selection bias). `t1-char40` completed in A but not in B, so B's blocking is not identical to A's.
- *Was the extra token use justified?* B used about 51% more output tokens per completed loop (3,877 vs 2,561), about 27% more call time per loop (30.5 s vs 23.9 s) and about 10% more estimated cost per loop (the Sonnet judge dominates cost), without a demonstrated quality gain; so on this evidence the extra consumption is not justified, with the caveat that the test has little power.
- *Limitations:* 15 (10) pairs from only 4 source texts, each text reused across noise levels, so pairs are not independent and the sign-flip test assumes exchangeability that is only approximate; one run per condition and one judge; p-values are coarse (limited sign patterns); non-significance is not evidence of equivalence. No data or seeds were altered to seek significance.

## 💰 Token and cost audit (10/90)
Measured from recorded usage ([results/token-audit.md](results/token-audit.md), [results/verification.md](results/verification.md)); costs are Claude Code CLI estimates, not billing.

| Category | Calls | Input | Cache write | Cache read | Output | Total tokens | Est. cost |
|---|--:|--:|--:|--:|--:|--:|--:|
| Product: baseline A translators (+ Step 4 loop) | 51 | 106 | 65,910 | 3,935 | 40,886 | 110,837 (34.8%) | $0.031 (10.0%) |
| Evaluation: judges + Version B translators | 78 | 160 | 113,907 | 30,241 | 63,532 | 207,840 (65.2%) | $0.278 (90.0%) |

The measured split is 35/65 by total tokens, 39/61 by output tokens and 12/88 by cache reads. The 10/90 *cost* split mostly reflects the higher Sonnet price of the judge and is not evidence for the conceptual 10/90 principle (about 10% of effort on the product, 90% on evaluation). Not recorded: the Step 4 same-session translation, the Step 7 orchestrator session, failed (refused) calls and the main coding conversation. One successful hop inside a blocked Version B loop (`t1-word40`) is included here and in `B-usage-summary.json` (`partial_blocked_loops_usage`). B vs. A: total recorded cost +$0.006; per completed loop +10% cost, +51% output tokens, +27% call time.

## 🔎 Main findings
1. Word noise at 20% damaged semantic similarity and judge scores more than character noise at 20%; Levenshtein was nearly flat — the three metrics disagree (Step 9).
2. A cosine threshold of 0.85 is not a safe meaning check: two of ten labeled samples had cosine > 0.9 but changed meaning (Step 10).
3. The judge matched all ten labels, but AI assistance was consulted during the manual labeling, so this is not independent validation.
4. Version B did not show a statistically demonstrated improvement (Step 11); non-significance is not evidence that B is worse, and the study has little power.
5. Provider refusals at 40% noise made the heaviest-noise results unobservable and biased.

## 🪞 Limitations and reflection
- **Data:** four source texts reused across noise levels (dependent observations), one run per condition, ten human labels.
- **Coverage:** A 16/20 and B 15/20 technically completed; blocked conditions are all at 40% noise; structural validity is an automated heuristic.
- **Human labels:** The labeling was performed manually by the student, without access to the LLM judge’s scores or similarity metrics. AI assistance was consulted during the labeling process for comparison. The final labels were selected and submitted by the student. The interface showed no scores or metrics, but because AI assistance was consulted, the labels are not fully independent ground truth.
- **Evidence:** the screenshot taken during the live Version B run captured a Windows lock screen and was deleted; the run is documented by its raw log and labeled saved-log views. Several Step 4 images are rendered views of saved results and are labeled as such.
- **Process:** the Step 7 judge test was invoked through a headless session with a Haiku orchestrator because a freshly created agent was not callable in the same turn; a cache clean in Step 6 (uv cache only) was disclosed and then forbidden.
- **Reflection:** building the evaluation harness took far more effort than the translators themselves, which matches the 10/90 idea qualitatively. Surface metrics were easy to compute and easy to misread, the judge looked best but was checked only against labels made while AI assistance was consulted, and provider safety filters can silently shape which conditions are observable. A stronger design would use more texts and repetitions, independent human raters and a negation/entity check beside cosine.

## ✅ Mandatory screenshot checkpoints (audit)
| Step | Evidence in this README | Kind |
|---|---|---|
| 4 | [agent invocations](screenshots/step04-agent-invocations.png) (live console report from real transcripts), five versions ([1](screenshots/step04-translation-loop-1.jpg), [2](screenshots/step04-translation-loop-2.jpg)) and [comparison](screenshots/step04-context-comparison.jpg) | console capture + rendered views of saved results |
| 6 | [self-test](screenshots/step06-similarity-selftest.png): Levenshtein, cosine similarity, cosine distance | live console |
| 9 | [graph viewer](screenshots/step09-noise-figure.png), [plot.py run](screenshots/step09-plot-run.png), analysis of metric disagreements | live console + viewer |
| 10 | [matrices viewer](screenshots/step10-confusion-matrices.png), [confusion.py run](screenshots/step10-confusion-run.png), [metrics table](screenshots/step10-metrics-table.png) | live console + viewer |
| 11 | [ab_test.py run](screenshots/step11b-ab-test.png), [A/B graph](screenshots/step11b-ab-graph.png), [validation](screenshots/step11b-validation.png), run log views | live console + saved-log views |

Documents: [PRD.md](PRD.md) · [evals.md](evals.md) · [results/final-audit.md](results/final-audit.md) · [results/evals-tracker.md](results/evals-tracker.md) (archived per-step tracker).
