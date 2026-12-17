# V2-30 findings: blame the bite (taste aversion for the delay wall)

**Answer by the frozen rules: NOT TESTABLE at both delays. And not a YES under any reading:** with that rule set aside,
two guards fail and the answer would be NO. But the behaviour changed more than in any delay-wall study so far:
**Bob ate about 70% less poison, in 16 of 16 brains at both delays, without dying more.** The cost: he ate about a
quarter less of every food.

Plan: `questions.md` (tag `V230-frozen`; the creator's "yes"); `amendment.md` (A1 build notes, A2 runs on Google before
the clouds stop). Checks before data 10/10 on the creator's PC, on Google and on Azure. Runs: 132 jobs on Google, 17 Dec
2026, none failed. Numbers: the frozen `analyse_v230.py` -> `findings_numbers.md`, `analysis.json`. **Blind recompute**
by a fresh subagent from the plan and the raw data only (`recompute_v230_blind.md`, code and output beside it):
**every number identical**, the same verdicts; data checks clean. Reuse of V2-29b's HAZ: valid (4/4 reruns bit-identical,
57,952 re-tested values identical).

## Primary: poison bites per 1,000 living steps, BLAME - HAZ (16 seeds, paired)
| delay | HAZ | BLAME | difference [95%] | p | 10% rule | guards failed | blame steps / life | verdict |
|---|---|---|---|---|---|---|---|---|
| 14 | 10.84 | 3.28 | -7.56 [-8.29, -6.79] | 0.00002 (16/16) | pass (-70%) | 1 safe, 3 all meals | 6.6 (< 20) | **NOT TESTABLE** |
| 42 | 11.89 | 3.57 | -8.32 [-8.96, -7.66] | 0.00002 (16/16) | pass (-70%) | 1 safe, 3 all meals | 7.3 (< 20) | **NOT TESTABLE** |
Guards that passed: ordinary meals, **selectivity** (poison taken when offered 0.24 -> 0.04 and 0.31 -> 0.04),
**specificity** (BLAME - RAND poison -8.1 and -6.4) and **survival** (+0.021, +0.005). Failed: safe food per 1,000
(-25%) and all meals (-28%), beyond the -20% margin.

**About the NOT TESTABLE rule (my error, recorded plainly):** the rule was meant to catch a blame that "barely acted".
I set its line at 20 blame steps per life, but a blame step comes only with a sickness, and BLAME's own success leaves
about 8 sicknesses per life in training. The line was set above what the rule could ever produce once it worked. The
frozen rule stands; the verdict is NOT TESTABLE. It would not have been a YES in any case (guards 1 and 3).

## What happened (secondaries)
- **The right bite matters.** Blame sent to random bites (RAND) wrecked Bob: survival 0.92 -> 0.12 / 0.18, 60-70% of his
  bites forced by the hunger reflex, home survival about 0.4: V2-29's malaise, much worse. Blame routed by the old
  memory (OLD) worked at delay 14 (poison 3.6, survival 0.89) but **collapsed at delay 42** (survival 0.06), where the
  old memory blames recent meals instead of the poison. BLAME - OLD at 42: poison -4.1, survival +0.87.
- **Survival held** with BLAME (0.946 and 0.925 vs HAZ 0.925 and 0.920); home survival slightly lower at 42 (-0.035).
- **Smart or rigid?** (the creator's question; poison taken when offered, Bob's own choices, HAZ -> BLAME)
  | energy | >= 150 | 125-150 | 100-125 | 80-100 | below 80 |
  |---|---|---|---|---|---|
  | delay 14 | 0.17 -> 0.03 | 0.40 -> 0.04 | 0.86 -> 0.27 | 0.95 -> 0.72 | 0.99 -> 0.99 |
  | delay 42 | 0.20 -> 0.02 | 0.47 -> 0.03 | 0.90 -> 0.22 | 0.96 -> 0.60 | 1.00 -> 1.00 |
  Fed, Bob refuses the poison almost always; as he gets hungry he takes it more; starving, he eats it as often as before.
  Relative to HAZ the aversion fades with hunger (BLAME/HAZ about 0.15 fed, 0.7 at 80-100, 1.0 below 80). **Leaning
  smart**, as the creator hoped; descriptive only (the plan made no test of it).
- Blame diagnostics: about 9.5 candidate bites per blame step (weights summing to about 0.87), and the gradient clip
  bit in 61-67% of blame steps: each blame step is as large as the clip allows. The hurt-channel weight grew
  (mean |W0| 0.08 -> 0.14).

## Reading (after the data, labelled as such; not tested)
1. Taste aversion works in Bob: blame sent back to the right bite by a sharp memory turns knowing into not eating, and
   it stays sensitive to hunger. This is the first delay-wall study where knowledge changed the choice.
2. The overreach is in the size and spread of the blame: each blame step is clipped at full size, and the weight not
   on the poison (about 9 other recent bites, many of them safe or ordinary food) pushes down eating in general.
3. Next candidates (the creator decides): blame only the bites the memory is sure of (a weight threshold), or a smaller
   blame step; with the NOT TESTABLE rule set on sicknesses that actually occur.
