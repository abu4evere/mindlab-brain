# Blind recompute: why random beats Bob in Button World (22 Dec 2026)

A fresh subagent used its own code, the plan, `worlds/buttons.py` and the raw files only (`recompute_blind.py`, output
`recompute_blind_out.txt`); not the runner, the analysis, the findings or the random-floor record.

- **Data:** 49 probe files and 32 saved ones, 5 lives each, no NaNs. All 240 probe lives and the 5 of the BASE rerun were
  replayed press by press in Button World and agree on steps, meals, first meal, felt hunger and survival. SAME's first
  life equals BASE's first life in 16 of 16 seeds.
- **Every number and reading of the plan matches:** CALM -0.013 [-0.175, +0.138]; TRY +0.163 [+0.088, +0.250]; SAME
  +0.125 [+0.050, +0.200]; FLOOR +0.175 [+0.100, +0.250].
- **After the data:** SAME's meals per 1,000 steps by life 63, 74, 79, 96, 102; lives 4-5 minus random presses on the same
  lands, with its own random stream, +25.6 [+16.5, +36.5] (15 of 16 seeds up).
- **Flagged and carried into the findings:** SAME is exactly on the 0.95 line; late SAME eats more often than random yet
  stays hungrier; CALM varies a lot by seed; TRY helps survival and hunger, not the number of meals.
