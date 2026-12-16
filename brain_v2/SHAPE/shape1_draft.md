# SHAPE-1 (DRAFT v2, not frozen): one brain, worlds of 1 to 5 dimensions

**Status: draft v2 by the assistant, 16 December 2026.** v1 went to the round-table (round 1: GPT and Gemini;
`roundtable_shape1_2026-12-16.md`). The creator (16 Dec): "Yes i agree we can go with this pathway" to the changes the
assistant proposed from round 1. v2 goes to round 2 (all four advisers), then to the creator for the final yes, then
it is frozen. Nothing is built or run before that. The big version (Bob learns which places connect,
`questions_draft.md`) comes later. SHAPE is Paper 2's "any dimension" evidence.

## Question
If the world tells the brain only **which places connect to which**, can one unchanged brain, with Bob's body, needs,
memory and way of learning, (1) live in worlds of 2, 3, 4 and 5 dimensions, and (2) live in a dimension it did not
grow up in, without retraining?

## What is already known
- **Value iteration on graphs exists:** Niu et al. (2018, AAAI), generalized value iteration networks, plan on irregular
  graphs and street networks and generalise to unseen, larger graphs (read: abstract). Goal-reaching planners in
  2D-embedded graphs; no body, needs, memory of a partly seen world, or other dimensions.
- **New here:** a whole agent (body, reflexes, remembered map, colours learned within each life, a reward map built
  from feelings, actor-critic learning) in lattices of 1 to 5 dimensions; the same small brain in each; transfer between
  dimensions without retraining. To search before freezing: agent studies in 4D or 5D worlds.

## The worlds
**Set A (about 200 places, the main set):** a d-dimensional box lattice, d = 1..5: 1D 200; 2D 14 × 14 = 196;
3D 6³ = 216; 4D 4⁴ = 256; 5D 3⁵ = 243. Straight links only (2d neighbours). About 10% of places are walls, redrawn
until the open places connect. Plus an **irregular world** (about 200 places linked by nearness at random).

**Set B (distance-matched, secondary):** for d = 1, 3, 4, 5, the smallest box whose mean shortest-path distance between
open places reaches the 2D world's (measured on generated lands before any brain exists), with the number of food
patches scaled to keep the share of food places as in 2D. The rule and the resulting sizes are fixed before data.

Everything else as Bob's home world: one shelter; food patches of 4 linked places that move twice per life at least 5
links away; regrowth 200 steps; life 3,000 steps; the same body and reflexes (they walk shortest paths on the
remembered map, which works on any graph); colours dealt anew each land and learned by the meaning table. Bob sees his
place and its neighbours. Reported for every world: places, links per place, diameter, mean path length, mean
distance from a random place to the nearest food.

## The brain (graph-Bob)
For each place x: the five channels of the remembered map f(x) (predicted wall, unseen, predicted food, predicted
shelter, staleness), their **mean** m(x) and their **maximum** M(x) over x's neighbours (both independent of how many
neighbours there are):
- reward map r(x) = Σⱼ levⱼ (aⱼ·f(x) + bⱼ·m(x) + cⱼ·M(x)) + b_r: one 15-number filter per level (1, hunger,
  tiredness, curiosity), a feeling-free piece plus one piece per feeling, as Bob's;
- passability p(x) = σ(a_p·f(x) + b_p·m(x) + c_p·M(x) + d_p), from bump lessons as today;
- **30 rounds** of value iteration along each place's links, Bob's rule, the same in every world;
- actor softmax over "stay" and the moves to each neighbour (one bias for stay, one shared for moves); critic as Bob's.
About 85 numbers, none depending on the dimension. Learning as Bob's: A2C on 64-step segments, discount 0.97, the
drive reward, bump lessons.

