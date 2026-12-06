# V2-10 analysis (frozen script)

**PRIMARY: home survival REPLAY-IS − FREE +0.105 [+0.013, +0.223] (n 8); REPLAY-IS − BEST -0.880 [-0.970, -0.765] (n 8) -> no keep**

- Content, REPLAY-IS − CRAFTER-REPLAY: +0.100 [+0.015, +0.208] (n 8) -> memories matter True
- Priority rule, FREE − REPLAY-IS sleep share at 250k: +0.492 [+0.322, +0.628] (n 8) -> V2-10's line

## Mind Lab at 250k (means over seeds)
| brain | home | A5s | R2 | n |
|---|---|---|---|---|
| BEST | 0.990 | 0.818 | 1.000 | 8 |
| FREE | 0.005 | 0.003 | 0.938 | 8 |
| REPLAY-IS | 0.110 | 0.060 | 0.861 | 8 |
| CRAFTER-REPLAY | 0.010 | 0.000 | 0.795 | 8 |
| CRITIC-REPLAY | 0.003 | 0.000 | 0.514 | 8 |

- CRITIC-REPLAY - FREE: home -0.003 [-0.010, +0.005] (n 8); A5s -0.003 [-0.007, +0.000] (n 8); R2 -0.424 [-0.753, -0.090] (n 8)
- CRITIC-REPLAY - REPLAY-IS: home -0.107 [-0.225, -0.018] (n 8); A5s -0.060 [-0.140, -0.003] (n 8); R2 -0.347 [-0.667, -0.010] (n 8)
- CRAFTER-REPLAY - FREE: home +0.005 [-0.005, +0.018] (n 8); A5s -0.003 [-0.007, +0.000] (n 8); R2 -0.142 [-0.240, -0.052] (n 8)
- FREE - BEST: home -0.985 [-0.995, -0.972] (n 8); A5s -0.815 [-0.833, -0.795] (n 8); R2 -0.062 [-0.118, -0.014] (n 8)
- REPLAY-IS - BEST: home -0.880 [-0.970, -0.765] (n 8); A5s -0.757 [-0.827, -0.665] (n 8); R2 -0.139 [-0.264, -0.028] (n 8)
- CRAFTER-REPLAY - BEST: home -0.980 [-0.992, -0.965] (n 8); A5s -0.818 [-0.835, -0.798] (n 8); R2 -0.205 [-0.295, -0.139] (n 8)
- CRITIC-REPLAY - BEST: home -0.988 [-0.995, -0.982] (n 8); A5s -0.818 [-0.835, -0.798] (n 8); R2 -0.486 [-0.823, -0.149] (n 8)

## Crafter (frozen checkpoint evals, 200 lives each)
- BEST (0k): reachable 9.02%, 22 1.51%
- FREE_50k: reachable 8.27%, 22 1.42%; − BEST -0.745 [-1.758, +0.040] (8.273 vs 9.017)
- FREE_150k: reachable 5.52%, 22 1.01%; − BEST -3.493 [-4.762, -2.424] (5.524 vs 9.017)
- FREE_250k: reachable 5.31%, 22 0.99%; − BEST -3.703 [-5.153, -2.401] (5.315 vs 9.017)
- REPLAY-IS_50k: reachable 9.40%, 22 1.53%; − BEST +0.381 [-0.335, +1.030] (9.398 vs 9.017); − FREE +1.126 [+0.322, +1.890] (9.398 vs 8.273)
- REPLAY-IS_150k: reachable 9.12%, 22 1.48%; − BEST +0.106 [-1.360, +1.141] (9.124 vs 9.017); − FREE +3.600 [+1.845, +5.280] (9.124 vs 5.524)
- REPLAY-IS_250k: reachable 9.07%, 22 1.48%; − BEST +0.054 [-1.400, +1.155] (9.071 vs 9.017); − FREE +3.756 [+2.120, +5.181] (9.071 vs 5.315)
- CRAFTER-REPLAY_50k: reachable 8.58%, 22 1.45%; − BEST -0.441 [-1.692, +0.569] (8.576 vs 9.017); − FREE +0.303 [-0.501, +0.971] (8.576 vs 8.273)
- CRAFTER-REPLAY_150k: reachable 6.00%, 22 1.05%; − BEST -3.017 [-4.257, -1.935] (6.000 vs 9.017); − FREE +0.476 [-0.911, +1.662] (6.000 vs 5.524)
- CRAFTER-REPLAY_250k: reachable 7.20%, 22 1.21%; − BEST -1.815 [-2.852, -0.845] (7.203 vs 9.017); − FREE +1.888 [+0.895, +2.913] (7.203 vs 5.315)
- CRITIC-REPLAY_50k: reachable 9.68%, 22 1.51%; − BEST +0.663 [+0.140, +1.158] (9.680 vs 9.017); − FREE +1.408 [+0.742, +2.088] (9.680 vs 8.273)
- CRITIC-REPLAY_150k: reachable 10.08%, 22 1.54%; − BEST +1.058 [+0.499, +1.623] (10.076 vs 9.017); − FREE +4.551 [+3.583, +5.984] (10.076 vs 5.524)
- CRITIC-REPLAY_250k: reachable 9.55%, 22 1.45%; − BEST +0.534 [-0.202, +1.279] (9.552 vs 9.017); − FREE +4.237 [+2.689, +5.718] (9.552 vs 5.315)

