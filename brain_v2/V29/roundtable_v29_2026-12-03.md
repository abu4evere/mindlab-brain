# Round-table: the V2-9 draft (learn where it hurts), 3 December 2026, round 1

The creator: "go ahead" (draft the adult-learning study for the council and sign-off). The same neutral question
(`council_question_r1.txt`) went to GPT (Instant), Gemini and DeepSeek, each in a new chat. **Grok did not answer: its
free tier limit was reached** (not upgraded; no money spent). Opinions, not sign-off.

## Votes
| member | sound test? | biggest weakness | test bed / pilot | drive or surprise | SHAM / SLOW / bumps | P(STRESS passes) |
|---|---|---|---|---|---|---|
| GPT | approve with changes (7.5/10) | stress says *when* to learn, not *what*: Levin's idea is local, this gate is global; check dose matching after clipping | fair, some policy conflict (food over exploring); pilot too weak: 4-6 seeds, also check FREE's home loss | **both, as two arms**; favours surprise (hunger can be high when knowledge is right) | SHAM keep, make sure it is truly independent of current stress; SLOW optional; bumps ungated; fix an equivalence margin for "equal gain" | 20% (surprise 30%) |
| Gemini | clean | global vs local: a starving Bob with high g rewrites shared weights during "panic" states | fair in principle, gain may be hard if the limit is the planner, not the policy; pilot too noisy: 4-6 seeds, check the learning slope too | **both**: drive stays high in a harsh world after learning (over-plasticity); surprise decays once the value adapts, a natural brake | SHAM keep, smaller shuffle blocks (8-16); **skip SLOW**; bumps ungated (a perceptual model, not policy) | 15% (surprise 25-30%) |
| DeepSeek | a sound test of drive-gated learning rate, not of Levin's stress spreading | high drive is confounded with rare, dangerous, non-stationary states; survival alone can't tell "plastic at hard moments" from oversampling them | mostly fair, not conflict-free; pilot right in spirit, badly underpowered | drive is the cleaner first test; both arms if budget allows | SHAM right idea, but block-32 shuffling may stay aligned if stress lasts long: permute more widely or match random episodes; "equal gain" needs an equivalence test; SLOW secondary only; bumps ungated | 15-20% unconditional (25-30% if the pilot passes) |

## Shared points
- **All three: the gate is global, Levin's idea is local.** The claim must be "timing-gated learning", not Levin's
  mechanism; if it fails, local plasticity (which parts change) is the next candidate.
- **All three: the pilot is underpowered.** 4-6 pilot seeds, and check FREE's home loss and learning slope too.
- **Surprise as a second gate:** two for a separate arm (GPT, Gemini, both favour it), one "if budget" (DeepSeek).
  Gemini's reason: a drive gate keeps learning high as long as the world is harsh, even after Bob has adapted; surprise
  fades once his predictions catch up.
- **SHAM:** keep, but make sure its multipliers are really unrelated to its own moments (GPT, DeepSeek); Gemini wants
  smaller blocks to keep the same drift over time. Both concerns are met by a **yoked** control (below).
- **SLOW: no** (Gemini skip, GPT optional, DeepSeek secondary only). **Bump lessons: ungated** (all three).
- **"Equal gain" needs a fixed equivalence margin** (GPT, DeepSeek); dose matching must be checked after clipping (GPT).
- Probabilities lower than the draft's 25%: 15-20% for the drive gate; 25-30% for a surprise gate.

## The assistant's proposed changes (for the creator)
1. **Add STRESS-S** (surprise gate: the segment's mean |TD error| over its running mean, the same clip). Two gates, so
   the primary uses 97.5% intervals (Bonferroni), as V2-4 did.
2. **SHAM becomes yoked:** each SHAM run applies, step for step, the multipliers another seed's STRESS run computed
   (seed s takes seed s+1's sequence, so the worlds don't line up). Same dose, same spread, the same drift over time,
   unrelated to its own moments. One SHAM per gate (SHAM-D, SHAM-S); the gated runs go first.
   A check: the correlation between SHAM's applied multiplier and its own stress is reported (expected near 0).
3. **Pilot: 4 seeds** (pilot brains, never test brains), gate on the mean FREE − FROZEN survival in H at 500k
   (+0.08), and report FREE's home loss and learning slope in the pilot.
4. **Dose check:** realised dose (mean multiplier) per run reported; a gated run whose mean multiplier is outside
   0.95-1.05 is rescaled by a pre-set rule (fixed before data in the amendment).
5. **No SLOW; bump lessons ungated;** the equivalence margin for "equal gain" stays −0.03 (H survival, lower end).
6. Arms: FROZEN, FREE, STRESS-D, STRESS-S, SHAM-D, SHAM-S: 5 trained x 16 seeds x 1M steps (80 runs), about a day and
   a half on Oracle and Google; the second PC only for work we can lose.
