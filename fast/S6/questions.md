# Step 6 check: does V2-28b in C++ give the same Bob as in Python? (FROZEN)

An engineering check, not a brain study (as steps 4 and 5): no council round (named). **Frozen 15 Dec 2026 at the
creator's word: "yes run it after V2-28b".** Tag `CPP6-frozen`; changes after this go into `amendment.md`.

## Why
Step 6 moved V2-28's adult phase and tests into C++ (`fast/adult.cpp`). Over 30,000 steps it repeats the Python
exactly (`check_adult_Isroil.log`: the same lives and bites, the brain within 1.8e-15). Over 1M steps the two will
part by rounding, as two machines do, so the fair test is statistical: do the grown Bobs behave the same?

## Design
Repeat V2-28b's 96 jobs (NOW / MEM / SHUF x D 14 / 42 x seeds 1-16; H = 50; the same childhoods, adult lands, test
lands and random streams) with `S6/s6.py` (`c228.py` with V2-28b's settings), on each cloud as soon as its share of
V2-28b's Python run has finished, after `build.py` and a short `check_adult.py 2000` pass on that machine. Outputs in
`fast/S6/output/`. Machines: Oracle and Google (free from about 04:00 EST 16 Dec; the clouds stop 18 Dec), about
40 minutes; each record names its machine and engine.

## Primary (equivalence; `analyse_s6.py`, committed before data)
Poison bites per 1,000 living steps (the V2-28 primary measure), C++ − Python, paired by seed, 95% percentile
bootstrap over the 16 seeds (10,000, default_rng(0)), **inside ±1.0 for MEM-L and for NOW-L** (V2-28's arms ate
about 12 per 1,000, so about ±8%).

## Secondaries (descriptive)
The same for the other four arm-delays; survival (±0.03) and safe bites (±1.0) for all six; V2-28b's frozen analysis
run on the C++ data: is every verdict (YES/NO at each delay, the guard) the same as on the Python data?

## If it fails
The engine is not used for hurt / poison studies until the difference is found (as step 4's rule).
