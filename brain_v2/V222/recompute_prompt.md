# Prompt for V2-22's blind recompute (written 13 Dec 2026, while the runs were going, before any analysis was seen)

Give this, unchanged, to a fresh session or subagent that has not seen `analyse_v222.py` or `output/analysis.*`.

---
You are doing an independent BLIND RECOMPUTE for Mind Lab V2-22 ("can Bob's own little pull grow into a goal?"). Do NOT
open `D:\mindlab\brain_v2\V222\analyse_v222.py`, `output/analysis.md`, `output/analysis.json`, or any findings/recompute
file. Read the frozen plan `D:\mindlab\brain_v2\V222\questions.md` fully and `amendment.md`; read `v222.py` only to learn
field names. Write your own Python (numpy) script outside D:\mindlab, save its printed output there too, and create
nothing under D:\mindlab except the report at the end.

Raw data: `output/test/{ARM}_{SEED}_{CK}.json` for ARM in EDGE, RANDOM-FOOD, HOME; SEED 1-16; CK in A500, B50, B150,
B250. Fields: `home.frontier_ward` (mean sated frontier-ward probability), `home.blocked`, `home.natural_detour`,
`home.c1`, `home.c2`, `home.n_sated`, `cost.{0.25,0.5,1.0}.entries_per_1000_sated`, `norms.{W0+ring,Wc,Ws}`. Training
logs: `output/trainlog_{ARM}_{SEED}.json` with `A` and `B` summaries (meals, exposure, exp_td, spawned, eaten, expired).

Per seed differences, paired by seed; 95% percentile bootstrap over seeds, 10,000 resamples (your own rng seed); report
mean [lo, hi] and +/- seed counts; "passes" = lower end above 0.
1. PRIMARY: at B250, home.frontier_ward, EDGE minus RANDOM-FOOD. Say whether it passes ("retained preference under
   extinction").
2. The same contrast at A500, B50, B150; EDGE minus HOME and RANDOM-FOOD minus HOME at A500 and B250.
3. At B250 and A500: EDGE minus RANDOM-FOOD for home.blocked, and for each cost dose's entries_per_1000_sated.
4. At A500 and B250: EDGE minus RANDOM-FOOD for norms W0+ring, Wc, Ws, and for home.c2.
5. Training: per arm, mean A meals, eaten/spawned in A, B exposure, B exp_td.
6. Sensitivity: regress the per-seed primary difference on the per-seed difference in B exposure (EDGE minus
   RANDOM-FOOD), ordinary least squares slope; report the slope and the bootstrap of (difference − slope × centred
   exposure difference).
7. Data checks: files present (192 test files, 48 train logs), n_sated per file.
Write `D:\mindlab\brain_v2\V222\recompute_v222_blind.md` (blind statement, files, definitions, numbers, verdicts,
issues) and reply with a short summary and the paths of your script and output.
---