## Behaviour in the evals (sleep share, cells visited, share of lives that drank)
- BEST_0k: sleep 0.083, cells 59.9, drink 0.873
- FREE_50k: sleep 0.246, cells 46.1, drink 0.756
- FREE_150k: sleep 0.752, cells 12.6, drink 0.251
- FREE_250k: sleep 0.748, cells 11.9, drink 0.219
- REPLAY-IS_50k: sleep 0.123, cells 54.9, drink 0.789
- REPLAY-IS_150k: sleep 0.275, cells 41.5, drink 0.570
- REPLAY-IS_250k: sleep 0.256, cells 42.4, drink 0.605
- CRAFTER-REPLAY_50k: sleep 0.304, cells 47.8, drink 0.680
- CRAFTER-REPLAY_150k: sleep 0.662, cells 15.6, drink 0.258
- CRAFTER-REPLAY_250k: sleep 0.530, cells 17.5, drink 0.360
- CRITIC-REPLAY_50k: sleep 0.153, cells 49.5, drink 0.714
- CRITIC-REPLAY_150k: sleep 0.037, cells 44.2, drink 0.504
- CRITIC-REPLAY_250k: sleep 0.015, cells 40.9, drink 0.497

## Learning logs (drift at 250k; replay diagnostics)
- FREE: drift 0.990 (n 8); rho n/a, clipped n/a, ESS n/a, cos n/a
- REPLAY-IS: drift 2.094 (n 8); rho 0.649, clipped 0.262, ESS 0.704, cos -0.215
- CRAFTER-REPLAY: drift 1.567 (n 8); rho 0.930, clipped 0.460, ESS 0.957, cos -0.019
- CRITIC-REPLAY: drift 3.342 (n 8); rho 0.567, clipped 0.263, ESS 0.607, cos -0.222
- KL(BEST‖FREE) on the bank: 50k 1.034, 150k 3.271, 250k 3.115
- KL(BEST‖REPLAY-IS) on the bank: 50k 0.346, 150k 2.422, 250k 3.272
- KL(BEST‖CRAFTER-REPLAY) on the bank: 50k 1.739, 150k 2.510, 250k 1.369
- KL(BEST‖CRITIC-REPLAY) on the bank: 50k 0.436, 150k 6.327, 250k 10.906

## The Bob Profile (means)
| brain | L2 | R2 | R5d | M2 | M2e | G2 | A2 | A5s | overall |
|---|---|---|---|---|---|---|---|---|---|
| BEST | 0.981 | 1.000 | 0.688 | 1.000 | 0.445 | 0.993 | 1.000 | 0.818 | 0.865 |
| FREE | 0.112 | 0.941 | 0.453 | 1.000 | 0.113 | 0.913 | 0.973 | 0.003 | 0.564 |
| REPLAY-IS | 0.203 | 0.858 | 0.562 | 0.695 | 0.152 | 0.999 | 0.920 | 0.060 | 0.556 |
| CRAFTER-REPLAY | 0.099 | 0.781 | 0.266 | 1.000 | 0.113 | 0.930 | 0.920 | 0.000 | 0.514 |
| CRITIC-REPLAY | 0.071 | 0.500 | 0.438 | 0.432 | 0.345 | 1.140 | 0.429 | 0.000 | 0.419 |
