# V2-30f round 1 (18 Dec 2026): ChatGPT (6.3 Astra), Gemini (Hydrogen), DeepSeek (default web)

Question sent: `council_question_r1.txt`. Opinions only; the creator decides. Grok not asked.

## All three: the window estimator is the weak point
A slow average of each life's largest blamed gap can fall **below** the slow poison's gap: in MIX, lives where only the
fast bad food reaches hurt 0.5 (gap 1) pull w down (ChatGPT: if 10% of lives give 1 and 90% give 42, the average is
37.9, and Bob would trust the poison before its sickness). Bob needs a safe **upper bound**, not an average.
- ChatGPT: 95th percentile of the per-life largest gaps, plus one step; raw HAZ hurt (not WARY's prior); skip lives with
  no qualifying colour; sickness before safe credit; HAZ's 200-step window unchanged.
- Gemini: a rolling median, or check the convergence (2% needs about 250 updates); a spurious long gap can also hold w up.
- DeepSeek: a high percentile or max, excluding gap-1-only lives, or a floor; the average only as a stabiliser.
- All: keep w global (a new colour has no colour-specific window).

## Primary and guards
Right (all three). ChatGPT: add a practical size: recover at least 25% of WARY's safe-food deficit against HAZ.
Gemini: write the +25% caps linearly (TRUST - 1.25 x WARY, upper bound < 0); log absolute deltas. DeepSeek: relative
caps can be weak near zero (Claude: WARY-MIX's pooled poison is about 1.0 per 1,000, so 25% is 0.25: strict, not weak).

## One-poison world check
Keep (all three): it tests that the change does not break V2-30d's YES and isolates the slow poison from the gap-1 food.

## Misleading YES
- Premature trust: count poison and bad-food bites credited as safe before their sickness (ChatGPT, DeepSeek).
- The gain could come from lower pi (weaker cold-start caution) rather than the window: split safe taken when offered
  into n_c = 0 vs n_c >= 1, compare pi (Gemini); first-bite vs repeat-bite acceptance (ChatGPT).
- Opportunity: report safe-food offers per 1,000 (ChatGPT, DeepSeek).
- A window above 150 is a failure to adapt, a finding, not "not testable" (ChatGPT, Gemini); report w per seed and
  that D 42 settles above D 14 (Gemini).
- Deaths by cause (a swap inside the survival band) (Gemini).
- Code: TRUST with w pinned at 200 must equal WARY bit for bit; no bite counted twice (Gemini).

## Agreed for draft v2
1. **w = the 95th percentile of the per-life largest qualifying gap over the last 100 qualifying lives, plus 1**
   (raw HAZ hurt >= 0.5; lives with none skipped); w stays 200 until 20 qualifying lives. Global, frozen in tests.
2. Practical size added to the primary: TRUST recovers at least 25% of WARY-MIX's safe-food deficit against HAZ-MIX.
3. Caps written per seed as TRUST - 1.25 x WARY (upper bound < 0); absolute deltas reported.
4. "w above 150" becomes a NO (failed to adapt), not NOT TESTABLE; w per seed reported.
5. New secondaries: premature safe credit of harmful bites; safe taken when offered at n_c = 0 vs >= 1; first vs repeat
   bites; safe offers per 1,000; pi TRUST vs WARY; deaths by cause.
6. Check: w pinned at 200 reproduces WARY bit for bit.
