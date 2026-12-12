# V2-17: Hunger that remembers, fixed (DRAFT; not frozen)

**Status: draft, 12 Dec 2026.** The creator: "do the fixed version first send it to council". Next: the round-table,
the creator's sign-off, a predictor-only gate, checks and the frozen analysis before any data. Must finish and be
downloaded before about 15 Dec; reuses V2-15/V2-16's world, lands, seeds and comparison arms (FROZEN, FREE, ANTIC).

## Why
V2-16 (final): the slow hunger memory learned the **opposite sign** (the season sense predicted *less* hunger, in every
seed) and stayed silent, so Bob behaved exactly like plain learning. Three build faults, found after the data:
1. **Death counted as no hunger** (the memory's value after death was 0; Bob's reward treats death as the worst drive).
   About 90% of test lives ended before the last winter was over, so winters looked like the *end* of hunger.
2. **Felt hunger too weak:** h = 0.005 (V - Vbar) could rarely exceed the real deficit.
3. **One moment only:** a linear readout of the body's levels now cannot tell how long a sense has been up.

## Question
With those three faults fixed, does the memory learn that the warning foretells hunger, and does Bob then **fill up
before a warned winter**, as **anticipation** (not a general habit), **beyond plain learning**?

## The memory, fixed (everything else as V2-16)
- **Death is the worst hunger:** at death the memory's target is s + gs x Vmax, with Vmax = 1 / (1 - gs) = 200 (a full
  deficit for ever), matching the reward's rule that death is the worst drive.
- **Felt hunger on a natural scale:** h = clip((V - Vbar) / (Vmax - Vbar), 0, 1): how far the expected future lies from
  the usual toward the worst. No free gain number.
- **A sense of time (general, for every sense alike):** x adds a slow trace of each body level (exponential average with
  time constant 100 steps) beside its present value: x = (1, s, f, c, a, e, s~, f~, c~, a~, e~), 11 weights from 0.
  Nothing names winter or autumn; the traces are the same for every sense.
- Unchanged: TD(0), gs 0.995, eta 0.01 (inputs in [0, 1]), baseline Vbar (time constant 5,000), s_eff = max(s, h),
  reward unchanged, memory frozen at test, V2-15's FREE learner (1M adult steps, discount 0.97).

## A gate before the main runs (GPT's predictor-only diagnostic, V2-16 council)
The memory alone learns while FROZEN BEST lives in W and in U (it is read, never felt: s_eff = s), 200k steps, seeds
1-4. **Gate:** in W, h in the last 50 autumn steps minus h at other times above 0 on all 4 seeds, and above its U value
on all 4. If the gate fails, the study stops and returns to the creator (the memory still cannot learn the warning).

## Arms (16 seeds)
ANTIC2 (W) and ANTIC2-U (U); FROZEN, FREE (V2-15) and ANTIC (V2-16) reused.

## Measures (as V2-16)
P1 fill-up vs FROZEN (lower end > +10); P2 signature vs ANTIC2-U (> 0); P3 alive past the last winter vs FROZEN (> 0);
P4 fill-up vs FREE (> 0); YES = all four. Secondaries: probes AO vs WO; the memory's weights and h before winter vs
other times (W vs U); ANTIC2 - ANTIC (do the fixes matter?); no-loss gate vs FROZEN and FREE; the curve rule.

## Predictions (before data)
Gate passes: about 65%. The memory's h rises before winter in W: about 60%. ANTIC2 fills up beyond FREE (P4): about 35%.
Full YES: about 20%.

## Open questions for the council
1. Is "death = a full deficit for ever" the right fix, or does it make the memory fear every risky step?
2. Is the natural scale h = (V - Vbar) / (Vmax - Vbar) sensible, or still too weak or too strong?
3. Are slow traces of every sense a fair, general "sense of time", or do they smuggle in the season's structure?
4. Should TD(lambda) replace TD(0) now (two members suggested it in V2-16)?
5. Is the predictor-only gate the right guard, and is the whole thing still worth the last cloud day, or should the
   body test go first?
