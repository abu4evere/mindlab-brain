# V2-15: The tomorrow test (can Bob fill up before a lean time?) (DRAFT; not frozen)

**Status: draft, 10 Dec 2026.** Not frozen. Next: the round-table (GPT, Gemini, DeepSeek, Grok), the creator's
sign-off, then a feasibility pilot (oracles only), checks and the frozen analysis before any brain data.

**Where it comes from:** the creator's "tomorrow test" idea (store food / fill up before a winter); the council ranked
it next after the LP fix (round-table 9 Dec); V2-14 found the adult learner at a plateau (about two-thirds of the
oracle) and pointed here; V2-7 found Bob's reach halves at about 25 steps.

## Why
- **ACL's oldest wall.** ACL's people lived hand to mouth: they stopped foraging when fed (U1: hunger is zero at two
  weeks of food, exactly where storing became possible), held a ninth of their winter (W1, P1), and preparing removed
  the hunger that taught it (E9.3). Nothing in them looked past the next hunger.
- **Bob has the same shape.** His reward is the drive below his setpoint (energy 150 of a possible 200). Eating when
  above 150 pays nothing now; it only helps later. With gamma 0.97 the future halves about every 23 steps, so a winter
  150+ steps away is almost invisible to him.
- **This needs no new body part.** The body already has a reserve: energy can rise to 200 (EMAX) while the setpoint is
  150. So "filling up" is possible today; the question is whether a brain learns to do it, and why or why not.

## Question
In a world with a lean season that comes with a warning, does Bob **fill up before it** (eat past his setpoint when
the warning comes), and so survive it? Is that **anticipation** (tied to the warning) or just a general habit of eating
more? And does a **longer horizon** (caring further ahead) make the difference?

## The world W ("winter"), BEST's home with one change
W3r's world (colours dealt anew on every land), normal metabolism (no 1.5x), life 3,000 steps, plus a season clock:
- **Winters:** two per life, at fixed steps (proposed: 900-1,079 and 2,100-2,279, length L = 180). During a winter no
  food cell is full (eaten cells do not regrow; full cells stay empty).
- **Autumn (the warning):** the 200 steps before each winter, food regrowth time doubles, so the land holds visibly
  fewer full food cells. This is the only cue; Bob sees it through his own map (the food channel). No clock input.
- **Why L ~ 180 (to be fixed by the feasibility pilot, before any brain runs):** a body entering at 200 lasts about 200
  steps; one entering at the setpoint (150) about 150. L must lie where filling up is needed AND enough to survive.
  Rule 12 (feasibility first): the pilot sets L, not Bob's results.

**World U ("surprise winter"), the control for anticipation:** the same two winters of length L, the same autumn
regrowth change, but the autumn comes at a random place in the life that is **not** followed by the winter (the winter
starts at an independent random step, no closer than 300 steps to the autumn). The same total food, the same lean
time; the warning carries no information. Filling up in autumn pays here only by luck.

