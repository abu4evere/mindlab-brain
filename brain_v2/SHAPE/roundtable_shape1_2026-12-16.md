# SHAPE-1 round-table, round 1 (16 Dec 2026)

Question sent: `council_question_r1.txt` (as one line: `council_question_r1_flat.txt`), the same text to each.
Members who answered: **GPT** (ChatGPT, logged out) and **Gemini** (logged out). **DeepSeek and Grok missed this
round:** DeepSeek needs a sign-in (the assistant does not type passwords) and logged-out Grok asks for a sign-up before
answering; the Claude in Chrome extension (the creator's signed-in browser) was not connected. Opinions only; the
frozen plan decides.

## GPT (full answer, as received)

1. Fairness across dimensions: Both, but they answer different questions and should not be conflated. Equal place
counts test whether the architecture tolerates changes in dimensionality at a fixed world size. Equal typical distance
to food tests whether it tolerates dimensionality independently of navigational difficulty. The current design strongly
favours higher dimensions: a 5D lattice offers many alternative routes and shorter paths, while a 1D lattice creates
bottlenecks. I would retain the proposed worlds as the primary experiment but add a distance-matched set of worlds as a
secondary experiment. Report graph diameter, mean shortest-path distance, average degree, and food-to-shelter distance
distributions. Otherwise, a dimensionality result may actually be a topology or task-difficulty result.

2. Planning depth: Keep 30 for the primary experiment. The question is explicitly whether one unchanged brain can
function across dimensions, and changing planning depth undermines that claim. However, this creates a serious
confound: 30 iterations cannot propagate information across a long 1D world. Include a diagnostic experiment with
deeper planning, perhaps 60, 120 and 240 iterations, to distinguish representational failure from insufficient planning
horizon. Do not silently fix the problem by scaling depth in the primary experiment. Also, 30 iterations do not
necessarily cover a 2D world globally; that depends on obstacles and the graph's diameter.

3. How each brain grows up: Use the same scripted-parent curriculum in every world for the primary experiment.
Starting from scratch introduces enormous variance and risks testing whether the learning algorithm can bootstrap
rather than whether the resulting brain generalises. But identical training recipes do not guarantee equivalent
experience: different dimensions change encounter rates, distances, and opportunities to learn. Record training
exposure, survival, and developmental performance. Crucially, distinguish native training from cross-dimensional
transfer.

4. Mean-of-neighbours filter: Yes, too blind. This is probably the architecture's most important weakness. Averaging
neighbours destroys directional and relational information. Two geometrically different local configurations can
produce identical representations. Investigate dimension-independent message passing: aggregate neighbour features
using shared learned transformations, with sum and mean aggregation, perhaps including maximum aggregation; or attention
over neighbours with shared weights. These do not require knowing dimensionality or coordinate directions. But retain
the proposed mean filter as a deliberately minimal baseline, or architectural improvements become entangled with the
original hypothesis.

5. Threshold and the irregular world: 0.5 is interpretable but arbitrary; half the normalised gap is not necessarily
competent. The ORACLE is a heuristic, not optimal, so the normalisation can distort comparisons. Report raw survival
alongside brain share, with confidence intervals. Include the irregular world as a secondary generalisation test, not
in the dimensionality primary. Pre-register the threshold. 16 training seeds may be inadequate for a reliable lower
bound; the bootstrap must resample independently trained brains, not test lives.

6. Convincing for Paper 2: demonstrate genuine zero-shot transfer (freeze a brain trained in one dimension and test it
in every other, no updates); show that performance is not merely the favourable connectivity of higher-dimensional
lattices; compare against GRID-Bob and a graph-based baseline under matched budgets; replicate across seeds and report
failures. Even then the defensible conclusion is that a particular embodied architecture generalises across a defined
family of graph environments, not that a mind can live in any dimension.

Three most serious problems: (1) the claim exceeds the experiment: five small regular lattices do not establish
generality across dimensions; (2) the representation may be insufficient: mean aggregation loses directional structure,
so failure could reflect the representation, not the dimension; (3) weak evaluation: 16 seeds, 50 lives, a heuristic
oracle and a normalised threshold; the bootstrap must resample trained brains.

Single most important change: **make the frozen cross-dimensional transfer matrix the central experiment**, not a
secondary: train in each dimension, freeze, test every brain in every dimension under identical conditions.

## Gemini (full answer, as received)

1. Fairness: Holding node count near 200 is not fair across dimensions because diameter and degree diverge sharply
(1D ~200-step paths, 5D ~10-step paths and 10 neighbours per node). Matching both is impossible on small lattices, so
fix a shared exploration/navigation horizon first, evaluate within-dimension brain share against matched ORACLE/RANDOM
baselines, and run a secondary ablation matching path length/food density where feasible rather than treating raw
survival across unequal geometries as equivalent.

2. Planning depth: Keep 30 rounds fixed if the claim is strictly "one unchanged brain." Scaling rounds with diameter
or degree turns depth into a world-specific hyperparameter and breaks the core premise; though 30 rounds in a 200-node
1D line means distant food and shelter cannot propagate into local values unless memory/reflexes bridge the gap.

3. Growing up: Use the same scripted-parent childhood across all worlds, not plain learning from scratch. In sparse,
shifting-food 4D/5D or 1D worlds, unguided A2C will likely stall before discovering useful policies, confounding
learnability with architectural viability.

4. Mean filter: Yes, m(x) is direction-blind: averaging across 2 neighbours in 1D vs 10 in 5D washes out local
structure and dilutes feature magnitudes as degree rises. Keep dimension-free pooling, but add max- or top-k neighbour
pooling (or edge-conditioned message passing) so a single high-value or low-passability neighbour isn't averaged away.

5. Threshold and irregular world: 0.5 is a reasonable floor only if ORACLE and RANDOM are strong enough that 0.5
reflects real planning rather than reflex heuristics; arbitrary without a power/effect-size check across 16 seeds.
Exclude the irregular world from the primary (keep it as a generalisation probe).

6. Convincing for Paper 2: "Any dimension" is overclaimed by small lattices up to 5D with known links, a scripted
food-seeking ORACLE and a shared move bias. A convincing test needs larger/held-out topologies, genuine multi-drive
trade-offs, transfer to unseen or higher dimensions, and proof that graph-Bob outperforms non-graph baselines without
leaking dimensionality through degree scaling.

Three most serious problems: (1) unfair geometry and degree scaling (path length and branching 2 to 10 conflated;
the mean shrinks signal contrast in higher dimensions; the reflexes already walk shortest paths and may carry the
navigation load, masking brain limits); (2) a weak, single-objective ORACLE ceiling (energy only), so the brain share
can be noisy or inflated; (3) under-specified compute and transfer criteria (16 seeds, a day per world, the clouds stop
18 Dec; the 6 x 6 matrix risks incomplete runs; transfer under-tested in the primary).

Single change: **add a dimension-matched control** (equal shortest-path distance to food and node count via world
sizing and patch placement) alongside the fixed ~200-node set, and **benchmark graph-Bob against a dimension-agnostic
baseline with the same inputs and reflexes but no value iteration**, to isolate what graph planning contributes.

## Where they agree (the assistant's reading)
1. Keep about 200 places as the main set, and add a distance-matched set; report each world's diameter, mean path
   length and number of neighbours.
2. Keep 30 rounds of planning fixed (the same brain); test deeper planning only as a diagnostic (1D especially).
3. The same scripted-parent childhood in every world, not learning from scratch.
4. The mean over neighbours is too blind and its signal shrinks as neighbours grow; add a **max over neighbours**
   (still independent of the dimension). GPT: keep the plain mean as a minimal comparison.
5. Brain share 0.5 is arbitrary: report raw survival beside it; the irregular world is a secondary probe; the bootstrap
   resamples trained brains (as planned).
6. The claim must be narrow: "this embodied architecture lives across a family of graph worlds", not "any dimension".
They differ on the single most important change: GPT, **transfer between dimensions as the central test**; Gemini, a
**distance-matched control and a no-planning baseline**.
