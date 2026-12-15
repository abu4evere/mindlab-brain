# SHAPE (DRAFT, not frozen): a brain that learns the shape of its world

**Status: draft by the assistant, 15 December 2026**, at the creator's word ("yes we should test that"), after a talk on
life in other dimensions (the creator: "I think complex civilization and life can be exist in any dimension ... our brain
generate everything in 3D"). Planned after V2-27 and V2-28. Needs the round-table, a frozen plan and the creator's yes.

## Why
Bob's planner is built for a flat grid: it reads each cell's 3 x 3 neighbourhood and spreads value in 4 directions. The
dimension is written into the brain, as 3D seems built into ours. Animals adapt the same machinery to their world (rat
place and grid cells map mostly surfaces; Egyptian fruit bats have 3D place cells, Ulanovsky's lab). A more general mind
would **learn which places connect to which** from its own moves, and so work unchanged in worlds of any shape.

## Idea (to be worked out with the council)
- Bob's world becomes a **graph of places** (cells and which ones a move leads to), not a fixed grid. His senses read his
  own place and its neighbours as he has experienced them.
- A **learned neighbourhood**: the planner spreads value along the moves Bob has found to work (a learned transition
  memory), not along a built-in 4-neighbour layout (related: successor representations, Dayan 1993; Stachenfeld et al.
  2017; to be read before the plan).
- The **same brain, unchanged**, in worlds of 1, 2 and 3 dimensions and in irregular worlds (places linked without any
  geometry), each with food, rest and the body's needs.

## Questions it could answer
1. Does one brain that learns its world's shape survive and learn in 1D, 2D and 3D worlds alike?
2. Does it match today's Bob (whose grid is built in) in 2D, or what does generality cost?
3. In which worlds does it fail (the creator's question: which worlds can hold minds at all; 1D is expected to be poor)?

## First checks to plan
The zero check (with a learned neighbourhood equal to the true grid, it plans exactly as today's Bob); the cost in
compute (a graph planner is slower than a grid one); a fair measure across dimensions (the same food density, distances
and needs).
