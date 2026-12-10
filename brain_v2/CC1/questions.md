# CC1: the ceiling check — is it the brain or the body? (FROZEN PLAN)

**Frozen** 9 Dec 2026 (tag CC1-frozen) with **the creator's sign-off**: "ok go ahead" (to "Want me to plan it?" after
the assistant's proposal of a tests-only ceiling check). Tests only: no training, nothing in Bob changes, so no council.

**Why.** The creator (9 Dec): "we will never know when our brain is good enough maybe currently it might be good but the
problem is body ... When we know to switch from brain to body?" A body's ceiling can be measured: put the best brain we
have into the same body, and the worst, and see where Bob falls between them.

## Agents (same body: the HR body, reflexes as stated)
- **SCRIPT:** W3's hand-written forager ("the ceiling" in W3's own code). It reads the map memory with the true kinds
  (it knows what every colour means) and its own body. It plays without the reflexes, as in V2-7.
- **RAND:** random moves, with the body's reflexes on (V2-7's RAND, body column).
- **Bob:** the best trained brain for that world, reflexes on: BEST at home; at the hungry worlds, BEST frozen and the
  best adult learner there (V2-9's FREE for H, V2-12's STALE for the PN world).

## Worlds and data
1. **Home** (W3r's world): V2-7's and V2-8's existing LIFE_TEST lives (lands 900001-050; SCRIPT and RAND from V2-7,
   BEST body column from V2-8), seeds 1-16 where they exist. No new runs.
2. **H**, the hungry world (V2-9): new runs of SCRIPT and RAND on H's test lands 997001-050.
3. **PN**, the hungry world with puzzle and noise tiles (V2-12): new runs of SCRIPT and RAND on 995001-050.
   (SCRIPT and RAND need no seed: SCRIPT is deterministic, RAND uses the land's own generator, as V2-7's tests.)

## The measure
**Brain share = (Bob − RAND) / (SCRIPT − RAND)** in survival, per world, with a 95% bootstrap over the 50 lands
(10,000 resamples, seed 20261209; Bob's survival per land = its mean over the 16 seeds).
- below 0.7: the brain is the limit (brain work pays most);
- 0.7-0.9: both;
- above 0.9: the body (or world) is the limit: even the best brain we have could not do much better here.
Descriptive also: lifespan and meals per 100 steps for each agent.

## Limits (named now)
- SCRIPT is the best brain we have, not the best possible: it knows the colours for free (Bob must learn them), so in
  worlds with dealt colours it is an upper reference, not the true ceiling.
- Crafter is not measured here (no hand-written Crafter player exists); CX3 already showed random moves score about as
  well as Bob there (10.3% vs 9.3%), which is the sign of a body/interface ceiling.
- One body; three worlds.
