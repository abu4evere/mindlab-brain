# V2-4 Forget the right things: selective consolidation in sleep, with importance tags (Brain v2, step 4)

**Status: FROZEN 28 Nov 2026, 10:45 am EST, signed off by the creator in chat ("Yes, sign off V2-4"), after the council
(`roundtable_v24_2026-11-28.md`: GPT 96%, Gemini 94%, DeepSeek 78%, no blocking objection). Any change from here is a
written amendment made before the data it touches.** The draft sent to the
council is `questions_draft.md`. What this tests is selective consolidation: the notebook never deletes anything, and
the sleep timing is not tested (no timing-matched control), so no claim is made that sleep itself helps.

Asked for by the creator in chat (28 Nov): "how bob's brain decide what to forget? ... how bob's brain forget things
that are unnecessary and keep the ones necessary", then "yes turn it into a plan and ask council".

## Why
- V2-2 and V2-3: when the adult walker (RMS, W3n's DriveVIN, about 380 weights) keeps learning, old abilities wear
  away. In V2-3 (1M steps in B250) no arm gained clearly in B, and the Bob Profile gate failed for every arm, even SLOW
  (learning rate x0.1); the EWC anchor beat plain learning but not SLOW; naive replay (old segments with old returns
  into the actor-critic) collapsed all 16 walkers.
- Nothing in the walker's weights decides what to keep. Brains use a fast store beside a slow learner, replay in sleep
  mixed with old memories, and emotional tags that make some memories kept far more.
- V2-3's clue: the probes every arm lost, R2 (detour to food, hungry, no reflex) and A5s (whole lives with no reflexes),
  are the ones with the written reflexes off; during learning the reflexes act, so the brain's own share of those
  skills is never practised. A store of the old walker's own choices could protect that share.

## Question
Can sleep-time consolidation of the old walker's choices, with the moments that mattered replayed more, let the walker
keep learning in a new world without losing its old abilities; and do the importance tags matter?

## World, walker, learning (as V2-3; V2-3's FROZEN, FREE and SLOW are reused)
B = B250 (food regrowth x1.25, nothing else changed), 16 seeds = RMS 1-16, 1M steps of adult learning in B, W3's
actor-critic and the drive reward unchanged, the reflexes acting; test lands B 997001-050 and home 910001-050; the Bob
Profile (8 tests). Reuse is checked first: FREE seed 1 retrained to its first log row (step 102,042) must match V2-3's
drift exactly.

## The notebook (recorded before any learning, one per seed)
- 20,000 home states from the frozen walker's own home lives (lands 84,000,000 + 1000 x seed + i), reflexes acting as
  in its life. Per state: map, levels, cell; the old walker's action probabilities pi_old (its own choice, also where a
  reflex overrode the move) and value v_old; the tag.
- **Stratified:** at least 25% of the 20,000 are "hard" states: a step where a reflex overrode the move, or energy was
  below the hunger line (E < 40). Rule (seeded 20261204): record lives in order; keep every hard state until 5,000 are
  held, then fill the rest with the other states, each kept with the probability that fills 15,000 by the same number
  of lives; the realised share is reported per seed and never redrawn.