**Childhood: BEST's recipe in every world:** 4M steps, a scripted parent (W3's script, run on the graph) present until
2.4M with its weight fading, both reflexes, imitation of strong-relief moments and their replay at the shelter,
balanced bump lessons, and the kept copy (of snapshots 2.4M-3.6M, the longest mean life over a 200k window). Training
lands never used for tests.

## Arms
| arm | worlds | seeds | why |
|---|---|---|---|
| graph-Bob | set A: 2D, 3D, 4D, 5D | 16 | the primaries |
| graph-Bob | set A: 1D, irregular | 8 | reported |
| graph-Bob | set B: 1D, 3D, 4D, 5D | 8 | is it the dimension or the distances? |
| MEAN-only (no maximum) | 2D, 5D | 8 | what the maximum adds (Gemini, GPT) |
| NO-PLAN (0 rounds: the actor reads r of each neighbour) | 2D, 5D | 8 | what planning adds (Gemini) |
| DEEP (120 rounds) | 1D | 8 | is 1D limited by planning depth? (GPT) |
| GRID-Bob (today's 3 × 3 architecture) | 2D | 8 | what generality costs in 2D |
| ORACLE (true world, walks to the nearest food when E < 150, reflexes) and RANDOM (random moves, reflexes) | every world | scripts | each world's ceiling and floor |
About 156 childhoods. Machines: the creator's PC (Idle) and the Uzbekistan PC; the clouds stop 18 Dec.

## Measures (50 fresh test lives per brain and world, learning off, sampled actions)
Survival to step 3,000 (primary), mean energy, meals per 1,000 steps. **Brain share** in a world =
(brain − RANDOM) / (ORACLE − RANDOM) on survival; raw survival always reported beside it.

## Primary (two tests; Holm: the smaller one-sided p ≤ 0.025, the larger ≤ 0.05; bootstrap over trained brains,
10,000 resamples, default_rng(0))
1. **Lives in 2 to 5 dimensions:** in each of 2D, 3D, 4D and 5D (set A), graph-Bob's brain share has a 95% lower end
   above 0.5. All four required (p = the largest of the four).
2. **Moves between dimensions untrained (GPT's central test):** every 2D-5D brain is tested in the other three of
   2D-5D. Transfer ratio for a pair (grown in s, tested in t) = its brain share in t divided by the native brains'
   mean brain share in t. The mean ratio over the 12 ordered pairs has a 95% lower end above 0.5 (resampling brains
   within each source world).

## Secondaries
- The full 6 × 6 transfer table (set A, 1D and the irregular world included).
- Set B against set A in each dimension (does matching distances change the picture?).
- MEAN-only and NO-PLAN against graph-Bob in 2D and 5D; DEEP against graph-Bob in 1D; graph-Bob against GRID-Bob in 2D.
- What the filters learn in each world.

## Expected (the assistant, before round 2)
Primary 1: 45%. Primary 2: 35%. 1D worst of all: 70%. NO-PLAN clearly below graph-Bob in 5D: 70%. The maximum helps
in 5D: 55%. Graph-Bob within 0.05 of GRID-Bob in 2D: 35%.

## Build (before data)
- **A C++ graph engine** (`fast/`): the graph world, its childhood and adult loops, graph-Bob's plan and backprop.
- **Checks:** (1) on a 2D lattice with the same reward and passability maps, graph value iteration equals today's grid
  planner exactly; (2) graph-Bob's gradients against finite differences; (3) the C++ graph world against a Python
  reference step for step; (4) determinism; (5) ORACLE and RANDOM run in every world; (6) the set-B sizes from their
  rule. The analysis script committed before data; the blind recompute after.
- Estimated: 1-2 days to build and check, 2-3 days of runs.

## Named limits
The world gives its links (learning them is the big version); straight links only; small worlds; one body; the oracle is
a script, not an optimum, and mostly energy-driven; "dimension" is the lattice's, not a physics; the claim, if YES, is
that this embodied architecture lives across this family of graph worlds, not that a mind can live in any dimension.
