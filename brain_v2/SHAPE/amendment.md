# SHAPE-1 amendments (each recorded before the data it touches)

## A1 (16 Dec 2026, building the worlds; no brain or pilot data exists)
**1D has no walls.** In a line, any wall inside cuts the open places in two, so the frozen rule "about 10% of places are
walls, redrawn until the open places connect" can never be met (it would loop for ever). The 1D world is the plain line
of 200 places. Every other world keeps 10% walls. 1D is not in the primaries.

## Build notes
- `lands.py`: the six worlds as graphs and each land's layout from its seed (walls, shelter, three 4-place food
  patches from a breadth-first cluster around a centre, start, world3's relocation times, the relocation seed, all-pair
  link distances on the whole graph for the "at least 5 links away" rule). `lands_stats.json`: each world's statistics
  on the 50 pilot lands (measured before any brain exists, as the plan asks).
- `fast/graph.cpp`, `fast/graphcore.py`: the C++ graph engine (the world, reflexes, W3's parent script, V2-15's O-FED,
  graph-Bob's plan and backprop with the log-k move correction, NO-PLAN as K = 0, BEST's childhood loop, test lives in
  four modes: brain, ORACLE, RANDOM, the parent script). Remembered moments keep their own land's graph and the five
  channels (the features are recomputed), so replay stays correct in the irregular world, where each land has its own
  links. Speed on the PC: about 1,800-3,200 childhood steps per second on one core.
- `fast/check_graph.py` 5/5 on the PC (`fast/check_graph_Isroil.log`): (1) graph value iteration = the grid planner on a
  15 x 15 lattice, every value and q exactly; (2) backprop = finite differences, every world, planning and NO-PLAN,
  largest relative difference 6.8e-8; (3) the C++ world = the independent Python reference
  (`ref_world.py`), 16,931 steps on 3 lands of each world, 26 food moves, 0 mismatches in channels, body, table,
  reflex, parent script and oracle; (4) determinism; (5) ORACLE and RANDOM run in every world.

## Pilot (16 Dec 2026, the PC; before any brain; `output/pilot/`)
Survival on the 50 pilot lands, ORACLE / RANDOM / the parent script (all with the reflexes):
1D 0.00 / 0.00 / 0.00; 2D 1.00 / 0.00 / 0.96; 3D 1.00 / 0.42 / 1.00; 4D 1.00 / 0.70 / 1.00; 5D 1.00 / 0.90 / 1.00;
IRR 1.00 / 0.00 / 0.94. Throughput 1,050-1,810 childhood steps per second per core (96 childhoods about 100
core-hours at the slowest world's speed).
By the frozen rules: **5D is not meaningful** (ORACLE - RANDOM 0.10 < 0.15), so as written both primaries would read
"not testable"; and **in 1D the parent script fails** (0.00 < 0.5), so the plan says stop and return to the creator
before growing brains there. Nothing is grown until the creator decides (see the creator's decision, to be recorded).
- Also: lattice distances are now computed once per world (`lands.py`; the same values, faster); job lists
  `jobs_oracle.txt` (the 64 primary childhoods), `jobs_google.txt` (the other 32 and the scripts); `run_shape1.sh`.
- `analyse_shape1.py` committed now, before any brain (smoke-tested on synthetic data).
