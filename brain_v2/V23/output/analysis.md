# V2-3 analysis (frozen script)

**Answer (a protection passes both parts and beats SLOW): NO**

| arm | B survival | B lifespan | home survival | Bob Profile mean |
|---|---|---|---|---|
| FROZEN | 0.670 | 2408 | 0.859 | 0.562 |
| FREE | 0.709 | 2432 | 0.843 | 0.523 |
| SLOW | 0.696 | 2405 | 0.861 | 0.558 |
| ANCHOR | 0.683 | 2367 | 0.857 | 0.553 |
| REHEARSE | 0.718 | 2427 | 0.834 | 0.541 |
| REPLAY | 0.181 | 993 | 0.325 | 0.329 |

## Primary, per arm
- **FREE: both parts False** — (a) B gain +0.039 [-0.030, +0.113] (9+/7- of 16) passed False; (b) home survival -0.016 [-0.060, +0.031] (4+/9- of 16), Bob Profile worse beyond margin ['L2', 'R2', 'M2', 'M2e', 'G2', 'A5s'], passed False; (a) without seeds 1-2 +0.046 [-0.034, +0.126] (8+/6- of 14)
- **SLOW: both parts False** — (a) B gain +0.026 [-0.021, +0.077] (9+/7- of 16) passed False; (b) home survival +0.003 [-0.022, +0.030] (6+/6- of 16), Bob Profile worse beyond margin ['R2', 'G2', 'A5s'], passed False; (a) without seeds 1-2 +0.029 [-0.026, +0.087] (8+/6- of 14)
- **ANCHOR: both parts False** — (a) B gain +0.013 [-0.042, +0.069] (8+/6- of 16) passed False; (b) home survival -0.001 [-0.036, +0.036] (6+/9- of 16), Bob Profile worse beyond margin ['R2', 'M2e', 'G2', 'A5s'], passed False; (a) without seeds 1-2 +0.010 [-0.053, +0.074] (6+/6- of 14)
- **REHEARSE: both parts False** — (a) B gain +0.048 [-0.010, +0.106] (10+/6- of 16) passed False; (b) home survival -0.025 [-0.100, +0.039] (7+/8- of 16), Bob Profile worse beyond margin ['L2', 'R2', 'R5d', 'M2', 'M2e', 'G2', 'A5s'], passed False; (a) without seeds 1-2 +0.034 [-0.026, +0.101] (8+/6- of 14)
- **REPLAY: both parts False** — (a) B gain -0.489 [-0.594, -0.380] (0+/16- of 16) passed False; (b) home survival -0.534 [-0.669, -0.398] (0+/16- of 16), Bob Profile worse beyond margin ['L2', 'R2', 'R5d', 'M2', 'M2e', 'G2', 'A2', 'A5s'], passed False; (a) without seeds 1-2 -0.507 [-0.613, -0.400] (0+/14- of 14)

## Protections vs SLOW (dominance rule)
- ANCHOR: beats SLOW False — B -0.014 [-0.052, +0.021] (7+/6- of 16); home -0.004 [-0.024, +0.017] (5+/8- of 16); Bob Profile mean -0.006 [-0.023, +0.011] (6+/10- of 16)
- REHEARSE: beats SLOW False — B +0.021 [-0.039, +0.079] (9+/7- of 16); home -0.027 [-0.094, +0.024] (6+/9- of 16); Bob Profile mean -0.018 [-0.036, +0.002] (5+/11- of 16)
- REPLAY: beats SLOW False — B -0.515 [-0.621, -0.404] (0+/16- of 16); home -0.536 [-0.667, -0.405] (0+/16- of 16); Bob Profile mean -0.230 [-0.289, -0.174] (0+/16- of 16)

## Protections vs FREE
- ANCHOR: B -0.026 [-0.065, +0.010] (6+/9- of 16); home +0.015 [-0.020, +0.056] (6+/6- of 16); Bob Profile mean +0.029 [+0.012, +0.048] (12+/4- of 16)
- REHEARSE: B +0.009 [-0.068, +0.075] (8+/8- of 16); home -0.009 [-0.082, +0.050] (8+/8- of 16); Bob Profile mean +0.017 [-0.012, +0.044] (11+/5- of 16)
- REPLAY: B -0.528 [-0.625, -0.417] (0+/16- of 16); home -0.518 [-0.650, -0.384] (0+/16- of 16); Bob Profile mean -0.195 [-0.257, -0.135] (0+/16- of 16)

## Secondaries
B lifespan, arm - FROZEN:
- FREE: +23.244 [-120.319, +165.526] (9+/7- of 16)
- SLOW: -3.573 [-99.463, +89.853] (9+/7- of 16)
- ANCHOR: -41.256 [-164.526, +72.619] (9+/7- of 16)
- REHEARSE: +18.235 [-132.563, +159.534] (7+/9- of 16)
- REPLAY: -1415.025 [-1753.274, -1064.180] (1+/15- of 16)
Snapshot snap250k:
- FREE: B +0.039 [-0.004, +0.085] (9+/4- of 16); home +0.017 [-0.015, +0.051] (10+/5- of 16)
- SLOW: B +0.005 [-0.030, +0.041] (7+/9- of 16); home -0.001 [-0.035, +0.034] (6+/7- of 16)
- ANCHOR: B +0.049 [-0.014, +0.114] (9+/7- of 16); home +0.003 [-0.035, +0.040] (8+/6- of 16)
- REHEARSE: B +0.043 [-0.014, +0.099] (11+/5- of 16); home +0.014 [-0.020, +0.050] (7+/8- of 16)
- REPLAY: B -0.291 [-0.397, -0.184] (1+/14- of 16); home -0.281 [-0.416, -0.158] (0+/15- of 16)
Snapshot snap500k:
- FREE: B +0.059 [+0.017, +0.100] (10+/3- of 16); home -0.006 [-0.042, +0.028] (7+/5- of 16)
- SLOW: B +0.046 [+0.014, +0.079] (11+/3- of 16); home -0.004 [-0.037, +0.026] (7+/8- of 16)
- ANCHOR: B +0.030 [-0.026, +0.092] (7+/7- of 16); home +0.020 [-0.019, +0.064] (9+/6- of 16)
- REHEARSE: B +0.040 [-0.039, +0.119] (8+/6- of 16); home -0.008 [-0.059, +0.044] (7+/7- of 16)
- REPLAY: B -0.296 [-0.386, -0.211] (1+/15- of 16); home -0.292 [-0.394, -0.207] (0+/16- of 16)
Weight drift from RMS at 1M: FREE 0.761, SLOW 0.202, ANCHOR 0.596, REHEARSE 1.172, REPLAY 2.100
REHEARSE home steps (mean): 1085287
