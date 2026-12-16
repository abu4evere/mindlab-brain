# SHAPE-1 (DRAFT v3, not frozen): one brain, worlds of 1 to 5 dimensions

**Status: draft v3 by the assistant, 16 December 2026.** v1 -> round 1 (GPT, Gemini); the creator: "Yes i agree we can
go with this pathway"; v2 -> round 2 (all four: DeepSeek, Grok, GPT, Gemini; all "not ready to freeze");
`roundtable_shape1_2026-12-16.md`. v3 takes round 2's shared fixes. It needs the creator's yes, then it is frozen (tag
SHAPE1-frozen); nothing is built or run before that. The big version (learning which places connect,
`questions_draft.md`) is later; SHAPE is Paper 2's "any dimension" evidence.

## Question
If the world tells the brain only **which places connect to which**, can one unchanged brain, with Bob's body, needs,
memory and way of learning, (1) live in worlds of 2, 3, 4 and 5 dimensions, and (2) live in a dimension it did not grow
up in, without retraining?

## What is already known
Value iteration on graphs exists (Niu et al. 2018, AAAI, generalized value iteration networks; read: abstract):
goal-reaching planners on irregular 2D-embedded graphs and street networks, without body, needs, a partly seen world or
other dimensions. New here: a whole agent in lattices of 1 to 5 dimensions, the same small brain in each, and transfer
between dimensions without retraining. To search before freezing: agent studies in 4D or 5D worlds.

## The worlds
A d-dimensional box lattice for d = 1..5 with about 200 places: 1D 200; 2D 14 × 14; 3D 6³; 4D 4⁴; 5D 3⁵; straight
links only; about 10% walls, redrawn until the open places connect. Plus an irregular world (about 200 places linked by
nearness at random). Otherwise Bob's home world (one shelter; three food patches of 4 linked places that move twice per
life at least 5 links away; regrowth 200; life 3,000; the same body, reflexes, meaning table, colours dealt per land).
Reported per world, measured on generated lands before any brain exists: places, links per place (mean and spread),
diameter, mean path length, mean distance to the nearest food. Test worlds: 50 fixed fresh lands per world, the same for
every brain. **Not in this run (named, for SHAPE-1b):** distance-matched worlds. As specified in v2 they are unsound
(matching 2D's mean path needs about 1,000 places in 3D and 7,776 in 5D, mostly boundary); a later version uses
periodic worlds (tori) or matches the distance to food.

## The brain (graph-Bob)
For each place x: the five channels of the remembered map f(x), their mean m(x) and their maximum M(x) over x's
neighbours.
- reward map r(x) = Σⱼ levⱼ (aⱼ·f(x) + bⱼ·m(x) + cⱼ·M(x)) + b_r: one 15-number filter per level (1, hunger,
  tiredness, curiosity);
- passability p(x) = σ(a_p·f(x) + b_p·m(x) + c_p·M(x) + d_p), from bump lessons;
- **30 rounds** of value iteration along each place's links, the same in every world;
- actor: softmax over "stay" (bias b_s) and each move to a neighbour (shared bias b_m **minus log k**, where k is the
  number of open-or-unknown moves), so that having more neighbours does not by itself make moving more likely (round
  2, GPT). Critic as Bob's.
About 85 numbers, none depending on the dimension. Named: the maximum over more neighbours runs higher even for the same
features (a degree effect the brain must absorb; MEAN-only, later, isolates it).
Learning as Bob's (A2C, 64-step segments, discount 0.97, the drive reward, bump lessons).
**Childhood:** BEST's recipe in every world (4M steps; the scripted parent, run on the graph, until 2.4M; both
reflexes; imitation and replay of strong-relief moments; balanced bump lessons; the kept copy from snapshots
2.4M-3.6M). **"Without retraining" means:** the brain's weights are frozen; within-life learning that every Bob always
has (the meaning table, the remembered map) stays on.

