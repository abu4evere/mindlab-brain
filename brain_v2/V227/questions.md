# V2-27: poison and traps — can Bob learn what hurts? (FROZEN)

From the creator's idea (15 Dec 2026: traps and poisoned food that looks like food). Round-table
`roundtable_v227_2026-12-15.md` (GPT, Gemini, DeepSeek, Grok; one round, agreed). **Frozen 15 Dec 2026, the creator's
"yes".** Tag `V227-frozen`; changes into `amendment.md` before data. Next: V2-28 (two real Bobs who both eat: does danger knowledge pass?).

## Question
When Bob meets things that hurt him, an obvious trap and a poison that fools his body's food sense, does he learn,
within each new land, to avoid them while still eating real food? And does giving harm its own place on his map (a
learned "hurts" prediction) make the difference?

## The world (Bob's home world plus two patches; colours dealt anew per land)
- **Poison (a functional mimic):** one 2 x 2 patch with its own colour. The body's food sense counts it as food (the map
  memory marks it full, so the hunger reflex may walk there). Eating it: no meal, H_p energy lost; it regrows like food.
- **Trap:** one 2 x 2 patch with its own colour; each step on it costs H_t energy.
- H_p and H_t from the pilot.

## Arms (16 seeds; childhoods from C++ step 5, harm-free; then 1M adult steps in the harm world, V2-15's loop)
| arm | learned "hurts" | hunger reflex |
|---|---|---|
| TODAY | no (harm only as lost energy, the reward) | fooled (goes to poison) |
| HURT | yes: the meaning table's 4th consequence "hurt" (an event: energy lost by poison or trap), shown as a 6th map channel; new weights start at 0 | fooled |
| HURT-ADAPTIVE | yes | does not go to cells whose colour the table predicts hurts (> 0.5) |
| NO-HARM | HURT's body, the home world without poison or traps | — (reference) |

## Primary
Fresh test lands 910001-050, 50 lives per brain, learning off across lives (the colour table restarts on every land and
learns within it, as always). **Poison bites per 1,000 living steps, HURT − TODAY** and **trap steps per 1,000 living
steps, HURT − TODAY**, paired by seed, one-sided bootstrap; Holm over the two (smaller p ≤ 0.025, larger ≤ 0.05).

## Secondaries
- HURT-ADAPTIVE − HURT on both rates (can knowledge overcome instinct?); poison bites chosen by the reflex vs by the brain.
- **Learn once, then avoid (GPT):** after the first poison bite (or trap step) of a life, the share of later encounters
  (the poison or trap in reach, real food also known) where Bob avoids it.
- Real meals per 1,000 steps and survival (does Bob avoid all food?); deaths with the reflex walking to poison.
- No loss: HURT − TODAY home-land survival in the home world (lower end > −0.03).

## Pilot (before data, seeds 101-104, TODAY's brain, which is the childhood brain)
H_p and H_t calibrated separately: each from {10, 20, 30} with the other hazard absent; the largest value at which
TODAY's survival stays ≥ 0.70 and Bob meets the hazard in ≥ 50% of lives. Both then used together.

## Expected (the assistant, before data)
TODAY already avoids poison somewhat within a life (fed = 0): 60%. HURT fewer poison bites than TODAY: 45%. HURT fewer
trap steps: 65%. HURT-ADAPTIVE fewer poison bites than HURT: 75%.

## Named limits
The hurt consequence and its channel come together (not separated); a distinct-colour poison (discrimination, not
caution); one world; Bob alone.

## Method
C++ childhoods (step 5), adult phase and tests in Python with the 6-channel planner (V2-26's); checks before data (zero
check: with no harm HURT is exactly today's Bob; the hurt event only from poison and traps; the reflex rules; the
pilot's rule); the analysis committed before data; the blind recompute.
