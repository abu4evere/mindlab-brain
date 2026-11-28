# V2-3 findings (Brain v2 step 3, Keep learning for life, with protection): NEGATIVE. No protection kept the old
# abilities while gaining in the new world; the gain in the new world itself was too small to count, for every arm

Frozen plan: `questions.md` (signed off by the assistant under the creator's sleep-mode autonomy after the council,
`roundtable_v23_2026-11-28.md`), with **amendment A1** (`amendment.md`, adopted before any main-run data). Run 27-28
Nov 2026 (EST) on Oracle, Google and the second computer; 80 adult-learning walkers (5 arms x 16 seeds, 1M steps each in
B) + 2 pilot walkers. Test files complete: 12,800 B lives and 12,800 home lives (FROZEN and the 5 arms at 1M, plus the
250k and 500k snapshots of each learning arm; every jsonl 50 distinct lives), 768 Bob Profile results (RMS + 5 arms, 8
tests, 16 seeds); every B life and every main training run in world B250; every run reached 1,000,000 steps. Numbers
from `output/analysis.md` (the frozen `analyse_v23.py`, committed before any main-run test life); **recomputed blind**
(`recompute_v23_blind.md`): every primary number agrees to the third decimal.

## Before data
- Checks `checks_v23.log`: **All: PASS (8/8)** (learning rate 0 = FROZEN bit for bit, ANCHOR's penalty 0 at the RMS
  weights, the REHEARSE and REPLAY schedules, B differs from A only as stated, determinism, resume).
- **The pilot (B1 = regrowth x2) and amendment A1.** A check of B1 while the pilot ran (`b_scan.py`, pilot lands only, no
  arm trained) showed B1 is unsurvivable even for W3's scripted forager (0.00 at R 400; 0.25 at R 300; 0.95 at R 250; the
  frozen walker 0.90/0.30 at R 250 for seeds 1/2). The pilot then gave FREE − FROZEN = 0.00 in B1 (both at the floor),
  which under the frozen rule would have chosen B2 (R x2 + moved shelter), harder still. Amendment A1, put to the council
  and adopted before any main-run data (GPT 97%, Gemini 95%, DeepSeek 86%): **B = B250, regrowth x1.25, nothing else
  changed**, chosen by W3's own calibration criterion (the scripted forager survives at least 0.90). The pilot is
  reported (`output/pilot_decision.json`) and decides nothing.
- Date note: `questions.md` says "Frozen 28 Nov"; by the clock it was frozen 27 Nov 2026, 15:14 EST.

## Results (per seed the mean over 50 lives; paired by seed; 95% bootstrap over 16 seeds)
| arm | B survival | B lifespan | home survival | Bob Profile mean |
|---|---|---|---|---|
| FROZEN (RMS) | 0.670 | 2408 | 0.859 | 0.562 |
| FREE | 0.709 | 2432 | 0.843 | 0.523 |
| SLOW | 0.696 | 2405 | 0.861 | 0.558 |
| ANCHOR | 0.683 | 2367 | 0.857 | 0.553 |
| REHEARSE | 0.718 | 2427 | 0.834 | 0.541 |
| REPLAY | 0.181 | 993 | 0.325 | 0.329 |

1. **Primary (a), gain in B, arm − FROZEN: no arm passes.** FREE +0.039 [−0.030, +0.113] (9+/7−); SLOW +0.026 [−0.021,
   +0.077]; ANCHOR +0.013 [−0.042, +0.069]; REHEARSE +0.048 [−0.010, +0.106] (10+/6−); REPLAY −0.489 [−0.594, −0.380]
   (0+/16−). Without the pilot seeds 1-2 the same (FREE +0.046 [−0.034, +0.126]; REHEARSE +0.034 [−0.026, +0.101]).
   Recompute: identical.
2. **Primary (b), no home loss: no arm passes.** Home survival barely moved for FREE, SLOW, ANCHOR, REHEARSE (means
   −0.025 to +0.003), but only SLOW's lower end clears −0.03 (SLOW −0.022; ANCHOR −0.036; FREE −0.060; REHEARSE −0.100).
   **The Bob Profile gate fails for every arm, SLOW included**; tests with the lower end below −0.05: FREE L2, R2, M2,
   M2e, G2, A5s; SLOW R2, G2, A5s; ANCHOR R2, M2e, G2, A5s; REHEARSE all but A2; REPLAY all 8. The common losses are R2
   (FREE −0.087, SLOW −0.090, ANCHOR −0.038) and A5s (FREE −0.118, SLOW −0.048, ANCHOR −0.062, REHEARSE −0.078); A2 rose
   for every arm but REPLAY (SLOW +0.076 [+0.018, ...]). Recompute: identical lists.
