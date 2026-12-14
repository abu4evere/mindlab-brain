# V2-24 blind recompute (do not open analyse_v224.py, analysis.json or findings.md)

Raw files: `output/test/{COND}_{BRAIN}_{SEED}.jsonl`, one JSON line per test life (key "land"; if a land repeats,
keep the last line for it). COND in W, U, AO, WO. BRAIN in GRU-HOME-0.97, GRU-HOME-0.995, GRU-0.97-W@1M,
GRU-0.995-W@1M, GRU-0.97-U@1M, GRU-0.995-U@1M, GRU-MEM-HURTS@1M, PPO-HOME, PPO-LSTM-W@1M. Seeds 1-16 (PPO: 1-8).
Bob's reference: `../V223/output/test/W_ONE_{SEED}.jsonl` (same format).

Per seed (pooled over its 50 lives):
- onset energy = the mean of all values in "onsetE";
- past = the mean of "past_last_winter";
- signature = i0/i1 - o0/o1, where (i0, i1) = the sums over lives of "meals_in" (meals at or above the setpoint while
  warned, all meals while warned) and (o0, o1) the same for "meals_out"; a share with a zero denominator counts 0.

Method: paired differences by seed; mean and a 95% percentile bootstrap over seeds (10,000 resamples of seeds with
replacement, numpy default_rng(0), resampling indices with `rng.integers(0, n, size=(10000, n))`); p = the share of
resampled means <= 0.

Recompute:
1. PRIMARY, for each discount g in 0.97, 0.995: fill-up = W onset of GRU-g-W@1M minus W onset of GRU-HOME-g;
   signature = W signature of GRU-g-W@1M minus U signature of GRU-g-U@1M. Report mean, interval and p for both.
   Prepares (per g) only if both p values pass Holm over the two discounts at one-sided 0.025 (p = max of the two
   p values; the smaller p <= 0.0125, the larger <= 0.025) and the fill-up mean >= +10.
2. Bob - GRU-g-W@1M W onset, and the same for past, both discounts.
3. PPO (seeds 1-8): fill-up PPO-LSTM-W@1M - PPO-HOME (W onset); past, same pair; Bob - PPO-LSTM-W@1M (W onset).
Report every number with its population (seeds and lives) beside it.
