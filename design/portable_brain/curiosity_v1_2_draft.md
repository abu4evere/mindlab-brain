# Curiosity v1.2: situations Bob forms from what he experiences, DRAFT v2

**Draft v2, 22 Dec 2026** (v1 after the creator's "ok go ahead draft the fix" -> round 1: ChatGPT, DeepSeek, Gemini;
`roundtable_curiosity_v12_2026-12-22.md` -> v2). Not built, not frozen: next the council,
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

## Pre-check (round 1, ChatGPT's doubt): does Bob's code keep the lamp difference?
On 4 seeds of the record-only rerun (with the slow code recorded), a linear probe on the code told the enabling switch's
lamp-on from lamp-off presses with **92% accuracy on held-out presses** (20 lives; the lowest 75%) against 69% by always
guessing the more common state; the two states' mean codes are 0.66 within-state spreads apart (separable, but close,
which is why 8 frozen prototypes lumped them). So the code does keep the difference, and splitting on the code (A)
can work; raw senses (B) are not needed. (`precheck_code_lamp.py`)

## The change: situations that split where predictions differ (Oudeyer's IAC way)
- **Start with one situation.** Every code goes to the situation whose centre is nearest (as now).
- **Choose a cut, then confirm it on new visits** (round 1: one test over many dimensions would split noise): when a
  situation has 40 recent codes with their action errors, try a median cut along each code dimension and keep the one
  that most reduces the spread of action errors, **compared within each action** (so how often each button is pressed
  cannot fake a split). Then wait for the **next 40 visits** and split only if the same cut again reduces the spread by
  more than the threshold on those new visits.
- **Threshold:** 2 standard errors, **checked on separate SHAM pilot seeds before freezing** (raised if noise splits
  there); **at least 15 visits on each side**; after a split or a failed confirmation, that situation waits 40 visits
  before trying again.
- **The halves start with no progress history** (round 1: a child easier than its parent would otherwise show
  "progress" just from the split); each earns curiosity only from its own blocks, so a split can never pay by itself.
- **Bounded:** at most 16 situations per body; no splitting once full.
- **What it uses:** only Bob's own code and his own prediction errors, in any body. Nothing about lamps, buttons or
  what anything means. Same settings in every world (40, 15, 2 standard errors, 16).
- **Unchanged:** the progress signal, the felt pull toward untried actions, the planner, the body, Candidate B.

**Gift audit (the creator's rule).** Built in already: learning progress per situation. New: a way of dividing
situations that looks only at where Bob's own predictions succeed and fail. It does not tell Bob what a situation is,
which ones matter, or what to do in them.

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
4. **Nothing broken:** REAL above SHAM (A1-A3 kept), SHAM stays near zero, **SHAM's split count reported** (noise
   must not split), survival and meals within Part B's margins with seed-level intervals.
5. **Reported beside:** splits per life, visits per situation, keys that complete blocks, how often 16 is reached;
   separation measured between states against within states (fragmentation must not look like success); A4's fade
   judged with fixed probes and with falling/levelled labels frozen before the judged visits; A5's errors compared at
   matched visit counts.

## Prior work
- Oudeyer, Kaplan & Hafner 2007, *Intrinsic motivation systems for autonomous mental development*, IEEE Transactions on
  Evolutionary Computation (DOI to check): IAC, learning progress per region, regions split when they hold enough
  examples, at the cut that best separates them. This draft follows it.
- Baranes & Oudeyer 2009, R-IAC (to check): splits chosen to maximise the difference in learning progress.
- Our own: curiosity v1.1 (design section 14), its Part A/B checks, diagnosis_A4_A5.md, the step-A rerun.

## Compute
Build and unit tests: about half a day. The check: about 2-3 hours on this PC.
