# LV1 draft: testing predictions of Levin's framework in a fully known system (DRAFT, not frozen)

**Status:** draft, 4 Dec 2026, for the council and the creator. The creator (4 Dec): test Levin's ideas in our research
and tell him the result; "yes draft it after the pilot". Source: Levin, "Ingressing Minds" (Philosophies 2026, sent to
the creator by Levin; note `D:\acl\docs\research\levin_ingressing_minds_2026-12-04.md`).

## What this can and cannot test (named first)
- **Cannot:** the "Platonic space" itself (where an ability comes from). A competence nobody programmed is also
  explained by ordinary emergence or by parts of our design we did not notice. No result here proves or refutes it.
- **Can:** three predictions his framework makes about minimal systems, in a system where every rule is known ("nowhere
  to hide", his section 5.5): (1) unprogrammed problem-solving appears when a goal is blocked (his sorting algorithms'
  "delayed gratification" around a broken cell); (2) some competence exists before any training (his random gene
  networks that can already learn); (3) the gap between what we put in and what comes out can be measured.
- The finding is worded as "consistent / not consistent with the framework's prediction", never "Levin is right/wrong".

## Agents (all tested, none trained here; 16 seeds each where they have seeds)
| agent | what it is | what we put in |
|---|---|---|
| **BEST** | V2-8's main Bob (kept copies 1-16), surprise rule off | the body, the drives, the recipe, 4M steps of childhood |
| **NAIVE** | BEST's brain with its starting (random) weights, before any training (the same 16 seeds) | the body and the architecture only |
| **RAND** | random moves through the same body (V2-7's control) | the body only |
| **SCRIPT** | W3's scripted forager (V2-7's control): written rules for walking to food | rules for everything it does |
Each agent is tested with the planner alone (reflexes off) and with the body (reflexes on), as V2-7 did.

## Tests (V2-7's battery code where it exists; one new test)
1. **R2 and R5d (detours):** the only way to the food first leads away from it (V2-7). Levin's "delayed gratification".
2. **BLOCK:** a wall appears on Bob's route mid-walk (V2-7), with its sham wall off the route.
3. **BROKEN-MOVE (new, the closest copy of his broken cell):** from step 3 of a walk to food, one move direction
   silently does nothing (Bob stays where he is), chosen as the first direction on Bob's shortest path at that moment; a
   sham breaks a direction that is on no shortest path. Measured: reaching the food within 3 x the remaining path, and
   whether the path taken differs from the undisturbed one. No rule anywhere tells any agent that a direction broke.
4. **Survival lives** on fresh lands (V2-7's BARE), for scale.

## Measures (proposed)
Per agent and seed, the success rate per test; paired by seed where both agents have seeds; 95% bootstrap over seeds.
- **Prediction 1 (unprogrammed workarounds):** BEST − RAND and NAIVE − RAND on BROKEN-MOVE and BLOCK (disturbed),
  lower end above 0; with the sham (disturbed − sham) showing the disturbance actually costs something.
- **Prediction 2 (competence before training):** NAIVE − RAND on R2, BLOCK, BROKEN-MOVE and survival, lower end above 0.
  Read with care: NAIVE's planner is our design (its value-spreading loop is built in), so a NAIVE competence is
  "from the architecture we wrote", which is exactly the question Levin asks about structure versus content.
- **The delta (prediction 3, descriptive):** for each agent, what we put in (rules, rewards, training) beside what it
  does on the barrier tests; SCRIPT marks what explicit rules give, RAND what nothing gives.

## Expected (the assistant, before data)
BEST beats RAND on BROKEN-MOVE: about 70% (it replans every step on its map, and its stochastic policy can step
around). NAIVE beats RAND anywhere: about 35%. Any agent shows a workaround SCRIPT's rules do not cover: about 40%.

## Cost
Tests only: 4 agents x 16 seeds x the battery, a few hours on one cloud machine. No training.

## Questions for the council
1. Is BROKEN-MOVE a fair copy of Levin's broken cell, and is the sham right?
2. Is NAIVE a meaningful "before training" agent, given that its architecture is ours?
3. What result would be worth reporting to Levin, and how should the claim be worded?
