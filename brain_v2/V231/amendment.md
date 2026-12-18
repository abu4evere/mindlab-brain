# V2-31 amendment (before any study data)

A1 (18 Dec 2026, written after the build and the pilot, before any study job ran). Build details the plan left open,
and the pilot's numbers (reports only; nothing was chosen from them).

**Build details**
1. **Keeping close:** the plan says the companion "steps towards him" when farther than 1 cell. Bob moves one cell a
   step, so a companion moving one cell could fall behind; it takes **up to 2 steps a step** (shortest path over the
   true walls) until it is within 1 cell again. The pilot: never farther than 1 after a step.
2. **Tasting:** when within 1 cell of Bob and at least 10 steps since its last taste, the companion looks at the full
   food cells within 1 cell of itself that are also in Bob's 3 x 3 view; it draws a food kind (poison, safe, ordinary)
   uniformly among the kinds present there, then a cell of that kind, steps onto it and tastes (no food used up). The
   seen taste is recorded under the colour Bob sees on that cell.
3. **Streams:** the companion has its own random stream per life, `[20261231, seed, life]` (placing it on a free cell
   next to Bob at the start, moving, tasting); SHAM's colour draws use a second stream `[20261231, seed, life, 1]`.
   Bob's world and Bob's own random streams are untouched (check 1: NOWATCH = WARY without a companion, bit for bit;
   check 3: Bob's world identical with and without the companion, step for step).
4. **Cries:** a cry is heard if the companion is within 5 cells (always, at 1 cell); its loudness is min(1, sicknesses
   that step) = 1.0 here. Bob also falls sick, but the scripted companion does not listen, so Bob's own cry is not built.
5. **NOWATCH** = V2-30d's WARY brains (`../V230d/output/adult/WARY-{S,L}_{seed}`), retested on this build with the
   companion present and ignored (`output/retest`); seeds 1-2 of each delay retrained on this build (`output/repro`,
   companion present and ignored) to show they equal V2-30d's brains number for number.
6. **Jobs:** 96 adult phases + tests (WATCH, SHAM, HARM x 2 delays x 16 seeds), 4 reruns, 32 retests: 132 on the Azure
   VM, 4 at once, after the 6 checks pass there (`check_v231.py`, `go.sh`).
7. **Analysis:** `analyse_v231.py`, committed before data: the frozen plan's primaries, Holm over the 4 tests, the
   one-sided bounds as the 5th / 95th bootstrap percentile (10,000 resamples of seeds, as in V2-30f), the gate over all
   WATCH test lives of the delay.

**Pilot** (`output/pilot/pilot_17.json`; V2-30d's WARY brain of seed 1 with WATCH's memory, 20 lands 970001-970020 that
no study uses; and V2-30d's fixed-map check on all 16 WARY brains):

| delay | tastes / life | poison tastes / life | cries / life | gate (share of lives) | farther than 1 | survival |
|---|---|---|---|---|---|---|
| 14 | 117.9 | 28.6 | 28.4 | 0.60 | 0 | 0.85 |
| 42 | 130.3 | 34.1 | 33.8 | 0.70 | 0 | 0.95 |

The planner's reward of a never-eaten food on the fixed map (mean of 16 brains; all 16 positive at every level):
hurt pi 0.554 / 0.540, pi/1.5 0.650 / 0.645, pi/2 0.698 / 0.698, 0 0.841 / 0.856 (delay 14 / 42). So one safe taste
seen (pi/1.5) moves the food about 30% of the way from "untried" to "trusted" in the planner's reward; nothing changed.

The gate passes in the pilot (0.60, 0.70) but not by much; the plan's rule stands (NOT TESTABLE below 0.5).

**The checks** (`check_v231.py`). Run 1 on the PC (`checks_v231_Isroil_run1_failed.log`): 4/6. Both failures were faults
of the check script, not of the build: check 3 read the delay before configuring its arm (so it expected cries 42 steps
after a poison taste in a delay-14 arm), and checks 3 and 4 also compared the step at which Bob died, where the
companion by design does nothing (the life is over). Fixed in the script (the delay read after configuring; the death
step skipped); checks 3 and 4 rerun on the PC: both pass (0 wrong cries in 20, 0 table, m_c or map differences). The
full 6 checks run again on the Azure VM before any job (`go.sh`).

**A2 (18 Dec 2026, during the runs, before any analysis): a correction to the plan's "Why", nothing else changes.**
The plan says "a rat avoids a food after a companion fell ill from it". For rats this is wrong: observer rats come to
*prefer* foods eaten by poisoned demonstrators; rats learn from others what to eat, not what to avoid (Galef and
colleagues; Jing, Zhou & Xu 2014, *Zoological Research* 35: 256-261). Learning to avoid a food by watching another fall
ill is shown in birds: red-winged blackbirds avoid a coloured food after watching another eat it and fall ill (Mason &
Reidinger 1982, *The Auk* 99: 548-554). Notes and what was read: ACL `docs/research/social_food_learning_2026-12-18.md`.
