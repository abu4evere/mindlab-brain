# V2-13 findings: learning progress that can't be farmed (9 Dec 2026)

Plan: `questions.md` (tag V213-frozen, the creator's "ok" of 9 Dec), after the round-table
`../next_after_V212/roundtable_next_2026-12-09.md`. Notes `amendment.md` (A1, before data). Checks 5/5 (laptop and
Google). Frozen analysis `analyse_v213.py`. Runs: 48 jobs on Google, 0 failures; STALE, ERROR, FROZEN reused from V2-12
(same code by hash, same machine). **Blind recompute** (`recompute_v213_blind.md`): every number identical.

## Answer: the record fix helped, but no learning-progress curiosity beat staleness. All six primaries fail.

| arm (16 seeds) | PN survival | noise tries /1000 | steps to know every colour | puzzle tries /1000 | home | A5s |
|---|---|---|---|---|---|---|
| FROZEN | 0.220 | 3.22 | 221 | 2.35 | 0.986 | 0.824 |
| STALE (today's curiosity) | **0.586** | 2.14 | 148 | 6.20 | 0.986 | 0.826 |
| LP-R (record learning progress) | 0.336 | 4.29 | 422 | 13.63 | 0.862 | 0.726 |
| BOTH-R (staleness + record LP) | 0.405 | 2.65 | 123 | 10.41 | 0.992 | 0.796 |
| ERROR (surprise) | 0.375 | 2.84 | 87 | 10.84 | 0.996 | 0.830 |
| SHAM-R (yoked, random to him) | 0.121 | 9.22 | 1,882 | 19.94 | 0.306 | 0.168 |
| *V2-12's leaky LP, for reference* | *0.214* | *4.09* | *84* | *25.88* | *0.998* | *0.839* |

1. **The fix did what it was meant to:** LP-R poked puzzle tiles half as often as V2-12's leaky LP (−12.2 per 1,000
   [−14.0, −10.6], 16/16) and survived more (+0.122 [+0.047, +0.204]; cross-machine, descriptive). BOTH-R rose from
   0.245 to 0.405.
2. **But staleness still wins on survival:** LP-R − STALE −0.250 [−0.323, −0.181]; BOTH-R − STALE −0.181 [−0.231,
   −0.129]. Neither passes primary 3.
3. **Learning the world:** LP-R learned colours *slower* than STALE (+274 steps [+50, +521]; 12% of lives never got
   every colour right): its rare reward gave little drive to explore. BOTH-R learned about as fast as STALE (−25
   [−73, +25]). Neither passes primary 2.
4. **Noise:** LP-R still tried noise tiles more than ERROR (+1.44 [+0.59, +2.42]); BOTH-R about the same as ERROR
   (−0.19 [−0.49, +0.13]). Primary 1 fails for both.
5. **No loss at home:** LP-R lost (home −0.124, A5s −0.097); BOTH-R kept home but slipped on A5s (−0.027, lower end
   −0.055 against −0.05). STALE and ERROR kept everything. SHAM-R collapsed again (home −0.680).
6. **The curious arms get worse with more training:** survival above FROZEN at 250k / 500k / 1M: BOTH-R +0.29 / +0.19
   / +0.19, LP-R +0.13 / +0.06 / +0.12, against STALE +0.35 / +0.35 / +0.37. Something in their curiosity slowly pulls
   them off course; the large one-time payments named in A1 are a candidate, not shown.

## What it means
- Two versions of learning-progress curiosity, a leaky one and a fixed one, both lose to staleness ("go where you
  haven't looked") in a world where every step costs energy. The creator's mix does best of the curious ones.
- The rare-reward version explores less and learns the world slower: progress needs something to make progress on, and
  staleness is what finds it (the council's "cold start" point, now measured).
- Random curiosity reward is destructive in both studies: what curiosity rewards matters more than how much.
- Staleness stays Bob's curiosity. Learning-progress curiosity may need a world where learning itself pays (where what
  he learns opens food or safety), not one where learning only costs steps.

## Files
`output/PN_*.jsonl` (with snapshots), `output/tests/RMW_*.json`, `output/analysis.md/json`, `recompute_v213_blind.md`.
