# V2-30c round-table, round 1 (17 Dec 2026)

Question: `council_question_r1.txt`. Opinions only; the creator decides.

## ChatGPT (GPT-6 Astra 6.3, Extra High), summary
Run MEAN first: it tests the explanation for SURE's collateral damage with the architecture unchanged.
1. Hurt-only is the cleaner next experiment; a per-colour aversion adds memory and a new mechanism: keep it for a later
   study if MEAN fails.
2. 36 weights may be too weak, but measure rather than guess: gradient norm before/after masking, the parameter update
   after clipping, and poison vs safe action probabilities on identical frozen states before/after blame. A capacity
   check: sweep the centre hurt weight negative by hand in frozen brains; if that gives selective avoidance but MEAN
   does not, it is learning strength; if even that fails, representation or planning.
3. Keep MEAN-RAND but record update norms; random bites give smaller gradients (weaker hurt inputs): ideally a
   norm-matched random control.
4. General avoidance can survive: safe food still carries about 0.10 hurt; 3x3 kernels penalise cells around poison;
   value iteration spreads penalties along approach routes; ordinary A2C adapts other weights to the new behaviour.
**Change before freezing:** the guards could let MEAN pass while keeping much general avoidance. Make **recovery of safe
taken-when-offered versus SURE confirmatory** (with a margin versus HAZ), and fix how much of SURE's poison reduction
MEAN must keep; otherwise a weaker aversion could pass as a more selective one.

## Gemini (Hydrogen, High), summary
1. Hurt-only is the fairer test of the question (routing, with the representation fixed; it keeps the body-state
   dependence across W0/Ws/Wf/Wc). A per-colour value is a different question (channel aliasing, spatial spillover):
   a later ablation.
2. Expressivity is probably enough: the four centre weights subtract w x hurt on a poison tile (0.95 vs 0.10). If MEAN
   underperforms, suspect optimisation or scale (few steps, softmax noise, the hunger reflex). Log: the hurt gradient
   norm before/after clip and the hurt-weight drift; the map reward of poison vs safe and Q(bite) - Q(not) when
   adjacent. Note: masking removes the other 245 components from the clip's norm, so the hurt weights may move *more*
   per step than in SURE.
3. **MEAN-RAND is only a very weak control:** the gradient on the hurt weights scales with hurt, and random bites mostly
   have hurt near 0 or 0.10, so MEAN-RAND gets a much smaller update; MEAN - MEAN-RAND becomes easy to pass. Also any
   negative push on the hurt weights hits poison about 9.5x harder than safe food just from the 0.95 : 0.10 ratio.
   Log cumulative update size in both arms; optionally a dose- or norm-matched negative push.
4. Leaks: the 0.10 safe-food floor (a strongly negative hurt weight still taxes safe food); 3x3 spatial spillover to
   neighbours of poison; ordinary A2C drift; bigger per-step moves after masking. The -20% safe guard is forgiving
   (SURE already sat at -16% to -25%): lean on safe taken-when-offered against HAZ and SURE.

## DeepSeek (free web, default model), summary
1. Fair but narrow: a clean test of planner-level "hurt means bad", not of a colour-specific meaning (the 36 weights are
   shared across colours and places and tell poison from safe food only through the HAZ values 0.95 vs 0.10). A
   per-colour aversion is a different, more direct hypothesis.
2. Possibly too weak, mainly because the shared 3x3 kernels cannot localise "this poison". Manipulation checks: do the
   hurt weights move after blame; does the planner's value at poison cells drop relative to safe cells; do
   poison-adjacent choices change. Dose-response over blame steps helps.
3. MEAN-RAND is a weak control (random bites have low hurt, so the step is often near zero): at best a placebo for extra
   optimiser steps; require evidence it changes the hurt weights, or use a yoked control.
4. Yes, a general "don't bite" can still be taught: lowering shared hurt weights touches every hurt signal, including
   safe food at 0.10. The only clean isolation would be a colour-specific value.

## Grok
Not asked (free limit earlier on 17 Dec).

## Where they agree (Claude's reading, for the creator)
- **All three:** MEAN (hurt-channel weights only) is the right next test; a per-colour aversion is a separate, later
  hypothesis.
- **All three: MEAN-RAND is a weak control** here (the hurt-only step scales with the bite's hurt, near 0 for random
  bites). The specificity of the blame was already shown in V2-30 and V2-30b. Proposal: drop it and spend the compute on
  what this study is about.
- **ChatGPT: make the real question confirmatory:** safe food taken when offered must recover against SURE, and MEAN must
  keep a fixed share of SURE's poison reduction, or a weaker aversion could pass as a more selective one.
- Diagnostics: hurt-weight drift (already logged), gradient norms before clipping (logged), the planner's value at
  poison vs safe cells (offline from the saved brains).
