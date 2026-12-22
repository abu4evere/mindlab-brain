# Curiosity v1.2: situations Bob forms from what he experiences, DRAFT v1

**Draft v1, 22 Dec 2026**, after the creator's "ok go ahead draft the fix". Not built, not frozen: next the council,
then the creator's yes, then the build (branch `curiosity-v1-2`), then a check frozen before data.

## Why (from curiosity v1.1's check and the record-only rerun)
Curiosity v1.1 (design section 14) pays Bob for learning progress per **situation** and action. Its check (Part A)
missed two marks: A4 (curiosity fading after mastery) and A5 (the predictor reaching a low error on the switches). The
record-only rerun of Part A (`portable/studies/curiosity_v12/`, bit-exact with the frozen run) shows:
All 16 seeds of the rerun reproduce the frozen Part A exactly (`diagnosis_regions_out.txt`).
1. **A4 was the check's line, not the brain.** Progress paid about ten times more on 40-visit blocks where the error
   was still falling (0.158 per visit, 461 blocks) than where it had levelled off (0.015, 408 blocks). The check
   called a switch "mastered" at an error of 0.05 while it was still falling (diagnosis_A4_A5.md: 0.17 -> 0.028 ->
   0.0245). Curiosity did what it should.
2. **A5 points at a real weakness: Bob cannot tell two situations apart.** For the switch that enables food, presses
   with the lamp already on and with it off fell in the **same situation 99.8% of the time** (65 lives); the action
   error is higher with the lamp on (0.034 vs 0.027 on natural presses after step 1000; in Part A's probes 0.064-0.080
   vs 0.047), yet curiosity cannot single that state out, since to him it is one place. The cause is in
   `LearningProgress.region`: the 8 situations are **the first 8 codes Bob ever saw**, kept forever and moved 1% toward
   each later code; one of them takes 35% of all steps, the smallest 1.6%.
3. **Not a problem: carry-over between lives.** Progress in the first 300 steps of lives 1-4 (0.14-0.24 per step) is
   like life 0 (0.18), so the reshuffle between lives does not leave stale progress behind.

## Question
If Bob forms his situations from his own experience, splitting a situation where his predictions do well in one part
and badly in another, does curiosity find the poorly predicted states (lamp on), the predictor learn them, and the rest
of v1.1's behaviour hold?

## The change: situations that split where predictions differ (Oudeyer's IAC way)
- **Start with one situation.** Every code goes to the situation whose centre is nearest (as now).
- **Split when there is enough evidence:** when a situation holds at least `2 x lp_window` (40) recent codes with their
  action errors, try cutting it in two along each dimension of the code at its median; keep the cut that most reduces
  the spread of the action errors (the sum of squared deviations inside each half). Split only if that reduction is
  larger than 2 standard errors (the same "2 standard errors" rule curiosity already uses), so noise does not split.
- **Each half becomes a situation** with its own centre (the mean code of its half) and its own progress history,
  starting from the parent's (so nothing is paid for the split itself).
- **Bounded:** at most 16 situations per body (the same memory bound as today's 8 x actions, doubled); no splitting
  once full.
- **What it uses:** only Bob's own code and his own prediction errors, in any body. Nothing about lamps, buttons or
  what anything means. Same settings in every world (40 codes, 2 standard errors, 16 at most).
- **Unchanged:** the progress signal, the felt pull toward untried actions, the planner, the body, Candidate B.

**Gift audit (the creator's rule).** Built in already: learning progress per situation. New: a way of dividing
situations that looks only at where Bob's own predictions succeed and fail. It does not tell Bob what a situation is,
which ones matter, or what to do in them.

## Alternatives the council is asked about
- (B) The same splitting, but on the body's raw senses instead of the code (closer to IAC's sensorimotor space; still
  portable, since each body has its own curiosity memory).
- (C) No splitting: ordinary online k-means with a shrinking step (1/n) and a new situation whenever a code is far
  from all existing ones; simpler, but blind to where predictions differ.

## The check (to be frozen before data)
New seeds (ButtonWorld, REAL vs SHAM as Part A, 16 or more paired seeds, 5 lives), the merged brain (Candidate B)
with the v1.2 situations against the same brain with v1.1's:
1. **Told apart:** the enabling switch's lamp-on and lamp-off presses fall in different situations (overlap well below
   1) in most lives.
2. **Found:** more presses of the switch with the lamp on (the poorly predicted state), and the predictor's error there
   lower, than with v1.1.
3. **Fade after mastery, measured properly:** progress paid on blocks where the error has levelled off (less than a
   10% further fall between 40-visit blocks) is well below the progress on blocks still falling (the A4 question with a
   fixed definition of "mastered").
4. **Nothing broken:** REAL above SHAM (A1-A3 kept), SHAM stays near zero (noise must not split into many situations),
   survival and meals within Part B's margins.

## Prior work
- Oudeyer, Kaplan & Hafner 2007, *Intrinsic motivation systems for autonomous mental development*, IEEE Transactions on
  Evolutionary Computation (DOI to check): IAC, learning progress per region, regions split when they hold enough
  examples, at the cut that best separates them. This draft follows it.
- Baranes & Oudeyer 2009, R-IAC (to check): splits chosen to maximise the difference in learning progress.
- Our own: curiosity v1.1 (design section 14), its Part A/B checks, diagnosis_A4_A5.md, the step-A rerun.

## Compute
Build and unit tests: about half a day. The check: about 2-3 hours on this PC.

## Questions for the council (round 1)
1. Split on the code by action-error spread (A), on raw senses (B), or no splitting (C)?
2. Is "reduce the error spread by more than 2 standard errors" a safe rule against noise splitting (SHAM)?
3. Is 16 situations at most a sensible bound for a portable brain?
4. Anything that would make the check misleading?
