# V2-5 findings: a new childhood with the goal layer built in (1 December 2026)

**Plan:** `questions.md` (frozen 29 Nov 2026, tag V25-frozen, the creator's sign-off; the "PROPOSED FINAL PLAN" section is
binding), round-table council `roundtable_v25_2026-11-29.md`, implementation notes `amendment.md` (A1, before data),
checks `checks_v25.log` (4/4 PASS), frozen analysis `analyse_v25.py` (committed before data).
- **Runs:** 48 childhoods of 4M steps (3 arms x 16 seeds), each with tests, snapshots, home lands and the Bob Profile:
  Oracle 32 jobs, Google 16 jobs, 0 failures (`output/main_jobs_oracle.log`, `output/main_jobs_google.log`).
- **Data:** complete (48 kept copies, 16 x 5 test files of 50 lands, snapshot tests for CHILD-GOAL and CHILD-NOGOAL,
  48 home files, 384 Bob Profile files). `output/analysis.md` / `.json`.
- **Blind recompute** by a fresh subagent that never saw the analysis script or its outputs (`recompute_v25_blind.md`):
  every number below agrees exactly (3 decimals).

## Answer: NO. Growing the goal layer in from birth did not make Bob use it.

| arm (CW2 test lands, 16 seeds x 50 lives) | chains per life | survival |
|---|---|---|
| CHILD-GOAL (goal layer from birth) | 0.711 | 0.820 |
| CHILD-NOGOAL (control: same world, goal layer empty) | 0.699 | 0.810 |
| CHILD-SHAM (a distance-matched wrong place) | 0.771 | 0.864 |
| ABLATE-ALL (CHILD-GOAL tested with the goal input off) | 0.761 | 0.824 |
| ABLATE-PLACE (goal place off, level kept) | 0.758 | 0.823 |
| GUIDE-REFLEX (V2-2's carry reflex, cited) | 1.749 | 0.818 |

1. **Primary (chains, CHILD-GOAL − CHILD-NOGOAL): +0.012 [−0.154, +0.172]** (8 seeds up, 8 down). **No gain.**
2. **Does it use the goal?** CHILD-GOAL − ABLATE-ALL **−0.050 [−0.095, −0.005]**: switching the goal input *off* at test
   slightly *raised* chains. CHILD-GOAL − CHILD-SHAM −0.060 [−0.254, +0.114]; − ABLATE-PLACE −0.046 [−0.110, +0.021].
   - "Learned to use the goal": **no**. "Uses the place information": **no**.
   - On goal steps, the walker moved closer to the goal 41-44% of the time, the same as toward the sham's wrong place
     (43-45%): it does not follow the goal, though its goal weights grew (norm 0.32; sham 0.30).
3. **Survival** CHILD-GOAL − CHILD-NOGOAL +0.010 [−0.048, +0.071]: no change.
4. **No-loss gates: failed by every arm, including the control.** Bob Profile mean (8 tests): CHILD-GOAL 0.530,
   CHILD-NOGOAL 0.535, CHILD-SHAM 0.545, against RMS 0.562; lower ends below −0.05 on all 8 tests (SHAM: 6). Home
   survival against V2-3's FROZEN: −0.031 [−0.086, +0.028], −0.037 [−0.090, +0.015], +0.006 [−0.059, +0.063] (all
   fail the −0.03 rule). Since the control fails too, **the small loss comes from the new childhood world (things,
   hands, station), not from the goal part.**
5. **Retirement test: failed.** CHILD-GOAL − GUIDE-REFLEX chains −1.038 [−1.478, −0.594] (14 of 16 seeds below): the
   carry reflex still makes 2.5 times the chains. It stays.

## Exploratory (labelled)
- **Snapshots** (chains, CHILD-GOAL − CHILD-NOGOAL): 1M +0.013, 2M −0.018, **2.4M −0.169 [−0.299, −0.040]** (the
  moment the parent leaves), 3M +0.006, end +0.026. Chains themselves rose through childhood (0.14 at 1M to 0.78 at
  the end), equally with and without the goal.
- **Childhood:** the goal was active in 7% of lives early, 29% after the parent left; the share of goal steps moving
  closer stayed about 0.43-0.45, hungry or fed.
- **Child beside adult (descriptive):** V2-2's adult GOAL walker 0.74 chains, FT-NOGOAL 0.84; the children 0.70-0.77.
  Child or adult, the goal layer adds nothing.

**The priors** (frozen): primary above 0, about 35% (council 25-50%): no. "Learned to use the goal", about 30%: no.
No-loss gates passed, about 35%: no.

## What it means (the assistant's reading)
1. **Option B, as tested, does not fix the goal problem.** The same goal layer that went unused as an adult add-on
   (V2-2) also goes unused when it grows up with the brain. So *when* the part is added was not the reason.
2. **The likely reason is the learning signal, not the timing.** Following the goal rarely changes Bob's reward: the
   drive reward pays only when energy is below 150, and the hunger reflex keeps him fed, so walking toward a goal place
   earns nothing the walker can notice. A part can only be learned if using it changes what the brain is rewarded for.
3. **A new childhood world costs a little of the old abilities** (every arm, control included), and the carry reflex
   remains far better at chains than any learned walker.
4. **Four Brain v2 negatives now share one shape** (V2-2, V2-3, V2-4, V2-5): the walker's own reward gives the new
   part no reason to matter. Options for the next step (for the creator and the council; none started):
   - make finishing a goal matter to the walker (a goal reward, or a reward when a chain pays off), a change of the
     reward, which the plans have so far kept fixed;
   - a varied childhood (several worlds, so adapting pays; the council's V2-6);
   - the smaller signal-learning step in Mind Lab suggested in the 1 Dec handoff, before more Brain v2 parts.
