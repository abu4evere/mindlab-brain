# V2-29b: a "what and when" memory for the delay wall (FROZEN)


**Frozen 16 Dec 2026 with the creator's "yes"** (draft v2; stage 1 already run and passed, as the plan's stopping
rule required: `output/stage1/score.md`). Tag `V229b-frozen`; any change goes into `amendment.md` before the data it
touches.
History: v1 (16 Dec 2026, `questions_draft_v1.md`, after the creator's "lets give Bob that richer memory for the delay
wall") -> the advisers' round 1 (GPT, Gemini, DeepSeek, Grok; `roundtable_v229b_2026-12-16.md`: all four found v1's
suspicion rule flawed) -> v2 (the creator: "yes"). Frozen only on the creator's yes.

## Why
V2-28 to V2-29: Bob's only tool for "what made me sick" is a fading list of recent meals whose blame follows recency.
It blames the most recent meals (at delay 42 the guilty bite weighs 0.43 against about 1 for a meal just before the
sickness) and it has no track record, so his ordinary food takes blame too. V2-29's felt warning built on that blame
became a general malaise (survival 0.92 -> 0.66 at delay 42). A feeling is only as good as the knowledge under it.

## Question
(1) Does a memory of **what was eaten and when**, compared with how often sickness comes anyway, tell the poison from
every other food sharply? (2) With that knowing, does feeling the predicted sickness at the bite (V2-29's ledger) make
Bob avoid the poison, beyond what the same knowing does without the feeling?

## The new memory: HAZ (a written rule, as MEM was; no new free number but the prior below)
For each colour c and each time gap k = 1..200 steps (the meal memory's window):
- exposure E[c, k]: how many of this life's bites of c are k steps in the past at some step so far (each bite adds 1
  to E[c, k] when its k-th step after the bite passes);
- sickness S[c, k]: how many of those steps had a sickness;
- the base rate h0 = sicknesses so far / steps so far;
- the gap's hazard, pulled towards the base rate by one pseudo-observation: h[c, k] = (S[c, k] + h0) / (E[c, k] + 1);
- **the colour's hurt = max over k of (h[c, k] - h0), and 0 if negative.**
The poison is followed by a sickness at the same gap every time, so its hurt at that gap rises towards 1; a food eaten
often without consequence (the ordinary food) is followed by sickness no more often than chance, so its hurt stays near
0; every colour starts at 0 (no fear of a new food). Bob is never told the delay: the gap is discovered. The hurt feeds
the planner's map channel and the felt lookup exactly where MEM's hurt does; nothing else changes. Order: at each step,
the sickness (if any) is applied, then E and S are updated for every bite 1-200 steps back, then h0.

## Stage 1: the memory, checked offline (before any brain is grown; a stopping rule)
Meal histories are recorded from V2-29's trained MEM brains living ordinary test lives (seeds 1-8, 20 pilot lands
911001-911020 used by no study, both delays): every bite (step, colour, which food) and every sickness. Each rule (MEM,
v1's suspicion rule, HAZ) is replayed over the identical histories, and scored at every new-food bite by **the
separation: the poison's hurt minus the larger of the safe food's and the ordinary food's**, and at the end of each life
by whether the poison has the highest hurt. **Rule:** HAZ goes on to stage 2 only if its mean separation is above MEM's
at both delays (paired by brain); otherwise stop and return to the creator. The numbers are reported whatever they are.

## Stage 2: the brains (16 seeds, D 14 and 42; the C++ adult engine, V2-29's loop: 1M adult steps, then tests)
| arm | the blame memory | felt ledger (V2-29's rule) |
|---|---|---|
| MEM | V2-28's fading meal list | none |
| MEM-FELT | fading meal list | yes |
| HAZ | what and when | none |
| HAZ-FELT | what and when | yes |
MEM and MEM-FELT are V2-29's MEM and FELT. They are reused only if a rerun of seeds 1-2 at both delays on the new build
reproduces them bit for bit (brain numbers and every test field); otherwise all 16 are rerun. New jobs: 64.

## Primary (Holm over the two delays: smaller p <= 0.025, larger <= 0.05)
**Caring from feeling, with the same knowing:** HAZ-FELT - HAZ in the poison share of new-food bites, paired by seed,
exact sign-flip p; a YES at a delay also needs (1) poison bites per 1,000 to fall (95% upper end below 0), (2) safe bites
per 1,000 within -20% of HAZ's mean, (3) ordinary meals per 1,000 within -20% of HAZ's mean, (4) survival not lower by
more than 0.03 (lower end above -0.03).
**Manipulation check (needed to read the primary):** in the test lives, the separation at new-food bites (as stage 1),
HAZ - MEM, must be above 0 at that delay (95% lower end); if not, the primary at that delay reads "not testable: the
knowing did not sharpen".

## Secondaries
The interaction (HAZ-FELT - HAZ) - (MEM-FELT - MEM) in the poison share and in survival (does sharp knowing make the
feeling useful rather than harmful?); HAZ-FELT - MEM; HAZ - MEM in the poison share (does knowing alone change eating?);
the hurt of each food at the end of lives; the gap HAZ finds for the poison (its best k) against the true D; felt cost
per bite by food; steps with felt energy below 150 and below 0; learning curves; home survival.

## Expected (the assistant, before freezing)
Stage 1 passes: 85%. Manipulation check passes: 80%. Primary YES at D 14: 50%, at D 42: 40% (the discount barrier,
GPT: to a 0.97 learner, +30 now and -50 after 42 steps is worth about +16, so knowing alone should not stop him; the
feeling moves the -50 to the bite). Knowing alone changes eating: 15%.

## Named limits
The memory and the felt link are written, not learned; one pseudo-observation towards the base rate is a choice; the
memory knows the bitten colour (not the place: one patch per food here); one poison, one safe food; Bob alone; D fixed
within a world.

## Compute
Stage 1: about 320 recorded lives (Python, light) and replays (seconds). Stage 2: 64 jobs of about 25 minutes plus 8
reproduction jobs. The clouds run V2-24b seeds 5-8 until they stop (18 Dec), with some spare cores; the Uzbekistan PC
runs V2-24b seeds 1-4. Placement decided after the freeze.
