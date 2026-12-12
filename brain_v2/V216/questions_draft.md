# V2-16: Hunger that remembers (anticipatory hunger learned from experience) (DRAFT; not frozen)

**Status: draft, 11 Dec 2026, 14:38 EST.** Not frozen. Next: the round-table (GPT, Gemini, DeepSeek, Grok), the
creator's sign-off, then checks and the frozen analysis before any data. It must finish and be downloaded before about
15 Dec (cloud credits end about 19-20 Dec), so it reuses V2-15's world, lands, seeds and comparison arms.

## Why
- **V2-15 (final, recompute identical):** Bob did not learn to fill up before a warned winter. The adult learner ate a
  little more in every world (a general habit, not anticipation), and a longer discount (0.995) made things worse. A
  written rule that walks to food while warned filled up (+26) and survived ten times as often, so the body can do it.
  The wall is credit over time: the pain comes 165-365 steps after the moment the choice is made.
- **The creator (10 Dec):** "there should be reason to eat and this would be pain. For humans pain was the most
  valuable lesson to grow." Bob does feel hunger below his setpoint; but in autumn he is at or above it, so nothing
  pushes him to eat. In people, hunger is partly **learned and anticipatory**: we get hungry at mealtimes and before
  long trips because experience taught us what comes next. Last winter's hunger teaches this autumn.
- **One timescale only (ACL's fly-brain review, gap 2):** Bob's critic learns one value on one fast timescale. A second,
  slow predictor of the body's own future need, learned from lived experience, is the smallest step toward a mind that
  carries a lesson across a long gap.

## Question
If Bob's brain gets a **slow memory of hunger** (a tiny predictor that learns, from his own life, how hungry he will be
over the next few hundred steps, and whose prediction he feels as hunger), does he **fill up before a warned winter**,
and is it **anticipation** (tied to the warning), not a general habit?

## The new part (written before any data)
- **The predictor:** h = (1 - gs) * V(x), with V linear in x = (1, s, f, c, a): Bob's own body levels (hunger deficit,
  fatigue, curiosity, the season sense). 5 numbers, starting at 0. Learned every step by TD(0) on his **hunger deficit**
  s: V(x_t) <- V(x_t) + eta [s_t + gs V(x_t+1) - V(x_t)], with **gs = 0.995** (half-life about 140 steps, LONG's value
  in V2-15) and **eta = 0.01** (BEST's learning rate). It sees nothing the brain does not already sense, and it is told
  nothing about winters.
- **Felt as hunger:** the planner reads s_eff = max(s, h) in place of s (only what the planner and actor see; the
  **reward is unchanged**: the drive is still the real deficit). So when experience says "hunger is coming", Bob feels
  hungry now and his existing food-seeking does the rest; eating stays automatic below 200 energy.
- Everything else is V2-15's FREE: BEST's kept copies, the season sense and Wa, adult learning 1M steps (discount 0.97,
  64-step segments, bump lessons), reflexes on, surprise rule off.

## Arms (16 seeds; V2-15's world W with L = 165, its lands and seeds)
| arm | world while learning | what |
|---|---|---|
| **ANTIC** | W | FREE + the slow hunger memory |
| **ANTIC-U** | U | the same in the world where the warning means nothing (the anticipation control) |
| FROZEN, RULE, FREE, FREE-U | (reused from V2-15, final) | no new runs; same lands, seeds and machines family |
Compute: 32 training jobs (Oracle 16 + Google 16, all at once), then tests (W, AO, WO, snapshots; U for ANTIC-U) and the
home battery: about 12 h.

## Measures (as V2-15; per seed mean over 50 test lives; 95% bootstrap over 16 seeds, 10,000 resamples)
- **P1 fill-up:** energy at winter onset, ANTIC - FROZEN, lower end above +10.
- **P2 anticipation:** season signature, ANTIC (W) - ANTIC-U (U), lower end above 0.
- **P3 it matters:** alive past the last winter, ANTIC - FROZEN, lower end above 0.
- **YES = P1, P2 and P3 all pass.**
- **Key secondaries:** ANTIC - FREE on P1 and P3 (does the memory add to plain learning?); probes AO vs WO (fills up
  after a warning even with no winter, not before an unwarned one: AO gain above 0 and above WO's); the predictor's
  learned weight on a (and its value in autumn vs other times); no-loss gate vs FROZEN and vs FREE (FREE itself lost
  home skills in V2-15).

## Predictions (before data)
The predictor learns that a foretells hunger (its weight on a > 0) in W: about 75%; not in U: about 80%. ANTIC fills up
(P1): about 45%. If it does, it is anticipation (P2): about 60%. Full YES: about 25%. ANTIC beats FREE on P1: about 55%.

## Risks and open questions for the council
1. **Is "predicted hunger felt as hunger" (s_eff = max(s, h)) writing the answer in?** It names no winter, no food, no
   season; it says only that expected need feels like need. But it is a built-in coupling.
2. **A baseline pull:** h is above 0 even in calm times (some hunger always lies ahead), so Bob may feel a little hungry
   always and eat more everywhere (the U twin and the probes should show this).
3. **Linear in 5 body levels:** is it enough, or too little (no map, no memory of past episodes)? Is TD(0) at 0.995 with
   one step's eta stable enough in 1M steps?
4. **gs = 0.995** is LONG's number, not anchored. Should it be learned or evolved instead?
5. **Time:** must run by about 14 Dec. Is there a cheaper or better single test of the same idea?

---------------------------------------------------------------------------------------------------------------------
## Proposed changes after round 1 (11 Dec 2026; `roundtable_v216_2026-12-11.md`); all four: "run with changes"
1. **Relative to a baseline (unanimous):** h = 0.005 x max(0, V(x) - Vbar), with Vbar a slow running average of V
   (time constant 5,000 steps, much slower than an autumn), so only more-than-usual expected hunger is felt.
2. **A fullness level in the predictor (Gemini; code check 3):** x = (1, s, f, c, a, e), e = max(0, E - 150) / 50, so
   being full can lower the prediction. The brain itself still reads (s_eff, f, c, a) as before.
3. **gamma_slow fixed at 0.995** (GPT, Gemini, DeepSeek), TD(0), eta 0.01 (inputs are already 0-1; code check 1).
4. **ANTIC - FREE joins the primaries (GPT):** YES needs P1, P2, P3 and **P4: energy at winter onset ANTIC - FREE, lower
   end above 0**, so the memory must add to plain learning, not only beat FROZEN.
5. **Predictor diagnostics (GPT, DeepSeek, Grok):** the predictor's weights and h(a = 1) - h(a = 0) in calm states (s = 0,
   e = 0), W vs U, from the saved predictors; and h before winters vs at other times (does it rise before hunger?).
6. **Continuous secondaries (DeepSeek):** lifespan in W beside the survival share.
Arms and compute unchanged (ANTIC, ANTIC-U; 32 jobs).
