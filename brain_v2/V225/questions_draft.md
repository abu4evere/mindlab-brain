# V2-25 (DRAFT, not frozen): the fly's trick for learning without forgetting

(Drafted as V2-24 on 13 Dec; renumbered V2-25 on 14 Dec 2026 when the creator put the standard-agent baseline right after V2-23.)

**Status: draft by the assistant, 13 December 2026 (night), while V2-23 runs.** Option F in
`D:/acl/docs/brain_next_options_2026-12-12.md` (the creator's yes to put it in the plan). Not shown to the council yet.
It needs the round-table, a frozen plan and the creator's yes before any code or data. The number V2-24 is provisional:
if V2-23's result calls for a direct follow-up, that goes first.

## Why
- **The wall.** Bob cannot learn a second world without losing the first. In CX3, learning in Crafter dropped his home
  survival from 0.99 to 0.01. Three attempts so far:
  - **V2-10, replay of home memories:** did not keep home (0.11).
  - **V2-11, freezing the planner and adding a Crafter-only head:** kept home exactly, but learned nothing new.
  - The V2-10 reading: "a mind that keeps old skills probably needs room".
- **The fly's answer** (Shen, Dasgupta and Navlakha, arXiv 2107.07617; abstract read). The fly's smell circuit learns
  new associations with little forgetting through two tricks:
  1. each input is expanded into a large, **sparse** code (few neurons active, different inputs use different neurons);
  2. **only the synapses of the active neurons change.**
- Bob's version: today each feeling reads the same 45 numbers (5 channels × the 3 × 3 patch: `brain_mv.py`, W0/Ws/Wf/Wc),
  dense and shared by every place and every world. So any lesson moves the weights that every other lesson also uses.

## The change (a general body property, not a named skill)
- **Expansion:** the 45 patch numbers go through a fixed random sparse projection into M "Kenyon" units. Each unit
  samples k of the 45 inputs.
- **Sparseness:** a winner-take-all keeps only the top A% of units active; the rest are set to 0.
- **Reading:** each feeling's filter (W0, Ws, Wf, Wc) and the passability perception (Wp) read the sparse code instead
  of the raw patch. The planner loop, the hand and the critic stay as they are.
- **Proposed numbers** (to be set by the council and a pilot, then frozen): M = 900 (20×), k = 6, A = 5%.
  - The projection is drawn once per seed and never learned.
  - The fly-like M/k/A (2,000 Kenyon cells, ~7 inputs each, ~5% active) is the anchor; scaled down for speed.
- **Locality comes free:** a linear readout's gradient on an inactive unit is exactly 0. So "only active synapses
  change" holds for the filters without an extra rule.
  - The shared numbers stay shared: the hand's lb and bo, the critic's wv and bv, and the planner's g and br.
  - A second arm freezes them while learning the new world, as the fly's circuit has no shared actor
    (V2-11 showed that freezing the shared part is what protects).

## Arms (proposed; 16 seeds each)
| arm | representation | role |
|---|---|---|
| DENSE | today's 45-number patch | baseline (BEST's own architecture, retrained here) |
| FLY | sparse expansion, top 5% | the test |
| WIDE | the same M = 900 expansion, no winner-take-all (all units on, ReLU) | sham: the same size and the same randomness, no sparseness |
| FLY-FROZEN-SHARED | FLY, and the shared numbers frozen during world B | secondary (the fly's full recipe) |

Each arm learns home from scratch (V2-8's home recipe) to criterion, then learns world B, then is tested back home with
learning off.

## World B (the open question for the council)
The test needs a second world where **new learning is possible and conflicts with home**. Crafter has a conflict, but
V2-11 found Bob at the interface's ceiling there: a free head added no skill. Candidates:
1. **Crafter (CX3's ADAPT):** the known wall, but little room to gain. Measures keeping only.
2. **A Mind Lab "other meanings" world:** the same body and drives, but the meaning of some colours is swapped (what
   looks like food at home is the hazard, and the reverse). This is a clean conflict, and new learning is clearly
   possible. Named limit: a made-up world.
3. **Both,** with 2 as the primary and Crafter as the outside check (the plan order Mind Lab → Crafter).

## Measures (proposed)
- **Primary (keeping):** home fresh-land survival after world B, FLY − WIDE, paired by seed. Pass: lower end > 0, **and**
  FLY learned world B no worse than DENSE (world-B survival, FLY − DENSE lower end > −0.10). The second condition stops
  "kept home by learning nothing" from counting.
- Secondaries:
  - FLY − DENSE on keeping;
  - FLY-FROZEN-SHARED vs FLY;
  - home skill before world B (the sparse code must not cost home learning: FLY − DENSE > −0.10);
  - the overlap of active units between home and world-B patches (manipulation check: the sparse codes should overlap
    less than WIDE's);
  - the mind reader (V2-21) on what each world's lesson changed;
  - the Bob Profile before and after.

## Expected (the assistant, before data; to be restated when frozen)
- FLY keeps home better than WIDE: 45%.
- FLY learns home as well as DENSE: 60%.
- FLY also learns world B at DENSE's level: 50%.
- Main risk: the 3 × 3 patch is too small and too similar across worlds for sparse codes to separate them. Then the
  overlap check will show it.

## Method and limits
Checks before data, the analysis committed before data, the blind recompute, and machines recorded. Limits:
- one expansion size;
- a fixed random projection (the fly's is random too, but shaped by development);
- the planner, hand and critic stay dense;
- a made-up world B if option 2 is chosen.

## Questions for the round-table
1. Is world 2 ("other meanings") a fair second world, or does it build in the answer?
2. Is WIDE the right sham, or should it also have the same number of active units (a random top-5% without learning
   locality)?
3. Should the shared numbers (hand, critic) be frozen in the main arm, or kept free as in the fly-less baseline?
4. Is retraining home from scratch per arm needed, or can FLY start from BEST by distillation? Distillation would be
   cheaper but changes the brain's history.
