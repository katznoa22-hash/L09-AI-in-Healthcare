# 🩺 L09-AI-in-Healthcare

**Evaluating AI agents with the Translation Loop — preserving medical meaning across languages.**

> Lesson 09 — *Evals* · Individual assignment · Status: **setup complete, experiments pending**

## 📖 Description
A multi-agent pipeline translates fictional healthcare texts **English → French → Hebrew → English** using three independent Haiku sub-agents. A separate Sonnet judge, string/embedding metrics and blind human labels measure how much medical meaning survives. Two prompt designs (A: simple, B: structured) are compared statistically.

## 🏥 Motivation
AI-assisted diagnosis increasingly crosses language boundaries. A mistranslated dosage, symptom or negation can change a clinical meaning, so faithfully measuring meaning preservation matters.

## ❓ Research Question
Does a structured prompt design (Version B) preserve medical meaning across the translation loop significantly better than simple prompts (Version A), and how do noise and context leakage affect it? See [PRD.md](PRD.md).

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
PRD.md  README.md  CLAUDE.md
```

## ⚙️ Installation
```powershell
winget install --id GitHub.cli -e      # GitHub CLI
uv run --with sentence-transformers python -c "from sentence_transformers import SentenceTransformer as S; S('paraphrase-multilingual-MiniLM-L12-v2'); print('MODEL READY')"
```
Requires Python 3.13, `uv`, Git and Claude Code. Model weights stay in the default local cache and are not committed.

## ✅ Progress (12 classroom steps)
The exact step titles follow the instructor's handout; update names as needed.
- [x] Setup: environment, repository, PRD, README, CLAUDE.md
- [ ] Step 1 — pending
- [ ] Step 2 — pending
- [ ] Step 3 — pending
- [ ] Step 4 — Context leakage experiment
- [ ] Step 5 — pending
- [ ] Step 6 — Semantic similarity self-test
- [ ] Step 7 — pending
- [ ] Step 8 — pending
- [ ] Step 9 — Noise sensitivity graph
- [ ] Step 10 — Confusion matrices
- [ ] Step 11 — Statistical A/B test
- [ ] Step 12 — pending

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
