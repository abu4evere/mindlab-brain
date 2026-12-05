# CX3 findings: today's Bob in Crafter, frozen and learning

**Status: final, 5 Dec 2026. The blind recompute matches** (`recompute_cx3_blind.md`: a fresh session that never saw `analyse_cx3.py`; every point estimate identical, intervals within the bootstrap's resampling noise, e.g. the primary +0.242 [−0.099, +0.612] vs [−0.107, +0.627]; same verdicts). Plan: `questions.md` (CX3-frozen,
the creator's sign-off 5 Dec 2026). Notes: `amendment.md` (A1). Numbers: `output/analysis.md` (the frozen script,
`analyse_cx3.py`). Runs: Oracle (12 jobs) and Google Cloud (264 jobs), Linux, 0 failures; the Crafter environment
is not exactly repeatable (A1.3), so every result is statistical over many lives.

## In one line
Today's Bob (BEST) is **no better than last time's** (MBb) in Crafter; and when Bob **kept learning inside Crafter**
with his own drive as the reward, he **got worse** (he learned to sleep) and **lost his Mind Lab skills**.

## 1. Primary: today's Bob vs last time's (both frozen), reachable score
- **BEST − MBB: +0.242 [−0.107, +0.627] points (9.32% vs 9.08%) → no gain** (two-level bootstrap, 8 brain copies,
  lives within; BEST 5,471 lives, MBB 5,390).
- Crafter's full 22-score: 1.542% vs 1.526%, +0.017 [−0.022, +0.057].
- Before data the assistant gave BEST > MBB about 45%; it did not happen.

## 2. The decomposition (secondary)
| comparison | reachable | 22-score |
|---|---|---|
| NOBUMP − MBB (the raising world) | **+0.662 [+0.367, +0.934]** | +0.066 [+0.031, +0.100] |
| BEST − NOBUMP (the "can I enter" filter) | **−0.421 [−0.736, −0.068]** | −0.049 [−0.090, −0.006] |
| BEST − RANDOM-5P | −1.016 [−1.303, −0.680] | +0.052 [+0.015, +0.091] |
| MBB − RANDOM-5P | −1.257 [−1.512, −1.000] | +0.035 [+0.006, +0.066] |

Reading: V2-8's raising world helps a little in Crafter; the learned bump filter, which helps at home, costs a little
here, so the two cancel. Every brain beats random moves on the 22-score but **loses on the reachable score**, because
the random mover "wakes up" in 97% of lives (it rests by chance) while the brains do 36-67%; the brains drink far more
(84-90% vs 38%). Neither score is a skill the brains were raised for; CX3 measures differences, not ability (limit named
in the plan).

| arm | lives | reachable | 22 | life | drink | eat cow | wood | wake up | zombie |
|---|---|---|---|---|---|---|---|---|---|
| MBB | 5390 | 9.08% | 1.53% | 186 | 89.8 | 15.6 | 88.2 | 36.4 | 20.1 |
| NOBUMP | 5281 | 9.74% | 1.59% | 189 | 84.6 | 16.2 | 91.2 | 67.5 | 18.0 |
| BEST | 5471 | 9.32% | 1.54% | 183 | 85.7 | 15.0 | 87.7 | 52.7 | 18.5 |
| RANDOM-5P | 5506 | 10.33% | 1.49% | 182 | 38.3 | 19.6 | 73.1 | 97.0 | 45.4 |

## 3. Learning inside Crafter (ADAPT, key secondary)
- Frozen checkpoints, the same 200 fresh lives per brain, 8 brains: reachable **8.89% → 8.76% → 7.09% → 5.29%** at
  0 / 50k / 150k / 250k steps (22-score 1.50 → 1.48 → 1.21 → 0.98%).
- **250k − 0: −3.597 [−4.770, −2.733] → learning made Bob worse**, on every seed's direction. (Expected before data:
  improves, about 55%; it did not.)

## 4. Did he keep his Mind Lab skills? No
ADAPT's 250k brains − BEST's, paired by seed (8): home survival **−0.982** [−0.990, −0.975], A5s **−0.815**
[−0.835, −0.790], R2 **−0.063** [−0.090, −0.035]; all three beyond the margins (−0.03, −0.05, −0.05). Weight drift
0.87-1.05 (large; the brains really moved). (Expected: keeps, about 50%; it did not.)

## 5. The Bob Profile (the creator's request)
| brain | L2 | R2 | R5d | M2 | M2e | G2 | A2 | A5s | overall |
|---|---|---|---|---|---|---|---|---|---|
| BEST (today's Bob, 16) | 0.981 | 1.000 | 0.695 | 1.000 | 0.435 | 0.991 | 1.000 | 0.824 | **0.866** |
| MBB (last time's, 8) | 0.994 | 1.000 | 0.875 | 1.000 | 0.430 | 1.001 | 1.000 | 0.845 | **0.893** |
| NOBUMP (8) | 0.948 | 0.462 | 0.062 | 1.000 | 0.432 | 0.992 | 1.000 | 0.708 | 0.701 |
| ADAPT after Crafter (8) | 0.106 | 0.951 | 0.469 | 1.000 | 0.128 | 0.940 | 0.991 | 0.003 | 0.573 |

Today's Bob and last time's are about equal on the profile (MBb slightly higher, mostly R5d); this profile is run in
W3r's world, which is home for BEST but not for MBb (A1.5), so the small edge is not a clear win either way.
ADAPT − BEST: L2 −0.874, M2e −0.318, R5d −0.219, A5s −0.815 (all intervals below 0); M2 and A2 unchanged.

## 6. Why learning failed (descriptive, after the frozen analysis; not a frozen test)
Read from ADAPT's checkpoint lives (same 200 lives per checkpoint, 8 brains):
- share of steps spent staying (= sleeping in CX2's body): **0.083 → 0.229 → 0.614 → 0.718**;
- cells visited per life: **59.7 → 11.6**; lives that ever drank: **87.4% → 18.8%**; every death is from health.
- At home after Crafter, ADAPT seed 1 lives 150-350 steps on fresh land (BEST: survives).
Reading (a hypothesis, untested): the reward is Bob's drive drop (hunger² + tiredness²). Staying lowers tiredness every
step, at once and for sure; finding water or food pays later and less surely. So the learner drifted into sleeping,
the move choices for searching were overwritten, and the same weights carry his home skills, so they went too. This is
**reward short-sightedness plus catastrophic forgetting**, the wall V2-10 ("when old habits become wrong") is meant to
face. V2-9's steady learning held at home because there the drive and the world were Bob's own; in Crafter the bridge's
stay = sleep made one need cheap to satisfy.

## What this means for Bob
- Today's Bob's gains (V2-5 to V2-8) are home skills (detours, learned meanings, the filter); they do **not** carry to
  Crafter by themselves.
- Learning in a new world with a naive drive reward is dangerous: it can buy one need at the cost of everything else and
  erase old skills. A Bob mind needs (a) a way to protect what it knows while learning (the creator's "keep old
  abilities" principle) and (b) a value that does not let one cheap need win. These are candidates for the next brain
  plan, to be decided with the creator.

## Limits
One body and hand (CX2's, no crafting verbs); the reward is Bob's drive, not Crafter's score (by design); 250k steps per
brain; the sleep diagnosis is descriptive; the Bob Profile for MBb runs outside its raising world.
