# V2-27 (DRAFT, not frozen): poison and traps — can Bob learn what hurts?

**Status: draft by the assistant, 15 December 2026**, from the creator's idea ("can we put trap ... first just trap ...
second one more looks like food lets say poisoned food ... does Bob learn to distinguish the actual food with that
poisoned food?", the creator: "yes go ahead"). Needs the round-table, a frozen plan and the creator's yes. Next after
it: V2-28, two real Bobs who both eat, with poison and hidden food (does danger knowledge pass between them?).

## Why
Bob learns what colours mean on every new land (W3r's meaning table: for each colour, does it block, feed, rest?), but
nothing in his world hurts him except hunger and tiredness. Real worlds have harmful things, some obvious (a trap) and
some disguised (a mimic: poison that looks like food). The old thorn study (W3h, 17 Nov, an older brain) found pain
teaches avoidance (40% fewer thorn steps). Today's Bob has never met harm, and never a mimic.

## The world (Bob's home world, plus two new kinds of cell; colours dealt per land as for the others)
- **Poison patch (a mimic):** one 2 x 2 patch with its own colour. The body's food sense counts it as food (it "looks
  like food": the map memory marks it as food, so the hunger reflex may walk there). Eating it gives **no meal and costs
  H_p energy**; it regrows like food. Its colour differs from real food, so learning can tell them apart.
- **Trap patch (obvious but unknown):** one 2 x 2 patch with its own colour; stepping on it costs H_t energy.
- H_p and H_t set by a pilot (before data) so that today's Bob survives at least half his lives (the V2-25 lesson: check a
  world is survivable first).

## The body change (one change, in the meaning table only)
- **HURT arm:** the meaning table gains a 4th consequence, "hurt" (did this colour cost energy without a meal?), and a 6th
  map channel shows each remembered cell's predicted hurt, as the wall/food/shelter channels show theirs. The new filter
  weights start at 0 (zero check: with no poison or trap, the arm is exactly today's Bob).
- **TODAY arm:** today's Bob. Poison can still be told apart, because the table learns "eating this colour did not feed
  me"; traps only through the energy they cost (the reward).

## Arms (16 seeds each; childhoods from C++ step 5; then 1M adult steps in the poison world, V2-15's loop)
TODAY, HURT; and NO-HARM (HURT's body in the home world without poison or traps; the reference for what harm costs).

## Primary (proposed)
On fresh test lands (learning off; the meaning table still learns within each life, as always): **poison bites per
life, HURT − TODAY** (lower is better), and **trap steps per 1,000, HURT − TODAY**.

## Secondaries (proposed)
Survival; real meals; the learning curve within a life (bites in the first vs last third: does Bob stop after the first
bite?); does the hunger reflex drag Bob to poison (bites the reflex chose vs the brain chose); no loss on home lands.

## Questions for the round-table
1. Should the hunger reflex, which walks to remembered food when energy is low, also be fooled by the poison (realistic:
   the body's instinct sees food), or follow only learned meanings (then the reflex learns too)?
2. Is "different colour" a fair mimic? (Colours are categories here: nothing is "similar" to food except by meaning.)
   Or should poison sometimes share the food's colour (then caution, not discrimination, is the right answer)?
3. Is a "hurt" consequence plus channel the right body change, or should harm be felt only as energy (TODAY) and the
   brain left to learn it?
4. Primary measures and the pilot rule for H_p and H_t?
5. Anything fatal?

## Expected (the assistant, before data)
TODAY already learns to avoid poison within a life (fed = 0): 60%. HURT fewer poison bites than TODAY: 45%. HURT fewer
trap steps than TODAY: 65%.
