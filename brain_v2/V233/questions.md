# V2-33: a 1D eye for a 2D world (FROZEN)

**Frozen 19 Dec 2026 with the creator's "alr i like this way"** (draft v2, after the explanation of the map-builder and
the 360-degree ring; the map's frame kept on the land's grid for now, as the draft names it). Tag `V233-frozen`; any
change goes into `amendment.md` before the data it touches.

**Draft v2, 19 Dec 2026** (v1 kept as `questions_draft_v1.md`; round 1: `roundtable_v233_2026-12-19.md`). v1 after the creator: "i think Bob's eye should see in 1D dimension since he is living in 2D
dimension. Our eyes see in 2D in 3D world just our brain convert that into 3D" (18 Dec) and "i think you gotta fix its
eye converting it to 1D view cuz if we do it at the end of the day our past results can change so lets go with just 1D
dimension view eye then the rest" (19 Dec). 

v2 changes after round 1: an arm EYE-NEAR (the eye with the fog at the old 3 x 3 footprint) to separate seeing farther
from seeing in a line; tests with the eye switched off (EYE-BLIND) to see how much the parent and the reflexes carry; the
map's accuracy measured; the range sense named honestly (1 / distance gives exact distance); the map-builder fed only by
the receptors' outputs; corner, own-cell and eaten-food rules fixed; the map's frame named as a known limit. All other studies are paused. The clean foundation (no parent, no walking reflexes, memory of colours
only) follows as V2-34 (`../V234/`), on the 1D-eyed Bob.

## Why
Audit item D1 (`AUDIT_meanings_2026-12-18.md`): Bob sees the 3 x 3 square around him **from above**, written straight
into a perfect map. A creature living inside a flat world could never see that way: it would see a **line**, things
hiding what is behind them, far things fainter; any map would be built by its brain from those lines and its own
movement. Changing the eye changes what every later Bob learns, so it comes first.

## The eye (body: a sense organ)
- **A ring of 32 light receptors** around Bob, looking out in 32 evenly spaced directions (360 degrees; Bob has no
  facing direction, since his moves are up, down, left, right). Each receptor's ray starts at the centre of Bob's cell
  and travels until it meets **the first opaque thing**: a wall, a full food cell, the shelter (later, another Bob).
  Opacity is a physical property of the thing, the same in every land. Empty floor and an eaten food cell let light
  pass. Bob's own cell never blocks his own rays (he feels it underfoot instead: its colour, by touch).
- **Each receptor reports the colour** of what it meets (the colour dealt for that kind on this land) **and its
  brightness, 1 / distance.** Named honestly: with no noise this is an exact range sense (distance = 1 / brightness),
  generous perception but not meaning; an approximate depth sense is a later study. Nothing beyond **the fog, 5 cells**,
  is seen.
- **Corners:** a ray that passes exactly through the point where two diagonal walls touch is stopped (the gap is
  closed), the same rule in the engine and in the Python reference.

## The map-builder (body: built-in geometry, like a visual system that evolved)
Bob's planner still works on a map, so a built-in part of his brain turns each strip into map memory. It is fed **only
the receptors' outputs** (each ray's direction, distance and colour) and Bob's own movement; it never sees the world's
cells or the engine's ray paths:
- **Where he is:** path integration from his actual displacement (a move that bumps leaves him in place).
- **What each ray says:** the cells the ray crossed before its hit are recorded as **seen clear** (light passed: nothing
  opaque there; an eaten food cell is cleared this way), the cell it hit as **seen with that colour**, each with the
  time; his own cell from touch. Cells no ray reaches are not updated. It knows nothing about food, walls or shelter.
- From there on, everything is as BEST (the meaning table per colour, the map's channels as its predictions, the
  planner). The rest of BEST is **unchanged on purpose** (the parent, the walking reflexes, the memory's stored kinds:
  fixed in V2-34), so this study measures the eye.
- **A known limit, named:** the map's frame is the land's grid, so Bob's path-integrated position is placed in that grid
  (as if he knew where in the room he started), with no drift. A start-centred map (he knows only where he is relative
  to where he began) needs a larger map and a slower planner; it is listed as a later fix in the audit's order.

## Arms (16 seeds each; childhood in the C++ engine, BEST's recipe)
- **OLD:** BEST as grown in step 5 (`fast/S5/output/C/C_CS_{seed}`), reused: the 3 x 3 view from above.
- **EYE:** BEST's whole childhood with the 1D eye (fog 5 cells) instead of the 3 x 3 view.
- **EYE-NEAR:** the 1D eye with the fog at 1.5 cells (about the old 3 x 3 footprint): seeing in a line, with occlusion,
  but not farther than before.
- **EYE-CLEAR** (diagnostic): the 1D eye without fog (32 rays may slip past a single far cell; noted).

## Tests (each kept copy, 50 lives each, nothing learns)
Fresh-land survival (Bob's fresh lands 910001-050) and test-land survival (W3's lands 900001-050), each arm with its own
eye, in the C++ adult engine. Also, without retraining: **EYE-BLIND**, EYE's and OLD's brains with sight switched off
(the map updated only by touch of the own cell): if survival barely falls, the parent and the reflexes, not the eye,
are carrying Bob.

## Primary (decision rule)
**EYE's fresh-land survival** (mean over the 16 brains; 95% bootstrap interval resampling brains; 10,000 resamples,
generator 0):
- **Adopted** if the lower bound is at least 0.80: the 1D eye replaces the 3 x 3 view for every later study (V2-34 on).
- **Adopted, weaker** if the mean is at least 0.50: it replaces the view, and the gap is reported.
- **Not yet** if the mean is below 0.50: the eye stays (the law asks for it), and V2-34 first finds out why (the fog,
  the map-builder, or learning), never by giving the view back.
Reported beside it: EYE - OLD (paired by seed), EYE - EYE-NEAR (what seeing farther adds), EYE-CLEAR - EYE (what the fog
costs), EYE - EYE-BLIND (what sight does at all).

## Secondaries
Test-land survival; life length; meals per 1,000; share of steps hungry; how much of the map is known over a life (cells
seen at least once; at each step); how long until he first finds food and the shelter; wall bumps; what the meaning
table learned; **the map's accuracy** against the true land (cells right, false observations, unknown) and ghost food (a cell still
remembered as food after it was eaten); how often Y and FR ran; speed per childhood.

## Expected before data (the creator fills in; Claude's guesses)
EYE adopted (lower bound >= 0.80): 65% (the parent and the reflexes still help); EYE-CLEAR at least as good as EYE: 70%.

## Build and compute
In `fast/life.cpp` (childhood) and `fast/adult.cpp` (tests): the ring of receptors (rays through the grid), the
map-builder, a switch between the 3 x 3 view and the eye. Checks before data: with the switch on the 3 x 3 view, the
engine equals step 5 bit for bit; the rays (a Python reference casts the same rays on test lands: the same hits,
colours, distances; walls hide what is behind them; nothing is seen beyond the fog; corners closed; no self-occlusion);
the map-builder is fed only the receptors' outputs and writes only what the rays crossed or hit; eaten cells clear;
the swap of hidden kinds (keeping colours, opacity and consequences) changes nothing; determinism. A pilot (seed 17, not a study seed) reports survival and map knowledge only. 48 new
childhoods (about 26-35 minutes each) + tests on the Azure VM (started for the run, stopped after; about 7 hours).