3. **The frozen answer is NO:** no protection passes both parts, and none beats SLOW by the frozen dominance rule.
   ANCHOR − SLOW: B −0.014 [−0.052, +0.021], home −0.004 [−0.024, +0.017], Bob Profile mean −0.006 [−0.023, +0.011];
   REHEARSE − SLOW: B +0.021 [−0.039, +0.079], home −0.027 [−0.094, +0.024], Bob Profile mean −0.018 [−0.036, +0.002];
   REPLAY far below. Caveat (the recompute's point): because plain learning (FREE) itself did not gain clearly in B, the
   test of protection was weak; "no protection works" is shown only for a setting where there was little to protect a
   gain for.
4. **Against FREE, ANCHOR does protect something:** Bob Profile mean ANCHOR − FREE +0.029 [+0.012, +0.048] (12+/4−),
   with B −0.026 [−0.065, +0.010]. The EWC anchor kept more of the profile than plain learning, but no more than simply
   learning ten times slower (SLOW), and neither kept all of it.
5. **REPLAY collapsed, in all 16 seeds** (on both machines that ran it): B survival 0.18, home 0.33, B lifespan −1415
   steps, weight drift from RMS 2.10 at 1M (FREE 0.76), already −0.29 in B at the 250k snapshot. The code does what the
   plan says (one stored home segment with its stored returns per B update). The likely reason: the walker learns by
   actor-critic, which assumes the experience is its own current behaviour; replaying the frozen walker's old segments
   with their old returns, about 50 times each (20,000 steps = about 312 segments, about 15,600 updates), gives a stale,
   uncorrected push. This is a failure of naive replay with an on-policy learner, not evidence against replay as such
   (a corrected version, e.g. importance-weighted, or replaying into the critic only, was not tested).

## Secondaries (never the primary)
- **The B gain was there midway and faded:** at the 500k snapshot FREE +0.059 [+0.017, +0.100] (10+/3−) and SLOW +0.046
  [+0.014, +0.079] (11+/3−) were above 0 in B with home unchanged; at 250k FREE +0.039 [−0.004, +0.085]; by 1M neither.
  The weights kept moving (drift FREE 0.22 / 0.51 / 0.76 at 100k / 500k / 1M) after the B gain stopped growing.
  Reported only; the frozen primary is at 1M.
- B lifespan, arm − FROZEN: FREE +23, SLOW −4, ANCHOR −41, REHEARSE +18 (intervals about ±140): nothing.
- Weight drift from RMS at 1M: SLOW 0.20, ANCHOR 0.60, FREE 0.76, REHEARSE 1.17, REPLAY 2.10. Drift does not predict
  the profile loss well: SLOW drifted a quarter as far as FREE yet lost R2 just as much.
- REHEARSE ran 1,085,287 home steps on average on top of its 1M B steps (about twice the learning), for a B gain no
  bigger than FREE's and a slightly worse profile.

## What went wrong in the running (no effect on the numbers)
- `run_arm.sh` was replaced while jobs were reading it (bash reads a script as it runs), so FREE 1-11 on this PC and
  some REHEARSE runs on Oracle logged "FAILED train" and skipped their tests. The trained walkers and their train logs
  were complete (1M steps); only the test step was lost, and it was rerun (`jobs_pc_fix.txt`, Oracle's wait-and-rerun).
  The "FAILED train" lines in the job logs are these. Lesson kept: never overwrite a running shell script.
- Jobs were moved between machines for capacity by a skip marker (ANCHOR 7-8 to Oracle; SLOW 9-16 and ANCHOR 5-6 to
  Google). The frozen walker's pilot lives on the PC and Oracle were identical land by land (only the machine name
  differs).

## What it means for Brain v2
- "Can the walker keep learning as an adult and keep its old abilities?" At this size and in this setup: no. Plain adult
  learning gains a little in a mildly harder world, too little to show at 16 seeds by 1M steps, and every way of
  learning wears down some Bob Profile probes (R2 and A5s most), as in V2-2. The cheap protections (slower learning, the
  EWC anchor) roughly halve the loss but do not remove it; rehearsal does not help; naive replay is harmful.
- Prediction before data: FREE gains in B, about 50% (not at 1M); a protection passes both parts, about 35% (none did).
- Worth weighing next (not decided here): stop at the best point instead of a fixed 1M (the 500k gain); replay done
  right for an actor-critic (importance-weighted, or critic-only); a larger walker (deferred by the council); find out
  what R2 and A5s actually measure, since even very small weight changes (SLOW) cost them.
