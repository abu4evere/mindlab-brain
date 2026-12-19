# V2-34 blind recompute: instructions for the checker

Recompute V2-34's key numbers yourself, from the frozen plan and the raw output files only, with your own code.

**Do not open:** `analyse_v234.py`, `analysis.json`, `findings_numbers.md`, any `findings*.md`, `roundtable*`,
`council*`, `checks*` files, `check_v234.py`, `v234.py`, the pilot, other `recompute_*` files in any folder, WORKLOG
files, git history. No network.

**You may open:** `questions.md` (the frozen plan), `amendment.md` (A1-A4), and the raw data in `output/test/`:
for each seed 1..16, `{name}_{seed}.json` for these names: CLEAN_CS, RANDOM, CLEAN_SHUF_CS, EYE_CS, OLD_CS, BOTH_CS,
NOPARENT_CS, NOREFLEX_CS, CLEAN-HARD_CS, BOTH-HARD_CS, EYE_NOREFLEX_CS, BOTH_NOREFLEX_CS, NOPARENT_NOREFLEX_CS,
CLEAN_final, BOTH_final, NOPARENT_final, NOREFLEX_final, CLEAN-HARD_final, BOTH-HARD_final (304 files).

Each test JSON has `fresh` (50 lives on lands 920001-050) and `test` (50 lives on lands 900001-050), plus `name`,
`seed`, `body`, `shuffle`, `machine`. Per-life fields include `survived` (1 or 0), `t` (living steps), `meals`, `land`,
`death_starve`, `first_shelter` (-1 if never), `map_seen`.

Follow the plan's definitions (fresh lands throughout):
1. **Primary:** CLEAN's survival from `CLEAN_CS_*`: per brain the share of its 50 fresh lives survived; the mean over
   the 16 brains; a 95% bootstrap interval resampling brains (10,000 resamples; use `numpy.random.default_rng(0)` for
   each quantity, drawing a 10,000 x 16 index matrix with `integers(0, 16, (10000, 16))`, brains in seed order 1..16);
   the interval = 2.5th and 97.5th percentiles.
2. **The learning checks:** the same bootstrap on the per-seed differences CLEAN - RANDOM and CLEAN - CLEAN_SHUF. The
   primary counts only if both lower bounds are above 0. Then the verdict by the plan's rule (viable if the primary's
   lower bound >= 0.80; weaker but used if its mean >= 0.50; otherwise not viable).
3. Paired by seed, the same bootstrap: CLEAN - EYE, CLEAN - OLD, NOREFLEX - CLEAN, NOPARENT - CLEAN,
   BOTH - NOPARENT - NOREFLEX + CLEAN, BOTH - EYE, BOTH-HARD - EYE, BOTH - BOTH-HARD, CLEAN - CLEAN-HARD (all `_CS`).
4. Manipulation checks: the mean over brains of each brain's share of fresh lives that never reached the shelter
   (`first_shelter` = -1), and of mean `map_seen`, for CLEAN_CS, EYE_CS, BOTH_CS, NOPARENT_CS, NOREFLEX_CS.
5. Data checks: 304 files present, 50 + 50 lives each, the same land lists in every file, `survived` in {0, 1}.

Report: what you opened and did not open, the data checks, a table of the numbers (3 decimals), your verdict, and any
disagreement you notice with the plan. Save your code as `recompute_v234_blind.py` and its printed output as
`recompute_v234_blind_out.txt` in this folder.
