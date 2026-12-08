# V2-11 notes written after the fact (8 Dec 2026, appended by the reviewing session; nothing else changed)

V2-11 was run by Antigravity (6-7 Dec). Two changes were made without a note at the time; recorded here honestly.

1. **Code split after the first launch failed (7 Dec 00:47, commit 7db7fdfd), after Crafter data for seeds 1 and 5
   existed.** `RoomMoveVIN` and its loaders moved from `v211.py` into `v211_model.py` so the home tests run without the
   `crafter` package; `run_v211.sh` took comma-separated seeds and skipped training already done. The report says the
   model's maths, settings and `analyse_v211.py` did not change. Not independently re-verified line by line.
2. **A typo in the frozen `analyse_v211.py`:** `DECOMP_ACH` lists `defeat_cow` where Crafter records `eat_cow`, so
   `analysis.md` shows 0.0% for it. The script was left as frozen; the blind recompute and `findings.md` give the
   real `eat_cow` rates. The reachable and 22-scores are not affected.
3. The raw outputs (output/, home/) were committed on 8 Dec (12 MB, 646 files).
