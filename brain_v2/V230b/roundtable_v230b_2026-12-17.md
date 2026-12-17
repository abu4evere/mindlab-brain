# V2-30b round-table, round 1 (17 Dec 2026)

Question: `council_question_r1.txt`. Opinions only; the creator decides.

## ChatGPT (GPT-6 Astra 6.3, Extra High), summary
Run SURE with two small revisions. Main worry: the safe-food drop may come from shared actor weights even when the
blame is exactly right.
1. Keep w >= 0.5 (abstaining when evidence is weak is valuable; largest-only forces blame). But excess hazard is not a
   posterior probability of causation: call 0.5 a "high-evidence line". State whether HAZ updates before or after the
   blame (when learning starts).
2. One change at a time; keep the learning rate. But the clip biting in 61-67% of steps is a warning: dropping weak
   candidates may concentrate the push on the poison without making it smaller. Log pre- and post-clip gradient
   norms; if SURE fails the meal guards, test a smaller rate next.
3. SURE-RAND yes: the kept weights given without replacement to random candidates among all eligible ones (the culprit
   can be drawn); report survival and exposure beside poison rates (random controls collapsed before).
4. NOT TESTABLE better, but 20% is somewhat arbitrary (a successful agent may get few sicknesses): report per seed total
   sicknesses, the fraction blamed, total blame steps; keep all seeds; treat low activation as a limit.
5. Strongest suspicion: **actor generalisation** (poison and safe food share movement, food features and approach).
   Add a cheap diagnostic: before and after each blame step, action probabilities on fixed matched observations with
   poison, safe and ordinary food at the same hunger, reflexes off for the measurement. If the safe food's probability
   drops when only the poison is blamed, generalisation is shown directly.
Also: SURE changes both precision and onset (it skips the first sickness), so any gain may partly come from fewer
punishments; record the distinction.

## Gemini (Hydrogen, High), summary
1. Keep the absolute gate w >= 0.5 (or argmax subject to w >= 0.5 for exactly one bite); pure argmax blames noise.
   Math checks: at S = E = 2, w >= 0.5 needs h0 <= 0.25; check E counts only matured exposures (two close D42 bites
   could give S = 2, E = 3, w < 0.5, delaying blame). Wording: w is excess hazard, not the probability of causation
   (that is w / h): call it a "high excess-hazard gate".
2. One change at a time; same rate and clip so SURE - BLAME isolates dropping the off-target weight. Check that
   "scaled to sum at most 1" never scales a lone 0.8 poison weight up to 1.0. Track the clip rate; a smaller blame step
   for a later study if safe food still drops.
3. SURE-RAND right (match count, weights and abstention). It will likely collapse survival again, so lean also on poison
   taken when offered.
4. New NOT TESTABLE rule much better; pool per seed over all training sicknesses; since the first sickness of a life is
   never blamed, fast learning (1-2 poison sicknesses per life) lowers the ratio for good reasons: report the rate on
   poison sicknesses #2+ too.
5. Top suspect: shared-weight / generic "bite" suppression (clip biting at 61-67%); missing poison's +30 should make
   Bob hungrier and eat more safe food, not 25% less: points to policy generalisation or food-area avoidance. Also the
   uncentred, undiscounted push is steep. **Cheap diagnostic on V2-30's existing data:** safe taken-when-offered vs safe
   meals per 1,000: if taken-when-offered fell about 25%, it is generalised bite suppression (SURE alone likely won't
   clear the guard); if flat, Bob just meets less safe food. Also check the bite logit across colours after a blame.

## Claude's check of Gemini's diagnostic (V2-30's numbers, already in findings_numbers.md)
Safe food taken when offered, HAZ -> BLAME: 0.356 -> 0.227 (D14), 0.348 -> 0.212 (D42): down about 36-39%. So BLAME
made Bob refuse safe food when it is right next to him, not only meet less of it: generalised bite suppression.

## DeepSeek (free web, default model), summary
1. Keep the absolute w >= 0.5 (an evidence line that deliberately skips the single first exposure); relative-max blames
   something even when all candidates are weak, the recency collapse risk. Do not call it "more likely than not": a
   high-excess threshold.
2. One change at a time; a smaller step is the next study if SURE still fails the meal guards.
3. SURE-RAND right if matched (same count, weights, candidate pool, per sickness, the true poison drawable at base rate).
4. New rule better: define the denominator (which sicknesses), add an absolute floor of blame events, report per-seed
   counts; NOT TESTABLE only if almost no blame was delivered.
5. Main residual risk: general bite aversion from the actor-only push generalising across colours; SURE reduces but may
   not remove it. Diagnostics: blamed colours and weights; action probabilities for safe vs poison; SURE vs SURE-RAND
   meal drop (similar = dose/generalisation, not selectivity). Next if needed: smaller step or a more colour-specific
   blame.

## Grok
Not asked (free limit reached earlier on 17 Dec).

## Where they agree (Claude's reading, for the creator)
- **All three:** keep the absolute w >= 0.5 gate; call it a "high excess-hazard line", not a probability of cause.
- **All three:** one change at a time (same rate and clip); a smaller blame step only in a later study if needed.
- **All three:** SURE-RAND is right if matched per sickness (count, weights, same candidate pool, abstaining when SURE
  abstains); report survival and taken-when-offered beside poison rates.
- **NOT TESTABLE:** pool per seed over all training sicknesses; report total sicknesses, fraction blamed, blame steps;
  report the fraction on poison sicknesses #2+ (Gemini); an absolute floor (DeepSeek).
- **The big warning (all three):** generalised "bite" suppression through shared actor weights. **V2-30's own data
  already shows it:** safe food taken when offered fell 0.36 -> 0.23 and 0.35 -> 0.21. So SURE may fix only part of the
  overreach. Add the diagnostic: action probabilities on fixed matched observations (poison / safe / ordinary food,
  same hunger, reflexes off) before and after blame steps (ChatGPT, Gemini).
