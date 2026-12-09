# V2-12 findings: curious about getting better (9 Dec 2026)

Plan: `questions.md` (tag V212-frozen, the creator's "yes" of 8 Dec), round-table `roundtable_v212_2026-12-08.md`,
notes `amendment.md` (A1: calibration and implementation, before data), checks `checks_v212.log` (10/10 on the laptop,
Oracle and Google), frozen analysis `analyse_v212.py` (committed before data). Runs: 96 jobs, 0 failures (Oracle: LP,
BOTH, SHAM-LP; Google: STALE, ERROR, FROZEN). **Blind recompute** (`recompute_v212_blind.md`, a fresh agent that never
saw the analysis script or its outputs): every number identical.

## Answer: no. Curiosity tied to the colour table made Bob learn his world faster, but he survived far worse.

| arm (16 seeds) | PN survival | noise tries /1000 | steps to know every colour | puzzle tries /1000 | lifespan vs STALE | home | A5s | R2 |
|---|---|---|---|---|---|---|---|---|
| FROZEN (no learning) | 0.220 | 3.22 | 221 | 2.35 | | 0.986 | 0.824 | 1.000 |
| STALE (today's curiosity) | **0.586** | **2.14** | 148 | 6.20 | | 0.986 | 0.826 | 1.000 |
| LP (getting better) | 0.214 | 4.09 | **84** | **25.88** | −731 | 0.998 | 0.839 | 0.990 |
| BOTH (the creator's mix) | 0.245 | 3.44 | **87** | 23.11 | −618 | 1.000 | 0.850 | 0.995 |
| ERROR (surprise) | 0.375 | 2.84 | **87** | 10.84 | −392 | 0.996 | 0.830 | 1.000 |
| SHAM-LP (random reward) | 0.105 | 9.36 | 1,995 | 20.31 | | 0.316 | 0.175 | 0.957 |

1. **Primary 1, the noisy-TV check: FAILED, the wrong way.** LP and BOTH tried noise tiles *more* than ERROR
   (LP − ERROR +1.249 [+0.912, +1.617]; BOTH − ERROR +0.603 [+0.314, +0.914]). By the plan's own reading, this check
   failing means the study cannot say that LP avoids what can't be learned.
2. **Primary 2, learns faster: PASSED.** LP and BOTH knew every learnable colour in about 85 steps vs STALE's 148
   (LP − STALE −64 [−94, −35]; BOTH − STALE −61 [−92, −33]). But **ERROR did the same (87)**: the gain comes from any
   curiosity tied to the table, not from learning progress in particular.
3. **Primary 3, survives better: FAILED, the wrong way.** LP 0.214 and BOTH 0.245 vs STALE 0.586 (−0.373 [−0.434,
   −0.316]; −0.341 [−0.394, −0.290]; 0+/16− for both): no better than not learning at all (FROZEN 0.220). Already at
   250k and 500k LP was at FROZEN's level, while STALE had gained +0.35.
4. **Why (secondary, descriptive):** LP and BOTH kept poking the puzzle tiles, about 4 times as often as STALE (+19.7
   and +16.9 tries per 1,000 steps), and lived about 600-730 steps less. In a world where every step costs 1.5x energy,
   that habit is fatal. The likely cause is the property named in A1 before data: after a colour is learned, each
   repeated correct event still pays a fading LP while the slow average catches up, so poking a known obstacle keeps
   paying. That LP signal rewarded repetition, not only progress.
5. **No loss at home** for STALE, LP, BOTH and ERROR (each vs FROZEN: home, A5s, R2 all within margins; LP and BOTH
   slightly above). **SHAM-LP collapsed:** a reward unrelated to his own learning wiped out home skills (home 0.316,
   A5s 0.175), in all 16 seeds. LP − SHAM-LP favours LP (survival +0.109 [+0.056, +0.159]), but against a collapsed
   control that says little.
6. **Limit found by the recompute:** STALE, ERROR and FROZEN ran on Google, LP, BOTH and SHAM-LP on Oracle; the arm
   contrasts are also cross-machine. Differences this large are not plausibly numerical, but it is named.

## What it means
- Curiosity that watches Bob's own predictions does speed up learning what things are (any such signal: LP or error).
- The learning-progress signal as built **paid for repetition**, so Bob poked known obstacles and starved. This is a
  flaw in the signal, not evidence against learning-progress curiosity itself. A corrected LP must pay only for a
  *drop* in error that has not been paid already (for example, progress counted once per improvement, or reward
  tied to the change in the table's prediction itself rather than to lagging averages).
- Random intrinsic reward is destructive (SHAM-LP): the content of curiosity matters, not just its amount.
- Staleness, today's curiosity, stays Bob's best in a world where effort is costly.

## Files
`output/PN_*.jsonl` (with 250k/500k snapshots), `output/tests/RMW_*.json`, `output/analysis.md/json`,
`recompute_v212_blind.md`, kept nets `output/net_*.npz`.
