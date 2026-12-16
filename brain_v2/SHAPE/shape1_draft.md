# SHAPE-1 (DRAFT, not frozen): one brain, worlds of 1 to 5 dimensions

**Status: draft by the assistant, 16 December 2026**, the small version first, as agreed with the creator (15 Dec: the
order V2-28b, SHAPE small, V2-29, the voice; SHAPE is Paper 2's "any dimension" evidence). The big version (Bob learns
which places connect, `questions_draft.md`) comes later. Needs the round-table, then the creator's yes, then a frozen
plan; nothing is built or run before that.

## Question
If the world tells the brain only **which places connect to which**, can one unchanged brain, with Bob's body, needs,
memory and way of learning, live in worlds of 1, 2, 3, 4 and 5 dimensions? And can a brain that grew up in one
dimension live in another without retraining?

Bob's planner today reads a 3 × 3 square around each cell and spreads value in four directions: two dimensions are
written into it. SHAPE-1 removes that, and nothing else.

## What is already known (read before this draft)
- **Value iteration on graphs exists:** Niu et al. (2018, AAAI), generalized value iteration networks, plan on irregular
  graphs and street networks and generalise to unseen, larger graphs (read: abstract). They are planners for reaching a
  goal, trained in 2D-embedded graphs; no body, no needs, no memory of a partly seen world, no other dimensions.
- **New here:** a whole agent (a body with energy and tiredness, reflexes, a remembered map, colours whose meaning is
  learned in each life, a reward map built from feelings, actor-critic learning) in lattices of 1 to 5 dimensions,
  the same tiny brain in each, and transfer between dimensions without retraining. To search before freezing: any
  agent study in 4D or 5D worlds.

## The worlds
- A **d-dimensional box lattice** for d = 1..5, about 200 places each: 1D 200; 2D 14 × 14 = 196; 3D 6 × 6 × 6 = 216;
  4D 4⁴ = 256; 5D 3⁵ = 243. Each place links to its 2d straight neighbours (no diagonals). About 10% of places are walls,
  redrawn until the open places connect. Also an **irregular world** (about 200 places linked by nearness at random, no
  dimension at all).
- Everything else as Bob's home world: one shelter, three food patches of 4 linked places that move twice per life to
  places at least 5 links away, regrowth 200 steps, life 3,000 steps, the same body and reflexes (the reflexes already
  walk shortest paths on the remembered map, which works on any graph), colours dealt anew every land and learned by the
  meaning table.
- Bob sees his own place and its neighbours (in 2D this is 5 places, where today's Bob sees 9).

## The brain (graph-Bob)
For each place x, the five channels of the remembered map f(x) (predicted wall, unseen, predicted food, predicted
shelter, staleness) and the mean over its neighbours m(x):
- reward map r(x) = Σⱼ levⱼ (aⱼ · f(x) + bⱼ · m(x)) + b_r: one 10-number filter per level (1, hunger, tiredness,
  curiosity), so still a feeling-free piece plus one piece per feeling;
- passability p(x) = σ(a_p · f(x) + b_p · m(x) + c_p), learned from bump lessons as today;
- 30 rounds of value iteration along each place's links (move to neighbour k, or stay), exactly Bob's rule;
- actor softmax over "stay" and the moves to each neighbour (one bias for stay, one shared for moves), critic as Bob's.
About 60 numbers, and none of them depends on the dimension: **the same brain can be put into any world**.
Learning as Bob's: A2C on 64-step segments, discount 0.97, the drive reward, bump lessons.

## Arms and machines
- graph-Bob in each of the 6 worlds, 16 seeds each, each grown with the same recipe (council question 3).
- **ORACLE** in each world: a script that sees the true world and walks to the nearest food when E < 150 (V2-15's
  O-FED), with the same reflexes. **RANDOM:** random moves with the reflexes. They set each world's ceiling and floor.
- **GRID-Bob** in the 2D world only: today's architecture (3 × 3 filters), the same recipe: what generality costs in 2D.
- Machines: the creator's PC (Idle) and the Uzbekistan PC; the clouds stop 18 Dec. Implementation: the world in Python
  (or the C++ engine, generalised to graphs), graph-Bob in PyTorch on CPU first; a C++ port if it is too slow.

## Measures (50 fresh test lives per brain and world, learning off)
Survival to step 3,000; mean energy; meals per 1,000 steps. **Brain share** in each world =
(graph-Bob − RANDOM) / (ORACLE − RANDOM) on survival, so a hard world does not count against the brain.

## Primary (to be set with the council)
"One brain lives in 2 to 5 dimensions" if in each of 2D, 3D, 4D and 5D graph-Bob's brain share has a 95% bootstrap
lower end above 0.5 (16 seeds). 1D and the irregular world are reported, not tested (1D is expected to be hard: long
distances, one way past every wall).

## Secondaries
- **Across dimensions, untrained:** each brain tested in every other world (a 6 × 6 table of brain shares). Can a 3D
  Bob live in 4D?
- **Cost of generality:** graph-Bob − GRID-Bob in 2D (survival).
- What the brain learns in each world: its filters compared across dimensions.

## Expected (the assistant, before the round-table)
Lives in 2D-5D: 50%. 1D clearly worst: 70%. Transfer between neighbouring dimensions at more than half of the native
brain share: 40%. Graph-Bob within 0.05 of GRID-Bob in 2D: 35%.

## Questions for the round-table
1. **Fairness across dimensions:** same number of places (as here), or the same typical distance to food? A 1D world of
   200 places has paths of about 200 steps, a 5D world of 243 places at most 10. Which is fairer, or both?
2. **Planning depth:** 30 rounds of value iteration cover a 2D world but not a 200-place line. Keep 30 everywhere (the
   brain stays the same), or scale with the world (the brain changes)?
3. **How each brain grows up:** today's Bob had a 4M-step childhood with a scripted parent. Same recipe in every world
   (fair, about 1 day of compute per world), or plain learning from scratch (simpler, may fail everywhere)?
4. **The mean-of-neighbours filter:** is it too blind (no sense of direction)? Alternatives that still do not depend on
   the dimension?
5. **The primary threshold** (brain share above 0.5) and whether the irregular world should be in the primary.
6. **What would make this result convincing to a reviewer** for Paper 2's claim, "a mind can live in a world of any
   dimension"?

## Named limits (so far)
The world gives its links (the big version, learning them, is later); straight links only; small worlds; one body;
the oracle is a script, not a true optimum; "dimension" here is the lattice's, not a physics.
