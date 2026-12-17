# V2-30c analysis (frozen script)

Reuse check: PASS (SURE repro brains identical: 4/4)

**D 14: NO**
- poison per 1,000, MEAN - HAZ: -4.08 [-5.59, -2.50], p 0.00020 (seeds -/+ 14/2), Holm pass; at least 10% of HAZ's 10.84: yes; share of sicknesses blamed 0.61, blame steps per brain 1593
- guards (one-sided 95%): safe -0.31 (lo -0.89, margin -2.37); ordinary +4.48 (lo +3.14, margin -7.63); all meals +0.10 (lo -2.59, margin -12.17); poison taken/offered -0.202 (hi -0.192); safe taken/offered MEAN - SURE +0.056 (lo +0.040); poison cut MEAN 4.08 vs half of SURE's 3.45; survival -0.100 (lo -0.126)
- guards passed: 1_safe, 2_ordinary, 3_meals, 4_selectivity, 5_appetite, 6_avoidance_kept; failed: 7_survival
- MEAN - SURE: safe +1.63 [+0.73, +2.45], all meals +12.82 [+9.63, +15.96], poison +2.82 [+1.25, +4.40], survival -0.108 [-0.141, -0.075], safe taken/offered +0.056 [+0.036, +0.074], poison taken/offered -0.010 [-0.015, -0.005]
- safe taken/offered MEAN - HAZ -0.037 [-0.053, -0.023]

**D 42: NO**
- poison per 1,000, MEAN - HAZ: -6.43 [-7.30, -5.59], p 0.00002 (seeds -/+ 16/0), Holm pass; at least 10% of HAZ's 11.89: yes; share of sicknesses blamed 0.64, blame steps per brain 1835
- guards (one-sided 95%): safe -0.70 (lo -1.17, margin -2.37); ordinary +5.25 (lo +4.37, margin -7.53); all meals -1.89 (lo -3.75, margin -12.28); poison taken/offered -0.268 (hi -0.258); safe taken/offered MEAN - SURE +0.072 (lo +0.055); poison cut MEAN 6.43 vs half of SURE's 4.22; survival -0.125 (lo -0.154)
- guards passed: 1_safe, 2_ordinary, 3_meals, 4_selectivity, 5_appetite, 6_avoidance_kept; failed: 7_survival
- MEAN - SURE: safe +2.28 [+1.61, +2.95], all meals +15.37 [+12.92, +17.91], poison +2.01 [+1.19, +2.84], survival -0.145 [-0.185, -0.104], safe taken/offered +0.072 [+0.052, +0.092], poison taken/offered -0.006 [-0.010, -0.001]
- safe taken/offered MEAN - HAZ -0.046 [-0.063, -0.028]

| arm | poison/1000 | safe/1000 | ordinary/1000 | meals/1000 | survival | poison taken | safe taken | reflex share of bites | home |
|---|---|---|---|---|---|---|---|---|---|
| HAZ-S | 10.84 | 11.86 | 38.13 | 60.83 | 0.925 | 0.236 | 0.356 | 0.002 | 0.981 |
| HAZ-L | 11.89 | 11.84 | 37.65 | 61.39 | 0.920 | 0.306 | 0.348 | 0.003 | 0.989 |
| SURE-S | 3.94 | 9.92 | 34.25 | 48.10 | 0.932 | 0.044 | 0.263 | 0.003 | 0.986 |
| SURE-L | 3.45 | 8.86 | 31.82 | 44.14 | 0.940 | 0.044 | 0.230 | 0.004 | 0.970 |
| MEAN-S | 6.76 | 11.55 | 42.62 | 60.93 | 0.825 | 0.034 | 0.319 | 0.002 | 0.984 |
| MEAN-L | 5.46 | 11.14 | 42.91 | 59.50 | 0.795 | 0.039 | 0.302 | 0.003 | 0.986 |

Smart vs rigid: poison taken / offered by energy band, pooled over brains (taken / offered)

| arm | own ge150 | own 125_150 | own 100_125 | own 80_100 | own lt80 | reflex ge150 | reflex 125_150 | reflex 100_125 | reflex 80_100 | reflex lt80 |
|---|---|---|---|---|---|---|---|---|---|---|
| HAZ-S | 0.168 (11757/69971) | 0.399 (6493/16266) | 0.864 (1849/2141) | 0.945 (598/633) | 0.993 (278/280) | 0.198 (21/106) | 0.250 (2/8) | 0.000 (0/22) | 0.333 (1/3) | 1.000 (7/7) |
| HAZ-L | 0.197 (11292/57319) | 0.465 (8288/17841) | 0.902 (3325/3688) | 0.959 (1104/1151) | 0.996 (689/692) | 0.153 (15/98) | 0.067 (1/15) | 0.250 (1/4) | 0.103 (3/29) | 0.938 (15/16) |
| SURE-S | 0.030 (2858/95936) | 0.048 (1741/36351) | 0.366 (827/2262) | 0.750 (198/264) | 0.988 (169/171) | 0.108 (17/157) | 0.000 (0/47) | 0.000 (0/36) | 0.034 (1/29) | 1.000 (22/22) |
| SURE-L | 0.028 (2298/82719) | 0.036 (1779/49391) | 0.263 (1328/5059) | 0.692 (269/389) | 0.989 (274/277) | 0.103 (15/145) | 0.028 (1/36) | 0.000 (0/34) | 0.091 (2/22) | 1.000 (67/67) |
| MEAN-S | 0.025 (2210/89084) | 0.029 (485/16694) | 0.254 (336/1325) | 0.853 (233/273) | 0.996 (271/272) | 0.123 (13/106) | 0.200 (4/20) | 0.571 (4/7) | 0.273 (3/11) | 1.000 (23/23) |
| MEAN-L | 0.027 (2248/82816) | 0.029 (502/17301) | 0.286 (438/1529) | 0.785 (300/382) | 0.997 (333/334) | 0.173 (22/127) | 0.097 (3/31) | 0.043 (1/23) | 0.444 (4/9) | 0.960 (48/50) |
