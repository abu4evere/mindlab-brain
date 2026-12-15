# V2-26 blind recompute (do not open analyse_v226.py, analysis.json or findings*.md)

Raw files: `output/test/{ARM}_{SEED}.json`, ARM in ALONE, SEE, COPY, NAIVE, EXPOSED, COPY-CH6OFF; SEED 1-16. Each file:
{"lives": [ {"land", "survived", "t", "events": [ {"t", "patch", "found", "meals_present", "meals_after",
"after_len"}, ... ]}, ... ], "old_survival": number, ...}. "found" is null when never found.

Per seed and arm, pooling every event of every life in the file:
- meals_after = mean of "meals_after" over events; meals_present = mean of "meals_present";
- found_median = median of the non-null "found"; found_share = share of events with non-null "found".
Bootstrap: paired by seed, 10,000 resamples of the 16 seeds, numpy default_rng(0), indices rng.integers(0, 16,
size=(10000, 16)); 95% percentile interval; one-sided p = share of resampled means <= 0.

1. PRIMARY: meals_after, COPY − ALONE and COPY − NAIVE (means, intervals, p). Both pass only if the smaller p <= 0.025
   and the larger <= 0.05.
2. Secondaries: meals_after COPY − SEE, COPY − EXPOSED, COPY − COPY-CH6OFF; "old_survival" COPY − ALONE (interval).
3. Per-arm means (over seeds) of meals_after, meals_present, found_share, found_median, old_survival.
4. Also (descriptive): per-arm mean of meals_present + meals_after (total meals at the moved patch per event), and
   COPY − ALONE on that total with its interval.
Report every number with its population (16 seeds; lives and events per file).