## Feasibility pilot (oracles; no brains; fixed now)
Two fixed-rule ORACLE foragers (CC2's oracle: sees the true food, walls and shelter): **O-FED** eats only when below the
setpoint; **O-FILL** also eats to full during autumn. On pilot lands 999101-999150, for L in {150, 165, 180, 195, 210}:
choose the **smallest L** at which O-FILL survives both winters in at least 0.90 of lives AND O-FED in at most 0.50.
If no L qualifies, the study stops and returns to the creator (the world cannot show a need to plan ahead).

## Arms (16 seeds each; BEST's kept copies, V2-8; reflexes on; surprise rule off)
| arm | world | learning (1M adult steps, V2-9's FREE rule: BEST's own actor-critic, 64-step segments) |
|---|---|---|
| FROZEN | W | none (tests only) |
| FREE | W | gamma 0.97 (as BEST) |
| LONG | W | gamma 0.995 (the future halves about every 140 steps; "a bigger light cone"); everything else as FREE |
| FREE-U | U | as FREE |
| LONG-U | U | as LONG |
The planner's own look-ahead (MoveVIN's learned gamma, K = 30 rounds) is unchanged in every arm; only the learner's
discount differs. (Question for the council: should LONG also lift the planner's gamma floor?)

## Measures (per seed, mean over 50 test lives; 95% bootstrap over 16 seeds, 10,000 resamples)
Test lands W 996001-050, U 995001-050 (never trained on); home 910001-050.
- **Primary 1, the tomorrow behaviour:** the **fill-up index** = mean energy at winter onset (W). LONG - FROZEN and
  FREE - FROZEN, lower end above +10 energy (a third of a meal's worth beyond chance-level eating).
- **Primary 2, it is anticipation:** the **autumn signature** = (share of meals eaten above the setpoint in autumn) -
  (the same share at other times). In W, LONG - LONG-U (and FREE - FREE-U), lower end above 0. A general "eat more"
  habit raises both worlds alike; anticipation shows only where the warning means something.
- **Primary 3, it matters:** survival through both winters, W, arm - FROZEN, lower end above 0.
- **No loss (the gate after every step):** home fresh-land survival (body on) and A5s / R2 vs FROZEN, as V2-9 (lower
  ends above -0.03 / -0.05).
- **Secondaries:** the brain share against O-FED and O-FILL (CC2's method); energy across the life (curves); where
  meals above the setpoint happen; the critic's value at autumn vs mid-season (does his value "see" winter coming?).

## Predictions (written before data)
- FREE does not fill up (horizon too short): about 70%.
- LONG fills up in W more than FROZEN: about 40%.
- If LONG fills up, it is anticipation (W > U signature): about 50%.
- No home loss for FREE (V2-9 found none): about 75%; for LONG: about 55% (a longer horizon can unsettle old values).

## Why each part is there
- **U** stops "eats more" from passing as "plans ahead" (E13R's lesson: a general habit spread, not preparation).
- **LONG vs FREE** tests the horizon idea directly, with one number changed.
- **The oracles** keep the world honest: L is set so filling up is necessary and sufficient before any brain is seen.

## Compute
5 arms x 16 seeds (FROZEN tests only): 64 training jobs of 1M steps (about 2-3 h each on Oracle, 16 at once: about
10-12 h), then tests. Must finish and be downloaded before about 15 Dec (credits end about 19-20 Dec).

## Open questions for the council
1. Is the autumn cue (slower regrowth, seen on the map) fair, or does it make the task too easy or too hidden?
2. Is gamma 0.995 the right single change for "a longer horizon", or should the planner's gamma move too?
3. Is 1M steps of adult learning enough when a winter comes only twice a life (about 660 winters in 1M steps)?
4. Should a "body only" arm (no learning, but the hunger reflex eats to EMAX in autumn) be added as a ceiling for the
   reflex route, or would that be writing the answer in?

---------------------------------------------------------------------------------------------------------------------
## Proposed changes after round 1 of the round-table (10 Dec 2026; `roundtable_v215_2026-12-10.md`)
All four members voted "run with changes". The assistant's proposal, from their points and the code checks:
1. **The warning becomes a body sense, and autumn is no longer scarce** (Gemini, GPT, DeepSeek; code checks 2-3). The
   food channel is binary and looks pass through the meaning table, so neither slower regrowth nor a new colour reaches
   Bob as a warning; doubling regrowth also made autumn scarce. Instead: a **season sense** a, a fourth body level beside
   hunger, fatigue and curiosity, rising from 0 to 1 over each autumn's 200 steps and 0 otherwise (like day length,
   which real animals use to fatten before winter). It enters the planner's reward map the way the other levels do, with
   new weights Wa (9 x 5 numbers, starting at 0, so FROZEN ignores it and learning must find it). Food regrowth is
   unchanged in autumn. In U the same sense rises at random times unrelated to winter.
   Risk recorded: V2-6 found a new input not learned even when it paid (before V2-9's adult learning); a NO here may
   repeat that.
2. **Winter onset random in W too** (Gemini): two winters per life at random times (at least 400 steps apart, autumn
   always the 200 steps before); in U, autumns and winters are placed independently. No clock-like timing to latch on to.
3. **Probes at test** (GPT): W-trained brains also tested on lives with autumn but no winter, and winter with no autumn
   (matched lands). Anticipation = fills up after a warning even when no winter follows, and not before an unwarned one.
4. **A positive control, never evidence** (GPT, Gemini, DeepSeek; Grok against): FROZEN BEST plus a written rule "when
   the season sense is up, walk to known food even when fed" (tests only). It shows whether Bob's body and planner can
   fill up when told when; it is not counted for any claim.
5. **Learning curves** (GPT, Grok, Gemini): snapshots at 250k, 500k, 750k, 1M; if the measure is still rising at 1M, a
   NO is read as "inconclusive", not "cannot".
6. **Feasibility extended** (DeepSeek): besides O-FED / O-FILL, FROZEN must survive both winters in at most 0.50 of
   pilot lives, so there is room to gain.
7. **LONG unchanged in kind** (code check 5): learner gamma 0.995; the planner's own gamma g keeps learning in every arm,
   as in V2-9, and is reported.
Primary 2 now reads the season sense: (share of meals above the setpoint while a > 0) minus (share otherwise), W arm
minus its U twin. Arms and compute unchanged (64 training jobs).
