# V2-23 blind recompute (do not open analyse_v223.py or findings.md)

Raw files: output/test/{COND}_{ARM}_{SEED}.jsonl, one JSON line per life (key "land"; if a land repeats, keep one).
COND in W, SHORT, SHORT-AO, SHORT-WO; ARM in ONE, MULTI, SLOW (and clamped ones such as MULTI-no25); SEED 1-16.

Per seed: onset energy = the mean over all values in "onsetE" pooled over the seed's 50 lives.
Recompute:
1. PRIMARY: in SHORT, per-seed onset energy MULTI − SLOW and MULTI − ONE, paired by seed; mean and a 95% percentile
   bootstrap over the 16 seeds (10,000 resamples, numpy default_rng(0), resampling seeds with replacement).
2. W: MULTI − ONE onset energy, same method.
3. Anticipation for MULTI vs ONE: AO gain = per-seed mean of "aut_endE" in SHORT-AO, MULTI − ONE; WO gain = per-seed
   onset energy in SHORT-WO, MULTI − ONE; report AO gain and AO − WO with intervals.
4. Clamp: SHORT onset energy, MULTI − MULTI-no25, with interval.
Report every number with the population (seeds and lives) beside it.
