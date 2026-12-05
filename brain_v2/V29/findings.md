# V2-9 findings: learn where it hurts (stress-gated plasticity) (5 Dec 2026)

Plan: `questions.md` (tag V29-frozen, the creator's "Yes" of 3 Dec); amendment A1 (pilot, the dose rule, notes; the
dose rule applied after the main runs: 9 STRESS-S runs below 0.95 repeated rescaled with their 9 yoked shams; first runs
kept in `output/first_run/`, first analysis kept as `output/analysis_first.md`). Analysis of record: the frozen
`analyse_v29.py` after the repeats (`output/analysis.md`). Machines: Oracle (STRESS, SHAM, the repeats), Google (FREE,
FROZEN), both Linux; 0 failures. Blind recompute: `recompute_v29_blind.md` (see the end).

## The table (16 seeds; H = the hungry world, 1.5x energy cost; home = fresh lands, reflexes on)
| arm | H survival | home | A5s (reflexes off) | R2 detours | dose | KL to BEST |
|---|---|---|---|---|---|---|
| FROZEN (BEST, no learning) | 0.249 | 0.986 | 0.824 | 1.000 | — | 0 |
| FREE (steady learning) | **0.698** | 0.996 | 0.818 | 1.000 | 1.000 | 0.87 |
| STRESS-D (learn when far from setpoints) | 0.504 | **0.881** | **0.720** | 0.946 | 0.987 | 1.69 |
| STRESS-S (learn when surprised) | 0.516 | 0.986 | 0.844 | 1.000 | 0.982 | 1.81 |
| SHAM-D (STRESS-D's amounts at unrelated moments) | 0.700 | 0.995 | 0.797 | 1.000 | 0.987 | 0.99 |
| SHAM-S | 0.672 | 0.994 | 0.809 | 1.000 | 0.982 | 0.91 |

## The frozen readings
1. **The study's YES: formally true, through STRESS-S.** STRESS-S gains in H (+0.268 [+0.158, +0.363], 97.5%) without
   losing at home (+0.000 [−0.010, +0.009]), A5s (+0.020 [−0.009, +0.047]) or R2 (+0.000). STRESS-D fails: it gains
   (+0.255) but loses at home (−0.105 [−0.268, −0.019]), A5s (−0.104) and R2 (−0.054).
2. **"It is the timing": no, for both gates.** STRESS − its yoked SHAM in H: STRESS-D −0.196 [−0.287, −0.115], STRESS-S
   −0.156 [−0.205, −0.112] (0+/16−). Home: STRESS-D −0.114 [−0.241, −0.034]; STRESS-S −0.008 [−0.018, +0.001]. Only
   STRESS-S's A5s is above its sham (+0.035 [+0.010, +0.060]).
3. **The wall did not appear in this test bed.** FREE gains the most in H (+0.449 [+0.367, +0.526], 16/16) and loses
   nothing at home (home +0.010 [+0.003, +0.018]; A5s −0.006 [−0.048, +0.031]; R2 0). By the plan's own reading for this
   case: the test bed shows no wall, so **no protection claim** can be made for the gates.
4. **Gating cost gain:** STRESS − FREE in H: STRESS-D −0.194 [−0.285, −0.122], STRESS-S −0.181 [−0.221, −0.141], both
   0+/16−. The gated runs also moved the home policy about twice as far from BEST (KL 1.7-1.8 vs 0.87): concentrating
   learning into the hard moments (73% of STRESS-D's dose in the high-drive half of segments, 63% for STRESS-S) makes
   larger, less useful changes, not smaller ones.

## What it means for Bob (the assistant's reading)
- **In this world, steady adult learning works and is safe.** An adult Bob in a hungrier world nearly triples his
  survival (0.25 -> 0.70) and keeps every home skill. The "wall" of V2-2/V2-3 was not a law of Bob's brain: it showed in
  worlds where learning had little to gain; here, with much to gain, learning simply works.
- **Learning only when it hurts is worse.** Moving the same amount of learning into stressful moments gains less and,
  for the drive gate, damages home skills. The idea taken from Levin (globally gated by stress) does not help here; his
  local version (which parts change) is untested.
- **Next (for the creator):** keep FREE as the adult learning rule; revisit the earlier wall in a world where learning
  is needed AND old skills are at risk (a world that makes some home habits wrong), before trying any protection again.

## Limits
One new world (a mild, global change that leaves home skills right); 1M steps; one gate signal per kind, global over the
whole brain; the dose rule changed 9 STRESS-S runs (the first runs are reported beside them and give the same readings).

## Blind recompute
`recompute_v29_blind.md`: a fresh agent that never saw `analyse_v29.py` or its outputs recomputed from the raw files
(all present, 50 lives each, lands exact; each SHAM applies exactly its source's multipliers, three wrapping by 3-17
updates as note 3 allows; the nine repeats carry the named scales). **Every reading agrees** (STRESS-S passes the
primary, STRESS-D fails; timing fails for both; gating costs H gain; FREE shows no wall; all doses inside 0.95-1.05).
Its notes, added here: STRESS-D seed 4 collapsed entirely (H 0.00, home 0.02); the gate follows its own stress
(correlation 0.895 for STRESS-D, 0.489 for STRESS-S) while the shams' does not (about 0); FROZEN and FREE ran on Google
and the gated and sham arms on Oracle, so those comparisons also cross machines (both Linux). Findings final.
