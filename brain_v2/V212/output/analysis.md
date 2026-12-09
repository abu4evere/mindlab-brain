# V2-12 analysis (frozen script analyse_v212.py)

| arm | PN survival | noise /1000 | steps to right | never right | puzzle /1000 | idle rest | home | A5s | R2 |
|---|---|---|---|---|---|---|---|---|---|
| FROZEN | 0.220 | 3.22 | 221 | 0.050 | 2.35 | 0.044 | 0.986 | 0.824 | 1.000 |
| STALE | 0.586 | 2.14 | 148 | 0.025 | 6.20 | 0.006 | 0.986 | 0.826 | 1.000 |
| LP | 0.214 | 4.09 | 84 | 0.003 | 25.88 | 0.008 | 0.998 | 0.839 | 0.990 |
| BOTH | 0.245 | 3.44 | 87 | 0.004 | 23.11 | 0.007 | 1.000 | 0.850 | 0.995 |
| ERROR | 0.375 | 2.84 | 87 | 0.004 | 10.84 | 0.007 | 0.996 | 0.830 | 1.000 |
| SHAM-LP | 0.105 | 9.36 | 1995 | 0.654 | 20.30 | 0.017 | 0.316 | 0.175 | 0.957 |

## Primary 1, the test works (noise attempts, upper end < 0)
- LP - ERROR: +1.249 [+0.912, +1.617] (15+/1- of 16) -> fail
- BOTH - ERROR: +0.603 [+0.314, +0.914] (14+/2- of 16) -> fail

## Primary 2, learns faster (steps to right, upper end < 0)
- LP - STALE: -64.440 [-94.473, -34.586] (4+/12- of 16) -> PASS
- BOTH - STALE: -61.434 [-92.000, -33.280] (3+/13- of 16) -> PASS

## Primary 3, survives better (PN survival, lower end > 0)
- LP - STALE: -0.373 [-0.434, -0.316] (0+/16- of 16) -> fail
- BOTH - STALE: -0.341 [-0.394, -0.290] (0+/16- of 16) -> fail

## No loss at home (arm - FROZEN)
- STALE: home +0.000 [-0.008, +0.006] (4+/4- of 16) ok; A5s +0.003 [-0.039, +0.045] (7+/8- of 16) ok; R2 +0.000 [+0.000, +0.000] (0+/0- of 16) ok -> kept
- LP: home +0.011 [+0.005, +0.018] (8+/0- of 16) ok; A5s +0.015 [-0.024, +0.047] (10+/4- of 16) ok; R2 -0.010 [-0.017, -0.003] (0+/6- of 16) ok -> kept
- BOTH: home +0.014 [+0.009, +0.020] (10+/0- of 16) ok; A5s +0.026 [+0.003, +0.049] (9+/3- of 16) ok; R2 -0.005 [-0.010, +0.000] (0+/3- of 16) ok -> kept
- ERROR: home +0.010 [+0.003, +0.018] (9+/2- of 16) ok; A5s +0.006 [-0.022, +0.036] (6+/7- of 16) ok; R2 +0.000 [+0.000, +0.000] (0+/0- of 16) ok -> kept
- SHAM-LP: home -0.670 [-0.750, -0.595] (0+/16- of 16) LOSS; A5s -0.649 [-0.703, -0.599] (0+/16- of 16) LOSS; R2 -0.043 [-0.116, +0.000] (0+/2- of 16) LOSS -> not kept

## The progress itself
- steps_to_right LP - SHAM-LP: -1910.597 [-2124.915, -1710.335] (0+/16- of 16)
- survived LP - SHAM-LP: +0.109 [+0.056, +0.159] (15+/1- of 16)

## Secondaries
- puz_per_1000 LP - STALE: +19.677 [+18.125, +21.234] (16+/0- of 16)
- puz_per_1000 BOTH - STALE: +16.904 [+14.784, +19.126] (16+/0- of 16)
- puz_per_1000 ERROR - STALE: +4.640 [+3.534, +5.771] (16+/0- of 16)
- rest_idle_share LP - STALE: +0.002 [+0.000, +0.004] (12+/4- of 16)
- rest_idle_share BOTH - STALE: +0.001 [-0.000, +0.003] (10+/6- of 16)
- rest_idle_share ERROR - STALE: +0.001 [-0.001, +0.003] (10+/6- of 16)
- lifespan LP - STALE: -730.701 [-899.862, -582.880] (0+/16- of 16)
- lifespan BOTH - STALE: -618.278 [-728.941, -507.028] (0+/16- of 16)
- lifespan ERROR - STALE: -392.330 [-513.113, -259.898] (2+/14- of 16)
- never_right LP - STALE: -0.022 [-0.033, -0.013] (1+/12- of 16)
- never_right BOTH - STALE: -0.021 [-0.031, -0.011] (0+/10- of 16)
- never_right ERROR - STALE: -0.021 [-0.031, -0.011] (1+/11- of 16)

## Snapshots (PN survival, arm - FROZEN)
- STALE_snap250k: +0.352 [+0.254, +0.445] (15+/1- of 16)
- STALE_snap500k: +0.354 [+0.275, +0.430] (16+/0- of 16)
- LP_snap250k: -0.001 [-0.081, +0.076] (8+/8- of 16)
- LP_snap500k: -0.025 [-0.121, +0.075] (6+/10- of 16)
- BOTH_snap250k: +0.101 [+0.012, +0.182] (12+/4- of 16)
- BOTH_snap500k: +0.002 [-0.081, +0.084] (7+/8- of 16)
- ERROR_snap250k: +0.231 [+0.130, +0.326] (13+/3- of 16)
- ERROR_snap500k: +0.177 [+0.081, +0.266] (14+/2- of 16)
- SHAM-LP_snap250k: +0.018 [-0.100, +0.139] (9+/6- of 16)
- SHAM-LP_snap500k: -0.046 [-0.167, +0.085] (4+/11- of 16)
