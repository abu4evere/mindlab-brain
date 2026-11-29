# V2-5: a new childhood with the goal layer built in from birth (FROZEN PLAN)

**Frozen** 29 Nov 2026 (tag V25-frozen) with **the creator's sign-off** in chat: "yes go ahead freeze it and start"
(to "Do you sign off V2-5?"). Council: `roundtable_v25_2026-11-29.md` (GPT, Gemini, DeepSeek, Grok; two rounds). The
binding plan is the draft below **as changed by the "PROPOSED FINAL PLAN" section at the end**; where they differ, the
final section wins.

**DRAFT, not frozen.** The creator's decision, 29 Nov 2026, after V2-4: "ok lets go with B" (a new childhood with the
new parts built in, instead of adding parts to the adult brain). Next: the round-table council (GPT, Gemini, DeepSeek,
Grok), then the creator's sign-off, then the plan is frozen (tag V25-frozen) before any code or data.

## Why
Three Brain v2 negatives with one shape (`brain_v2_roadmap_draft.md`):
- V2-2: a goal layer added to the adult walker and fine-tuned for 1M steps was not used (GOAL − GOAL-ABLATE +0.004);
  its findings named "goals learned during childhood rather than adulthood" as a next step;
- V2-3: free adult learning wore down old abilities;
- V2-4: protected adult learning kept them and learned nothing new.
People do not add a prefrontal cortex in adulthood; their parts grow up together. The cleanest test of option B is to
take the **same part that failed as an adult add-on** (V2-2's goal layer) and grow it in from birth, with everything
else as close to the old childhood as possible.

## Question
If Bob's walker is raised from a random start with the goal layer present from birth, in a childhood world that has
things, hands and a station (so goals can mean something), does it learn to use the goal, while keeping the old
abilities?

## The childhood (W3n's recipe, the one that made the RMS walkers)
- **Recipe unchanged:** W3n's HR arm (W3m's SL: W3k's run R, 4.0M steps, fade at 2.4M, the sleep reflex, the hunger
  reflex at energy 80), the walker's own actor-critic update and its own drive reward, unchanged (no new reward).
  Seeds 1-16, the same seeds as RMS, so each new walker starts from the same random weights as its RMS sibling.
- **The childhood world:** W3n's world plus CW2's things, exactly (A and B spots, 2 hands, take / drop / use /
  operate(k), K = 4 shuffled per land, the station where the join works, C = 2 food meals), with CW1's consequence
  model live in every life (counts reset at birth, as in CW1/CW2). The same world for every arm.
