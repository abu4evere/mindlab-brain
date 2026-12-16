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

## A3 (16 Dec 2026, an independent code review while the childhoods run; no result downloaded or seen)

An independent review of the engine and the scripts (a second AI, Gemini in Antigravity; `agents/tasks/T001.md`,
`agents/results/T001.md`) found no error in the brain's maths (its own finite-difference reference of the whole
training loop agreed to about 1e-11) and seven points. I checked each against the code. What follows changes no
brain, no test and no primary rule; the brains are being grown, so the engine stays as frozen.

1. **Training lands overlap between seeds (certain; kept, reported).** `train_land(seed, life) = 50,000,000 +
   1000 x seed + life`, and a childhood lives more than 1,000 lives, so seed s's lives 1,001-2,000 use seed s+1's
   lands 1-1,000 (in the same world; worlds and test lands never overlap). The brains still differ in their starting
   weights, their random streams and when each land comes, so the seeds stay separate childhoods, but they are not
   on fully separate lands. Reported as a limit; later studies use a stride of 100,000 or a seed sequence.
2. **Colours are not dealt per land (certain; no effect here).** `shape1.codes` returns [6, 3, 5] on every land
   (the colour shuffle is switched on only by BEST's configure, which SHAPE does not call). The brain sees a place
   only through the meaning table's counts for that place's colour, and the table starts empty each life, so a
   reshuffle is a pure relabelling and gives the same lives. The plan's words "colours dealt per land" were not
   carried out; reported; fixed in later studies.
3. **The minus log k of the move bias (as frozen; reported).** k counts the moves to places not remembered as walls
   (the plan's words), while every linked move stays in the softmax; next to walls the correction is weaker, and k
   uses what the map remembers of walls, which the brain itself has not yet learned. Kept as frozen; to be named in
   the methods; SHAPE-1b can use the number of links instead.
4. **`PCG64::choice` keeps 16 numbers on the stack (certain code fault; probably never reached).** An action set
   larger than 16 (a place with 16 or more links) would write past it. Lattices reach at most 11 (5D). IRR places
   had at most 12 links on the 4,100 lands the reviewer drew. Before the findings, the IRR training lands each seed
   actually lived on (from its life count) are checked for 16 or more links; any seed that met one is reported.
   Fixed (a size check) in the engine for later studies, not in the running one.
5. **Analysis (changed now, before any data; the primaries unchanged).** `analyse_shape1.py` gains the secondaries
   the plan names that it left out: mean energy and meals per 1,000 steps per arm and world (and ORACLE, RANDOM),
   reflex shares for every grown-in x tested-in pair (so transfer done by the reflexes is visible), the raw survival
   of G seeds 1-8 beside NO-PLAN (and the difference), the kept copies' 83 numbers per world (mean, sd) for "what the
   filters learn", and the transferred-minus-native difference with the bootstrap drawn within each source world as
   Primary 2 is (the first, pooled version is kept and printed too). A guard: a primary world whose ORACLE - RANDOM gap
   on the test lands is 0 or less makes that primary "not testable" (the share would be undefined; before, a NaN
   could have read as p = 0). The [95%] columns are two-sided intervals; the Holm decision uses the one-sided p's,
   which are saved in `analysis.json`. Tested on made-up data (runs to the end).
6. **"The kept copy" (wording).** The plan says "the kept copy from snapshots 2.4M-3.6M"; the code uses BEST's
   actual rule (`w3k.life_hook`: the copy with the best mean lifespan over a rolling 200,000 steps, checked at every
   life end from 2.6M to 4.0M), which is what BEST did. The plan's wording was wrong, not the code.
7. **Small points** (no effect on these runs): no guard if a relocation finds no far place (never seen: at least 19
   places in 5D over 100 lands); curiosity sums over a place and its links, so it grows with the number of links (as
   in the reference world); comments and unused fields in `graph.cpp`; NO-PLAN still runs the wall lessons (they do
   not change its actions). Noted for the engine's next version.
