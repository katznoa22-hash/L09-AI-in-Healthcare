# Inspection of a 40% word-noise loop (t4-word40, Version A)

> Stored for the final report. Not linked from the README until after the blind human labeling (Step 10), because it discusses a loop's content.

The only completed 40%-word-noise loop is `t4-word40` (the other three, t1/t2/t3-word40, were refused by the Haiku API at the first hop; see `results/A-incomplete.md`).

**Stage 0 – noise (seed 42, before the first translator).** 35 of 88 word tokens were replaced by unrelated words (banana-style nouns). Information damaged *before any translation*:
- Content words replaced: "Patient" → "Sandwich"; "Maria Alvarez" → "Castle Penguin" (physician identity lost); "2026" → "compass" (year lost); other clinical context words ("electrocardiogram", "suspected", "monitoring", "report", "stroke", "twice", "started", "follow-up visit", "weeks") are replaced as well.
- Still intact: "Daniel Cohen", "12 January", "142/91", "126", "500", the negations "does not … " and "no history of …", and "confirmed"/"not" fragments. But with the surrounding words replaced, these anchors no longer form a coherent clinical statement (e.g. "no history of orchestra").

**Hop 1 – EN→FR (Haiku, Version A prompt).** The model did **not translate**. It answered with a short meta message in French saying it would not repeat the translation and inviting a new English text. This is where essentially **all** information was lost: no name, number, date, negation or clinical finding survived. The one-line Version A prompt ("Translate … Output only the translation.") gives no instruction for unintelligible input, so the model left the translator role.

**Hop 2 – FR→HE and Hop 3 – HE→EN.** Both hops faithfully translated the meta message they received, so the final English is a statement about not repeating a translation, with no relation to the original report. The pipeline has no check that a hop actually translated, so the error propagated unchanged to the end.

**Observations for the report**
1. At 40% word noise the dominant failure is not mistranslation but *task abandonment* by the first translator, which also breaks the assumption that later hops see a translation of the input.
2. Anchors such as numbers and negations can survive noise yet be meaningless; metric scores should therefore be read together with the judge's reasoning.
3. Three of the four word-40% loops and one char-40% loop (4 of 20 conditions in total) were refused by the provider at hop 1; only t4-word40 completed. Heavy noise on medical text interacts with the model provider's content safeguards. This is a limitation of the experiment and a finding in itself.
4. Version B can address (1) with explicit instructions for degraded input; that is a Step 11 question and was not tested here.

**Audit note.** The later local coverage audit (`results/A-condition-status.csv`) found that non-translation replies also occurred in `t4-none00`, `t4-char20` and `t4-char40` (hop 2 or 3 returned the wrong language), so this failure mode is not specific to 40% word noise.
