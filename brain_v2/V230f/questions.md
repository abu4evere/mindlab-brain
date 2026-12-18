# V2-30f: trust a new food sooner once it proves safe (FROZEN)

**Frozen 18 Dec 2026 with the creator's "Yes you can go ahead"** (draft v2, with the starvation guard made absolute
just before freezing, as WARY-MIX's starvation count is near zero). Tag `V230f-frozen`; any change goes into
`amendment.md` before the data it touches.

History: v1 (`questions_draft_v1.md`) -> round 1 (ChatGPT, Gemini, DeepSeek; `roundtable_v230f_2026-12-18.md`) -> v2
(`questions_draft_v2.md`, with the creator's point on eating less vs going hungry).

## Why
V2-30e (mixed food): the combined Bob (WARY) survived far better than every other Bob (0.72 / 0.68 vs 0.49 / 0.34 for
HAZ) but ate too little (NO on appetite). Pooled, most of his lower eating was harmful food; the real cost was the
**safe new food** (-46%; taken when offered 0.16 vs 0.35). The cause is in how WARY's caution fades: a bite counts as
"turned out safe" (n_c) only when it is **200 steps old** (HAZ's longest gap), so a food that is in fact safe stays
suspect for 200 steps after each first bite, however long harm usually takes to come. Yet Bob's own memory already
knows when harm comes: HAZ found the poison's true gap (14 or 42) in every test life where it found one (V2-30e data),
and the bad food's at 1.

## Question
If Bob learns across lives **how long harm usually takes to come**, and counts a bite as safe once that long has passed
(instead of always 200 steps), does he eat more of the safe new food while keeping WARY's survival and avoidance?

## The change: TRUST (one new learned number, w)
- **w, the harm window, learned by Bob across lives** (like pi), as a safe **upper bound**, not an average (round 1: an
  average can fall below the slow poison's gap, because lives where only the fast food is blamed give gap 1): at the end
  of each finished training life, the largest gap HAZ blames among food colours whose raw HAZ hurt is >= 0.5 is
  recorded (lives with none are skipped); **w = the 95th percentile of the last 100 recorded gaps, plus 1**. w stays
  **200** (today's rule, so TRUST begins as WARY) until 20 lives have been recorded; frozen in tests.
- **A bite counts toward n_c once it is more than w steps old** (instead of 200), or at once when a sickness follows at
  the gap HAZ blames (as now). Nothing else changes: the suspicion is still pi / (1 + n_c), pi is learned as in WARY,
  HAZ and the blame are unchanged.
- Expected w: about 15 at delay 14 and about 43 at delay 42 (the slowest harm in each world). General, like the caution
  itself: any event kind gets the same rule; how long to wait before trusting is learned from how long harm has taken.

## Arms (16 seeds; delays 14 and 42)
- **MIX world** (V2-30e's): **TRUST-MIX** (new) against **WARY-MIX** (V2-30e's brains, reused; seeds 1-2 rerun bit-exact)
  and HAZ-MIX (reused, for the guards).
- **One-poison world** (V2-30d's), a check that the change does not break the first YES: **TRUST** (new) against
  **WARY** (V2-30d's brains, reused; seeds 1-2 rerun) and HAZ (reused).
64 new jobs + 8 reruns.

## Eating less is not the same as going hungry (the creator, 18 Dec 2026)
"Animals eat more when there is food and store fat for later; if Bob eats less, that may be his body, not his brain."
Bob's body: energy at most 200, comfortable at 150, a meal +30, and his drive rewards only getting back toward 150, so
eating more than he needs gains him nothing and he can store only about 1.5 meals above comfort (no fat). Meals per
1,000 is therefore a weak measure of appetite. In V2-30e WARY ate less but **starved least** (4 starvation deaths in 800
lives vs HAZ's 22). So here hunger is judged by the body: **guard 6** below, and a fat store is a roadmap body step.

## Rates: pooled
Lesson of V2-30d and V2-30e: per-life rates weigh short lives heavily, and the arms differ in short lives, so the two
readings disagreed. Here every food rate is **pooled per brain** (sum of bites / sum of living steps over the brain's 50
test lives); survival stays the share of lives survived; taken when offered pooled as before.

## Primary
**Safe new food per 1,000 (pooled), TRUST-MIX - WARY-MIX, per delay**, paired by seed, one-sided exact sign-flip
(TRUST higher), bootstrap, Holm over the two delays.
**YES** only if, in addition (one-sided 95% bounds, paired by seed, per delay):
1. survival, TRUST-MIX - WARY-MIX: lower bound above -0.03;
2. poison and bad food per 1,000, TRUST-MIX against WARY-MIX: each below +25% (avoidance kept);
3. one-poison world: survival, TRUST - WARY: lower bound above -0.03; poison, TRUST against WARY: below +25% (the first YES
   not broken);
4. the safe gain is real trust, not hunger: safe food taken when offered, TRUST-MIX - WARY-MIX: lower bound above 0.
6. the body does not go hungry, TRUST-MIX against WARY-MIX: the share of living steps with energy below the hunger line
   (80): upper bound below +25% (per seed, TRUST - 1.25 x WARY); starvation deaths per brain (of 50 lives): upper bound
   of the difference below +1 (absolute, since WARY-MIX's count is near zero: 4 in 800 lives in V2-30e).
5. practical size: TRUST-MIX recovers at least 25% of WARY-MIX's safe-food deficit against HAZ-MIX (pooled means).
Guards 2 and 3's caps are judged per seed as TRUST - 1.25 x WARY (upper bound below 0); absolute differences reported.
A learned w above 150 on average at a delay is a NO (the window failed to adapt), reported with w per seed.

## Secondaries
- w over training and at the end, per seed, per delay and world (D 42's should settle above D 14's).
- **Premature trust:** poison and bad-food bites credited as safe before their sickness came.
- **Where the gain comes from:** safe food taken when offered at n_c = 0 (cold start) vs n_c >= 1; first vs repeat bites
  of the safe food; safe-food offers per 1,000; pi, TRUST vs WARY (a gain from lower pi would not be the window's).
- Time from the first to the next bite of the safe food more than 3 steps later; poison and bad bites before and after
  their first harm; deaths by cause; all meals and harmless food against HAZ (pooled; V2-30e's appetite question);
  home survival.

## Expected before data (the creator fills in; Claude's guesses)
TRUST eats more safe food than WARY in MIX: 75%. Survival held: 70%. The one-poison world unchanged: 75%. Risk: with
the window shorter, a slow poison bitten once may be trusted too soon if HAZ's gap is not yet learned in a life (then
w is the cross-life estimate; a wrong w would cost poison bites).

## Prior work
- **Learned waiting before trust:** taste-aversion learning has a time window that animals tune to their food
  (Garcia & Koelling 1966; Rozin & Kalat 1971, DOI to check); "safe exposure" learning in rats (learned safety: Kalat
  & Rozin 1973, *Journal of Comparative and Physiological Psychology*, DOI to check): a new food eaten without later
  illness becomes trusted, and how long after the meal counts as "without illness" matters.
- Machine work: TVT and RUDDER (`D:/mindlab/PRIOR_WORK.md`) learn which past step mattered, not how long to wait before
  trusting; none found that learns a trust window for new options (to search before freezing).

## Compute
72 jobs, about 1-1.5 hours on Google (until about 19 Dec 1-2 AM) and Azure.
