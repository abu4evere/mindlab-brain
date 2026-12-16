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

# Round 2 (16 Dec 2026; plan v2, `council_question_r2.txt`; sent through the creator's Chrome)

## DeepSeek (final answer, as received; its visible thinking left out)
(a) Transfer ratio: defined but not fair as a primary. If the native mean share is <= 0 the ratio is undefined or
negative; a mean of 12 ratios is dominated by small denominators; it ignores uncertainty in the target-native
denominator; and 0.5 is weaker than primary 1 (native 0.8 -> transferred only > 0.4). Change to a ratio of mean shares,
or better an absolute retention / non-inferiority test: transferred mean share > 0.5 and the lower CI of (transferred
- native) above a predeclared margin, e.g. -0.10. Bootstrap source and target brains jointly; predefine handling of
non-positive denominators; report each target separately.
(b) Set B not sound as stated; acceptable only as a toleranced secondary: matching the mean path length does not match
the distance distribution, nearest-food distance, degree, diameter, bottlenecks or boundaries; scaling food changes
patch counts and may make "move >= 5 links away" impossible; "smallest box that reaches" overshoots. Predeclare
tolerances (mean and upper-quantile path length, nearest-food distance, degree, diameter within 10-20%) and check that
relocation is feasible; if no size fits, report failure.
(c) Still missing: power / sample-size reasoning for 16 seeds and 50 lives; ORACLE may not exceed RANDOM (share
undefined); test-world generation and world-level variance; a rule for negative shares; multiplicity for secondaries;
NO-PLAN / MEAN / DEEP comparability under the same childhood; "without retraining" should be equivalence /
non-inferiority, not ratio > 0.5.
(d) Probably too big: 156 x 4M = 624M steps; 30 rounds over ~200 places ~ 3.7e12 node updates plus DEEP and backprop.
Benchmark first. Cut first: DEEP, GRID, MEAN-only, then set B / 1D / irregular; keep 2D-5D graph-Bob and one NO-PLAN.
(e) Not ready to freeze: fix the transfer primary, set-B tolerances, power / oracle / negative-share rules, run a
24-hour benchmark, then cut arms to fit.

## Grok (Fast; full answer)
(a) Clear and one-sided but not fully fair: a weak native denominator inflates ratios; the mean of 12 ordered pairs is
unweighted and ignores reciprocity. Change: geometric mean or the fraction of pairs above 0.5, or a direct test that the
transferred share stays > 0.5 in absolute terms on every target; keep the native denominator as a secondary diagnostic.
(b) A reasonable first-order control, but it does not control diameter, local degree, food-shelter distances, or how
informative 30 planning rounds stay; usable as a secondary; a null difference is not proof that dimension is
irrelevant. (c) No power analysis for the joint primary; ORACLE is a heuristic (share can exceed 1); a transfer failure
can be blamed on the fixed parent; 30 rounds checked only in 1D (DEEP); the set-B sizes and the analysis script must be
fixed and listed before data. (d) About 156 childhoods is tight-to-impossible in 3 days with build and debugging; cut
DEEP, MEAN-only and GRID-Bob (or 4 seeds), irregular and set B to 4 seeds; keep the 16-seed 2-5D core and the two
primaries. (e) Not ready: fix the transfer primary, list set-B sizes and the analysis, add a power note, prune.

## GPT (round 2, new chat, signed in)
Not ready to freeze. (a) Comparing transferred with native brains in the same target is right, but: unstable
denominators (require native minus RANDOM survival >= 0.15 or declare the target uninterpretable); the average of 12
pairs hides failures (2D->3D can mask 5D collapse); resample native brains too and keep correlations. Proposed: the mean
transfer ratio into each of the four targets, all four above 0.5 (intersection-union); report all 12 pairs. Say that
"no retraining" freezes the actor-critic weights while within-life colour learning and map updating stay on. (b) Mean
path length alone does not match neighbours per step, nearest-food distance, food accessibility, diameter or reach
within 30 rounds; match within a tolerance, report and constrain nearest-food distance; a sensitivity analysis, not
causal isolation. (c) Most serious: **degree confounding**: the maximum grows with the number of neighbours even for
identical features, and a single shared move bias makes moving more likely than staying as neighbours grow; add a
degree-aware action normalisation or control it. Also: check the scripted parent's competence in each dimension; 50
lives should span many lands (shared-land correlation); guard against ORACLE close to RANDOM; the exact 2D equivalence
check must match the planner's connectivity and update. (d) The arms total **160** childhoods, not 156 (640M steps);
cut set B from this run, postpone DEEP, GRID-Bob, MEAN-only; keep 2D-5D graph-Bob, the transfer tests and a small
NO-PLAN; benchmark first. (e) Freeze after: target-wise transfer, degenerate-baseline rules and full bootstrap, the
degree effects, and a scope set by measured runtime.

## Gemini (round 2, new chat, signed in)
(a) Leaky and forgiving: the native mean is treated as exact; if natives barely clear 0.5 in 5D, a transferred 0.26
passes; averaging lets easy downward transfers mask upward collapse (higher degree pushes m and M out of range);
negative shares distort the mean. Fix: resample source and native brains jointly, clamp ratios at 0, add an
upward-transfer check. (b) Unsound in high dimensions: matching 2D's mean path (about 9.5-10) needs about 1,000 places
in 3D, 2,401 in 4D and 7,776 in 5D; Bob cannot explore that in 3,000 steps, and a 6^5 box is mostly boundary, so its
degree falls well below 10. Fix: periodic boundaries (tori) for set B, or match the median distance to nearest food.
(c) The reflexes walk shortest paths on the remembered map: report the share of steps taken by reflexes and run a
local-only reflex ablation, or reviewers will credit the reflex, not the planner; check in a pilot that the scripted
parent survives well in 4D-5D. (d) The core fits; set B 5D does not; cut set B 5D, then DEEP, then the irregular world.
(e) Not ready: reflex share and isolation, set B (tori or food-distance matching), the transfer bootstrap and an
upward-transfer check.

## Round 2: where they agree (the assistant's reading)
All four: **not ready to freeze.**
1. **Transfer primary:** drop the pooled mean of ratios; test each target dimension on its own (all four required),
   in absolute terms (transferred brain share above 0.5), so easy downward transfers cannot hide upward failures;
   native comparisons secondary; full bootstrap.
2. **Degenerate baselines:** a world counts only if ORACLE beats RANDOM by a set margin; rule for negative shares.
3. **Degree effects (GPT):** the max over more neighbours runs higher, and more move options favour moving: correct
   the actor for the number of neighbours, and name the max effect (MEAN-only shows it).
4. **Reflexes (Gemini):** report the share of steps and meals the reflexes decide in every world.
5. **Pilot before the run:** the scripted parent, ORACLE and RANDOM in each world; a throughput benchmark.
6. **Scope:** set B as specified is unsound (place counts explode in 4D-5D); postpone it (tori later), with DEEP,
   GRID-Bob and MEAN-only; keep 2D-5D at 16 seeds, NO-PLAN, 1D and irregular at 8.
7. A power note; the arithmetic: 160, not 156.