## Arms (96 childhoods)
| arm | worlds | seeds |
|---|---|---|
| graph-Bob | 2D, 3D, 4D, 5D | 16 each (the primaries) |
| graph-Bob | 1D, irregular | 8 each (reported) |
| NO-PLAN (0 rounds: the actor reads r of each neighbour) | 2D, 5D | 8 each |
| ORACLE (true world, nearest food when E < 150, reflexes), RANDOM (random moves, reflexes) | every world | scripts |
Postponed to SHAPE-1b: distance-matched worlds, DEEP (120 rounds in 1D), GRID-Bob, MEAN-only.

## Pilot (before any brain is grown; rules fixed now)
1. **Throughput benchmark** of the C++ graph engine. If the 96 childhoods would take more than 4 days on the two PCs,
   cut in this order before data: irregular, then 1D, then NO-PLAN to 2D only; the primaries are never cut.
2. **Each world must be meaningful:** ORACLE minus RANDOM survival at least 0.15 on 50 pilot lands; a world that fails
   is reported as uninterpretable and leaves the primaries (if a 2D-5D world fails, that primary reads "not testable",
   never YES).
3. **The scripted parent must work in each world:** its survival on the pilot lands reported; if below 0.5 in a world,
   stop and return to the creator before growing brains there.

## Measures (50 test lives per brain and world, learning off, sampled actions)
Survival to step 3,000 (primary), mean energy, meals per 1,000. **Brain share** = (brain − RANDOM) / (ORACLE − RANDOM)
on survival (it may be below 0 or above 1; it is not clipped). Raw survival always beside it. **Reflex share** (round 2,
Gemini): the share of steps and of meals decided by the reflexes, per arm and world, so that navigation done by the
written shortest-path reflexes is visible.

## Primary (two tests; Holm: the smaller one-sided p ≤ 0.025, the larger ≤ 0.05; bootstrap over trained brains,
10,000 resamples, default_rng(0))
1. **Lives in 2 to 5 dimensions:** in each of 2D, 3D, 4D and 5D, graph-Bob's mean brain share (16 brains) has a 95%
   lower end above 0.5. All four required (p = the largest of the four).
2. **Lives in a dimension it did not grow up in** (round 2: target-wise and absolute): for each target t in 2D-5D, the
   48 brains grown in the other three of 2D-5D, tested in t, have a mean brain share in t with a 95% lower end above
   0.5 (bootstrap resampling brains within each source world). All four targets required (p = the largest), so upward
   transfers (into 5D) cannot be hidden by downward ones.

## Secondaries
The full 6 × 6 table of brain shares (each source into each target, 1D and irregular included); transferred minus native
brain share per target (non-inferiority view, bootstrap over both groups); NO-PLAN against graph-Bob in 2D and 5D;
reflex shares; what the filters learn per world.

## Power note (before data)
With 16 brains and a seed-to-seed spread like Bob's (SD about 0.1-0.15 on survival-scale measures), the 95% lower end
sits about 0.05-0.08 below the mean: primary 1 needs true brain shares of about 0.58 or more in every world to pass.
Primary 2 pools 48 brains per target and needs about 0.55 or more.

## Expected (the assistant, before freezing)
Primary 1: 40%. Primary 2: 30%. 1D worst: 70%. NO-PLAN clearly below graph-Bob in 5D: 70%. Reflex share of meals above
half in some world: 30%.

## Build (before data)
A C++ graph engine (`fast/`): the graph world, the childhood and adult loops, graph-Bob's plan and backprop. Checks: (1)
on a 2D lattice, graph value iteration equals today's grid planner's update exactly (same connectivity, same rule) for
given reward and passability maps; (2) gradients against finite differences; (3) the C++ graph world against a Python
reference, step by step; (4) determinism; (5) ORACLE and RANDOM in every world; (6) the world statistics above. The
analysis script committed before data; the blind recompute after.

## Named limits
The world gives its links; straight links only; small worlds of about 200 places; one body; the oracle is a script,
mostly energy-driven, not an optimum; the 50 test lands are shared by all brains (land effects are not resampled);
"dimension" is the lattice's, not a physics. If YES, the claim is that this embodied architecture lives across this
family of graph worlds and moves between them untrained, not that a mind can live in any dimension.
