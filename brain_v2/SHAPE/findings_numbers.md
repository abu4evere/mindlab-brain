# SHAPE-1 analysis (frozen script)

**Primary 1, lives in 2-4 dimensions: YES**; **Primary 2, lives untrained in another dimension: YES** (Holm on p_max: 0.0000, 0.0000)

| world | ORACLE | RANDOM | P1 native share [95%] | P2 transferred share [95%] |
|---|---|---|---|---|
| 2D | 1.000 | 0.000 | 0.964 [0.945, 0.980] | 0.966 [0.955, 0.976] |
| 3D | 1.000 | 0.340 | 0.996 [0.991, 1.000] | 0.981 [0.972, 0.989] |
| 4D | 1.000 | 0.840 | 0.867 [0.789, 0.938] | 0.914 [0.859, 0.961] |

## 6 x 6: mean brain share (raw survival), rows grown in, columns tested in

| grown \ tested | 1D | 2D | 3D | 4D | 5D | IRR |
|---|---|---|---|---|---|---|
| 1D | nan (0.00) | 0.04 (0.04) | -0.19 (0.21) | -3.30 (0.31) | -15.25 (0.35) | 0.01 (0.01) |
| 2D | nan (0.00) | 0.96 (0.96) | 0.98 (0.99) | 0.88 (0.98) | 0.44 (0.98) | 0.94 (0.94) |
| 3D | nan (0.00) | 0.98 (0.98) | 1.00 (1.00) | 0.95 (0.99) | 0.91 (1.00) | 0.97 (0.97) |
| 4D | nan (0.00) | 0.95 (0.95) | 0.98 (0.98) | 0.87 (0.98) | 0.47 (0.98) | 0.89 (0.89) |
| 5D | nan (0.00) | 0.83 (0.83) | 0.96 (0.97) | 0.87 (0.98) | 0.44 (0.98) | 0.72 (0.72) |
| IRR | nan (0.00) | 0.92 (0.92) | 0.88 (0.92) | 0.66 (0.94) | -0.56 (0.94) | 0.93 (0.93) |

## Secondaries
- transferred - native share, 2D: +0.002 [-0.018, +0.024]
- transferred - native share, 3D: -0.015 [-0.026, -0.006]
- transferred - native share, 4D: +0.047 [-0.043, +0.145]
- NO-PLAN - G share, 2D (seeds 1-8): -0.248 [-0.315, -0.190]
- NO-PLAN - G share, 5D (seeds 1-8): +0.500 [+0.188, +0.875]
- reflex share G_1D: steps 0.160, meals 0.155
- reflex share G_2D: steps 0.004, meals 0.004
- reflex share G_3D: steps 0.003, meals 0.001
- reflex share G_4D: steps 0.003, meals 0.002
- reflex share G_5D: steps 0.003, meals 0.002
- reflex share G_IRR: steps 0.009, meals 0.011
- reflex share NP_2D: steps 0.134, meals 0.095
- reflex share NP_5D: steps 0.012, meals 0.004
- reflex share oracle_1D: steps 0.237, meals 0.228
- reflex share random_1D: steps 0.004, meals 0.250
- reflex share oracle_2D: steps 0.031, meals 0.004
- reflex share random_2D: steps 0.110, meals 0.425
- reflex share oracle_3D: steps 0.003, meals 0.000
- reflex share random_3D: steps 0.188, meals 0.481
- reflex share oracle_4D: steps 0.000, meals 0.000
- reflex share random_4D: steps 0.187, meals 0.528
- reflex share oracle_5D: steps 0.000, meals 0.000
- reflex share random_5D: steps 0.172, meals 0.489
- reflex share oracle_IRR: steps 0.052, meals 0.008
- reflex share random_IRR: steps 0.059, meals 0.291
- ORACLE - RANDOM on the test lands, 1D: +0.000
- ORACLE - RANDOM on the test lands, 2D: +1.000
- ORACLE - RANDOM on the test lands, 3D: +0.660
- ORACLE - RANDOM on the test lands, 4D: +0.160
- ORACLE - RANDOM on the test lands, 5D: +0.040
- ORACLE - RANDOM on the test lands, IRR: +1.000

