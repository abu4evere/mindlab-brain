# V2-33 blind recompute: instructions for the checker

Recompute V2-33's key numbers yourself, from the frozen plan and the raw output files only, with your own code.

**Do not open:** `analyse_v233.py`, `analysis.json`, `findings_numbers.md`, any `findings*.md`, `roundtable*`,
`council*`, `checks*` files, `check_v233.py`, `eye_ref.py`, `v233.py`, the pilot, other `recompute_*` files in any
folder, WORKLOG files, git history. No network.

**You may open:** `questions.md` (the frozen plan), `amendment.md` (A1-A3), and the raw data in `output/test/`:
`{EYE,EYENEAR,EYECLEAR,OLD,EYE_BLIND,OLD_BLIND}_CS_{1..16}.json` and `{EYE,EYENEAR,EYECLEAR}_final_{1..16}.json`.

Each test JSON has `fresh` (50 lives on lands 910001-050) and `test` (50 lives on lands 900001-050), plus `name`,
`seed`, `eye`, `machine`. Per-life fields include `survived` (1 or 0), `t` (living steps), `meals`, `land`,
`map_seen`, `map_right`, `map_ghost_food` (means over the life's map samples), `first_shelter` (-1 if never).

Follow the plan's definitions:
1. **Primary:** EYE's fresh-land survival from `EYE_CS_*`: per brain, the share of its 50 fresh lives survived; the mean
   over the 16 brains; a 95% bootstrap interval resampling brains (10,000 resamples; the plan says generator 0: use
   `numpy.random.default_rng(0)`, drawing a 10,000 x 16 index matrix with `integers(0, 16, (10000, 16))`); the
   interval = 2.5th and 97.5th percentiles (amendment A3). The verdict by the plan's rule.
2. Paired by seed, the same bootstrap on the per-seed differences: EYE - OLD, EYE - EYENEAR, EYECLEAR - EYE,
   EYE - EYE_BLIND, OLD - OLD_BLIND (all `_CS_`, fresh lands).
3. Manipulation checks: the mean over brains of per-brain mean `map_seen` and `map_right` (fresh lands) for EYE_CS,
   EYENEAR_CS, EYECLEAR_CS, OLD_CS and EYE_BLIND_CS.
4. Data checks: 144 files present, 50 + 50 lives each, the same land lists in every file, `survived` in {0, 1}.

Report: what you opened and did not open, the data checks, a table of the numbers (3 decimals), your verdict, and any
disagreement you notice with the plan. Save your code as `recompute_v233_blind.py` and its printed output as
`recompute_v233_blind_out.txt` in this folder.
