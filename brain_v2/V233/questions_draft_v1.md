# V2-33: a 1D eye for a 2D world, DRAFT v1

**Draft v1, 19 Dec 2026**, after the creator: "i think Bob's eye should see in 1D dimension since he is living in 2D
dimension. Our eyes see in 2D in 3D world just our brain convert that into 3D" (18 Dec) and "i think you gotta fix its
eye converting it to 1D view cuz if we do it at the end of the day our past results can change so lets go with just 1D
dimension view eye then the rest" (19 Dec). Not frozen: the advisers' round 1, the creator's yes, then freeze (tag
`V233-frozen`). All other studies are paused. The clean foundation (no parent, no walking reflexes, memory of colours
only) follows as V2-34 (`../V234/`), on the 1D-eyed Bob.

## Why
Audit item D1 (`AUDIT_meanings_2026-12-18.md`): Bob sees the 3 x 3 square around him **from above**, written straight
into a perfect map. A creature living inside a flat world could never see that way: it would see a **line**, things
hiding what is behind them, far things fainter; any map would be built by its brain from those lines and its own
movement. Changing the eye changes what every later Bob learns, so it comes first.

## The eye (body: a sense organ)
- **A ring of 32 light receptors** around Bob, looking out in 32 evenly spaced directions (360 degrees; Bob has no
  facing direction, since his moves are up, down, left, right). Each receptor's ray starts at the centre of Bob's cell
  and travels until it meets **the first thing** in the plane: a wall, a full food cell, the shelter (later, another
  Bob). Empty floor, and an eaten food cell, let light pass.
- **Each receptor reports two numbers:** the **colour** of what it meets (the colour dealt for that kind on this land)
  and its **brightness**, which falls with distance (1 / distance); nothing beyond **the fog, 5 cells**, is seen
  (brightness 0). Walls and things hide what is behind them.
- So Bob's eye is a strip of 32 coloured, more or less bright points: a 1D picture.

## The map-builder (body: built-in geometry, like a visual system that evolved)
Bob's planner still works on a map, so a built-in part of his brain turns each strip into map memory, using only
geometry and his own movement:
- **Where he is:** path integration from his own moves (a move that bumps leaves him in place); the map's frame is the
  land's grid (an approximation, noted: the start cell's place in that frame is given, as in BEST).
- **What each ray says:** the cells a ray crosses before its hit are recorded as **seen empty** (floor), the cell it hits
  as **seen with that colour**, each with the time; Bob's own cell too (he stands on it). Cells no ray reaches are not
  updated. It knows nothing about food, walls or shelter: only "a colour was seen there" and "light passed there".
- From there on, everything is as BEST: the meaning table learns per colour what it does (blocked, fed, rested, hurt),
  the map's channels are its predictions, the planner plans.
This replaces the 3 x 3 square seen from above. The rest of BEST is **unchanged on purpose** (the parent, the walking
reflexes and the memory's stored kinds are fixed one step later, in V2-34), so this study measures the eye alone.

## Arms (16 seeds each; childhood in the C++ engine, BEST's recipe)
- **OLD:** BEST as grown in step 5 (`fast/S5/output/C/C_CS_{seed}`), reused: the 3 x 3 view from above.
- **EYE:** BEST's whole childhood with the 1D eye (fog 5 cells) instead of the 3 x 3 view.
- **EYE-CLEAR** (diagnostic): the 1D eye without fog (light travels to the first thing however far).

## Tests (each kept copy, 50 lives each, nothing learns)
Fresh-land survival (Bob's fresh lands 910001-050) and test-land survival (W3's lands 900001-050), each arm with its own
eye, in the C++ adult engine.

## Primary (decision rule)
**EYE's fresh-land survival** (mean over the 16 brains; 95% bootstrap interval resampling brains; 10,000 resamples,
generator 0):
- **Adopted** if the lower bound is at least 0.80: the 1D eye replaces the 3 x 3 view for every later study (V2-34 on).
- **Adopted, weaker** if the mean is at least 0.50: it replaces the view, and the gap is reported.
- **Not yet** if the mean is below 0.50: the eye stays (the law asks for it), and V2-34 first finds out why (the fog,
  the map-builder, or learning), never by giving the view back.
Reported beside it: EYE - OLD (paired by seed), EYE-CLEAR - EYE (what the fog costs).

## Secondaries
Test-land survival; life length; meals per 1,000; share of steps hungry; how much of the map is known over a life (cells
seen at least once; at each step); how long until he first finds food and the shelter; wall bumps; what the meaning
table learned; the planner's map compared with the true land (cells right / wrong / unknown); speed per childhood.

## Expected before data (the creator fills in; Claude's guesses)
EYE adopted (lower bound >= 0.80): 65% (the parent and the reflexes still help); EYE-CLEAR at least as good as EYE: 70%.

## Build and compute
In `fast/life.cpp` (childhood) and `fast/adult.cpp` (tests): the ring of receptors (rays through the grid), the
map-builder, a switch between the 3 x 3 view and the eye. Checks before data: with the switch on the 3 x 3 view, the
engine equals step 5 bit for bit; the rays (a Python reference casts the same rays on test lands: the same hits,
colours, distances; walls hide what is behind them; nothing is seen beyond the fog); the map-builder writes only what
the rays crossed or hit; determinism. A pilot (seed 17, not a study seed) reports survival and map knowledge only. 32 new
childhoods (about 26-35 minutes each) + tests on the Azure VM (started for the run, stopped after; about 5 hours).

## Questions for the advisers (round 1)
1. Is a 360-degree ring of 32 receptors right, or should Bob have a facing direction and a narrower eye?
2. Should food and the shelter hide what is behind them (as walls do), and is "brightness = 1 / distance" a fair
   depth cue, or does it give away exact distances?
3. Is the fog (5 cells) needed, and is 5 fair? (The world is a 15 x 15 room with a few short inside walls.)
4. Is a built-in map-builder (geometry only) honest, or does it already give Bob too much (the grid frame, path
   integration, "light passed here = empty")?
5. What could make EYE look good or bad for the wrong reason?
