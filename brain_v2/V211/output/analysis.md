# V2-11 analysis (frozen script)

**CRAFTER VERDICT: learned_new_skill=False, collapse_prevented=True**

## Mind Lab at 250k (means over seeds)
| brain | home | A5s | R2 | n |
|---|---|---|---|---|
| BEST | 0.990 | 0.818 | 1.000 | 8 |
| FREE | 0.005 | 0.003 | 0.934 | 8 |
| CAPACITY-CTRL | 0.013 | 0.007 | 0.979 | 8 |
| SEP-HEAD | 0.990 | 0.818 | 1.000 | 8 |
| FROZEN-SHARED | 0.990 | 0.825 | 0.997 | 8 |

- SEP-HEAD - BEST: home +0.000 [+0.000, +0.000] (n 8); A5s +0.000 [+0.000, +0.000] (n 8); R2 +0.000 [+0.000, +0.000] (n 8)
- SEP-HEAD - FREE: home +0.985 [+0.980, +0.992] (n 8); A5s +0.815 [+0.795, +0.833] (n 8); R2 +0.066 [+0.042, +0.094] (n 8)
- SEP-HEAD - FROZEN-SHARED: home +0.000 [-0.008, +0.008] (n 8); A5s -0.008 [-0.050, +0.027] (n 8); R2 +0.003 [+0.000, +0.010] (n 8)
- SEP-HEAD - CAPACITY-CTRL: home +0.978 [+0.968, +0.988] (n 8); A5s +0.810 [+0.787, +0.827] (n 8); R2 +0.021 [+0.003, +0.045] (n 8)
- FROZEN-SHARED - BEST: home +0.000 [-0.008, +0.008] (n 8); A5s +0.008 [-0.027, +0.050] (n 8); R2 -0.003 [-0.010, +0.000] (n 8)
- CAPACITY-CTRL - BEST: home -0.978 [-0.988, -0.968] (n 8); A5s -0.810 [-0.827, -0.787] (n 8); R2 -0.021 [-0.045, -0.003] (n 8)
- FREE - BEST: home -0.985 [-0.992, -0.980] (n 8); A5s -0.815 [-0.833, -0.795] (n 8); R2 -0.066 [-0.094, -0.042] (n 8)

## Crafter (frozen checkpoint evals, 200 lives each)
- BEST (0k): reachable 8.97%, 22 1.50%
- FREE_50k: reachable 8.60%, 22 1.46%; - BEST -0.373 [-1.513, +0.520] (8.597 vs 8.970)
- FREE_150k: reachable 5.81%, 22 1.03%; - BEST -3.157 [-4.068, -2.415] (5.813 vs 8.970)
- FREE_250k: reachable 4.80%, 22 0.92%; - BEST -4.175 [-5.684, -2.942] (4.795 vs 8.970)
- CAPACITY-CTRL_50k: reachable 9.17%, 22 1.50%; - BEST +0.202 [-0.392, +0.826] (9.173 vs 8.970); - FREE +0.576 [-0.238, +1.581] (9.173 vs 8.597)
- CAPACITY-CTRL_150k: reachable 7.33%, 22 1.26%; - BEST -1.638 [-2.584, -0.887] (7.332 vs 8.970); - FREE +1.519 [+0.623, +2.517] (7.332 vs 5.813)
- CAPACITY-CTRL_250k: reachable 7.09%, 22 1.18%; - BEST -1.879 [-2.902, -0.963] (7.092 vs 8.970); - FREE +2.296 [+1.363, +3.366] (7.092 vs 4.795)
- SEP-HEAD_50k: reachable 8.97%, 22 1.50%; - BEST -0.003 [-0.428, +0.420] (8.968 vs 8.970); - FREE +0.371 [-0.591, +1.552] (8.968 vs 8.597); - CAPACITY-CTRL -0.205 [-0.857, +0.432] (8.968 vs 9.173)
- SEP-HEAD_150k: reachable 8.88%, 22 1.48%; - BEST -0.090 [-0.450, +0.266] (8.880 vs 8.970); - FREE +3.067 [+2.287, +4.030] (8.880 vs 5.813); - CAPACITY-CTRL +1.548 [+0.744, +2.624] (8.880 vs 7.332)
- SEP-HEAD_250k: reachable 8.93%, 22 1.51%; - BEST -0.041 [-0.400, +0.325] (8.929 vs 8.970); - FREE +4.134 [+2.967, +5.609] (8.929 vs 4.795); - CAPACITY-CTRL +1.838 [+0.935, +2.859] (8.929 vs 7.092)

## Decomposed Crafter Behaviour (sleep, survival steps, cells, achievements %)
- BEST_0k: sleep 0.081, steps 179.2, cells 59.9; collect_drink 87.4%, collect_wood 85.9%, defeat_cow 0.0%, defeat_zombie 17.1%, wake_up 49.1%
- FREE_50k: sleep 0.221, steps 182.8, cells 51.0; collect_drink 77.8%, collect_wood 79.0%, defeat_cow 0.0%, defeat_zombie 11.9%, wake_up 61.3%
- FREE_150k: sleep 0.743, steps 167.1, cells 13.0; collect_drink 27.8%, collect_wood 38.8%, defeat_cow 0.0%, defeat_zombie 7.6%, wake_up 92.8%
- FREE_250k: sleep 0.789, steps 166.0, cells 9.5; collect_drink 16.9%, collect_wood 23.3%, defeat_cow 0.0%, defeat_zombie 6.7%, wake_up 95.7%
- CAPACITY-CTRL_50k: sleep 0.179, steps 181.3, cells 56.0; collect_drink 80.0%, collect_wood 85.7%, defeat_cow 0.0%, defeat_zombie 15.9%, wake_up 64.1%
- CAPACITY-CTRL_150k: sleep 0.548, steps 169.6, cells 22.9; collect_drink 42.4%, collect_wood 57.1%, defeat_cow 0.0%, defeat_zombie 13.5%, wake_up 88.9%
- CAPACITY-CTRL_250k: sleep 0.592, steps 173.5, cells 16.9; collect_drink 30.0%, collect_wood 45.9%, defeat_cow 0.0%, defeat_zombie 15.6%, wake_up 94.3%
- SEP-HEAD_50k: sleep 0.082, steps 183.4, cells 59.6; collect_drink 88.4%, collect_wood 85.8%, defeat_cow 0.0%, defeat_zombie 16.8%, wake_up 48.9%
- SEP-HEAD_150k: sleep 0.088, steps 180.5, cells 60.4; collect_drink 86.8%, collect_wood 85.3%, defeat_cow 0.0%, defeat_zombie 15.7%, wake_up 51.2%
- SEP-HEAD_250k: sleep 0.091, steps 181.3, cells 60.4; collect_drink 87.1%, collect_wood 86.0%, defeat_cow 0.0%, defeat_zombie 15.0%, wake_up 55.6%
