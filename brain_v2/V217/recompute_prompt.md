# Prompt for V2-17's blind recompute (written 12 Dec 2026, before the main data were in)

Give this, unchanged, to a fresh session or subagent that has not seen `analyse_v217.py` or `output/analysis.*`.

---
You are doing an independent BLIND RECOMPUTE for Mind Lab V2-17 ("hunger that remembers, fixed"). Do NOT open
`D:\mindlab\brain_v2\V217\analyse_v217.py`, `output/analysis.md`, `output/analysis.json`, or any findings/recompute file
in V215, V216 or V217. Work only from the frozen plan `D:\mindlab\brain_v2\V217\questions.md` (read it fully) and the
raw files. Write your own Python script outside D:\mindlab, run it with env OPENBLAS_NUM_THREADS=1, and change nothing
inside D:\mindlab.

Raw data (one JSON line per test life, 50 lands per file; if a land repeats keep the last):
- V2-17 arms: `D:\mindlab\brain_v2\V217\output\test\{WORLD}_{ARM}_{SEED}{TAG}.jsonl`; ARM in ANTIC2, ANTIC2R (worlds W,
  AO, WO; TAG empty or _snap250k/_snap500k/_snap750k on W) and ANTIC2-U, ANTIC2R-U (world U).
- FROZEN and FREE: `D:\mindlab\brain_v2\V215\output\test\...`; ANTIC: `D:\mindlab\brain_v2\V216\output\test\...`.
- Fields: onsetE (energy at each winter onset reached alive), past_last_winter (0/1), lifespan, meals_in [meals at or
  above setpoint while the season sense a > 0, all meals while a > 0], meals_out [the same while a = 0], aut_endE,
  h_by_phase (V2-17 only: mean felt hunger h in phases late/early/calm/winter/other; a phase may be absent in a life),
  died_outside_winter (V2-17 only).
- Home battery: `...\output\tests\RMW_{ARM}_{SEED}.json` (V2-17 arms in V217, FROZEN and FREE in V215): tests.BARE.body =
  lives with "survived" (home), tests.BARE.planner (A5s), tests.R2.planner.disturbed (booleans).
- Saved memories: `D:\mindlab\brain_v2\V217\output\net_{ARM}_{SEED}.npz`, key mem_w (11 weights on x = (1, s, f, c, a, e,
  s~, f~, c~, a~, e~)); index 4 = a, index 9 = a~.

Per seed: average over its 50 lives (energy measures pooled over all winters/autumns of the seed's lives; signature:
pool the seed's meal counts, share_in = in_above/in_all minus share_out = out_above/out_all; h by phase: mean over the
lives that have that phase). Pair by seed 1-16; per-seed differences; 95% percentile bootstrap over seeds, 10,000
resamples (your own seed). For **ANTIC2** and for **ANTIC2R** separately report mean [lo, hi] and +/- seed counts:
1. P1 energy at winter onset (W) arm - FROZEN; 2. P2 signature arm (W) - arm-U (U); 3. P3 past_last_winter (W) arm -
FROZEN; 4. P4 energy at onset (W) arm - FREE; 5. AO energy at autumn end arm - FROZEN, WO energy at onset arm - FROZEN,
and (AO gain - WO gain); 6. arm(1M) - arm(_snap750k) energy at onset; 7. home, A5s, R2: arm - FROZEN and arm - FREE;
8. h late - h calm (W) and h late (W) - h late (arm-U in U); 9. mem_w[4] and mem_w[9] for the arm and its U twin;
10. died_outside_winter share arm - FROZEN (FROZEN from V215 has no such field: compute it as lives that died with
lifespan not inside a winter, from the `wins` and `L` fields: died = not survived; inside a winter if
any w0 <= lifespan < w0 + L). Also ANTIC2R - ANTIC2 on P1 and P3, and plain means of onsetE and past_last_winter for
FROZEN, FREE, ANTIC, ANTIC2, ANTIC2R. Say whether YES holds for each arm (P1 lower end > +10, P2 > 0, P3 > 0, P4 > 0).
Reply with a compact table and the path of your script.
---
