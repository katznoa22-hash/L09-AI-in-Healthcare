# Product Requirements Document — L09-AI-in-Healthcare

**Course:** Generative AI — Lesson 09, *Evals: Evaluating AI Agents with the Translation Loop*
**Scope:** Classroom exercise, Part B only (bonus assignment and Homework 04 are out of scope)
**Topic:** Artificial Intelligence in Healthcare — AI-assisted medical diagnosis and preserving medical meaning across translations
**Status:** Final audit (Step 12). Acceptance criteria below keep their original wording; each is annotated with its measured status.

## 1. Objectives
1. Build a multi-agent translation loop and measure how faithfully meaning survives round-trip translation.
2. Compare two prompt designs (A: simple, B: structured) with rigorous, reproducible evaluation.
3. Study robustness to noise and the effect of context leakage between agents.
4. Validate automatic metrics (LLM judge, cosine similarity) against blind human labels.

## 2. Research Question
> Does a structured, role-specific prompt design (Version B) preserve medical meaning across the English → French → Hebrew → English translation loop significantly better than simple prompts (Version A), and how do noise and context leakage affect that preservation?

Null hypothesis H0: no difference in mean meaning-preservation between A and B. Alternative H1: B > A (one-sided).

## 3. Scope
**In scope:** four fictional healthcare texts; three Haiku translation sub-agents; Sonnet judge; noise injection; Levenshtein/cosine metrics; human evaluation; permutation test; cost analysis; graphs; conclusions.
**Out of scope:** bonus assignment, Homework 04, real patient data, clinical validation.
All texts are fictional and contain no real patient information.

## 4. Functional Requirements
| ID | Requirement |
|----|-------------|
| FR1 | Three independent translation sub-agents (Haiku): EN→FR, FR→HE, HE→EN, each with isolated context. |
| FR2 | Independent QA judge (Sonnet) scoring semantic fidelity 1–5 against the original. |
| FR3 | Four fictional English texts of 60–100 words: academic, news, informal, factual. |
| FR4 | Context leakage experiment: compare isolated agents with agents that see prior hops' output/original. |
| FR5 | Noise injector: character noise and word noise; seed 42. |
| FR6 | Five conditions: none, char 20%, char 40%, word 20%, word 40%. |
| FR7 | Normalized Levenshtein similarity between original and back-translation. |
| FR8 | Cosine similarity and cosine distance using the local multilingual embedding model. |
| FR9 | Version A (simple prompts) and Version B (improved structured prompts), 20 loops each. |
| FR10 | Blind human evaluation of 10 samples (sampling seed 1). |
| FR11 | Confusion matrices: human vs. judge; human vs. cosine ≥ 0.85; with accuracy, precision, recall. |
| FR12 | Paired permutation test: 10,000 random sign flips, seed 0, one-sided p-value and effect size. |
| FR13 | Token usage and cost analysis per version and agent. |
| FR14 | Graphs (noise sensitivity, confusion matrices, A/B comparison) and written conclusions. |

## 5. Technical Requirements
- Python 3.13 managed with `uv`; UTF-8 throughout; Windows paths with Hebrew and spaces supported.
- Embeddings: `paraphrase-multilingual-MiniLM-L12-v2` (sentence-transformers), 384 dimensions, default local cache, never committed.
- Translation agents: Claude Haiku; judge: Claude Sonnet; agents defined under `.claude/agents/`.
- Deterministic computations (metrics, noise, statistics, plots) in Python, with fixed seeds (noise 42, human sample 1, permutation 0).
- All raw runs logged under `runs/`; aggregated outputs under `results/`.
- Secrets, caches, virtual environments and model weights excluded from Git.

## 6. Architecture
```
Original text → [Noise injector] → Haiku EN→FR → Haiku FR→HE → Haiku HE→EN → Back-translation
Original + Back-translation → Levenshtein · Cosine (local model) · Sonnet judge (1–5)
Sampled outputs → Blind human labels → Confusion matrices → Permutation test (A vs. B)
```

