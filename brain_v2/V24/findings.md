# V2-4 findings ("forget the right things": sleep consolidation from a notebook of old choices): NEGATIVE.
# Sleep kept the old abilities almost perfectly, but blocked the gain in the new world; the tags did not matter

Frozen plan: `questions.md` (tag V24-frozen, 28 Nov 2026 10:45 EST; the creator's sign-off in chat; council GPT,
Gemini, DeepSeek). Checks `checks_v24.log`: All: PASS (11/11). Analysis: the frozen `analyse_v24.py`, committed before
any main-run test life; numbers below from `output/analysis.md` (run 29 Nov 2026 on the laptop, Windows; console output
`output/analysis_stdout.txt`). Blind recompute: `recompute_v24_blind.md` (see the end).

## What ran (28-29 Nov 2026)
- 48 adult-learning walkers (SLEEP, SLEEP-TAG, SHAM-TAG x 16 seeds, 1M steps each in B = B250, V2-3's world) and 32
  NOISE walkers (NOISE20, NOISE76 x 16). Every run finished; 0 failures in every job log.
- Machines (Linux x86_64 both): Oracle trained the three arms for seeds 1-7 and 14-16 and ran every NOISE check; Google
  trained seeds 8-13. The second computer's share was stopped early and none of its runs is used (its notebooks for
  seeds 12-15 were kept and are the copies in the repository; Oracle regenerated 14-15 itself, and the two differ only by rounding, at most 6e-15 in any
  value, so the same states). Retention (`v24.py retention`) ran on Oracle for all 16 seeds; seeds 8-13 were re-run
  there once their walkers had been copied over (the first pass had their new arms missing). Logs:
  `output/*_jobs_{oracle,google}.log`, `output/moved_jobs_oracle.log`, `output/retention_oracle.log`.
- V2-3's FROZEN, FREE and SLOW files reused as planned (`../V23/output`, `../V23/bp_output`).

## Results (per seed the mean over 50 lives; paired by seed; bootstrap over 16 seeds)
| arm | B survival | B lifespan | home survival | Bob Profile mean |
|---|---|---|---|---|
| FROZEN (RMS) | 0.670 | 2408 | 0.859 | 0.562 |
| FREE | 0.709 | 2432 | 0.843 | 0.523 |
| SLOW | 0.696 | 2405 | 0.861 | 0.558 |
| SLEEP | 0.661 | 2373 | 0.846 | 0.561 |
| SLEEP-TAG | 0.666 | 2397 | 0.854 | 0.563 |
| SHAM-TAG | 0.661 | 2352 | 0.839 | 0.558 |
| NOISE20 (check) | — | — | 0.844 | 0.549 |
| NOISE76 (check) | — | — | 0.555 | 0.427 |

1. **Primary, conclusion 1 ("keeps learning without losing", 97.5%): NO for both arms.**
   - SLEEP: B − FROZEN −0.009 [−0.043, +0.024] (8+/7−); B − FREE −0.048 [−0.135, +0.032]; home − FROZEN −0.012
     [−0.036, +0.014]; Bob Profile worse than the margin on M2e (lower end −0.064) and G2 (−0.056).
   - SLEEP-TAG: B − FROZEN −0.004 [−0.046, +0.030] (8+/5−); B − FREE −0.043 [−0.144, +0.046]; home − FROZEN −0.005
     [−0.028, +0.019] (passes); Bob Profile: **no test beyond the margin** (passes; lowest lower end R5d −0.047).
   - So SLEEP-TAG passed both no-loss parts and failed only on learning: no gain in B.
2. **Conclusion 2 ("protects without blocking"): no** for every arm (B − FREE lower ends below −0.03; B − FROZEN means
   below 0).
3. **Do the tags matter: no.** SLEEP-TAG − SLEEP, Bob Profile mean +0.002 [−0.005, +0.009]; SLEEP-TAG − SHAM-TAG +0.006
   [−0.004, +0.016]; home +0.007 and +0.015, both intervals across 0.

## Secondaries (95%)
- **Protection worked.** Policy retention, KL(old || now) on 2,000 independent home states, mean over seeds: SLEEP 0.008,
  SLEEP-TAG 0.007, SHAM-TAG 0.008, against FREE 0.564 and SLOW 0.306 (SLEEP − FREE −0.556 [−0.711, −0.426], 0+/16−).
  The old abilities V2-3 lost came back: R2 arm − RMS SLEEP −0.003 [−0.030, +0.021], SLEEP-TAG −0.007 (FREE −0.087,
  SLOW −0.090); A5s SLEEP +0.014, **SLEEP-TAG +0.028 [+0.004, +0.053]** (FREE −0.118, SLOW −0.048). Bob Profile mean
  against FREE: SLEEP +0.038 [+0.010, +0.067], SLEEP-TAG +0.040 [+0.017, +0.067].
