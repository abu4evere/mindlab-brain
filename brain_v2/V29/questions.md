# V2-9: Learn where it hurts (stress-gated plasticity) (FROZEN PLAN)

**Frozen** 4 Dec 2026 (tag V29-frozen). **Sign-off: the creator, 3 Dec 2026: "Yes"** to the draft with the assistant's
proposed changes after the round-table (`roundtable_v29_2026-12-03.md`; recorded in `HANDOVER_2026-12-03.md`). The binding
plan is the draft below as changed by the "Accepted changes" section at its end; where they differ, that section wins.
Claim limit (all council members): this tests a global timing gate, not Levin's local mechanism.


**Status: draft, 3 Dec 2026.** Not frozen. Next: the round-table (GPT, Gemini, DeepSeek, Grok), then the creator's
sign-off, then checks and the frozen analysis before any data.

**The creator's order** (1 Dec, after V2-6): Bob from his best parts (done, V2-8: BEST is the main Bob), then fix adult
learning before any goal study. The creator's aim (1 Dec): "we have to build learning brain ... it does not need to be
correct all the time but it has to be cognitive that learns over time."

## Why
- **The wall.** Every adult-learning study failed one of two ways. Free learning gains a little and wears away old
  skills, the reflexes-off ones first (V2-2; V2-3: R2 and A5s lost). Even learning ten times slower, or anchored to
  the old weights, did not keep them, and gained nothing clear either (V2-3: no arm gained, the Bob Profile gate failed
  for every arm, SLOW included). V2-4's sleep notebook kept them (retention KL 0.008) and learned nothing (new-world
  gain −0.004). A new input is not learned even when it pays (V2-6).
- **A correction this draft rests on** (appended to V2-7's and V2-8's findings today): the turned keys (survival 0) do
  not show this wall. That test ran with learning off, and Bob's moves are wired to fixed directions, so it could not
  show relearning at all. The wall rests on V2-2 to V2-6.
