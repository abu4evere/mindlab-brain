# Round 1 on the 3D Snake transfer main study draft (22 Dec 2026)

Question sent: `council_snake3d_main_r1.txt`. Opinions only; the creator decides. ChatGPT (6.3 Astra Extra High) and
DeepSeek (default web) answered. **Gemini did not answer:** its model list no longer has Hydrogen (now Auto, Helium,
Neon, Carbon); "Neon" (deeper analysis) was chosen and was still thinking after more than 5 minutes, so the round went
on without it. Grok not asked.

## ChatGPT: approve with a few changes
1. Keep whole-curve reach as the primary (transfer = learning faster even if both converge); lives 81-120 as a secondary
   "late" measure, called an asymptote only if the curve has levelled off.
2. 32 seeds is defensible but may be underpowered for small effects (pilot half-widths: cross 5.3, same 10.6 points;
   expected at 32 seeds: 3.7 and 7.5); prefers 48-64 seeds if compute allows.
3. Neck reversal: record the rate per opportunity (fatal immediate vertical reversals / vertical moves followed by
   another decision), per third. The habit reading is supported by: higher early reversal rate in the 2D-trained brain,
   similar vertical exploration in both, the gap closing with experience, and cross-layer performance recovering with it.
4. Misleading positives: cross-layer apples are harder to see (matched distance is not matched visibility); a
   significant same-layer gain with an inconclusive cross gain does not establish a difference (use the interaction);
   longer-living brains get more training steps (record cumulative steps); declare in advance which contrast carries
   the headline, bootstrap all conditions together by seed.
   The most interesting outcome: positive and negative transfer at once.

## DeepSeek
1. Prefers a late window (81-120) as primary if both arms are near plateau by then; otherwise whole curve plus thirds;
   do not pick the window after seeing data.
2. 32 seeds may be underpowered; more seeds (64+) matter more than more lives; check the plateau.
3. Neck reversal is fair as a diagnostic, not as the sole test: record opposite-vertical reversals per opportunity,
   time since the last layer change, and same-layer controls; raw death counts mislead (exposure differs).
4. A positive could be a **generic warm-start effect** (any pretraining helps: optimiser state, plasticity), not Snake
   knowledge, especially if only same-layer gains show. Add an **irrelevant-pretraining control** and an
   equal-compute fresh control; treat "same-layer only" as a warm start, not layer transfer.

## Claude's checks
- In 3D Snake a vertical move straight after the opposite one always enters the neck (body length >= 3 at birth), so
  every such attempt is fatal; "per opportunity" = such reversals / vertical moves followed by another move.
- An irrelevant-world control is available in the portable brain: ButtonWorld (`portable/worlds/buttons.py`), a
  different world with its own body; its pretraining can be matched to the 2D Snake arm's number of steps.
- Compute: 48 seeds x 3 arms is about the same as 64 x 2 (about 7-9 hours on this PC, 6 seeds at a time).

## Agreed for draft v2
1. Primary stays the whole-curve reach (decided before data); lives 81-120 secondary, "asymptote" only if level.
2. **48 seeds** (`600..647`).
3. **A third arm: ButtonWorld-pretrained** (the same shared core, pretrained in ButtonWorld for the same number of steps
   as that seed's 2D Snake pretraining), to separate Snake-specific transfer from a generic warm start.
4. **Headline declared in advance:** `gain_same` (2D Snake vs fresh, same-layer boards); its Snake-specificity is read
   from 2D Snake vs ButtonWorld; height transfer from `gain_cross` and the interaction (a same-layer gain alone does not
   show a difference between boards).
5. Neck reversals recorded per opportunity, per third, with layer changes (exposure); cumulative 3D steps per arm.
6. Visibility of cross-layer apples noted as a limit (apples on other layers are seen only through the up/down rays).
