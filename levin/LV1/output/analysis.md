# LV1 analysis (frozen script)

## What each agent does (means over seeds)

| agent | column | what we put in | BROKEN | sham | undisturbed | BLOCK | R2 | R5d | BARE | signature | no attempt |
|---|---|---|---|---|---|---|---|---|---|---|---|
| BEST | body | body + planner + 4M-step childhood (reward, parent, bump lessons) | 0.180 | 0.920 | 0.980 | 1.000 | 1.000 | 1.000 | 0.986 | 0.000 | 0.180 |
| BEST | planner | body + planner + 4M-step childhood (reward, parent, bump lessons) | 0.311 | 0.902 | 0.980 | 0.943 | 1.000 | 0.688 | 0.824 | 0.003 | 0.227 |
| NAIVE | body | body + planner, random weights, no training | 0.180 | 0.920 | 0.980 | 1.000 | 1.000 | 1.000 | 0.040 | 0.000 | 0.180 |
| NAIVE | planner | body + planner, random weights, no training | 0.031 | 0.048 | 0.047 | 0.040 | 0.010 | 0.000 | 0.000 | 0.005 | 0.480 |
| BEST-NOPLAN | body | BEST's weights, planner reduced to 1 round | 0.180 | 0.920 | 0.980 | 1.000 | 1.000 | 1.000 | 0.416 | 0.000 | 0.180 |
| BEST-NOPLAN | planner | BEST's weights, planner reduced to 1 round | 0.012 | 0.030 | 0.027 | 0.025 | 0.010 | 0.000 | 0.000 | 0.007 | 0.414 |
| NAIVE-NOPLAN | body | random weights, planner reduced to 1 round | 0.180 | 0.920 | 0.980 | 1.000 | 1.000 | 1.000 | 0.041 | 0.000 | 0.180 |
| NAIVE-NOPLAN | planner | random weights, planner reduced to 1 round | 0.005 | 0.016 | 0.013 | 0.027 | 0.002 | 0.000 | 0.000 | 0.000 | 0.488 |
| RAND | body | body only, random moves | 0.180 | 0.920 | 0.980 | 1.000 | 1.000 | 1.000 | 0.100 | 0.000 | 0.180 |
| RAND | planner | body only, random moves | 0.012 | 0.018 | 0.015 | 0.015 | 0.000 | 0.008 | 0.000 | 0.003 | 0.537 |
| SCRIPT | planner | written rules for every move (W3's forager) | 0.180 | 0.920 | 0.980 | 1.000 | 1.000 | 1.000 | 0.940 | 0.000 | 0.180 |

## Prediction 1: workarounds vs random moves
- **planner:** BEST-RAND BROKEN +0.299 [+0.277, +0.323] (16+/0- of 16); BEST BROKEN disturbed-sham -0.591 [-0.611, -0.569] (0+/16- of 16); BEST-RAND BLOCK +0.928 [+0.912, +0.940] (16+/0- of 16); BEST BLOCK disturbed-sham -0.028 [-0.034, -0.020] (0+/14- of 16); NAIVE-RAND BROKEN +0.019 [-0.003, +0.044] (5+/3- of 16); NAIVE BROKEN disturbed-sham -0.017 [-0.034, -0.002] (1+/5- of 16); NAIVE-RAND BLOCK +0.025 [+0.004, +0.049] (8+/2- of 16); NAIVE BLOCK disturbed-sham -0.004 [-0.014, +0.005] (3+/4- of 16)
- **body:** BEST-RAND BROKEN +0.000 [+0.000, +0.000] (0+/0- of 16); BEST BROKEN disturbed-sham -0.740 [-0.740, -0.740] (0+/16- of 16); BEST-RAND BLOCK +0.000 [+0.000, +0.000] (0+/0- of 16); BEST BLOCK disturbed-sham +0.020 [+0.020, +0.020] (16+/0- of 16); NAIVE-RAND BROKEN +0.000 [+0.000, +0.000] (0+/0- of 16); NAIVE BROKEN disturbed-sham -0.740 [-0.740, -0.740] (0+/16- of 16); NAIVE-RAND BLOCK +0.000 [+0.000, +0.000] (0+/0- of 16); NAIVE BLOCK disturbed-sham +0.020 [+0.020, +0.020] (16+/0- of 16)

## The planning loop (full vs one round)
- **planner:** NAIVE-NAIVE-NOPLAN BROKEN +0.026 [+0.005, +0.050] (7+/2- of 16); NAIVE-NAIVE-NOPLAN BLOCK +0.014 [-0.008, +0.035] (7+/5- of 16); NAIVE-NAIVE-NOPLAN R2 +0.009 [+0.000, +0.017] (5+/1- of 16); NAIVE-NAIVE-NOPLAN R5d +0.000 [+0.000, +0.000] (0+/0- of 16); BEST-BEST-NOPLAN BROKEN +0.300 [+0.277, +0.325] (16+/0- of 16); BEST-BEST-NOPLAN BLOCK +0.918 [+0.904, +0.931] (16+/0- of 16); BEST-BEST-NOPLAN R2 +0.990 [+0.983, +0.997] (16+/0- of 16); BEST-BEST-NOPLAN R5d +0.688 [+0.633, +0.742] (16+/0- of 16)
- **body:** NAIVE-NAIVE-NOPLAN BROKEN +0.000 [+0.000, +0.000] (0+/0- of 16); NAIVE-NAIVE-NOPLAN BLOCK +0.000 [+0.000, +0.000] (0+/0- of 16); NAIVE-NAIVE-NOPLAN R2 +0.000 [+0.000, +0.000] (0+/0- of 16); NAIVE-NAIVE-NOPLAN R5d +0.000 [+0.000, +0.000] (0+/0- of 16); BEST-BEST-NOPLAN BROKEN +0.000 [+0.000, +0.000] (0+/0- of 16); BEST-BEST-NOPLAN BLOCK +0.000 [+0.000, +0.000] (0+/0- of 16); BEST-BEST-NOPLAN R2 +0.000 [+0.000, +0.000] (0+/0- of 16); BEST-BEST-NOPLAN R5d +0.000 [+0.000, +0.000] (0+/0- of 16)

## The signature (move away after the failure, then reach the food) vs RAND
- **planner:** BEST-RAND +0.001 [-0.006, +0.006] (2+/1- of 16); NAIVE-RAND +0.002 [-0.006, +0.011] (2+/1- of 16); BEST-NOPLAN-RAND +0.004 [-0.005, +0.013] (3+/1- of 16); NAIVE-NOPLAN-RAND -0.003 [-0.008, +0.000] (0+/1- of 16)
- **body:** BEST-RAND +0.000 [+0.000, +0.000] (0+/0- of 16); NAIVE-RAND +0.000 [+0.000, +0.000] (0+/0- of 16); BEST-NOPLAN-RAND +0.000 [+0.000, +0.000] (0+/0- of 16); NAIVE-NOPLAN-RAND +0.000 [+0.000, +0.000] (0+/0- of 16)

## Prediction 2: competence before training (NAIVE - RAND)
- **planner:** R2 +0.010 [+0.003, +0.019] (5+/0- of 16); R5d -0.008 [-0.023, +0.000] (0+/1- of 16); BLOCK +0.025 [+0.004, +0.049] (8+/2- of 16); BROKEN +0.019 [-0.003, +0.044] (5+/3- of 16); BARE +0.000 [+0.000, +0.000] (0+/0- of 16)
- **body:** R2 +0.000 [+0.000, +0.000] (0+/0- of 16); R5d +0.000 [+0.000, +0.000] (0+/0- of 16); BLOCK +0.000 [+0.000, +0.000] (0+/0- of 16); BROKEN +0.000 [+0.000, +0.000] (0+/0- of 16); BARE -0.060 [-0.084, -0.031] (3+/13- of 16)

## Details (planner column)
- BEST: p(broken direction) at the break 0.7489702439812373, attempts per walk 10.7675
- NAIVE: p(broken direction) at the break 0.1995282235970621, attempts per walk 1.1754385964912282
- BEST-NOPLAN: p(broken direction) at the break 0.30195657186256175, attempts per walk 2.800786369593709
- NAIVE-NOPLAN: p(broken direction) at the break 0.2008899813582308, attempts per walk 1.0269179004037685
