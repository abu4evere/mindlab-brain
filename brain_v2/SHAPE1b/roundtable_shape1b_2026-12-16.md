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

# Round 2 (16 Dec 2026; draft v2, `council_question_r2.txt`, sent as `council_question_r2_flat.txt` through the
creator's Chrome, in the same four conversations; condensed by the assistant)

## GPT: "Almost ready, but not yet frozen"
(a) Slower regrowth tests scarcity and revisiting memory; one shared R preferred (separate R means separately
calibrated conditions). The ORACLE band 0.60-0.90 is too wide (30 points, three times the margin): aim at 0.75 ±0.05;
50 pilot lives give limited precision. **Biggest problem: Bob could survive 0% in all four HARD worlds and pass
equivalence.** Pre-register a HARD competence requirement against RANDOM. ±0.10 is defensible as a practical
threshold, but not "because ±0.05 is underpowered" (power does not decide importance).
(b) DEG changes degree and also paths, clustering, local geometry, feature distributions (king's moves are not eight
dimensional directions). VOL: 48 patches change foraging; **critical: a 56x56 torus has diameter 56, beyond the 30
rounds of planning**, so VOL cannot tell volume from planning reach. Keep DEG as a diagnostic, remove VOL's causal
reading. Eight DEG-grown childhoods would tell "cannot transfer into DEG" from "cannot learn there".
(c) Keep all 12 pairs; max of the twelve one-sided p's is a valid intersection-union test; a pair not shown is "not
established", not "failed".
(d) Keep pairing across brains and lands; one rollout per brain and land (policy randomness is inside the land
noise); define how bootstrap p's are made (including TOST); Holm on the three family p's; resample ORACLE/RANDOM on
the same lands; freeze every "not testable" fallback; check real path lengths with walls, not only torus diameters.
(e) Non-negotiable: the HARD competence gate (e.g. the lower bound of native HARD survival minus RANDOM above 0.20 in
every world). Downgrade VOL.

## Gemini: "not ready to freeze"
(a) Testing an unseen R mixes competence with scarcity adaptation. A 0.60-0.90 band lets T2 sit at 0.62 and T5 at
0.89 under one R, using up the margin: tighten to 0.70-0.80 (per-world R if needed). ±0.10 workable only if ORACLE is
tightly matched.
(b) **VOL's diameter 56 exceeds 30 rounds** (and 48 patches turn search into grazing); DEG's king's moves make
triangles (4D lattices have none) and T2 weights may be out of distribution for 8 links. Fix VOL (60 rounds or a 30x30
torus with 12 patches); replace NO-PLAN T2 with a DEG childhood arm (12 seeds).
(c) Keep the 12-way intersection (SHAPE-1's transfers were above 0.85).
(d) Holm valid. Percentile intervals may undercover at 16 (suggests basic or BCa); define the one-sided p as the share
of resamples violating the bound; pre-commit that a world failing calibration leaves the others at the frozen
thresholds, no alpha recycling.
(e) Insist: fix VOL's diameter and narrow the HARD band to 0.70-0.80.

## DeepSeek: "Not ready to freeze after the pilot yet"
(a) HARD tests transfer into scarcity, not the trained condition; one shared R much better; ±0.10 too loose for
"equally good" and 16 brains show it only if the true difference is near 0 (raise T4/T5 seeds or justify the margin).
(b) DEG and VOL are bundle diagnostics, not clean separators; **a DEG childhood arm (16 seeds) is cheap** and tells
links from places in learning; VOL childhood too costly and still confounded.
(c) All 12 is right for the universal claim but demanding; report the worst pair.
(d) Separate the equivalence family from the two superiority tests (Holm only within superiority); define how "not
testable" enters Holm; report per-pair and per-land distributions.
(e) Insist: a DEG childhood arm (16 seeds); if possible also more seeds in T4/T5.

## Grok (Fast): "Not yet ready to freeze"
(a) Shared R only if all worlds fall in the band, else per-world, pre-registered. ±0.10 still loose; prefer ±0.07, or
energy as a secondary. (b) Partial separators only (king's moves are not 4D; 48 patches change foraging); a childhood
arm would be stronger but costly; interpret cautiously. (c) All 12 is the honest test; report the worst pair.
(d) Holm with the TOST p is fine; add a power simulation for the 12-way intersection and a rule for a world that misses
the HARD band. (e) Insist: margin ±0.07 (or energy as the equivalence measure) and a power simulation.

## Where they agree
1. **VOL is broken as specified** (GPT, Gemini: diameter 56 > 30 rounds; all four: 48 patches change foraging).
2. **A DEG childhood arm is worth its small cost** (GPT 8, Gemini 12, DeepSeek 16 seeds; Grok: stronger but costly).
3. **The HARD ORACLE band is too wide** (GPT, Gemini: about 0.70-0.80); one shared R preferred (GPT, DeepSeek).
4. **Keep all 12 transfer pairs** (all four; report the worst pair).
5. **Freeze every fallback** ("not testable" in Holm, a world missing the HARD band).
Split: the margin (GPT, Gemini: ±0.10 defensible/workable if ORACLE is tight; Grok ±0.07; DeepSeek: too loose);
Holm with the TOST p (GPT, Gemini, Grok: fine; DeepSeek: separate family).

## Power check (the assistant, from SHAPE-1's data, before v3)
SHAPE-1's six transfer pairs among 2D-4D had 16-brain means 0.88-0.99 (spread 0.02-0.19); worst lower end about 0.80.
Simulated: if every one of 12 pairs had mean 0.80 and spread 0.25, all 12 pass 99% of the time; at 0.70 and 0.30,
14%; at 0.65, 0.4%. The 12-way test is passed by strong transfer and failed by modest transfer: as intended.

## The assistant's reading (v3)
- VOL dropped (no 2D torus of about 3,000 places fits inside 30 rounds of planning); the volume question becomes a named
  limit. **DEG becomes a childhood arm** (16 seeds; about 16 core-hours) and stays a test world for every brain.
- HARD: ORACLE band 0.70-0.80; one shared R if it puts every main world in the band, otherwise per-world R (recorded);
  a finer menu; 100 pilot lands for this calibration.
- **HARD competence gate (GPT):** Primary 3 counts only if, in every main world, the native brains' HARD survival
  minus RANDOM's has a lower end above 0.20; otherwise Primary 3 reads "no competence, not testable".
- Margin kept at ±0.10 raw survival, justified as a practical difference (one life in ten) with ORACLE matched within
  0.10; ±0.07 reported as a secondary (Grok). Holm kept over the three family p's (three of four advisers).
- Fallbacks frozen: a world failing its pilot rule after the next size up is "not testable"; Holm runs over the
  testable primaries at the frozen thresholds, no recycling. One-sided p = share of resamples violating the bound
  (percentile bootstrap, as in every Mind Lab study; intervals labelled as such).
- Paths with walls checked in the pilot: the open graph's largest distance must be at most 30 on every land used.