- **The idea (Levin, from the creator's meeting and his writing):** in a body, a part far from where it should be is
  stressed, and its stress spreads to its neighbours and makes them more willing to change; parts that are fine stay
  as they are. For Bob: **learn hard when things are going wrong, and hardly at all when they are fine.** All the
  learning in V2-2 to V2-4 ran at one rate in every moment, so the calm moments, most of a life, slowly rewrote the
  skills that make them calm. Real brains do gate plasticity: arousal and uncertainty signals (noradrenaline,
  acetylcholine) raise learning rates when the world is surprising, and lower them when it is predictable.
- **Never tried here:** V2-3's protections changed *how much* Bob learns (slower, anchored, rehearsed); V2-4 changed
  *what* he practises. None changed *when* he learns.

## Question
When BEST, as an adult, lives in a harder world, does learning gated by his own stress let him gain there **without
losing** his old abilities; and is it the **timing** that does it (not just the amount of learning)?

## The test bed (chosen to fix V2-3's and V2-6's weak points)
- **Brain:** BEST's kept copies (V2-8), seeds 1-16, with the surprise rule off (as in BEST's main tests).
- **Home:** W3r's world (colours dealt anew on every land), where BEST grew up.
- **The new world H, "the hungry world":** the same lands and rules, but every step costs **1.5 times** the energy
  (V2-7's METAB perturbation, here for the whole adult life, from the first step of every life). Why this one:
  BEST does badly there (V2-7/V2-8: survival with faster metabolism 0.515 body, 0.425 planner), so there is room to
  gain; Bob senses it through an input he already uses (his hunger level rises faster), unlike V2-6's new channel; and
  it changes no wall, food or shelter, so home skills are not wrong in H.
- **Pilot gate (the test must work; fixed now):** FREE − FROZEN survival in H on pilot seeds 1-2 (pilot brains, never
  test brains; pilot lands 999001-020), after 500k steps, at least +0.08. If not, H's cost becomes 2.0 times and the
  pilot is rerun once; if still not, the study stops as "the test bed cannot show adult gain" and comes back to the
  creator (V2-3's lesson: its free learner did not gain, so its protections could show nothing).

## Adult learning (V2-3's loop on BEST)
1M steps of adult life in H for each trained arm; BEST's own actor-critic and drive reward unchanged; 64-step
segments; the reflexes acting; the scripted parent gone (he is an adult). BEST's bump lessons go on in every learning
arm, ungated (they are the body's own lesson, the same in every arm).

## Arms (16 seeds each)
| arm | learning rate for each segment |
|---|---|
| **FROZEN** | 0 (tests only) |
| **FREE** | BEST's rate, constant (V2-3's FREE) |
| **STRESS** | BEST's rate x g, where g = this segment's stress / the running mean stress (last 100 segments), clipped to [0, 4]; so on average the same amount of learning as FREE, moved to the hard moments |
| **SHAM** | the same multipliers as STRESS computes, randomly shuffled within each block of 32 segments (seeded): the same amount and spread of learning, unrelated to the moment |

**Stress (fixed now): Bob's distance from his setpoints**, his drive D = hunger deficit squared + tiredness squared
(W3's drive, already the basis of his reward), averaged over the segment. This is literally Levin's "far from where it
should be". (An alternative, surprise = the size of his value prediction error, is a question for the council.)

## Measures (per seed, mean over 50 lives; paired by seed; 95% bootstrap over 16 seeds, 10,000 resamples)
Test lands: H 997001-050 (never trained on), home 910001-050 (fresh lands, colours dealt anew).
- **Primary, "learns without losing" (the study's YES), for STRESS, all needed:**
  (a) **gain:** survival in H, STRESS − FROZEN, lower end above 0;
  (b) **no home loss:** fresh-land survival (reflexes on) STRESS − FROZEN, lower end above −0.03;
  (c) **the fragile skills kept:** fresh-land survival with reflexes off (A5s) and detours (R2, planner alone),
      STRESS − FROZEN, lower ends above −0.05.
- **"It is the timing" (key secondary):** STRESS − SHAM on the home measures (b, c), lower end above 0, with H gain not
  lower than SHAM's (STRESS − SHAM in H, lower end above −0.03).
- **Against free learning:** STRESS − FREE in H (does gating cost gain?), and FREE's own home loss (does the test bed
  show the wall? If FREE loses nothing at home, the study says so and makes no protection claim).
- Secondaries: policy change on 2,000 home states (KL to BEST); weight drift; the realised learning dose per arm (sum of
  multipliers; STRESS and SHAM must match, FREE close); where STRESS's learning went (share of the dose in low-energy
  moments); 250k and 500k snapshots; the Levin profile on the map and needs (planner alone) for each arm.

## What each result would mean
- **STRESS passes and beats SHAM:** learning when it hurts lets an adult Bob keep learning without losing himself.
  It becomes Bob's adult learning rule; next, the tomorrow test or grown goals with an adult who can learn.
- **STRESS passes, SHAM too:** spreading learning unevenly helps, but not because of stress; look elsewhere for why.
- **FREE gains and loses, STRESS loses too:** timing is not enough; the next candidates are a fast store beside the
  slow learner (V2-4's notebook as a fast memory, not a brake) or local plasticity (which parts change).
- **FREE gains and loses nothing:** this test bed doesn't show the wall; no protection claim.

## Checks before data (tolerances fixed now)
1. With g fixed at 1, STRESS reproduces FREE bit for bit (same machine); with learning rate 0, FREE = FROZEN.
2. g: computed only from the segment's own drive and the past running mean; clipped as stated; mean close to 1 over a
   pilot run (reported). SHAM's multipliers are a permutation of the ones it computed, block by block.
3. H differs from home only in the energy cost per step (code diff); the reflexes act as in home.
4. The pilot gate as stated; determinism; resume.

## Compute and time
3 trained arms x 16 seeds x 1M steps (BEST trains at about 0.3-0.9M steps an hour per run), plus the pilot (2 seeds,
500k) and tests: about a day on Oracle and Google, with the second PC only for work we can lose. Before the cloud
credits end (download by about 15 Dec).

## Expected (the assistant, before data)
Pilot gate passes at 1.5x: about 60%. FREE loses at home (the wall shows): about 55%. STRESS passes the primary: about
25%. STRESS beats SHAM on home retention: about 20%.

## Limits (named now)
- Gating in time only, one stress for the whole brain; Levin's idea is also about place (which parts change), not
  tested here.
- One new world, one kind of difficulty; H is a mild, global change.
- The reflexes may hide both gain and loss with reflexes on (measured with them off too).
- 1M steps is not a lifetime. Success would mean an adult Bob that learns without losing himself in one new world,
  not a general learning brain.

## Questions for the council
1. Is the hungry world a fair test bed (gain possible, home skills not wrong there), and is the pilot gate right?
2. Stress as distance from setpoints (drive) or as surprise (value prediction error), or both as two arms?
3. Is SHAM (shuffled within blocks of 32) the right control for timing? Should SLOW (rate x0.1) be added as the classic
   "learn less" reference?
4. Should the bump lessons be gated too, or stay the same in every arm?
5. The no-loss margins (−0.03 survival, −0.05 for R2 and A5s): keep?

---------------------------------------------------------------------------------------------------------------------
## Accepted changes (binding; they win over the draft above where they differ)
1. **Add STRESS-S** (surprise gate: the segment's mean |TD error| over its running mean, the same clip). Two gates, so
   the primary uses 97.5% intervals (Bonferroni), as V2-4 did.
2. **SHAM becomes yoked:** each SHAM run applies, step for step, the multipliers another seed's STRESS run computed
   (seed s takes seed s+1's sequence, so the worlds don't line up). Same dose, same spread, the same drift over time,
   unrelated to its own moments. One SHAM per gate (SHAM-D, SHAM-S); the gated runs go first.
   A check: the correlation between SHAM's applied multiplier and its own stress is reported (expected near 0).
3. **Pilot: 4 seeds** (pilot brains, never test brains), gate on the mean FREE − FROZEN survival in H at 500k
   (+0.08), and report FREE's home loss and learning slope in the pilot.
4. **Dose check:** realised dose (mean multiplier) per run reported; a gated run whose mean multiplier is outside
   0.95-1.05 is rescaled by a pre-set rule (fixed before data in the amendment).
5. **No SLOW; bump lessons ungated;** the equivalence margin for "equal gain" stays −0.03 (H survival, lower end).
6. Arms: FROZEN, FREE, STRESS-D, STRESS-S, SHAM-D, SHAM-S: 5 trained x 16 seeds x 1M steps (80 runs), about a day and
   a half on Oracle and Google; the second PC only for work we can lose.