## 7. Methodology
1. **Data:** write four fictional texts (60–100 words) in the four genres.
2. **Leakage experiment (Step 4):** run the loop with isolated vs. leaked context; compare outcomes.
3. **Similarity self-test (Step 6):** verify the metric implementations on known pairs.
4. **Noise sensitivity (Step 9):** apply the five conditions (seed 42); plot score vs. noise level.
5. **A/B runs:** 20 loops per version across texts/conditions; record outputs, tokens, cost.
6. **Human evaluation (Step 10):** blind-label 10 samples drawn with seed 1; build confusion matrices against judge and cosine ≥ 0.85.
7. **Statistics (Step 11):** paired permutation test, 10,000 sign flips, seed 0, one-sided; report p-value and effect size.
8. **Cost and conclusions:** tabulate tokens/cost; interpret results honestly, including limitations.

## 8. Acceptance Criteria
- [x] Environment, repo and embedding model (384-dim) verified.
- [x] Four texts meet word-count and genre requirements (84–93 words by whitespace split).
- [ ] 20 loops per version completed and logged. **UNMET:** Version A 16/20 technically completed (11 structurally valid), Version B 15/20 (15 valid); the remaining conditions were refused by the provider safety filter and are documented in `results/A-condition-status.csv` / `B-condition-status.csv`.
- [~] All five noise conditions evaluated with seed 42. **PARTIAL:** all five were attempted; the 40% conditions are incomplete (A 4/8, B 3/8 technically completed).
- [x] Metrics reproducible by re-running scripts (`tools/verify_final.py` recomputes every reported number; LLM outputs themselves are not deterministic).
- [~] Human evaluation of exactly 10 blind samples (seed 1) recorded: the required sample size was met. **Limitation:** the student manually reviewed all ten pairs and personally made every labeling decision, without access to the judge's scores or similarity metrics (sole annotator); AI was consulted for comparison, so the labels are not fully independent of AI.
- [x] Confusion matrices with accuracy, precision, recall produced.
- [x] Permutation test: 10,000 flips, seed 0, one-sided p-value and effect size reported (15 primary and 10 sensitivity pairs; no significant improvement).
- [x] Token/cost analysis completed (CLI estimates only; some usage not recorded, see `results/token-audit.md`).
- [x] Five mandatory screenshots captured (Steps 4, 6, 9, 10, 11). Some are labeled saved-log or rendered views; the live Version B run capture was deleted (lock screen).
- [x] README updated with real results only; no fabricated data.

## 9. Deliverables
`PRD.md`, `README.md`, `CLAUDE.md`, agent definitions (`.claude/agents/`), texts, prompt versions A/B, run logs, result tables and graphs, screenshots, and the public GitHub repository `L09-AI-in-Healthcare`.

## 10. Classroom Stages and Submission Rules
1. **Step 1:** Project setup and local embedding model.
2. **Step 2:** Create four English evaluation texts.
3. **Step 3:** Create three translation sub-agents, Version A.
4. **Step 4:** First translation loop and context leakage experiment.
5. **Step 5:** Controlled character and word noise injection.
6. **Step 6:** Semantic similarity and Levenshtein evaluation.
7. **Step 7:** Independent LLM judge with a structured rubric.
8. **Step 8:** Automated execution of 20 translation loops, Version A.
9. **Step 9:** Noise sensitivity visualization and analysis.
10. **Step 10:** Blind human labeling and confusion matrices.
11. **Step 11:** Version B and paired permutation hypothesis testing.
12. **Step 12:** Evaluation report, reflection and token cost audit.

Screenshot checkpoints (real captures only, stored in `screenshots/`): Step 4, 6, 9, 10, 11.

Submission requirements:
- Individual assignment, Lesson 09; all 12 stages; bonus and Homework 04 excluded.
- Maintain `PRD.md`, `README.md` and `evals.md` (explanations, analysis, insights, token/cost tracking).
- Personal submission documents stay outside Git. The repository is public; instructor access was verified (no invitation needed).
- The personal submission form (original instructor template) is maintained outside the repository and submitted separately through Moodle.
- No fabricated results or evidence.