- **Learning was blocked.** No sleep arm gained in B at any point: snapshots B − FROZEN at 250k −0.004 / +0.019 /
  −0.006 and at 500k +0.014 / +0.012 / +0.016 (SLEEP / SLEEP-TAG / SHAM-TAG), all across 0. FREE and SLOW did gain
  for a while (500k: FREE +0.059 [+0.017, +0.101], SLOW +0.046 [+0.014, +0.080]) and lost it again by 1M. No sleep arm
  beats SLOW by V2-3's dominance rule (B −0.030 to −0.035).
- Weight drift from RMS at 1M: SLEEP 0.290, SLEEP-TAG 0.295, SHAM-TAG 0.288 (FREE 0.761, SLOW 0.202): the sleep walkers
  moved their weights more than SLOW did, yet their home choices barely changed (KL 0.008).
- NOISE (the check that the tests can see a loss): noise at SLOW's drift (NOISE20) costs a little (Bob Profile −0.013
  [−0.023, −0.003]; R2 and A5s not beyond −0.05); at FREE's drift (NOISE76) a lot (Bob Profile −0.135; home −0.304). So
  the tests do detect damage, and the sleep arms' near-zero loss is real protection, not blind tests.
- Consolidation as planned: every arm paid every owed update (owed at end 0, none capped); compute below FREE and SLOW
  (about 9,600-10,200 s per run against 12,000-12,300).
- Notebook audit: hard share 0.250 in every notebook; **R2-like hungry-detour states 0.000** (as noted before data: the
  hunger reflex keeps the walker fed at home, so the notebook never holds them); same notebook for every arm.

## Expected (before data) and what happened
SLEEP conclusion 1 about 15%, SLEEP-TAG about 20%: both no. Conclusion 2 about 40%: no. Tags matter about 25%: no.
NOISE20 costs R2 or A5s beyond −0.05, about 40%: no.

## What it means for Bob (the assistant's reading)
1. **Sleep replay does what it says on protection.** Replaying a notebook of the old walker's own choices kept home
   behaviour almost unchanged (KL 0.008 against 0.56 for free learning) and restored exactly the abilities V2-3 lost
   (R2, A5s). This is the first adult-learning arm in Brain v2 that passes the no-loss gate (SLEEP-TAG).
2. **But it protected by blocking.** The walkers learned nothing usable in the new world. The old choices and the new
   world pull on the same situations (B looks exactly like home; limit 1 in the plan), so replaying the old choices
   undoes the new ones.
3. **The new world offered little to learn.** Even free learning gained only +0.039 by 1M (not clear) and +0.059 at its
   best (500k). A study of "learn without losing" needs a new world where learning clearly pays and that looks
   different, so old and new knowledge can sit side by side.
4. **Two failures with one shape.** V2-3: unprotected adult learning lost old abilities. V2-4: protected adult learning
   kept them and gained nothing. Both bolt learning onto a brain whose structure was fixed in childhood. This is the
   third Brain v2 negative after V2-2; it is the evidence the creator asked to see before choosing between (A) adding
   parts to the adult brain and (B) a new childhood with the parts built in.

## Limits
B looks exactly like home; the notebook holds no R2-like states; one surprise tag; the walker is tiny (about 380
weights); 1M steps is not a lifetime; machines differ (Oracle and Google, both Linux; analysis on Windows), as recorded.

## Blind recompute
`recompute_v24_blind.md`: a fresh agent that did not see `analyse_v24.py` or its outputs recomputed from the raw files
(1,456 files, all present, 50 lives each, lands exact). **Every primary number and reading agrees** to the third
decimal (SLEEP B − FROZEN −0.0088 [−0.0425, +0.0238]; SLEEP-TAG −0.0037 [−0.0462, +0.0300]; SLEEP-TAG passes home and
the Bob Profile, lowest lower end R5d −0.047; SLEEP fails M2e −0.064 and G2 −0.056; tags no; retention SLEEP − FREE
−0.556 [−0.711, −0.426]). Its one note: the Bob Profile's 0-1 score rule ("the first of success, survived, ratio,
tracks, else lifespan / 3000") is stated in the frozen analysis script's header and carried from V2-2/V2-3, not in
`questions.md` or `v24.py`; it used that rule from its brief. Findings final.
