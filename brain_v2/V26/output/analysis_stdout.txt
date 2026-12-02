# V2-6 analysis (frozen script analyse_v26.py)

## CW2 test lands 990001-050 (the decisions)

| arm | flash meals / 1,000 steps | survival | lifespan | all meals / 1,000 | flashes seen | eaten | toward flash |
|---|---|---|---|---|---|---|---|
| SIGNAL | 1.676 | 0.826 | 2638 | 37.77 | 0.523 | 0.275 | 0.444 |
| SHAM | 1.680 | 0.814 | 2603 | 37.63 | 0.510 | 0.278 | 0.441 |
| NO-SIGNAL | 1.591 | 0.796 | 2539 | 37.42 | 0.502 | 0.274 | 0.439 |
| FOODMARK | 1.828 | 0.816 | 2596 | 38.16 | 0.520 | 0.298 | 0.438 |
| SIGNAL-OFF | 1.673 | 0.845 | 2651 | 38.05 | 0.513 | 0.275 | 0.443 |

- **Primary** SIGNAL - NO-SIGNAL (flash meals / 1,000): +0.085 [+0.013, +0.156] (10+/6- of 16)
- SIGNAL - SHAM: -0.004 [-0.121, +0.114] (7+/9- of 16)
- SIGNAL - SIGNAL-OFF: +0.002 [-0.071, +0.076] (9+/7- of 16)
- **Test works** FOODMARK - NO-SIGNAL: +0.237 [+0.119, +0.363] (14+/2- of 16)
- Verdict: **primary gain only (not all three)** (primary gain True, learned False, test works True)
- Toward the marked cell: SIGNAL 0.444, SHAM 0.424; difference +0.020 [+0.016, +0.025] (16+/0- of 16)
- Survival SIGNAL - NO-SIGNAL +0.030 [-0.012, +0.073] (10+/6- of 16); FOODMARK - NO-SIGNAL +0.020 [-0.029, +0.066] (9+/5- of 16); lifespan SIGNAL - NO-SIGNAL +98.847 [-4.888, +202.363] (10+/6- of 16)
- All meals / 1,000, SIGNAL - NO-SIGNAL: +0.344 [-0.303, +0.994] (8+/8- of 16)
- Inside the brain (exploratory), SIGNAL, signal on - off: planner value at the marked cell -0.059 [-0.141, +0.013] (7+/9- of 16); critic value at Bob's cell -0.010 [-0.019, -0.002] (5+/11- of 16)

## unseen lands 995001-050 (beside)

| arm | flash meals / 1,000 steps | survival | lifespan | all meals / 1,000 | flashes seen | eaten | toward flash |
|---|---|---|---|---|---|---|---|
| SIGNAL | 1.698 | 0.796 | 2566 | 37.15 | 0.517 | 0.282 | 0.439 |
| SHAM | 1.578 | 0.762 | 2467 | 36.47 | 0.492 | 0.267 | 0.439 |
| NO-SIGNAL | 1.623 | 0.751 | 2452 | 36.76 | 0.491 | 0.275 | 0.437 |
| FOODMARK | 1.904 | 0.804 | 2572 | 37.04 | 0.517 | 0.308 | 0.434 |
| SIGNAL-OFF | 1.654 | 0.794 | 2519 | 37.07 | 0.506 | 0.277 | 0.439 |

- **Primary** SIGNAL - NO-SIGNAL (flash meals / 1,000): +0.075 [-0.010, +0.170] (9+/7- of 16)
- SIGNAL - SHAM: +0.120 [+0.053, +0.184] (14+/2- of 16)
- SIGNAL - SIGNAL-OFF: +0.045 [-0.030, +0.122] (10+/6- of 16)
- **Test works** FOODMARK - NO-SIGNAL: +0.281 [+0.191, +0.366] (15+/1- of 16)
- Verdict: **not learned** (primary gain False, learned False, test works True)
- Toward the marked cell: SIGNAL 0.439, SHAM 0.422; difference +0.017 [+0.011, +0.023] (14+/2- of 16)
- Survival SIGNAL - NO-SIGNAL +0.045 [+0.000, +0.086] (10+/3- of 16); FOODMARK - NO-SIGNAL +0.053 [-0.007, +0.110] (9+/6- of 16); lifespan SIGNAL - NO-SIGNAL +113.613 [+20.246, +195.799] (12+/4- of 16)
- All meals / 1,000, SIGNAL - NO-SIGNAL: +0.394 [-0.343, +1.204] (9+/7- of 16)
- Inside the brain (exploratory), SIGNAL, signal on - off: planner value at the marked cell -0.062 [-0.146, +0.011] (7+/9- of 16); critic value at Bob's cell -0.010 [-0.020, -0.002] (5+/11- of 16)

## Snapshots (test lands; exploratory beside the 1M reading)

| copy | SIGNAL - NO-SIGNAL | SIGNAL - SHAM | SIGNAL - SIGNAL-OFF | FOODMARK - NO-SIGNAL |
|---|---|---|---|---|
| 250k | +0.043 [-0.075, +0.163] (10+/6- of 16) | -0.008 [-0.123, +0.112] (8+/8- of 16) | -0.021 [-0.091, +0.051] (6+/10- of 16) | +0.283 [+0.160, +0.418] (14+/2- of 16) |
| 500k | -0.010 [-0.102, +0.085] (8+/8- of 16) | +0.050 [-0.054, +0.161] (9+/7- of 16) | -0.036 [-0.103, +0.035] (5+/11- of 16) | +0.298 [+0.206, +0.385] (15+/1- of 16) |
| end | +0.085 [+0.013, +0.156] (10+/6- of 16) | -0.004 [-0.121, +0.114] (7+/9- of 16) | +0.002 [-0.071, +0.076] (9+/7- of 16) | +0.237 [+0.119, +0.363] (14+/2- of 16) |

## Training (flash meals per 1,000 training steps; new-weight norm), mean over seeds per 100k

| k steps | SIGNAL | SHAM | NO-SIGNAL | FOODMARK |
|---|---|---|---|---|
| 100 | 2.01 (0.06) | 2.05 (0.06) | 2.05 (0.00) | 2.26 (0.00) |
| 200 | 1.99 (0.09) | 1.95 (0.08) | 2.01 (0.00) | 2.24 (0.00) |
| 300 | 1.93 (0.11) | 1.93 (0.10) | 2.00 (0.00) | 2.21 (0.00) |
| 400 | 1.89 (0.12) | 1.87 (0.11) | 1.91 (0.00) | 2.11 (0.00) |
| 500 | 1.92 (0.13) | 1.83 (0.12) | 1.96 (0.00) | 2.09 (0.00) |
| 600 | 1.90 (0.15) | 1.84 (0.13) | 1.90 (0.00) | 2.12 (0.00) |
| 700 | 1.86 (0.16) | 1.79 (0.14) | 1.88 (0.00) | 2.12 (0.00) |
| 800 | 1.80 (0.17) | 1.77 (0.15) | 1.86 (0.00) | 2.01 (0.00) |
| 900 | 1.81 (0.17) | 1.82 (0.16) | 1.78 (0.00) | 1.97 (0.00) |
| 1000 | 1.78 (0.18) | 1.75 (0.16) | 1.76 (0.00) | 1.96 (0.00) |
