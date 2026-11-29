# V2-4 analysis (frozen script)

**Answer, conclusion 1 (SLEEP or SLEEP-TAG keeps learning without losing, 97.5%): NO**

Conclusion 2 (protects without blocking, descriptive): no. The tags matter: no.

| arm | B survival | B lifespan | home survival | Bob Profile mean |
|---|---|---|---|---|
| FROZEN | 0.670 | 2408 | 0.859 | 0.562 |
| FREE | 0.709 | 2432 | 0.843 | 0.523 |
| SLOW | 0.696 | 2405 | 0.861 | 0.558 |
| SLEEP | 0.661 | 2373 | 0.846 | 0.561 |
| SLEEP-TAG | 0.666 | 2397 | 0.854 | 0.563 |
| SHAM-TAG | 0.661 | 2352 | 0.839 | 0.558 |
| NOISE20 | — | — | 0.844 | 0.549 |
| NOISE76 | — | — | 0.555 | 0.427 |

## Primary (97.5%)
- **SLEEP: conclusion 1 False, conclusion 2 False** — B − FROZEN -0.009 [-0.043, +0.024] (8+/7- of 16, 97.5%); B − FREE -0.048 [-0.135, +0.032] (6+/9- of 16, 97.5%); home − FROZEN -0.012 [-0.036, +0.014] (3+/10- of 16, 97.5%); Bob Profile worse beyond margin ['M2e', 'G2'] (lower ends: L2 -0.021, R2 -0.035, R5d +0.000, M2 -0.017, M2e -0.064, G2 -0.056, A2 -0.013, A5s -0.016)
- **SLEEP-TAG: conclusion 1 False, conclusion 2 False** — B − FROZEN -0.004 [-0.046, +0.030] (8+/5- of 16, 97.5%); B − FREE -0.043 [-0.144, +0.046] (7+/8- of 16, 97.5%); home − FROZEN -0.005 [-0.028, +0.019] (5+/8- of 16, 97.5%); Bob Profile worse beyond margin [] (lower ends: L2 -0.027, R2 -0.035, R5d -0.047, M2 -0.014, M2e -0.040, G2 -0.026, A2 -0.031, A5s +0.001)
- SHAM-TAG (secondary, 95%): conclusion 1 parts False, 2 False — B − FROZEN -0.009 [-0.039, +0.020] (6+/8- of 16); B − FREE -0.048 [-0.133, +0.032] (7+/9- of 16); home -0.020 [-0.046, +0.006] (5+/9- of 16); worse []

## Do the tags matter (95%)
- SLEEP-TAG − SLEEP: Bob Profile mean +0.002 [-0.005, +0.009] (10+/6- of 16); home +0.007 [-0.009, +0.025] (6+/6- of 16); B +0.005 [-0.039, +0.044] (7+/6- of 16)
- SLEEP-TAG − SHAM-TAG: Bob Profile mean +0.006 [-0.004, +0.016] (9+/7- of 16); home +0.015 [-0.013, +0.043] (9+/7- of 16); B +0.005 [-0.027, +0.038] (9+/6- of 16)

## Against SLOW (V2-3's dominance rule) and FREE
- SLEEP: beats SLOW False — B -0.035 [-0.086, +0.017] (6+/9- of 16); home -0.015 [-0.042, +0.011] (5+/9- of 16); Bob Profile mean +0.003 [-0.011, +0.015] (11+/5- of 16)
- SLEEP-TAG: beats SLOW False — B -0.030 [-0.106, +0.031] (7+/9- of 16); home -0.008 [-0.035, +0.017] (7+/5- of 16); Bob Profile mean +0.005 [-0.006, +0.016] (11+/5- of 16)
- SHAM-TAG: beats SLOW False — B -0.035 [-0.105, +0.026] (6+/7- of 16); home -0.023 [-0.060, +0.011] (5+/10- of 16); Bob Profile mean -0.001 [-0.014, +0.012] (8+/8- of 16)
- SLEEP − FREE: B -0.048 [-0.121, +0.022] (6+/9- of 16); home +0.004 [-0.044, +0.051] (8+/6- of 16); Bob Profile mean +0.038 [+0.010, +0.067] (11+/5- of 16)
- SLEEP-TAG − FREE: B -0.043 [-0.130, +0.036] (7+/8- of 16); home +0.011 [-0.035, +0.057] (9+/7- of 16); Bob Profile mean +0.040 [+0.017, +0.067] (12+/4- of 16)
- SHAM-TAG − FREE: B -0.048 [-0.133, +0.032] (7+/9- of 16); home -0.004 [-0.064, +0.053] (9+/6- of 16); Bob Profile mean +0.034 [+0.006, +0.065] (11+/5- of 16)

