# V2-18: A body that must turn (does Bob learn his own size?) (DRAFT; not frozen, nothing built)

**Status: draft, 12 Dec 2026**, written while V2-17 runs. From the creator's idea (12 Dec): "to act freely dimensions
matter ... people squeeze sometimes for example when they are entering through small door they think about that in their
brain". Next: the round-table, the creator's sign-off, then a feasibility pilot. Likely needs compute after the cloud
credits end (about 19-20 Dec): the PC and the second PC, or new machines.

## Why
- **The body is often the limit** (CC1/CC2: at home and in Crafter the body, not the brain, sets the ceiling; the
  creator: "brain needs body and body needs world").
- **People plan with a model of their own body:** walking toward a doorway, they start to turn their shoulders when it is
  narrower than about 1.3 times their shoulder width (Warren and Whang 1987; `D:\acl\docs\research\anticipation_and_body_2026-12-12.md`).
- **Bob has the first seed of this:** he learned "can I enter here?" from bumps (W3p; BEST's detours 100%). But his body
  is one cell, so a gap is just open or shut; there is nothing about himself to learn.

## Question
Given a body two cells long that can turn, in lands with gaps only passable turned, does Bob learn his own size well
enough to **turn before the gap** (planning with a body model), rather than only after bumping (trial and error)?

## The body (Body v1.5; written before looking at any result)
- Bob occupies two cells: a head and a tail, lying horizontally or vertically. Moves: forward, back, turn (rotate 90
  degrees about the head), stay. A move is blocked if either cell would enter a wall. Feedback as Body v1 (did I move?).
- Senses unchanged except one bit: my orientation. Nobody tells him his length.
- Food, shelter, energy, fatigue as W3r's home; colours dealt anew on every land (meaning table as BEST).

## The brain
MoveVIN plans on a map with one value layer per orientation (two layers, plus turning between them), and learns
passability per orientation from bumps (W3p's bump lessons, one filter per orientation). This is the smallest change that
lets a body model exist; the planner's rule stays MoveVIN's.

## The world
W3r's lands plus **narrow gaps**: one-cell corridors in walls that a horizontal body passes only vertically, and vice
versa. Some food lies only behind them. Matched control lands with the same walls but gaps two cells wide (no turn
needed).

## Arms (to discuss)
- **BODY:** the two-cell Bob with per-orientation learning, a new childhood (BEST's recipe) in the gap lands.
- **NOMODEL:** the same body, one passability filter for both orientations (cannot learn that the body's shape matters).
- **POINT:** BEST, a one-cell body, in the same lands (the old body's ceiling).
- **SCRIPT:** a written forager that turns when a gap is ahead (a ceiling for this body).

## Measures (to fix with the council)
- **Primary, the Warren-Whang measure:** for each approach to a narrow gap, the distance at which Bob turns. Turning
  before contact (distance >= 1) means a body model; turning only after a bump means trial and error.
- Food reached behind narrow gaps; survival; bumps per gap passage; the learned passability per orientation.
- No-loss gate: the Bob Profile (home survival, detours) for the new body vs BEST.

## Predictions (before anything is built)
BODY turns before contact in most approaches: about 55%. NOMODEL cannot: about 80%. BODY's survival in gap lands beats
NOMODEL: about 60%.

## Open questions for the council
1. Is one value layer per orientation (a hand-made split of the map) a fair "body model", or does it write the answer
   in? Could the orientation instead be a learned input to one map?
2. Should the body's length be learnable or varied across lives (a growing child)?
3. Is a new childhood needed, or can BEST adapt as an adult (V2-9's FREE rule) to a new body?
4. What is the smallest world that still makes turning necessary and fair?
5. Compute: a new childhood is about 4M steps per brain; is a smaller pilot (4 seeds) the right first step?
