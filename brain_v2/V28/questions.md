# V2-8: Bob from his best parts (FROZEN)

**Frozen** 2 Dec 2026 (tag V28-frozen) with **the creator's sign-off** in chat: "go ahead" (to the assistant's recommendation after the round-table `roundtable_v28_2026-12-02.md`: add the no-bump arm with 8 seeds, keep the −0.03 margin, report survival with and without the surprise rule and the mid-life colour swap). Any implementation detail not fixed below is recorded in `amendment.md` before any study data.

**Why.** The creator's order (1 Dec): V2-6, the Levin test, then "Bob from his best parts". V2-7 showed that only W3p's
detour planner (MoveVIN with balanced bump lessons, "MBb") finds new routes on the map (planner alone: detours 1.000,
a wall on the way 0.980, denser lands 0.948, against the current Bob's 0.278 / 0.656 / 0.075), follows needs best, and
costs nothing in any other space tested. But MBb grew up in W3n's world, where Bob is told what every colour means. The
current Bob (RMS, W3r) learns the meanings himself on every new land (fresh-land survival 0.859), and with V2-1's surprise
rule he survives a mid-life colour swap (0.851). The best parts have never lived in one Bob.

**Question.** Does a Bob grown with MBb's planner in W3r's world (learning what colours mean) keep both abilities:
MBb's detours **and** RMS's learned meanings?

## The one new Bob (BEST), seeds 1-16
- **The recipe is W3r's RM run, unchanged** (W3n's HR body with both reflexes, the scripted parent until 2.4M steps,
  the replay, the kept copy, 4M steps; W3r's world: colours dealt anew on every land, the meaning table learning from
  bumps, meals and rest), **with one change: the brain is W3p's MBb** (MoveVIN, its "can I enter here?" filter learning
  from balanced bump lessons while training). The colour table is trained as RM's was (plain counts); the surprise rule
  is a test-time switch, as in V2-1 and V2-7.
- **NOBUMP (the council's ablation; seeds 1-8):** the same recipe with MoveVIN but **no bump lessons** (its "can I
  enter here?" filter is learned only through the ordinary actor-critic training, as W3p's MV): does the bump-trained
  filter still carry the detours in the colour world?
- **References, not retrained:** RMS (W3r's RM kept copies, seeds 1-16) and MBb (W3p's kept copies, seeds 1-8), tested
  with the same code.

## Measures (per seed; paired by seed; 95% bootstrap over seeds, 10,000 resamples)
1. **Primary A, the detours are kept:** BEST − RMS on V2-7's R2 (planner alone); a gain if the lower end > 0.
2. **Primary B, the meanings are kept (no-loss):** fresh-land survival (W3r's primary: lands 910001-050, colours dealt
   anew), BEST − RMS lower end above −0.03.
3. **"Best parts" = both A and B.**
4. **The Levin profile:** V2-7's full battery on BEST (both columns), with and without the surprise rule; reported
   against V2-7's results for RMS and MBb. Expected reading: level 2 on the map and in needs (planner alone), beliefs
   provisional with the surprise rule.
5. **The ablation:** BEST − NOBUMP on seeds 1-8 on R2 (planner alone) and fresh-land survival (paired, 95% bootstrap).
6. Secondaries (also): fresh-land survival with and without the surprise rule; the mid-life colour swap with and without
   it (V2-7's BELIEFS test);  the Bob Profile (8 tests) against RMS; the mid-life colour swap with the surprise rule; the reach probe;
   BEST against MBb on seeds 1-8 (does the meaning world cost the detour planner anything?); the "can I enter here?"
   filter's wall/open gap (W3p's mechanism measure).

## What each result would mean
- **Both kept:** BEST becomes the main Bob for every later study (the adult-learning fix next, then the light cone).
- **Detours kept, meanings lost:** MoveVIN and the meaning table interfere; the next step is to find where (for
  example the filter reading the table's uncertain wall predictions).
- **Meanings kept, detours lost:** the bump lessons do not work through learned meanings; the filter may need the true
  wall information it had in W3n's world, which would be a written crutch to remove later.
- **Neither:** combining parts is not free; the parts must be redesigned together.

## Checks before data
1. Zero check: with BEST's brain switched to DriveVIN and the bump lessons off, the training reproduces W3r's RM run
   bit for bit on a short stretch (same machine).
2. With the meaning table replaced by the true kinds and W3r's world by W3n's, BEST's training reproduces W3p's MBb run
   bit for bit on a short stretch.
3. The bump lessons happen only while training, balanced as in W3p; the kept copy is taken as in W3r.
4. Determinism and resume.

## Compute and time
16 childhoods of 4M steps (about the cost of W3r's or W3p's runs, roughly 10-18 hours each) on Oracle (16 at once) and
Google (8), then tests (the V2-7 battery and the Bob Profile, a few hours). About 1.5-2 days in all; everything
downloaded before about 15 Dec (the cloud credits end about 19-20 Dec).

## Expected (the assistant, before data)
Primary A (detours kept), about 75%. Primary B (meanings kept), about 65%. Both, about 55%. BEST at level 2 on the map
(planner alone), about 65%.

## Limits (named now)
- One combination, one recipe; no search over settings.
- BEST still has the written reflexes and a written parent in childhood; retiring them is later work.
- No adult learning: this builds a better starting Bob; it does not make him learn as an adult (V2-6, V2-7's turned
  keys).
