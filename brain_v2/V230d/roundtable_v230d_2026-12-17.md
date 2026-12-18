# V2-30d round-table, round 1 (17 Dec 2026)

Question: `council_question_r1.txt`. Opinions only; the creator decides.

## Gemini (Hydrogen, High), summary
1. A hazard prior is the cleaner first test (inside HAZ's pseudo-count structure, no hand-coded "nibble and wait").
   At t = 0 it cannot tell poison from safe food: early protection comes from slowing the bite rate until one food's
   hurt drops. **Timing check:** if E rose at the bite, the first bite would halve the hazard at once (pi -> pi/2) and
   make a just-bitten colour (the poison too) look safer than untouched ones, inviting early bingeing.
2. pi learned across lives is sound (colours reset every land, so a base rate of dangerous foods must be learned) but:
   **censoring bias** (uneaten poison colours, or early deaths, end below 0.5 and pull pi down; estimate pi only over
   colours with enough matured exposures); an unweighted running mean is dragged by early untrained lives (use a slow
   average or a trailing window); check whether h0 is fixed or tracked (pi - h0 grows as h0 falls).
3. WARY-FLAT is right, but **yoke its pi to WARY's** (its permanent caution changes its own pi) or report both curves;
   compare **cause of death (poison vs starvation)**; check how much of WARY - MEAN the FLAT arm recovers alone.
4. Survival as primary: right (the main defect left). Add cause of death and median step of death; note the -0.03
   bound is tight with 16 seeds under Holm.
5. The general "don't bite" can come back: **cold-start refusal** (every food starts at hurt pi - h0, about 0.2-0.3;
   **check MEAN's trained hurt weights on that value before running**: if the map reward goes negative, Bob refuses all
   food until the reflex forces a bite); spillover in training (every new colour now carries hurt, so the hurt weights
   are pushed on all of them); inertia after unlucky coincidences ((1 + pi)/2 about 0.67 after one coincidental
   sickness). Track ordinary food taken when offered and time to the first bite of ordinary food.
**Spec catch:** guard 4 compares with SURE, which is not in the arms list: list SURE as a reused reference.

## ChatGPT (GPT-6 Astra 6.3, Extra High), summary (it offered two versions for the creator to compare; Claude chose
neither: "Skip"; both agree)
- **The mathematical problem:** because hurt is the maximum over 200 gaps, **one unexposed gap keeps the prior**: a safe
  food could stay suspicious for 200 steps after its first bite, close to the median early death (about 220 steps).
  **Separate novelty from HAZ:** hurt(c) = max(HAZ(c), pi / (1 + n_c)), n_c = bites of c with observed outcomes
  (familiarity); keep HAZ's own calculation for blame. Define when an outcome counts as observed.
- pi: learn it, but beware feedback bias (uneaten colours and early deaths): estimate pi from ordinary HAZ evidence,
  independent of the novelty term; track untested colours separately; **freeze pi during tests**; add **WARY-FIXED
  (pi = 1/3)** as a diagnostic if affordable. (A probability that a colour is dangerous is not the same as a
  probability of sickness at a gap.)
- WARY-FLAT: keep it (with the separated formula), same pi schedule for both.
- Survival primary: yes; superiority over FLAT perhaps secondary; define the poison gate on per-life rates.
- General refusal: the main risk (every food starts unfamiliar). Diagnostics: time and energy at first meal, deaths
  before the first meal, **repeated bites of the same colour before its first possible sickness**, ordinary and safe
  acceptance in the first 300 steps, brain vs reflex bites, early deaths with zero poison. Prediction: WARY cuts early
  poison but may swap poisoning deaths for starvation. Best outcome: Bob learning "sample, wait, then trust" by himself.

## DeepSeek (free web, default model), summary
1. Clean only at the valuation level; real neophobia also means sampling small first bites: measure time to first bite;
   a behavioural arm if we claim neophobia.
2. pi across lives is sound as meta-learning but circular (pi changes exposure, which changes the share that ends
   >= 0.5; the 0.5 line is arbitrary): keep it learned, log it, freeze it within a life, add a fixed-pi control.
3. WARY-FLAT right for fading vs static, not a full control for eating-rate differences.
4. Survival as primary defensible but noisy; treat poison and safe taken as gates.
5. Yes, a general novel-food penalty: avoidance can block the safe experience that would end it (a "don't bite" trap).

## Grok
Not asked (free limit earlier).

## Claude's checks after round 1
- Gemini's suggested check, run on V2-30c's MEAN brains: the map reward of a lone food with hurt 0 / 0.2 / 0.3 / 0.33 is
  +0.85 / +0.60 / +0.47 / +0.43 (D14) and +0.87 / +0.61 / +0.48 / +0.44 (D42), positive in 16/16 brains: a new food with
  suspicion about 1/3 stays attractive, at about half a trusted food's value. No cold-start refusal from the prior
  alone (the weights may still change in training).
- ChatGPT's max-over-gaps problem is real for the v1 formula: HAZ's hurt uses only gaps with exposures; with the prior
  in every gap, unexposed gaps would hold pi for up to 200 steps. The separated novelty term fixes it.

## Where they agree (for the creator)
1. **Use a separate novelty term:** hurt(c) = max(HAZ hurt, pi / (1 + n_c)); n_c = the colour's bites whose outcome has
   been seen; HAZ unchanged for blame.
2. **pi learned but guarded:** from ordinary HAZ evidence (colours with enough matured exposures), a slow average,
   frozen during tests; the same schedule for WARY-FLAT; add WARY-FIXED (pi = 1/3) if affordable.
3. **List SURE as a reused reference** (guard 4).
4. **New diagnostics:** cause of death (poison or starvation), time and energy at first meal, deaths before the first
   meal, repeated bites of a colour before its first possible sickness ("sample, wait, then trust"), ordinary food taken
   when offered.
