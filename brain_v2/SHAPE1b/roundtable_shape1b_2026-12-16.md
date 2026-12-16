# SHAPE-1b: the advisers' round 1 (16 Dec 2026; draft v1)

Question: `council_question_r1.txt` (sent as one line, `council_question_r1_flat.txt`), the same text to each, through
the creator's Chrome (signed in): GPT (ChatGPT, "6 High"), Gemini ("Hydrogen High"), DeepSeek (as an attached text
file, with the line "Please answer the attached text as instructed in it."), Grok (Fast). Opinions only. Below: each
answer condensed point by point by the assistant (the full answers stay in the creator's chat histories: ChatGPT
"Review SHAPE-1b design", Gemini "SHAPE-1b Critique", DeepSeek "SHAPE1b critique", Grok "Critique of SHAPE-1b Study
Design").

## GPT: "Revise before freezing"
1. The RANDOM-dies rule is a defensible calibration, not proof of equal difficulty. Left confounded: volume (16x the
   places, the same 12 food cells), degree (4 vs 10 directions; the move-bias fix does not fix choosing among more
   neighbours), the max-over-links feature behaving differently with 10 links, and discovery (shortest path to food is
   not the time to find food). RANDOM at the floor cannot tell "hard" from "very hard". Keep the sizes; add a cheap
   non-learning explorer baseline; measure food-discovery time, share of places explored, time to the first meal.
2. Keep the equivalence primary but note ±0.10 is about ten points of survival, not obviously negligible; the 90%
   intervals do not survive Holm automatically (use adjusted p's). Near 1.0, equivalence shows similar survival, not
   similar competence: add one pre-registered harder test-only condition (e.g. slower regrowth), calibrated by pilot;
   measure energy, near-death and discovery there. Not energy alone as the primary.
3. Pooling 48 transferred brains can hide a catastrophic pair: report all 12 directed pairs, add a worst-pair guard or
   non-inferiority. Bootstrap test lands as well as brains (paired), and carry RANDOM/ORACLE uncertainty into shares.
   Say exactly what "learning off" freezes (weights vs the meaning table and map within a life). Old box brains with
   the old move rule mix transfer with an engine difference. A parent surviving 0.5 is a weak gate.
4. Keep 16 seeds if equivalence matters (12 saves ~119 core-hours but widens errors ~15%). Cut NO-PLAN T5 first.
   Benchmark many jobs at once, not one.
5. Cheapest strong addition: test the frozen brains on a second set of worlds with a changed food layout (robustness,
   not a primary). Can show "one architecture survives and transfers across calibrated 2D-5D tori"; cannot show
   "dimension has no effect" (dimension, degree, volume, exploration stay coupled).

## Gemini
1. RANDOM at 0.00 in T2, T4, T5 is censored at the floor, not matched; T5 has 16x places and 2.5x links. Alternative:
   fix the volume (~500 places with rectangular tori, e.g. 22², 8³, 5x5x5x4, 4x4x3x3x3) and tune regrowth or energy
   burn so ORACLE ~0.80-0.85 and RANDOM ~0.05-0.10.
2. Near-ceiling ±0.10 is an artefact; native-only equivalence is not dimension invariance. Use an uncensored measure
   (energy, meals) or a stress test where native shares are ~0.65-0.80; else tighten to ±0.05.
3. Degree is confounded with dimension. Pooled transfer hides hard pairs (report the worst). Test the scripted parent
   on the test lands. Switching the old brains' move rule puts them out of distribution.
4. Keep 16 seeds. Cut the box-in-torus arm first, then NO-PLAN only in T5. Suggests stopping value iteration early
   when it has converged (to halve T5's cost).
5. Add a 2D degree-10 control (a 2D torus with extra links), a test-only hard sweep (ORACLE ~0.80), the parent's
   score on the test lands.

## DeepSeek: "do not freeze as drafted"
1. Not a sound single definition: one coarse threshold (RANDOM 0.00-0.07, ORACLE 1.00); volume, degree, action-set
   size, branching, exploration and memory, per-step planning cost stay confounded; on tori volume and dimension are
   tied, so no single affordable rule matches all. Report a matching vector; add a large-volume 2D control (~56x56)
   and a degree-matched irregular control.
2. Equivalence in share near 1 is weak; use raw survival and energy/meals with a raw-scale margin (e.g. 0.05
   survival) on a harder condition (less food, slower regrowth, longer life or no parent); share secondary.
3. Bootstrap over brains only is wrong when the same 50 lands are reused: cluster by land (mixed model). Baselines
   need intervals. Transfer is confounded by the source world's volume: report source by target. The old box brains
   with the old k are not "unchanged": drop or label. Degree and action-set size are a direct cue of d. "Next size up"
   after the pilot is outcome-dependent: freeze after the pilot, report everything.
4. 16 seeds close to necessary for equivalence; cut box brains, then NO-PLAN T5, then seeds only in cheap worlds;
   keep T4-T5 at 16.
5. Land-cluster bootstrap, baselines with intervals, per-land and per-seed distributions, the two controls, a harder
   condition, a degree/action-set covariate analysis.

## Grok (Fast)
1. Partly sound; volume, degree, graph size and exploration load remain; regress share on log(places) and on degree
   as secondaries.
2. ±0.10 in share is too permissive near the ceiling; use raw survival or energy with ±0.05-0.07, or a harder
   condition (shorter life, scarcer food, 15% walls); share secondary.
3. No control for size or degree apart from dimension; 50 test lands thin for T5; NO-PLAN only in T2/T5; box-to-torus
   is only a topology change. Add exploration coverage or a value-error measure.
4. 16 is comfortable, 12 would do; cut box-to-torus, NO-PLAN T5, then seeds.
5. log(N)/degree regressions, a harder test battery, per-dimension coverage in the first 500 steps.

## Where they agree (all four unless named)
1. **The ceiling:** equivalence near survival 1 shows little. Move Primary 3 to a harder, test-only condition and to raw
   survival (energy beside it).
2. **Volume and degree stay tied to dimension** in lattices; say so, and add cheap controls that separate them.
3. **Report every transfer pair** (GPT, Gemini, DeepSeek): a pooled mean can hide one failing pair.
4. **Bootstrap test lands as well as brains**, with baselines' uncertainty (GPT, DeepSeek).
5. **Drop the old box brains in tori** (Gemini, Grok, DeepSeek; GPT: label as legacy).
6. **Keep 16 seeds** (GPT, Gemini, DeepSeek; Grok: 12 would do).
7. **Exploration measures:** time to the first meal, share of places visited (GPT, Grok).

## The assistant's reading (what changes in v2)
- Primary 3 moves to a HARD test condition (slower food regrowth, one setting for all worlds chosen by a pilot rule so
  that ORACLE survives 0.6-0.9 in every world), on raw survival, margin ±0.10 (about the spread SHAPE-1 brains show;
  ±0.05 would be unpowered with 16 brains once survival leaves the ceiling). Energy and meals beside it.
- Primary 2 requires every one of the 12 directed pairs (16 brains each), not a pooled mean.
- Two-level bootstrap: brains and test lands (shares computed with baselines on the same resampled lands).
- 100 test lands per world (cheap).
- Test-only controls that separate the bundle: DEG (a 2D torus with king's moves: 8 links, sized by the same rule) and
  VOL (a 2D torus of about 3,125 places with 16x the food patches, so food is as close as in T2).
- Exploration measures (time to the first meal, places visited by step 500) logged in every test life; the scripted
  parent scored on the test lands.
- Dropped: the old box brains in tori. Declined: stopping value iteration early (it changes the brain and its
  gradients; the compute fits without it); a fixed-volume design as the main one (matching volume forces food density
  to differ, a confound of its own; the VOL control covers the volume question).
- The claim narrows, as GPT says: "one architecture lives and transfers across 2D-5D lattice worlds of matched
  difficulty", and, if Primary 3 holds, "equally well in them, off the ceiling"; not "dimension has no effect".
