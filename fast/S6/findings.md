# Step 6 check findings: V2-28b in C++ gives the same Bob as in Python (16 Dec 2026)

**Status: final. The blind recompute matches** (`recompute_s6_blind.md`: a fresh session that read only the plans and
the 192 raw test files; every number the same). Plan `questions.md` (tag CPP6-frozen; the creator's "yes run it after
V2-28b"); amendment A1 (Google's check-1 map tolerance 1e-12 after a 1.1e-16 difference; before any Google data).
Runs: Oracle seeds 1-11 (66 jobs), Google 12-16 (30), 0 failures; each seed on the same machine for both engines.

## Answer: SAME RESULTS
| primary: poison bites per 1,000, C++ - Python (16 seeds) | mean [95%] | inside +-1.0 |
|---|---|---|
| MEM-L | -0.023 [-0.102, +0.059] | yes |
| NOW-L | -0.166 [-0.599, +0.164] | yes |

- **V2-28b's verdicts are the same on both engines:** NO at D 14 and D 42, guards holding (C++: MEM - NOW poison
  bites -0.36 and +0.34, p 0.22 and 0.81; Python -0.47 and +0.19, p 0.09 and 0.66).
- **Secondaries:** 17 of 18 inside their margins. The one outside: survival at MEM-S, C++ - Python -0.019 [-0.038,
  -0.000] against +-0.03 (7 of 16 seeds differ; the largest by 5 of 50 lives); descriptive only.
- **61 of the 96 runs are bit-identical** between the engines over 1M training steps and 200 test lives; the other 35
  differ in all their lives (rounding chaos, as between machines; step 2).

## What it means
The C++ adult phase (`fast/adult.cpp`, step 6) may be used for hurt and poison studies, recorded as its own engine,
every arm of a study on the same engine (step 4's rule). About 3 times faster per job than the Python (with the C++
planner).
