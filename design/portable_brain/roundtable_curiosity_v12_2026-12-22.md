# Round 1 on curiosity v1.2 (22 Dec 2026): ChatGPT (6.3 Astra Extra High), DeepSeek (default web), Gemini (Auto)

Question: `council_curiosity_v12_r1.txt`. Opinions only; the creator decides. (Gemini's "Neon" hung on the last round, so
"Auto" was used.) Grok not asked.

## 1. A (split on the code), B (split on raw senses) or C (k-means)?
- **DeepSeek: A.** Portable, uses Bob's own code and errors; B brings back body-specific detail; C splits by code
  distance, which can follow noise or drift rather than what matters for prediction.
- **Gemini: A.** B ties it to one body's geometry; C would still lump lamp-on and lamp-off together if their codes sit
  close.
- **ChatGPT: B now, A next.** Bob already senses the lamps; splitting on raw senses removes the doubt whether the code
  keeps that difference. A is more interesting long term (situations involving memory). C ignores whether a
  distinction matters for learning.

## 2. Is "more than 2 standard errors" safe against noise splitting (SHAM)?
**All three: no.** Trying a cut on every dimension, again and again, is a multiple-comparison search; 40 codes are few;
errors are correlated in time. Fixes offered: choose the cut on 40 visits, then **confirm it on the next 40** before
splitting (ChatGPT, DeepSeek); compare errors **within each action**, so action frequencies cannot fake a split
(ChatGPT); a minimum size per half and a cooldown between splits (Gemini, DeepSeek); **calibrate the threshold on
separate SHAM pilot seeds before freezing** (ChatGPT); report SHAM's split count (DeepSeek).

## 3. Is 16 situations a sensible bound?
**All three: yes, as a ceiling.** Watch saturation (if v1.2 often hits 16, the cap is doing the work); at 16 x 5
actions x two 20-visit blocks, about 3,200 visits are needed before every key can be compared, so fragmentation can
starve curiosity of evidence (ChatGPT); report occupancy and how many keys complete blocks; a minimum visits per
situation / anti-churn rule (Gemini).

## 4. What could make the check misleading?
- **Inherited history can manufacture curiosity** (ChatGPT's strongest point; Gemini too): a child that is easier than
  its harder parent would show "progress" just from the split. Splitting alone must never pay, including in the
  child's first completed block. Gemini: reset or discount the inherited history.
- **A4 circularity:** falling error and progress are related by construction; check the fade with independent,
  fixed-distribution probes (ChatGPT); freeze the falling/levelled labels and judge on later visits (DeepSeek).
- **A5:** better situations change where Bob explores, not the predictor's capacity; compare errors at matched visit
  counts (Gemini, ChatGPT).
- **Separation:** compare between-state with within-state separation; heavy fragmentation can look like success
  (ChatGPT). In-sample split quality inflates; use held-out visits (DeepSeek).
- SHAM "near zero" is trivial if SHAM never splits; check the shuffle does not change error variance (Gemini).
- Report split counts, visits per situation, and seed-level intervals for survival and meals.

## Claude's checks
- ChatGPT's doubt (does the code keep the lamp difference?) can be tested before building, on saved runs: a simple
  probe on the slow code for lamp-on vs lamp-off presses of the enabling switch. If the code does not separate them,
  no split on the code can, and B is needed.

## Agreed for draft v2
1. **A, with a pre-check:** first test whether the slow code separates the two lamp states; if not, split on raw senses
   (B) instead. (The creator decides.)
2. **Split rule:** candidate cut chosen on 40 visits, **confirmed on the next 40 held-out visits** (the error reduction
   must repeat beyond 2 standard errors there), compared within each action; at least 15 visits per half; a cooldown of
   40 visits between splits of the same situation. The threshold is calibrated on separate SHAM pilot seeds before
   freezing.
3. **Children start with no progress history** (their own blocks only), so a split can never pay by itself.
4. Ceiling 16; report occupancy, splits, completed blocks.
5. Check: A4 fade judged with fixed probes and labels frozen before the judged visits; A5 at matched visit counts;
   between- vs within-state separation; SHAM split count; seed-level intervals for survival and meals.