## Secondaries
R2 and A5s, arm − RMS:
- FREE: R2 -0.087 [-0.137, -0.040] (3+/11- of 16); A5s -0.118 [-0.181, -0.057] (2+/14- of 16)
- SLOW: R2 -0.090 [-0.120, -0.062] (0+/14- of 16); A5s -0.048 [-0.087, -0.009] (4+/10- of 16)
- SLEEP: R2 -0.003 [-0.030, +0.021] (7+/8- of 16); A5s +0.014 [-0.014, +0.043] (8+/6- of 16)
- SLEEP-TAG: R2 -0.007 [-0.031, +0.016] (6+/7- of 16); A5s +0.028 [+0.004, +0.053] (9+/4- of 16)
- SHAM-TAG: R2 -0.005 [-0.031, +0.019] (7+/6- of 16); A5s -0.005 [-0.031, +0.022] (8+/8- of 16)
- NOISE20: R2 +0.000 [-0.030, +0.030] (5+/7- of 16); A5s -0.011 [-0.039, +0.018] (6+/9- of 16)
- NOISE76: R2 -0.097 [-0.158, -0.036] (5+/10- of 16); A5s -0.174 [-0.237, -0.110] (1+/14- of 16)
NOISE: NOISE20 costs R2 or A5s beyond −0.05: False
- NOISE20: Bob Profile mean − RMS -0.013 [-0.023, -0.003] (5+/11- of 16); home − FROZEN -0.015 [-0.047, +0.016] (4+/11- of 16); worse beyond margin ['R5d', 'M2e', 'A2']
- NOISE76: Bob Profile mean − RMS -0.135 [-0.197, -0.083] (1+/15- of 16); home − FROZEN -0.304 [-0.453, -0.166] (0+/15- of 16); worse beyond margin ['L2', 'R2', 'R5d', 'M2', 'M2e', 'G2', 'A2', 'A5s']
B lifespan, arm − FROZEN:
- FREE: +23.244 [-122.276, +164.338] (9+/7- of 16)
- SLOW: -3.573 [-100.354, +91.182] (9+/7- of 16)
- SLEEP: -35.576 [-87.295, +20.490] (4+/12- of 16)
- SLEEP-TAG: -11.559 [-105.880, +76.043] (10+/6- of 16)
- SHAM-TAG: -56.917 [-144.474, +24.659] (5+/11- of 16)
Snapshot snap250k:
- FREE: B +0.039 [-0.004, +0.086] (9+/4- of 16); home +0.017 [-0.015, +0.051] (10+/5- of 16)
- SLOW: B +0.005 [-0.030, +0.041] (7+/9- of 16); home -0.001 [-0.035, +0.034] (6+/7- of 16)
- SLEEP: B -0.004 [-0.060, +0.044] (10+/5- of 16); home +0.001 [-0.031, +0.033] (8+/6- of 16)
- SLEEP-TAG: B +0.019 [-0.007, +0.045] (8+/7- of 16); home +0.009 [-0.014, +0.034] (5+/6- of 16)
- SHAM-TAG: B -0.006 [-0.041, +0.026] (8+/7- of 16); home -0.016 [-0.046, +0.015] (6+/8- of 16)
Snapshot snap500k:
- FREE: B +0.059 [+0.017, +0.101] (10+/3- of 16); home -0.006 [-0.041, +0.028] (7+/5- of 16)
- SLOW: B +0.046 [+0.014, +0.080] (11+/3- of 16); home -0.004 [-0.037, +0.026] (7+/8- of 16)
- SLEEP: B +0.014 [-0.016, +0.049] (8+/7- of 16); home +0.001 [-0.029, +0.034] (7+/6- of 16)
- SLEEP-TAG: B +0.012 [-0.025, +0.050] (6+/8- of 16); home +0.000 [-0.026, +0.026] (8+/8- of 16)
- SHAM-TAG: B +0.016 [-0.018, +0.052] (9+/6- of 16); home +0.006 [-0.018, +0.031] (8+/7- of 16)
Retention KL(pi_old || pi_now) on 2,000 independent home states (mean over seeds): FREE 0.5640, FREE_snap250k 0.3118, FREE_snap500k 0.3352, FROZEN -0.0000, SHAM-TAG 0.0076, SHAM-TAG_snap250k 0.0607, SHAM-TAG_snap500k 0.0383, SLEEP 0.0080, SLEEP-TAG 0.0073, SLEEP-TAG_snap250k 0.0221, SLEEP-TAG_snap500k 0.0361, SLEEP_snap250k 0.0518, SLEEP_snap500k 0.0270, SLOW 0.3058, SLOW_snap250k 0.2306, SLOW_snap500k 0.2692
- SLOW − FREE: -0.258 [-0.356, -0.158] (2+/14- of 16)
- SLEEP − FREE: -0.556 [-0.711, -0.426] (0+/16- of 16)
- SLEEP-TAG − FREE: -0.557 [-0.713, -0.426] (0+/16- of 16)
- SHAM-TAG − FREE: -0.556 [-0.711, -0.426] (0+/16- of 16)
Weight drift from RMS at 1M: FREE 0.761, SLOW 0.202, SLEEP 0.290, SLEEP-TAG 0.295, SHAM-TAG 0.288
Compute: FREE seconds_mean 12330; SLOW seconds_mean 11953; SLEEP seconds_mean 10183, updates_B 15727, consolidation_paid 15727, owed_at_end 0, payments 3043; SLEEP-TAG seconds_mean 9811, updates_B 15726, consolidation_paid 15726, owed_at_end 0, payments 3028; SHAM-TAG seconds_mean 9630, updates_B 15726, consolidation_paid 15726, owed_at_end 0, payments 3038
Consolidation: SLEEP payments 4.869e+04, at_sleep 4.202e+04, at_end 6672, capped 0, max_owed 48, gnorm_mean 247.7, kl_mean 0.01311, kl_last_10pct 0.01253; SLEEP-TAG payments 4.844e+04, at_sleep 4.18e+04, at_end 6638, capped 0, max_owed 48, gnorm_mean 282, kl_mean 0.01471, kl_last_10pct 0.01422; SHAM-TAG payments 4.86e+04, at_sleep 4.192e+04, at_end 6683, capped 0, max_owed 48, gnorm_mean 250.1, kl_mean 0.01317, kl_last_10pct 0.01271
Notebook: hard share min 0.250; R2-like share mean 0.000; effective sample fraction (tagged) 0.656; top-10% surprise make-up {'meal': 0.1, 'override': 0.432, 'lowE': 0.139, 'r2': 0.0, 'danger': 0.153}; danger footnote {'meal': 0.02, 'override': 0.662, 'lowE': 0.31, 'r2': 0.0, 'danger': 0.358}; same notebook for every arm True