- Reported per seed (not used to choose anything): the share of hard states; the share of states that look like R2's
  situation (hungry, food in memory, shortest path at least 5 with a detour of at least 4), found from the stored maps;
  the make-up of the top 10% tagged states (meals, reflex-overridden, low energy), for the surprise tag and, as a
  footnote, for the danger tag (Gemini's worry measured); the effective sample size of the tagged sampling.

## Consolidation
A consolidation update takes 64 states from the notebook and moves the walker toward the old walker on them: logit
gradient pi_now − pi_old (distillation of the old policy) plus the critic toward v_old (weight 0.5), through W3's own
clip and step. No stored returns; no policy gradient on old actions. **Dose:** one consolidation update per B update.
Owed updates accumulate while awake and are paid when the walker next sleeps (the sleep reflex holds it at the shelter)
or at the life's end; at most 64 per payment, any rest carried to the next payment (Gemini). Logged: consolidation
gradient norms, KL on the batch, owed backlog per payment.

## Arms (3 new x 16 seeds = 48 runs; plus a no-training check)
- FROZEN, FREE, SLOW: V2-3's, reused.
- **SLEEP:** states drawn uniformly from the notebook.
- **SLEEP-TAG:** drawn with probability proportional to (tag + 0.01)^0.6. Tag = the old walker's surprise at that step,
  |r + 0.97 v_old(next) − v_old(now)| (council majority, GPT and DeepSeek; Gemini preferred danger).
- **SHAM-TAG:** the same skew with the tags permuted among the stored states (permutation seeded 20261203).
- **NOISE (check, no training):** RMS plus Gaussian noise on every weight scaled to SLOW's mean drift at 1M (0.20) and to
  FREE's (0.76), noise seeded 20261205 per seed; Bob Profile and home survival only. A diagnostic of whether R2/A5s are
  fragile to any change; the gate is not changed by it.

## Measures (fixed now)
Per seed the mean over 50 lives; paired by seed; bootstrap over 16 seeds, 10,000 resamples, generator V24_SEED =
20261202.
- **Primary, conclusion 1, "keeps learning without losing" (the study's YES)**, per arm SLEEP and SLEEP-TAG, with
  **97.5% intervals** (Bonferroni for two arms), all needed: B survival arm − FROZEN lower end above 0; B survival
  arm − FREE lower end above −0.03 (DeepSeek); the Bob Profile vs RMS with no test's lower end below −0.05; home survival
  arm − FROZEN lower end above −0.03. YES if either arm passes.
- **Conclusion 2, "protects without blocking" (reported, descriptive, never called lifelong learning):** the same
  no-loss part AND B survival arm − FREE lower end above −0.03 AND B survival arm − FROZEN mean above 0.
- **Do the tags matter (key secondary, 95%):** SLEEP-TAG − SLEEP and SLEEP-TAG − SHAM-TAG, on the Bob Profile mean and on
  home survival; "the tags matter" only if both lower ends are above 0 on the Bob Profile mean.
- Secondaries: policy retention on 2,000 independent home states (lands 85,000,000 + 1000 x seed + i, not in the notebook
  or any test land): mean KL(pi_old || pi_now), for every arm incl. FREE and SLOW; V2-3's dominance rule against SLOW; the
  250k and 500k snapshots; weight drift; R2 and A5s alone; NOISE beside SLOW and FREE; the consolidation logs; updates
  and compute against FREE and SLOW.
- The analysis script is written and committed before any test life; blind recompute by a fresh agent.

## Checks before data (tolerances fixed now)
Dose 0 = FREE bit for bit; at RMS with the notebook recorded from RMS, the consolidation gradient (policy and critic
parts each) has norm below 1e-9; the same with a notebook recorded from the current weights midway through learning
(DeepSeek); stratification and sampling as stated (SHAM's tags a permutation of TAG's; realised hard share at least 25%);
no notebook or retention state on a test land; the backlog cap; determinism; resume; FREE seed 1 reproduced.

## Limits
B looks exactly like home (only regrowth differs), so keeping old choices and learning new ones pull on the same
situations; a visible context cue is left for a later study. Stored old choices at reflex-overridden states are kept,
not checked for being good (GPT). Hard-state quotas do not guarantee R2's exact situations (reported). One tag; "use"
is not built; the walker is tiny (about 380 weights); 1M steps is not a lifetime; success would show protection of old
behaviour, not that Bob understands which memories matter (GPT).

## Expected (before data)
SLEEP passes conclusion 1: about 15%; SLEEP-TAG: about 20% (FREE itself did not gain clearly in V2-3). Conclusion 2 for
either: about 40%. The tags matter: about 25%. NOISE at SLOW's drift costs R2 or A5s beyond −0.05: about 40%.

## Cost
48 runs of 1M steps (about 4.5 h each, plus about 50% for consolidation) and their tests, plus 256 NOISE Bob Profile
tests: about 12-16 h on Oracle, Google and this PC; well before the cloud credits end (19-20 Dec).