## Amendment A3 secondaries (added before any data)

- transferred - native share, 2D, bootstrap within each source world: +0.002 [-0.017, +0.024]
- transferred - native share, 3D, bootstrap within each source world: -0.015 [-0.026, -0.006]
- transferred - native share, 4D, bootstrap within each source world: +0.047 [-0.043, +0.141]
- NO-PLAN - G raw survival, 2D (seeds 1-8): -0.247 (NO-PLAN 0.728, G 0.975)
- NO-PLAN - G raw survival, 5D (seeds 1-8): +0.020 (NO-PLAN 0.998, G 0.978)

| grown \ tested | 1D | 2D | 3D | 4D | 5D | IRR |
|---|---|---|---|---|---|---|
| 1D | E 111, meals 33.1, reflex steps 0.16 | E 95, meals 28.9, reflex steps 0.12 | E 105, meals 32.5, reflex steps 0.07 | E 108, meals 33.1, reflex steps 0.06 | E 111, meals 33.4, reflex steps 0.05 | E 91, meals 25.4, reflex steps 0.14 |
| 2D | E 112, meals 34.5, reflex steps 0.21 | E 156, meals 39.2, reflex steps 0.00 | E 158, meals 37.1, reflex steps 0.00 | E 157, meals 36.3, reflex steps 0.00 | E 157, meals 36.1, reflex steps 0.00 | E 147, meals 36.2, reflex steps 0.01 |
| 3D | E 112, meals 34.3, reflex steps 0.20 | E 143, meals 35.0, reflex steps 0.01 | E 139, meals 33.7, reflex steps 0.00 | E 139, meals 33.5, reflex steps 0.00 | E 139, meals 33.5, reflex steps 0.00 | E 137, meals 34.3, reflex steps 0.03 |
| 4D | E 112, meals 33.0, reflex steps 0.18 | E 137, meals 34.3, reflex steps 0.01 | E 135, meals 33.4, reflex steps 0.00 | E 135, meals 33.3, reflex steps 0.00 | E 135, meals 33.4, reflex steps 0.00 | E 132, meals 33.8, reflex steps 0.03 |
| 5D | E 111, meals 31.0, reflex steps 0.14 | E 135, meals 34.0, reflex steps 0.01 | E 134, meals 33.4, reflex steps 0.00 | E 134, meals 33.3, reflex steps 0.00 | E 134, meals 33.3, reflex steps 0.00 | E 129, meals 33.5, reflex steps 0.03 |
| IRR | E 112, meals 35.5, reflex steps 0.21 | E 157, meals 42.1, reflex steps 0.00 | E 162, meals 42.5, reflex steps 0.00 | E 164, meals 43.0, reflex steps 0.00 | E 165, meals 43.6, reflex steps 0.00 | E 150, meals 37.9, reflex steps 0.01 |
- ORACLE 1D: E 117, meals per 1,000 29.9; RANDOM 1D: E 85, meals per 1,000 4.0
- ORACLE 2D: E 161, meals per 1,000 33.7; RANDOM 2D: E 96, meals per 1,000 26.1
- ORACLE 3D: E 162, meals per 1,000 33.5; RANDOM 3D: E 108, meals per 1,000 33.0
- ORACLE 4D: E 162, meals per 1,000 33.6; RANDOM 4D: E 109, meals per 1,000 33.5
- ORACLE 5D: E 162, meals per 1,000 33.5; RANDOM 5D: E 112, meals per 1,000 33.7
- ORACLE IRR: E 159, meals per 1,000 33.6; RANDOM IRR: E 97, meals per 1,000 19.1
- worlds with no ORACLE - RANDOM gap on the test lands (brain share undefined): ['1D']
