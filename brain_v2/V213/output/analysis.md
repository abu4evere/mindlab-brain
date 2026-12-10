# V2-13 analysis (frozen script analyse_v213.py; LP, BOTH, SHAM-LP = LP-R, BOTH-R, SHAM-R)

| arm | PN survival | noise /1000 | steps to right | never right | puzzle /1000 | idle rest | home | A5s | R2 |
|---|---|---|---|---|---|---|---|---|---|
| FROZEN | 0.220 | 3.22 | 221 | 0.050 | 2.35 | 0.044 | 0.986 | 0.824 | 1.000 |
| STALE | 0.586 | 2.14 | 148 | 0.025 | 6.20 | 0.006 | 0.986 | 0.826 | 1.000 |
| LP | 0.336 | 4.29 | 422 | 0.119 | 13.63 | 0.005 | 0.862 | 0.726 | 0.997 |
| BOTH | 0.405 | 2.65 | 123 | 0.016 | 10.41 | 0.005 | 0.992 | 0.796 | 1.000 |
| ERROR | 0.375 | 2.84 | 87 | 0.004 | 10.84 | 0.007 | 0.996 | 0.830 | 1.000 |
| SHAM-LP | 0.121 | 9.22 | 1882 | 0.615 | 19.94 | 0.022 | 0.306 | 0.168 | 0.953 |

## Primary 1, the test works (noise attempts, upper end < 0)
- LP - ERROR: +1.444 [+0.593, +2.416] (13+/3- of 16) -> fail
- BOTH - ERROR: -0.190 [-0.493, +0.134] (6+/10- of 16) -> fail

## Primary 2, learns faster (steps to right, upper end < 0)
- LP - STALE: +273.980 [+49.904, +520.952] (9+/7- of 16) -> fail
- BOTH - STALE: -25.089 [-72.731, +24.750] (5+/11- of 16) -> fail

## Primary 3, survives better (PN survival, lower end > 0)
- LP - STALE: -0.250 [-0.323, -0.181] (0+/15- of 16) -> fail
- BOTH - STALE: -0.181 [-0.231, -0.129] (1+/15- of 16) -> fail

## No loss at home (arm - FROZEN)
- STALE: home +0.000 [-0.008, +0.006] (4+/4- of 16) ok; A5s +0.003 [-0.039, +0.045] (7+/8- of 16) ok; R2 +0.000 [+0.000, +0.000] (0+/0- of 16) ok -> kept
- LP: home -0.124 [-0.215, -0.039] (6+/6- of 16) LOSS; A5s -0.097 [-0.185, -0.016] (7+/9- of 16) LOSS; R2 -0.003 [-0.009, +0.000] (0+/2- of 16) ok -> not kept
- BOTH: home +0.006 [-0.001, +0.013] (7+/2- of 16) ok; A5s -0.027 [-0.055, +0.000] (6+/10- of 16) LOSS; R2 +0.000 [+0.000, +0.000] (0+/0- of 16) ok -> not kept
- ERROR: home +0.010 [+0.003, +0.018] (9+/2- of 16) ok; A5s +0.006 [-0.022, +0.036] (6+/7- of 16) ok; R2 +0.000 [+0.000, +0.000] (0+/0- of 16) ok -> kept
- SHAM-LP: home -0.680 [-0.741, -0.621] (0+/16- of 16) LOSS; A5s -0.656 [-0.709, -0.604] (0+/16- of 16) LOSS; R2 -0.047 [-0.141, +0.000] (0+/1- of 16) LOSS -> not kept

## The progress itself
- steps_to_right LP - SHAM-LP: -1459.757 [-1745.330, -1148.426] (0+/16- of 16)
- survived LP - SHAM-LP: +0.215 [+0.128, +0.301] (14+/2- of 16)

## Secondaries
- puz_per_1000 LP - STALE: +7.433 [+6.064, +9.009] (16+/0- of 16)
- puz_per_1000 BOTH - STALE: +4.212 [+3.247, +5.166] (16+/0- of 16)
- puz_per_1000 ERROR - STALE: +4.640 [+3.534, +5.771] (16+/0- of 16)
- rest_idle_share LP - STALE: -0.001 [-0.002, +0.001] (6+/10- of 16)
- rest_idle_share BOTH - STALE: -0.001 [-0.002, +0.000] (7+/9- of 16)
- rest_idle_share ERROR - STALE: +0.001 [-0.001, +0.003] (10+/6- of 16)
- lifespan LP - STALE: -600.000 [-805.826, -411.267] (0+/16- of 16)
- lifespan BOTH - STALE: -305.949 [-431.619, -179.430] (3+/13- of 16)
- lifespan ERROR - STALE: -392.330 [-513.113, -259.898] (2+/14- of 16)
- never_right LP - STALE: +0.094 [+0.018, +0.177] (9+/7- of 16)
- never_right BOTH - STALE: -0.009 [-0.025, +0.007] (4+/9- of 16)
- never_right ERROR - STALE: -0.021 [-0.031, -0.011] (1+/11- of 16)
- survived LP-R - LP(V2-12): +0.122 [+0.047, +0.204] (12+/4- of 16)
- steps_to_right LP-R - LP(V2-12): +338.420 [+124.000, +577.140] (9+/7- of 16)
- puz_per_1000 LP-R - LP(V2-12): -12.243 [-14.025, -10.601] (0+/16- of 16)
- noise_per_1000 LP-R - LP(V2-12): +0.195 [-0.844, +1.377] (6+/10- of 16)

## Snapshots (PN survival, arm - FROZEN)
- STALE_snap250k: +0.352 [+0.254, +0.445] (15+/1- of 16)
- STALE_snap500k: +0.354 [+0.275, +0.430] (16+/0- of 16)
- LP_snap250k: +0.133 [+0.033, +0.229] (11+/5- of 16)
- LP_snap500k: +0.059 [-0.051, +0.165] (10+/6- of 16)
- BOTH_snap250k: +0.290 [+0.200, +0.375] (14+/1- of 16)
- BOTH_snap500k: +0.194 [+0.086, +0.295] (14+/1- of 16)
- ERROR_snap250k: +0.231 [+0.130, +0.326] (13+/3- of 16)
- ERROR_snap500k: +0.177 [+0.081, +0.266] (14+/2- of 16)
- SHAM-LP_snap250k: -0.179 [-0.249, -0.116] (0+/15- of 16)
- SHAM-LP_snap500k: -0.146 [-0.224, -0.073] (2+/13- of 16)
