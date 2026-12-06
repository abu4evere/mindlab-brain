# V2-10 findings: learning a new world without losing the old one (6 Dec 2026)

**Status: final, 6 Dec 2026. The blind recompute matches** (`recompute_v210_blind.md`: a fresh session that never saw `analyse_v210.py`; every number identical to the third decimal, the same verdicts: no keep, memories matter, replay lowered sleep). Plan: `questions.md`
(V210-frozen, the creator's "yes" of 5 Dec). Notes: `amendment.md` (A1). Numbers: `output/analysis.md` (the frozen
`analyse_v210.py`, committed before data). Runs: Oracle (seeds 1-4, every arm) and Google (seeds 5-8, every arm), both
Linux; 40 jobs, 0 failures; 104 Crafter evals of 200 lives, 40 Mind Lab batteries, 320 Bob Profile results.

## In one line
Replaying his own home memories (corrected, V-trace) **did not keep Bob's home skills** (home survival 0.11 vs BEST's
0.99: no keep), but it **stopped the Crafter collapse**: with home replay Bob no longer learned to sleep, and his Crafter
score stayed at BEST's level instead of falling by 40%.

## 1. Primary (keeping): NO KEEP
- Home fresh-land survival at 250k: REPLAY-IS − FREE **+0.105 [+0.013, +0.223]** (0.110 vs 0.005): above 0, but
  REPLAY-IS − BEST **−0.880 [−0.970, −0.765]**, far beyond the −0.10 margin. The gain comes mostly from 2 seeds
  (5: 0.34, 8: 0.38; the other six 0.00-0.08).
- Content: REPLAY-IS − CRAFTER-REPLAY +0.100 [+0.015, +0.208]: the small protection comes from the home memories, not
  from the extra replay updates (CRAFTER-REPLAY − FREE +0.005 [−0.005, +0.018]).
- Expected before data: REPLAY-IS keeps home much better than FREE, 65%. It is better, but nowhere near kept.

| brain (8 seeds) | home | A5s | R2 | Bob Profile |
|---|---|---|---|---|
| BEST (start) | 0.990 | 0.818 | 1.000 | 0.865 |
| FREE | 0.005 | 0.003 | 0.938 | 0.564 |
| REPLAY-IS | 0.110 | 0.060 | 0.861 | 0.556 |
| CRAFTER-REPLAY | 0.010 | 0.000 | 0.795 | 0.514 |
| CRITIC-REPLAY | 0.003 | 0.000 | 0.514 | 0.419 |

## 2. Crafter (key secondary): home replay prevented the collapse
Reachable score, frozen evals (200 lives per brain; BEST 0k 9.02%):
| arm | 50k | 150k | 250k | 250k − FREE | 250k − BEST |
|---|---|---|---|---|---|
| FREE | 8.27% | 5.52% | 5.31% | — | −3.70 [−5.15, −2.40] |
| REPLAY-IS | 9.40% | 9.12% | **9.07%** | **+3.76 [+2.12, +5.18]** | +0.05 [−1.40, +1.16] |
| CRAFTER-REPLAY | 8.58% | 6.00% | 7.20% | +1.89 [+0.90, +2.91] | −1.82 [−2.85, −0.85] |
| CRITIC-REPLAY | 9.68% | 10.08% | **9.55%** | **+4.24 [+2.69, +5.72]** | +0.53 [−0.20, +1.28] |

Behaviour at 250k (share of steps asleep / cells visited / lives that drank): BEST 0.08 / 60 / 0.87; FREE 0.75 / 12 /
0.22; REPLAY-IS 0.26 / 42 / 0.61; CRAFTER-REPLAY 0.53 / 18 / 0.36; CRITIC-REPLAY **0.015** / 41 / 0.50.
- Priority rule: FREE − REPLAY-IS sleep share +0.492 [+0.322, +0.628] → replay lowered sleep; by the frozen rule the
  next study stays on V2-10's line (V2-11 need not come first).
- No arm learned to do **better** than BEST in Crafter by 250k (CRITIC-REPLAY was above BEST at 150k, +1.06
  [+0.50, +1.62], and fell back). Expected before data: REPLAY-IS better in Crafter than FREE, 35%: it happened.

## 3. Replay diagnostics
Drift at 250k: FREE 0.99, CRAFTER-REPLAY 1.57, REPLAY-IS 2.09, CRITIC-REPLAY 3.34. Mean ρ: REPLAY-IS 0.65 (26%
clipped), CRITIC-REPLAY 0.57, CRAFTER-REPLAY 0.93; the Crafter and home gradients point against each other (cosine
−0.22 on average; −0.75 at 50k for REPLAY-IS seed 1). KL(BEST ‖ arm) on the home bank at 250k: FREE 3.1, REPLAY-IS 3.3,
CRAFTER-REPLAY 1.4, CRITIC-REPLAY 10.9. So the home policy drifted away about as far with home replay as without it.

## What it means for Bob (the assistant's reading; descriptive beyond the frozen readings)
- **Old memories protect what Bob values, not how Bob acts.** Replaying home lives kept Bob's sense of what is worth
  doing (the critic, trained on home outcomes, does not believe "sleep all day" pays), and that alone stopped the
  sleep trap in Crafter: CRITIC-REPLAY, which only replays into the critic, slept 1.5% of the time and scored best in
  Crafter, yet its home skills and Bob Profile fell furthest (0.42). REPLAY-IS kept a little home skill, two seeds out
  of eight in a real way.
- **The forgetting wall still stands.** With 236 shared numbers, Crafter's moves and home's moves pull the same weights
  in opposite directions (negative gradient cosine), and 1:1 replay cannot hold both. A mind that keeps old skills
  probably needs **room**: separate or growing parts for a new world (a new head per world, or added units), not just
  rehearsal in the same small brain.
- So CX3's two faults turned out to be linked: the "cheap need" (sleep) was partly a forgetting of value, and home
  memories cure it; the skills are a separate wall.
- Next candidates (for the creator): (a) room: a separate action head (or added units) for Crafter with the shared
  planner protected; (b) more replay (a higher ratio) as a dose check; (c) the value study (V2-11) only if sleep returns.

## Limits
One new world; one replay ratio; 8 seeds; the home gain rests on 2 seeds; machines differ by seed (paired comparisons
stay within one machine); retention measured while replay was on.

## Blind recompute (appended)
`recompute_v210_blind.md` agrees on every number and verdict. Its notes, added here: (1) the Bob Profile's G2 score is a
ratio that is not capped at 1 (16 of 40 files above 1, up to 1.55, mostly short-lived brains), which lifts the weaker
brains' profile slightly (CRITIC-REPLAY's G2 mean 1.14); the same convention as every earlier profile, so the overall
means are comparable across studies but flatter the collapsed brains a little; (2) the Bob Profile's R2 and the
battery's R2 are separate runs and differ slightly (FREE 0.941 vs 0.938). Findings final.
