# V2-16 findings: hunger that remembers (12 Dec 2026)

**Plan:** `questions.md` (frozen 11 Dec 2026, tag V216-frozen, the creator's "ok go ahead"), round-table
`roundtable_v216_2026-12-11.md`, checks `checks_v216.log` (5/5 on the laptop; 4/4 quick on Oracle and Google), frozen
analysis `analyse_v216.py` (committed before data). Runs: Oracle 16 (ANTIC), Google 16 (ANTIC-U), 0 failures; FROZEN and
FREE reused from V2-15. Numbers: `output/analysis.md`; **blind recompute matches** (`recompute_v216_blind.md`).

## Answer: no. The slow hunger memory did not make Bob fill up before a warned winter, and added nothing to plain learning.

| arm (world W; 16 seeds x 50 lives) | energy at winter onset | alive past the last winter | lifespan |
|---|---|---|---|
| FROZEN (V2-15) | 153.8 | 0.049 | 1140 |
| FREE (V2-15) | 165.0 | 0.092 | 1201 |
| ANTIC | 165.0 | 0.105 | 1213 |

1. **Primaries:** P1 fill-up vs FROZEN +11.2 [+7.9, +14.4] (lower end misses +10); P2 season signature vs ANTIC-U
   -0.001 [-0.022, +0.020]; P3 alive past the last winter vs FROZEN +0.056 [+0.034, +0.076] (passes); **P4 vs FREE
   -0.0 [-1.8, +1.8]**. No YES. Not "inconclusive" by the curve rule (1M - 750k +1.3 [-0.9, +3.4]).
2. **ANTIC is FREE again.** Same fill-up, same probes (warning without winter +10.9, winter without warning +9.9;
   difference +0.9 [-0.4, +2.5]), survival and lifespan within noise of FREE (+0.013, +12 steps). V2-15's general
   eat-more habit, nothing more.
3. **The memory learned the opposite sign.** Its weight on the season sense is negative in every seed of both worlds
   (W -6.25 [-6.43, -6.08]; U -5.24), already at 100k steps; h before a winter is lower than at other times (-0.0183).
   So the warning made Bob feel slightly *less* hungry ahead, and since h is floored at the baseline, the memory was
   almost always silent (s_eff = s).
4. **No-loss gate:** fails vs FROZEN (home -0.068, A5s -0.160) as FREE did in V2-15; holds vs FREE (home -0.013, A5s
   -0.021). The memory itself cost nothing more. R2 1.0 everywhere.
5. Predictions: the predictor learns a positive weight on a in W 75% (no: negative), in U 20% (negative, as predicted
   not positive); ANTIC fills up 45% (no by the threshold); P4 50% (no); full YES 20% (no).

## Why (after the data; the assistant's reading, not tested)
Three faults of the build, not of the idea, are the likeliest causes. They are recorded here, not fixed:
1. **Death counted as no hunger.** At death the memory's next value was 0 (`Pred.end_life`), while Bob's reward treats
   death as the worst drive. About 90% of test lives ended before the last winter was over, so for the memory a winter often *ended* the stream of
   hunger. The plan froze this rule ("at death the next value is 0"); it was a design error, not a coding slip.
2. **Felt hunger too weak to matter.** h = 0.005 (V - Vbar) is a per-step average of future deficit; with the weights
   learned (the bias near Vbar), h could rarely rise above Bob's real hunger even where it was positive.
3. **Too little to go on.** A linear readout of the body's levels at one moment cannot represent "200 steps before a
   winter"; in W the "not autumn" states include winter itself and its hungry aftermath, so autumn compares as calmer.
In U the negative weight is expected: the plan placed U's autumns at least 300 steps before any winter.

## What it means
The idea (last winter's pain teaching this autumn) is not tested fairly yet: this memory never carried the lesson in
the right direction. A fair next version would count death as the worst hunger, scale the felt hunger so it can exceed
real hunger when the memory is sure, and give the memory something that tracks time since or until events (not only
the body at this moment). It goes to the council and the creator first.

## Limits
One world family, 1M steps, a 6-weight linear memory with TD(0); FROZEN and FREE come from V2-15 (same lands, seeds and
machine families).
