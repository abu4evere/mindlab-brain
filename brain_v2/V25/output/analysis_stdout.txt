# V2-5 analysis (frozen script)

**Primary (chains per life, CHILD-GOAL − CHILD-NOGOAL): +0.012 [-0.154, +0.172] (8+/8- of 16) -> no gain**

Learned to use the goal (primary and CHILD-GOAL − ABLATE-ALL): **False**; uses the place information (also − SHAM): **False**

| arm | chains | survival | lifespan |
|---|---|---|---|
| CHILD-GOAL | 0.711 | 0.820 | 2615 |
| CHILD-NOGOAL | 0.699 | 0.810 | 2547 |
| CHILD-SHAM | 0.771 | 0.864 | 2679 |
| ABLATE-ALL | 0.761 | 0.824 | 2620 |
| ABLATE-PLACE | 0.758 | 0.823 | 2618 |
| GUIDE-REFLEX | 1.749 | 0.818 | nan |

- CHILD-GOAL − ABLATE-ALL: -0.050 [-0.095, -0.005] (4+/10- of 16)
- CHILD-GOAL − CHILD-SHAM: -0.060 [-0.254, +0.114] (6+/10- of 16)
- CHILD-GOAL − ABLATE-PLACE: -0.046 [-0.110, +0.021] (5+/10- of 16)
- survival CHILD-GOAL − CHILD-NOGOAL: +0.010 [-0.048, +0.071] (7+/8- of 16)

## No-loss gates (goal-less walker)
- **CHILD-GOAL**: Bob Profile passed False (worse: ['L2', 'R2', 'R5d', 'M2', 'M2e', 'G2', 'A2', 'A5s']; lower ends: L2 -0.057, R2 -0.106, R5d -0.086, M2 -0.111, M2e -0.079, G2 -0.076, A2 -0.152, A5s -0.111; mean 0.530 vs RMS 0.562); home − FROZEN -0.031 [-0.086, +0.028] (4+/9- of 16) passed False
- **CHILD-NOGOAL**: Bob Profile passed False (worse: ['L2', 'R2', 'R5d', 'M2', 'M2e', 'G2', 'A2', 'A5s']; lower ends: L2 -0.084, R2 -0.092, R5d -0.055, M2 -0.094, M2e -0.064, G2 -0.062, A2 -0.165, A5s -0.103; mean 0.535 vs RMS 0.562); home − FROZEN -0.037 [-0.090, +0.015] (7+/8- of 16) passed False
- **CHILD-SHAM**: Bob Profile passed False (worse: ['R2', 'M2', 'M2e', 'G2', 'A2', 'A5s']; lower ends: L2 -0.047, R2 -0.108, R5d -0.031, M2 -0.101, M2e -0.090, G2 -0.091, A2 -0.183, A5s -0.056; mean 0.545 vs RMS 0.562); home − FROZEN +0.006 [-0.059, +0.063] (8+/6- of 16) passed False

## Retirement test: passed False — chains − GUIDE-REFLEX -1.038 [-1.478, -0.594] (2+/14- of 16); survival +0.002 [-0.065, +0.075] (7+/9- of 16)

## Snapshots (chains, CHILD-GOAL − CHILD-NOGOAL)
- 1000k: +0.013 [-0.092, +0.115] (7+/7- of 16) (CHILD-GOAL mean 0.144)
- 2000k: -0.018 [-0.074, +0.038] (8+/8- of 16) (CHILD-GOAL mean 0.114)
- 2400k: -0.169 [-0.299, -0.040] (5+/10- of 16) (CHILD-GOAL mean 0.436)
- 3000k: +0.006 [-0.141, +0.163] (7+/8- of 16) (CHILD-GOAL mean 0.684)
- end: +0.026 [-0.106, +0.161] (7+/9- of 16) (CHILD-GOAL mean 0.782)

## Goal behaviour on the test lands (share of goal steps moving closer)
- CHILD-GOAL: hungry 0.412, fed 0.439; lives with a goal 0.341
- CHILD-SHAM: hungry 0.430, fed 0.445; lives with a goal 0.319
- ABLATE-PLACE: hungry 0.414, fed 0.437; lives with a goal 0.341

## Childhood (by stretch of walker steps; means over seeds)
- CHILD-GOAL: from 0: lives with goal 0.069, chains/life 0.092, toward hungry 0.443 fed 0.443; from 800000: lives with goal 0.119, chains/life 0.165, toward hungry 0.453 fed 0.448; from 1600000: lives with goal 0.150, chains/life 0.213, toward hungry 0.454 fed 0.451; from 2400000: lives with goal 0.293, chains/life 0.629, toward hungry 0.425 fed 0.437; from 3200000: lives with goal 0.286, chains/life 0.649, toward hungry 0.424 fed 0.442; final goal weight norm 0.3171382532081324
- CHILD-NOGOAL: from 0: lives with goal 0.000, chains/life 0.084, toward hungry 0.000 fed 0.000; from 800000: lives with goal 0.000, chains/life 0.165, toward hungry 0.000 fed 0.000; from 1600000: lives with goal 0.000, chains/life 0.224, toward hungry 0.000 fed 0.000; from 2400000: lives with goal 0.000, chains/life 0.573, toward hungry 0.000 fed 0.000; from 3200000: lives with goal 0.000, chains/life 0.636, toward hungry 0.000 fed 0.000; final goal weight norm 0.0
- CHILD-SHAM: from 0: lives with goal 0.068, chains/life 0.085, toward hungry 0.444 fed 0.445; from 800000: lives with goal 0.116, chains/life 0.158, toward hungry 0.453 fed 0.451; from 1600000: lives with goal 0.147, chains/life 0.218, toward hungry 0.455 fed 0.452; from 2400000: lives with goal 0.283, chains/life 0.598, toward hungry 0.427 fed 0.439; from 3200000: lives with goal 0.281, chains/life 0.650, toward hungry 0.428 fed 0.443; final goal weight norm 0.3042409025365498

V2-2's adult walkers (descriptive): GOAL chains 0.74, FT-NOGOAL 0.8362499999999999
