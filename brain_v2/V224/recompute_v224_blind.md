# V2-24 blind recompute

- **Who:** a fresh Claude Code subagent. It was blind to the analysis: it did not open `analyse_v224.py`, any
  `analysis.json` or any findings file, and it read no other session's notes about results.
- **Date:** 2026-12-14, 17:59 EST (from `date`).
- **Inputs:** `recompute_prompt.md` only, plus the raw JSONL in `output/test/` and Bob's reference
  `../V223/output/test/W_ONE_{SEED}.jsonl`.
- **Script:** `recompute_v224_blind.py`, written from scratch. Its full printed output is in
  `recompute_v224_blind_output.txt`.

## Method in brief

- Each file was read one life per line, keyed by "land", with the last line kept when a land repeats.
  - Every file used has 50 lines and 50 distinct lands, so no duplicates came up.
- Per seed, pooled over its 50 lives:
  - onset = the mean of all values in "onsetE";
  - past = the mean of "past_last_winter";
  - signature = i0/i1 − o0/o1, using sums over lives of "meals_in" and "meals_out" (a zero denominator gives 0).
- Comparisons use paired differences by seed. The mean comes with a 95% percentile bootstrap over seeds:
  - 10,000 resamples, using `numpy default_rng(0)` and `rng.integers(0, n, size=(10000, n))`;
  - p = the share of resampled means that are ≤ 0.
- Holm runs over the two discounts. Each discount's p is the larger of its fill-up p and its signature p. The smaller
  of the two discount p values must be ≤ 0.0125 and the larger ≤ 0.025, and the fill-up mean must be ≥ +10.

## Primary (W condition; 16 seeds, 50 lives per seed in each arm)

| discount | measure | mean | 95% interval | p |
|---|---|---|---|---|
| 0.97 | fill-up: W onset, GRU-0.97-W@1M − GRU-HOME-0.97 | −0.395 | [−5.962, +5.058] | 0.5668 |
| 0.97 | signature: W GRU-0.97-W@1M − U GRU-0.97-U@1M | −0.049 | [−0.104, +0.003] | 0.9675 |
| 0.995 | fill-up: W onset, GRU-0.995-W@1M − GRU-HOME-0.995 | −2.149 | [−10.268, +6.895] | 0.6938 |
| 0.995 | signature: W GRU-0.995-W@1M − U GRU-0.995-U@1M | −0.031 | [−0.080, +0.021] | 0.8821 |

**Holm result:**
- 0.995: its p is 0.8821. It is the smaller p, so its threshold is 0.0125, and it fails.
- 0.97: its p is 0.9675, against a threshold of 0.025. It fails, and it would also fail because the 0.995 step failed.
- The fill-up mean is below +10 at both discounts.

**Neither discount prepares:** 0.97 does not prepare, and 0.995 does not prepare.

## Bob (V2-23 ONE, W) minus GRU W@1M (16 seeds, 50 lives per seed in each arm)

| discount | measure | mean | 95% interval | p |
|---|---|---|---|---|
| 0.97 | onset | +57.069 | [+50.718, +62.972] | 0.0000 |
| 0.97 | past | +0.440 | [+0.399, +0.483] | 0.0000 |
| 0.995 | onset | +71.787 | [+66.806, +77.026] | 0.0000 |
| 0.995 | past | +0.453 | [+0.412, +0.495] | 0.0000 |

## PPO (W; seeds 1–8, 50 lives per seed in each arm)

| measure | mean | 95% interval | p |
|---|---|---|---|
| fill-up: W onset, PPO-LSTM-W@1M − PPO-HOME | −12.866 | [−16.227, −9.446] | 1.0000 |
| past: PPO-LSTM-W@1M − PPO-HOME | −0.075 | [−0.098, −0.050] | 1.0000 |
| Bob − PPO-LSTM-W@1M, W onset | +42.609 | [+37.204, +48.091] | 0.0000 |

## Per-condition means (the mean over seeds of the per-seed values; 50 lives per seed)

GRU arms have 16 seeds; PPO arms have seeds 1–8. In the AO condition no life has any "onsetE" value, so onset is
undefined (n/a).

| cond | brain | seeds | onset | past | signature | onset values (total) |
|---|---|---|---|---|---|---|
| W | GRU-HOME-0.97 | 16 | 126.10 | 0.0088 | −0.0809 | 485 |
| U | GRU-HOME-0.97 | 16 | 127.17 | 0.0075 | −0.0520 | 506 |
| AO | GRU-HOME-0.97 | 16 | n/a | 0.0000 | −0.0312 | 0 |
| WO | GRU-HOME-0.97 | 16 | 125.11 | 0.0112 | −0.3617 | 493 |
| W | GRU-HOME-0.995 | 16 | 113.13 | 0.0000 | −0.1042 | 196 |
| U | GRU-HOME-0.995 | 16 | 112.33 | 0.0013 | −0.0526 | 247 |
| AO | GRU-HOME-0.995 | 16 | n/a | 0.0000 | −0.0716 | 0 |
| WO | GRU-HOME-0.995 | 16 | 112.03 | 0.0000 | −0.2051 | 197 |
| W | GRU-0.97-W@1M | 16 | 125.70 | 0.0125 | −0.0923 | 490 |
| AO | GRU-0.97-W@1M | 16 | n/a | 0.0000 | −0.0559 | 0 |
| WO | GRU-0.97-W@1M | 16 | 126.01 | 0.0138 | −0.3704 | 489 |
| W | GRU-0.995-W@1M | 16 | 110.98 | 0.0000 | −0.0909 | 209 |
| AO | GRU-0.995-W@1M | 16 | n/a | 0.0000 | −0.0596 | 0 |
| WO | GRU-0.995-W@1M | 16 | 111.19 | 0.0013 | −0.2034 | 212 |
| U | GRU-0.97-U@1M | 16 | 127.89 | 0.0138 | −0.0433 | 542 |
| U | GRU-0.995-U@1M | 16 | 107.05 | 0.0000 | −0.0596 | 236 |
| W | GRU-MEM-HURTS@1M | 16 | 126.80 | 0.0125 | −0.0785 | 476 |
| AO | GRU-MEM-HURTS@1M | 16 | n/a | 0.0000 | −0.0503 | 0 |
| WO | GRU-MEM-HURTS@1M | 16 | 128.41 | 0.0125 | −0.3647 | 474 |
| W | PPO-HOME | 8 | 153.13 | 0.0925 | −0.0196 | 462 |
| W | PPO-LSTM-W@1M | 8 | 140.27 | 0.0175 | −0.0551 | 340 |
| W | Bob (V2-23 ONE) | 16 | 182.77 | 0.4525 | +0.1027 | — |

**Notes:**
- Only the @1M checkpoints named in the prompt were used. The other files in `output/test/` (@2M to @5M, and
  PPO-LSTM-W@2M/@4M) were not used.
- Every primary, Bob and PPO comparison kept all of its seeds: 16 for GRU, 8 for PPO. No seed was dropped for having
  missing onset values.
