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

## A2 (16 Dec 2026, the creator's decisions after the pilot; before any brain)
1. **The primaries are on 2D, 3D and 4D** (the creator: "Main tests on 2D-4D"). 5D failed the frozen
   meaningful-world rule (RANDOM survives 0.90, ORACLE - RANDOM 0.10 < 0.15: with food 1-2 links away the reflexes
   alone keep a random walker alive). 5D is still grown (16 seeds) and tested everywhere, and reported as a finding,
   not in the yes/no. Primary 1: native brain share lower end > 0.5 in each of 2D, 3D, 4D. Primary 2: for each target
   in 2D-4D, the 32 brains grown in the other two of 2D-4D. The claim, if YES, becomes "2 to 4 dimensions".
2. **1D brains are grown anyway** (the creator chose to grow them, knowing that the parent script fails there); 1D
   stays outside the primaries and is reported.
3. Exploratory, the creator's question (`explore_ring.py`, `output/pilot/explore_ring.json`; not study data): the 1D
   line bent into a ring of 200: ORACLE 0.02, RANDOM 0.00, parent 0.00 (farthest place 100, mean path 50, food 22):
   bending the line barely helps; the limit is the energy budget along a single path.
4. Machines: the clouds are free until 18 Dec, so the childhoods run there first (Oracle the 64 2D-5D jobs, Google
   the other 32 after its step-6 check finishes); anything left goes to the PC and the Uzbekistan PC. Every arm runs
   the same engine; each record names its machine.
