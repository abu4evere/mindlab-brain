# V2-24 findings: would a standard AI agent prepare for winter too?

Plan `questions.md` (tag V224-frozen); amendments A1-A4 (`amendment.md`); frozen analysis `analyse_v224.py` (output
`output/analysis.md`, `output/analysis.json`). Data complete: 16 GRU seeds per discount (seeds 1-10 on Oracle and
Google, 11-16 on the Uzbekistan PC), 8 PPO-LSTM seeds (Oracle); every test file 50 lives. Each row's machine is recorded
in the test files. **Final: the blind recompute matches** (`recompute_v224_blind.md`: a fresh subagent, blind to the
analysis script, recomputed every primary, Bob and PPO number from the raw files; all equal to three decimals).

## Answer
**No. The standard agents do not prepare for winter (verdict: STANDARD AGENTS FAIL).** Neither discount passes either
half of the primary; the fill-up interval excludes +10 at both.

| primary (16 seeds, 50 lives each) | gamma 0.97 | gamma 0.995 |
|---|---|---|
| fill-up: W onset energy, GRU-W@1M − GRU-HOME | −0.40 [−5.96, +5.06] (7+/9−; p 0.57) | −2.15 [−10.27, +6.90] (6+/10−; p 0.69) |
| signature: W − U | −0.049 [−0.104, +0.003] (4+/12−; p 0.97) | −0.031 [−0.080, +0.021] (5+/11−; p 0.88) |
| prepares (Holm, fill-up ≥ +10) | no | no |

## Bob against them (secondaries; Bob = V2-23's ONE arm, W tests, 16 seeds)
| | W onset energy | survives past the last winter |
|---|---|---|
| Bob | 182.8 | 0.453 |
| GRU-0.97 after W (1M) | 125.7 | 0.013 |
| GRU-0.995 after W (1M) | 111.0 | 0.000 |
| GRU-MEM-HURTS (Bob's felt-hunger memory given to the GRU) | 126.8 | 0.013 |
| PPO-LSTM after W (1M; 8 seeds) | 140.3 | 0.018 |

- Bob − GRU-0.97: onset +57.1 [+50.7, +63.0], past +0.440 [+0.399, +0.483] (16+/0− each).
- Bob − GRU-0.995: onset +71.8 [+66.8, +77.0], past +0.453 [+0.412, +0.495] (16+/0− each).
- Bob − GRU-MEM-HURTS: onset +56.0 [+48.0, +64.5]. Giving the GRU Bob's felt-hunger memory changes nothing (onset +1.1
  [−4.7, +7.2] over GRU-0.97-W; fill-up +0.7 [−5.6, +6.3]).
- No anticipation in the probes (AO gain − WO gain): −0.75 [−5.2, +3.5] (0.97), −1.12 [−5.9, +3.2] (0.995).
- Extended budgets (descriptive; up to 5M by the plateau rule, A4 for three seeds): fill-up +0.13 [−3.5, +3.7] (0.97),
  −3.63 [−12.7, +6.1] (0.995).

## The fairer rival: PPO-LSTM (secondary, 8 seeds, gamma 0.995)
- **It learned home well:** 7 of 8 seeds reached Bob's home criterion (fresh-land survival ≥ 0.9; at 4-8M steps; seed 8
  reached 0.86 at 10M). The A2C-GRU reached it on 0 of 32 runs (mean home survival 0.37 at 0.97, 0.06 at 0.995, after
  10M).
- **Winter training made it prepare less, not more:** W onset energy 153.1 at home → 140.3 after 1M in W; fill-up
  −12.9 [−16.2, −9.4] (0+/8−); survival past the last winter 0.092 → 0.018 (−0.075 [−0.098, −0.050], 0+/8−).
- Bob − PPO-LSTM-W@1M (seeds 1-8): onset +42.6 [+37.2, +48.1] (8+/0−); Bob's past-the-last-winter on those seeds 0.415.

## What it means
- Learning to prepare for a predictable winter is not something a standard recurrent actor-critic picks up from the
  same body, senses, reward and experience, at 160-180 times Bob's size, with either discount, or with Bob's felt-hunger
  memory added. A home-competent PPO-LSTM is the strongest evidence: it lives well at home, yet a million steps of
  winters leave it entering winter with less energy than before.
- Limits (named in the plan): our own implementations of standard parts (V2-24b answers this with an untouched library
  agent, running); Bob's childhood had a scripted parent and the rivals learned from scratch, so this compares complete
  developmental systems; one world; the GRU never reached the home criterion, so its seasonal result says less than
  PPO's.

## Population
GRU: 16 seeds × 2 discounts × (HOME, W@1M, U@1M, final budgets) × 50 test lives per condition; GRU-MEM-HURTS 16 seeds;
PPO-LSTM 8 seeds × (HOME, W@1M, final) × 50 W test lives. Bob: V2-23 ONE, 16 seeds × 50 W lives.
