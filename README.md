# 🩺 L09-AI-in-Healthcare

**Evaluating AI agents with the Translation Loop — preserving medical meaning across languages.**

> Lesson 09 — *Evals* · Individual assignment · Status: **Steps 1–3 complete, Steps 4–12 pending**

## 📖 Description
A multi-agent pipeline translates fictional healthcare texts **English → French → Hebrew → English** using three independent Haiku sub-agents. A separate Sonnet judge, string/embedding metrics and blind human labels measure how much medical meaning survives. Two prompt designs (A: simple, B: structured) are compared statistically.

## 🏥 Motivation
AI-assisted diagnosis increasingly crosses language boundaries. A mistranslated dosage, symptom or negation can change a clinical meaning, so faithfully measuring meaning preservation matters.

## ❓ Research Question
Does a structured prompt design (Version B) preserve medical meaning across the translation loop significantly better than simple prompts (Version A), and how do noise and context leakage affect it? See [PRD.md](PRD.md). Evaluation log: [evals.md](evals.md).

## 🧰 Technology Stack
Python 3.13 · uv · sentence-transformers (`paraphrase-multilingual-MiniLM-L12-v2`) · Claude Haiku (translators) · Claude Sonnet (judge) · Claude Code · Git/GitHub · matplotlib

## 🏗️ Architecture
```mermaid
flowchart LR
    T[Original EN text] --> N[Noise injector<br/>seed 42]
    N --> A1[Haiku EN→FR]
    A1 --> A2[Haiku FR→HE]
    A2 --> A3[Haiku HE→EN]
    A3 --> B[Back-translation]
    T --> M
    B --> M[Metrics]
    M --> L[Levenshtein]
    M --> C[Cosine sim/dist]
    M --> J[Sonnet judge 1–5]
    B --> H[Blind human eval<br/>10 samples, seed 1]
    H --> CM[Confusion matrices]
    J --> CM
    C --> CM
    L --> S[Permutation test A vs B<br/>10,000 flips, seed 0]
    J --> S
```

## 📁 Project Structure
```
.claude/agents/   agent definitions
texts/            four fictional source texts
versions/A, B/    prompt versions
runs/             raw run logs
results/          metrics, tables, graphs
screenshots/      instructor checkpoints
PRD.md  README.md  evals.md  CLAUDE.md
```

## ⚙️ Installation
```powershell
winget install --id GitHub.cli -e      # GitHub CLI
uv run --with sentence-transformers python -c "from sentence_transformers import SentenceTransformer as S; S('paraphrase-multilingual-MiniLM-L12-v2'); print('MODEL READY')"
```
Requires Python 3.13, `uv`, Git and Claude Code. Model weights stay in the default local cache and are not committed.

## ✅ Progress (12 classroom steps)
- [x] Step 1 — Project setup and local embedding model
- [x] Step 2 — Create four English evaluation texts
- [x] Step 3 — Create three translation sub-agents, Version A
- [ ] Step 4 — First translation loop and context leakage experiment 📸
- [ ] Step 5 — Controlled character and word noise injection
- [ ] Step 6 — Semantic similarity and Levenshtein evaluation 📸
- [ ] Step 7 — Independent LLM judge with a structured rubric
- [ ] Step 8 — Automated execution of 20 translation loops, Version A
- [ ] Step 9 — Noise sensitivity visualization and analysis 📸
- [ ] Step 10 — Blind human labeling and confusion matrices 📸
- [ ] Step 11 — Version B and paired permutation hypothesis testing 📸
- [ ] Step 12 — Evaluation report, reflection and token cost audit

📸 = mandatory screenshot checkpoint. Setup (PRD, README, CLAUDE.md, repo, embedding model) is complete; Step 1 is done.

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

## 📸 Mandatory Instructor Checkpoints
| Step | Evidence | Status |
|------|----------|--------|
| 4 | Context leakage experiment | ⏳ Pending |
| 6 | Semantic similarity self-test | ⏳ Pending |
| 9 | Noise sensitivity graph | ⏳ Pending |
| 10 | Confusion matrices | ⏳ Pending |
| 11 | Statistical A/B test | ⏳ Pending |

### Step 4 — Context leakage experiment
_Pending — screenshot to be added in `screenshots/`._
### Step 6 — Semantic similarity self-test
_Pending._
### Step 9 — Noise sensitivity graph
_Pending._
### Step 10 — Confusion matrices
_Pending._
### Step 11 — Statistical A/B test
_Pending._

## 📊 Results & Analysis
- Results summary: _pending_
- Version A vs. B: _pending_
- Token usage and cost: _pending_
- Conclusions and limitations: _pending_

No results are reported until they are produced by real experiment runs.
