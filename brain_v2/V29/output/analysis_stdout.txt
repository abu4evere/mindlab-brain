# V2-9 analysis (frozen script)

**The study's YES (either gate passes the primary at 97.5%): True**

| arm | H survival | home (BARE, reflexes on) | A5s (reflexes off) | R2 (planner) |
|---|---|---|---|---|
| FROZEN | 0.249 | 0.986 | 0.824 | 1.000 |
| FREE | 0.698 | 0.996 | 0.818 | 1.000 |
| STRESS-D | 0.504 | 0.881 | 0.720 | 0.946 |
| STRESS-S | 0.516 | 0.986 | 0.844 | 1.000 |
| SHAM-D | 0.700 | 0.995 | 0.797 | 1.000 |
| SHAM-S | 0.672 | 0.994 | 0.809 | 1.000 |

## STRESS-D: primary no
- (a) H gain vs FROZEN: +0.255 [+0.118, +0.379] (14+/2- of 16, 97.5%)
- (b) home vs FROZEN: -0.105 [-0.268, -0.019] (3+/11- of 16, 97.5%)
- (c) A5s vs FROZEN: -0.104 [-0.239, -0.010] (5+/11- of 16, 97.5%); R2: -0.054 [-0.215, +0.000] (0+/1- of 16, 97.5%)
- timing (vs its yoked sham): False — home -0.114 [-0.241, -0.034] (0+/12- of 16, 95%); A5s -0.077 [-0.201, +0.015] (7+/8- of 16, 95%); R2 -0.054 [-0.161, +0.000] (0+/1- of 16, 95%); H -0.196 [-0.287, -0.115] (1+/15- of 16, 95%)

## STRESS-S: primary PASS
- (a) H gain vs FROZEN: +0.268 [+0.158, +0.363] (14+/2- of 16, 97.5%)
- (b) home vs FROZEN: +0.000 [-0.010, +0.009] (5+/4- of 16, 97.5%)
- (c) A5s vs FROZEN: +0.020 [-0.009, +0.047] (9+/2- of 16, 97.5%); R2: +0.000 [+0.000, +0.000] (0+/0- of 16, 97.5%)
- timing (vs its yoked sham): False — home -0.008 [-0.018, +0.001] (3+/6- of 16, 95%); A5s +0.035 [+0.010, +0.060] (11+/3- of 16, 95%); R2 +0.000 [+0.000, +0.000] (0+/0- of 16, 95%); H -0.156 [-0.205, -0.112] (0+/16- of 16, 95%)

## Secondaries
- STRESS-D − FREE in H: -0.194 [-0.285, -0.122] (0+/16- of 16, 95%); KL − FREE's: +0.823 [+0.646, +1.002] (16+/0- of 16, 95%)
- STRESS-S − FREE in H: -0.181 [-0.221, -0.141] (0+/16- of 16, 95%); KL − FREE's: +0.943 [+0.792, +1.104] (16+/0- of 16, 95%)
- FREE's home loss: home +0.010 [+0.003, +0.018] (9+/2- of 16, 95%); A5s -0.006 [-0.048, +0.031] (7+/6- of 16, 95%); R2 +0.000 [+0.000, +0.000] (0+/0- of 16, 95%)
- arm − FROZEN in H: FREE +0.449 [+0.367, +0.526] (16+/0- of 16, 95%); STRESS-D +0.255 [+0.135, +0.366] (14+/2- of 16, 95%); STRESS-S +0.268 [+0.173, +0.353] (14+/2- of 16, 95%); SHAM-D +0.451 [+0.358, +0.541] (16+/0- of 16, 95%); SHAM-S +0.424 [+0.330, +0.510] (15+/0- of 16, 95%)
- KL(BEST || arm), mean: FREE 0.8699, STRESS-D 1.6925, STRESS-S 1.8132, SHAM-D 0.9857, SHAM-S 0.9146
- dose (mean multiplier per run): FREE 1.000 [1.000, 1.000], STRESS-D 0.987 [0.971, 1.005], STRESS-S 0.982 [0.952, 1.019], SHAM-D 0.987 [0.971, 1.005], SHAM-S 0.982 [0.952, 1.019]
- SHAM's multiplier vs its own stress, mean correlation: SHAM-D -0.003, SHAM-S +0.003
- share of the dose in the high-drive half of segments: FREE 0.500, STRESS-D 0.731, STRESS-S 0.633, SHAM-D 0.499, SHAM-S 0.500
- snap250k in H vs FROZEN: FREE +0.424 [+0.319, +0.511] (15+/1- of 16, 95%); STRESS-D +0.344 [+0.227, +0.449] (14+/2- of 16, 95%); STRESS-S +0.372 [+0.291, +0.449] (16+/0- of 16, 95%); SHAM-D +0.396 [+0.303, +0.483] (16+/0- of 16, 95%); SHAM-S +0.414 [+0.291, +0.524] (14+/2- of 16, 95%)
- snap500k in H vs FROZEN: FREE +0.466 [+0.368, +0.556] (16+/0- of 16, 95%); STRESS-D +0.254 [+0.142, +0.352] (13+/3- of 16, 95%); STRESS-S +0.290 [+0.199, +0.371] (14+/2- of 16, 95%); SHAM-D +0.431 [+0.344, +0.511] (16+/0- of 16, 95%); SHAM-S +0.476 [+0.389, +0.559] (16+/0- of 16, 95%)
