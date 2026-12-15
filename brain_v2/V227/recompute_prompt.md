# V2-27 blind recompute (do not open analyse_v227.py, analysis.json or findings*.md)

Raw files: `output/test/{ARM}_{SEED}.json`, ARM in TODAY, HURT, ADAPT, NOHARM; SEED 1-16. Each file:
{"lives": [ {"survived", "t", "bites", "trap_steps", "meals", "reflex_bites", "bites_per_1000", "trap_per_1000",
"meals_per_1000", "enc_after", "avoid_after", ...}, ... (50 lives) ], "home_survival": number, ...}.

Per seed and arm: the mean over its 50 lives of "bites_per_1000", "trap_per_1000", "meals_per_1000", "survived";
reflex share = sum of reflex_bites / sum of bites over the lives; avoided after the first bite = sum of avoid_after /
sum of enc_after; home = "home_survival".
Bootstrap: paired by seed, 10,000 resamples of the 16 seeds, numpy default_rng(0), indices rng.integers(0, 16,
size=(10000, 16)); 95% percentile interval; for "fewer" contrasts p = share of resampled means >= 0.

1. PRIMARY: poison bites per 1,000, HURT − TODAY; trap steps per 1,000, HURT − TODAY (means, intervals, p). Both pass
   only if the smaller p <= 0.025 and the larger <= 0.05.
2. Secondaries: ADAPT − HURT on both rates (p as above); home survival HURT − TODAY with its 95% interval (is the lower
   end > −0.03?).
3. Per-arm means (over seeds) of every measure listed above.
Report every number with its population (16 seeds, 50 lives each).