- **No carry reflex** in any arm (it is what a goal would replace; V2-2's GOAL arms had none either).

## Arms (3 x 16 childhoods of 4M steps)
| arm | goal layer and level during childhood and test |
|---|---|
| **CHILD-GOAL** | V2-2's part exactly: a sixth map layer marking the place the consequence model's EXPERIENCED value runs through (CW2's GUIDE rule, never the untried bonus), and a fourth level g = that value / (2 x MEAL), capped at 1; the new weights start at 0 like V2-2's |
| **CHILD-NOGOAL** | the same childhood world, the goal layer always empty (the control: it separates the goal part from the new world) |
| **CHILD-SHAM** | a distance-matched wrong place (CW2's sham rule), same g |
| GOAL-ABLATE (test only) | CHILD-GOAL's walker tested with the goal layer and g set to 0 |
Cited, not rerun: RMS (the old childhood) and V2-2's adult GOAL / FT-NOGOAL walkers.

## Measures (proposed)
Per seed the mean over 50 lives; paired by seed; 95% bootstrap over 16 seeds, 10,000 resamples.
- **Primary: chains per life on CW2's test lands (990001-050), CHILD-GOAL − CHILD-NOGOAL**, a gain if the lower end is
  above 0.
- **Does it use the goal (key secondary):** CHILD-GOAL − GOAL-ABLATE and CHILD-GOAL − CHILD-SHAM, lower ends above 0.
  The finding "the brain learned to use the goal" needs the primary AND CHILD-GOAL − GOAL-ABLATE.
- **Child against adult (descriptive; different walkers):** CHILD-GOAL's goal use (− ABLATE) beside V2-2's GOAL
  (+0.004); chains beside V2-2's GOAL and the carry reflex (GUIDE-REFLEX).
- **No-loss gates:** the Bob Profile (the 8 tests, each test's main 0-1 score) of each new walker against its RMS
  sibling, no lower end below −0.05; plain-land survival (W3r lands) against RMS, lower end above −0.03.
- **Retirement test (V2-2's rule):** the carry reflex can be retired only if CHILD-GOAL matches GUIDE-REFLEX in chains
  (lower end above −0.2) and survival (above −0.03) and passes the no-loss gates.
- Secondaries: snapshots at 1M, 2M, 3M (chains, goal use); the share of lives and steps with the goal active during
  childhood; ||Wg||; survival and lifespan in CW2 lands.

## Checks before data (proposed)
1. Zero check: with the goal weights at 0 and no things in the world, the new training code reproduces W3n's HR training
   of seed 1 bit for bit for the first 100k steps.
2. With things but the goal layer empty, CHILD-NOGOAL's code path matches CHILD-GOAL's except the goal channel.
3. The goal layer marks only experienced-value places; the sham is distance-matched (CW2's checks reused).
4. Determinism and resume.
A short pilot (seeds 1-2, 400k steps, not reused) times a run and records how often the goal is active in childhood.

## Expected (before data, the assistant)
Primary above 0: about 40%. CHILD-GOAL − GOAL-ABLATE above 0: about 45%. No-loss gates passed: about 35% (a different
childhood world makes a different walker; the profile can move either way).

## Limits (named now)
- Two things differ from RMS's childhood: the world with things and the goal layer. CHILD-NOGOAL isolates the goal; any
  comparison with RMS mixes both.
- The drive reward pays energy only below 150 of 200 (V2-2's main worry): a fed walker gets little reason to follow a
  goal. Kept unchanged here (no new reward); a hunger-scaled goal level (Gemini's V2-2 fallback) is a question for the
  council.
- One part. A varied childhood (several worlds) is a separate candidate (below).

## Open questions for the council and the creator
1. Is the goal layer the right first part to grow in, or should the first new childhood be a **varied childhood**
   (several worlds, so the brain learns to adapt within a life; V2-3/V2-4's lesson), or both at once?
2. Keep the reward unchanged, or use the hunger-scaled goal level?
3. 3 arms x 16 seeds of 4M steps (about 48 runs; roughly 2-3 days on Oracle and Google) or fewer seeds?

## Compute and timing
48 childhoods of 4M steps plus tests and the Bob Profile, on Oracle (16 threads) and Google (8); about 2-3 days by
earlier run times, well before the cloud credits end (about 19-20 Dec). Every result downloaded before about 15 Dec.

---------------------------------------------------------------------------------------------------------------------
# PROPOSED FINAL PLAN (after the round-table, `roundtable_v25_2026-11-29.md`); becomes `questions.md` (tag V25-frozen)
# only after the creator's explicit yes

Everything above stays as the record. Changes from the draft, all from the council:
1. **Goal layer first, isolated** in CW2's world (4/4); a varied childhood is a later study (V2-6).
2. **g exactly as V2-2** (experienced goal value / (2 x MEAL), capped at 1); **no hunger scaling** (4/4: the walker's
   hunger level s already multiplies the Ws lens, so hunger-gated goal use can be learned). CHILD-NOGOAL: goal channel
   empty and g = 0. CHILD-SHAM: the distance-matched wrong place **with the same g** (as V2-2).
3. **Two test-only ablations** of CHILD-GOAL's walker: **ABLATE-ALL** (goal channel and g = 0; V2-2's GOAL-ABLATE, so
   the numbers compare) and **ABLATE-PLACE** (goal channel 0, g kept; GPT, Gemini).
4. **Readings:** "learned to use the goal" needs the primary (CHILD-GOAL − CHILD-NOGOAL lower end above 0) AND
   CHILD-GOAL − ABLATE-ALL lower end above 0. "Uses the place information" additionally needs CHILD-GOAL − CHILD-SHAM
   lower end above 0 (GPT). Success means learned goal pursuit, not goal generation (GPT).
5. **16 seeds** (4/4). The pilot (seeds 1-2, 400k steps, never reused) only times a run and checks the logs.
6. **Diagnostics, fixed now (DeepSeek, GPT, Gemini):** per life, steps with g > 0, joins, steps hungry (s > 0); the share
   of goal-active steps that move closer to the goal, hungry vs fed; drive reward in the 50 steps after goal steps,
   hungry vs fed; the goal-channel weight norm and its mean gradient size per 100k steps; all at snapshots 1M, 2M,
   2.4M (the parent leaves), 3M and 4M.
7. **Named limit (GPT):** the parent (W3's scripted forager, copied every 4th step for the first 2.4M steps) knows
   nothing of things or goals; the same for every arm. The child's own learning runs on every step throughout.
8. The new goal weights start at exactly 0 (as V2-2), so every other weight starts as its RMS sibling's (check 1).

Expected (the assistant, after the council): primary about 35%; "learned to use the goal" (primary and ABLATE-ALL)
about 30%; no-loss gates about 35%. Council: GPT 35%, Gemini 40%, Grok 45-50%, DeepSeek 25-30%.
