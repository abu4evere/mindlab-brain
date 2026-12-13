# Prompt for V2-20's blind recompute (written 12 Dec 2026, before any data were in)

Give this, unchanged, to a fresh session or subagent that has not seen `analyse_v220.py` or `output/analysis.*`.

---
You are doing an independent BLIND RECOMPUTE for Mind Lab V2-20 ("does preparing for tomorrow hold up?"). Do NOT open
`D:\mindlab\brain_v2\V220\analyse_v220.py`, `output/analysis.md`, `output/analysis.json`, or any findings/recompute file
in V215, V216, V217 or V220. Work only from the frozen plan `D:\mindlab\brain_v2\V220\questions.md` (read it fully) and
the raw files. Write your own Python script outside D:\mindlab, run it with env OPENBLAS_NUM_THREADS=1, and change
nothing inside D:\mindlab.

Raw data (one JSON line per test life, 50 lands per file; if a land repeats keep the last):
`D:\mindlab\brain_v2\V220\output\test\{COND}_{ARM}_{SEED}.jsonl`, COND in LONG, THREE, SPARSE, SHORT, SHORT-AO,
SHORT-WO; ARM in FROZEN, RULE, FREE, ANTIC2, ANTIC2R; SEED 1-16.
Fields: onsetE (energy at each winter onset reached alive, in order), past_last_winter (0/1), lifespan, survived,
winters_reached, aut_endE (energy at each autumn end reached alive), calmE (mean energy over calm steps: no warning, not
in winter, no winter within the next 300 steps; null if none), warnE (mean energy while warned; null if none),
h_by_phase (ANTIC arms: mean felt hunger h in phases late/early/calm/winter/other; a phase may be absent), wins, L.

Per seed: average over its 50 lives (onset energy pooled over all winters reached alive by the seed's lives; autumn-end
energy pooled likewise; calmE / warnE / h by phase: mean over the lives that have a value). Pair by seed 1-16; per-seed
differences; 95% percentile bootstrap over seeds, 10,000 resamples (your own seed). "Passes" = lower end above 0.
Report mean [lo, hi] and +/- seed counts:
1. For ANTIC2R in each of LONG, THREE, SPARSE and SHORT: P1 onset energy ANTIC2R - FROZEN; P2 onset energy ANTIC2R -
   FREE; P3 past_last_winter ANTIC2R - FROZEN. HOLDS = P1, P2 and P3 all pass in LONG, THREE and SPARSE (SHORT is
   separate). Say HOLDS true or false, and which tests fail.
2. The same three for ANTIC2.
3. SHORT probes, for ANTIC2 and ANTIC2R: AO gain = autumn-end energy in SHORT-AO, arm - FROZEN; WO gain = onset energy in
   SHORT-WO, arm - FROZEN; and (AO gain - WO gain) per seed. Anticipation = AO gain passes and (AO - WO) passes.
4. calmE arm - FROZEN for ANTIC2 and ANTIC2R in each of LONG, THREE, SPARSE, SHORT.
5. Share of the written rule's gain closed in each of the four: mean(ANTIC2R - FREE) / mean(RULE - FREE), on onset energy
   and on past_last_winter (point values).
6. THREE: mean winters reached per arm; ANTIC2R - FROZEN onset energy for winter 1, 2 and 3 separately (per seed the
   mean over lives that reached that winter alive).
7. past_last_winter ANTIC2R - FREE and ANTIC2 - FREE in each of the four.
8. Plain means over seeds of onset energy, past_last_winter and lifespan for every arm and condition.
Reply with a compact table and the path of your script.
---
