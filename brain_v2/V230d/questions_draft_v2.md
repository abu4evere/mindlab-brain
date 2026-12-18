# V2-30d: caution with new food (neophobia), DRAFT v2

**Draft v2, 17 Dec 2026.** History: v1 (`questions_draft_v1.md`, after the creator's "ok do it") -> round 1 (ChatGPT,
Gemini, DeepSeek; `roundtable_v230d_2026-12-17.md`) -> v2. Not frozen: frozen only on the creator's yes (tag
`V230d-frozen`).

## Why
V2-30c: blaming the poison's meaning on the map (MEAN) ended the general "don't bite" (all meals back to HAZ's level,
safe food taken when offered far above SURE's), cut poison 38% / 54% (81-82% pooled), and in the lives Bob survived he
ate almost no poison (1.4-1.5 per 1,000 vs HAZ's 9-11). But he died 2.3-2.6 times as often as HAZ: **the lives that
ended early (median about 220 steps) carried very high poison rates.** Each life starts with an empty memory, the first
sickness is never blamed, and MEAN's Bob is a keener eater overall, so he eats new foods freely before he knows them,
and the first sicknesses come when he cannot afford them.
Animals add something before the first bad meal: **neophobia**, caution with food never eaten before. Wild rats eat
only a little of a new food and more once nothing bad follows (Barnett 1958, *British Journal of Psychology*,
10.1111/j.2044-8295.1958.tb00657.x); young children refuse new foods until repeated safe tastes (Birch & Marlin 1982,
*Appetite*, 10.1016/s0195-6663(82)80053-6). Both DOIs checked; not yet read in full. Taste aversion protects after the
first harm; neophobia protects before it.

## Question
If Bob treats a food he has not yet eaten this life as somewhat suspect, with the suspicion fading as he eats it without
harm, does he survive as well as before while keeping MEAN's poison avoidance and appetite?

## The change: WARY (one new term; pi learned by Bob, not set by us)
**A separate novelty term** (all three advisers; v1 put the prior inside HAZ's every gap, and because hurt is the
maximum over 200 gaps a safe food would have stayed suspicious for up to 200 steps after its first bite):
**hurt(c) = max(HAZ's hurt(c), pi / (1 + n_c))**, where n_c counts this life's bites of colour c whose outcome has been
seen (a bite counts once 200 steps have passed, or at once when a sickness follows it at the gap HAZ blames). HAZ
itself is unchanged and still decides the blame. A food never eaten this life starts at hurt pi; each bite whose
outcome turned out safe divides the suspicion (pi/2, pi/3, ...); a food that does make Bob sick rises through HAZ.
**pi is learned by Bob across lives**, guarded against the biases round 1 named: at the end of each adult life, the
share of food colours with at least 3 observed bites whose HAZ hurt ended at 0.5 or more (colours with too little
evidence are left out, so early deaths and avoided colours do not pull it down); pi is a slow average of these shares
(each life moves it 2% of the way), starting at 0; **pi is frozen during tests**. In this world one food colour in
three is the poison, so pi should settle near 1/3. Checked before freezing on V2-30c's MEAN brains: a lone food with
hurt 0.3 keeps a positive map reward (+0.47 vs +0.85 for a trusted food) in 16/16 brains, so the prior alone does not
make Bob refuse all food.
Everything else is MEAN: the same blame (sure bites, hurt-channel weights only), learning and world.

**Built as a general rule, tested on food first (the creator, 17 Dec 2026: "make sure we are adding that generally,
not only about food").** The prior is written for *any kind of event the memory tracks*, not as a food patch: an event
kind never met this life starts with suspicion pi (learned across lives for that kind of event), fading with every
safe meeting and growing with harm. Today HAZ tracks one kind of event, the bites of each colour, so in V2-30d the rule
shows as caution with new food. When the memory later tracks other kinds (stepping on a kind of ground, meeting a
given Bob, hearing a sound), each gets the same rule with no rebuilding, so Bob is wary of unexplored places or of a
stranger Bob and relaxed with what has proved safe. Two safeguards stay general too: links count only when they beat
chance (the base rate), and blame needs the high excess-hazard line (SURE), so that tracking more kinds of event does
not make Bob superstitious (more things tracked, more chance coincidences). Recognising *which* Bob is which is a
separate step needed before wariness of strangers can work (V2-26's eyes show "a Bob", not who).

## Arms (16 seeds; delays 14 and 42)
- **HAZ**, **SURE** and **MEAN**: reused (V2-30b's HAZ and SURE tests, V2-30c's MEAN tests; MEAN seeds 1-2 rerun
  bit-exact on the new build). SURE is the reference for guard 4.
- **WARY**: MEAN + the prior above.
- **WARY-FLAT** (a control): hurt(c) = max(HAZ's hurt(c), pi): the same suspicion on every colour that **never fades**,
  with **pi yoked to WARY's** (the same seed's WARY pi schedule), so the two differ only in the fading. Separates
  "caution that learns" from "a general fear of all food".
- **WARY-FIXED** (a diagnostic, not in the verdict): WARY with pi fixed at 1/3 from the start (is learning pi needed?).

## Primary
**Survival, WARY - MEAN, per delay** (the thing to fix), paired by seed, one-sided exact sign-flip (WARY higher),
bootstrap, Holm over the two delays.
**YES** only if, in addition (one-sided 95% bounds, paired by seed):
1. survival, WARY - HAZ: lower bound above -0.03 (back to HAZ's level);
2. poison per 1,000, WARY - HAZ: upper bound below 0, and the cut at least 10% of HAZ's mean (avoidance kept);
3. all meals per 1,000, WARY - HAZ: lower bound above -20% of HAZ's mean (appetite kept);
4. safe food taken when offered, WARY - SURE: lower bound above 0 (no general "don't bite" back);
5. survival, WARY - WARY-FLAT: lower bound above 0 (the fading matters, not a general fear).
NOT TESTABLE at a delay where WARY's pi stays below 0.05 at the end of training on average (the prior never formed).

## Secondaries
- **Cause of death** (poison: a sickness in the 50 steps before death; else starvation) and the step of death.
- **The first 300 steps of a life:** poison, safe and ordinary bites; poison before the first sickness; deaths before the
  first meal; time and energy at the first meal.
- **"Sample, wait, then trust"** (ChatGPT): repeated bites of a colour before its first possible sickness; time to the
  first bite of each new food; ordinary food taken when offered.
- pi over training (WARY, WARY-FIXED); the map's reward of a never-eaten food (fixed-map check as V2-30c); brain vs
  reflex bites; smart or rigid by energy band; home survival; WARY-FIXED - WARY on every measure.

## Expected before data (the creator fills in; Claude's guesses)
WARY survives better than MEAN: 70%. WARY reaches HAZ's survival: 50%. WARY keeps at least half of MEAN's poison cut:
65%. WARY-FLAT starves more than WARY: 70%.

## Compute
96 new jobs (WARY, WARY-FLAT, WARY-FIXED x 2 delays x 16 seeds) + 4 MEAN reruns; Azure and the PCs (the clouds stop about 19 Dec
1-2 AM; Google may still take part of it).

## Questions for the advisers (round 1)
1. Is "the pseudo-observation at a learned pi instead of the base rate" a clean neophobia, or should caution act on
   behaviour directly (eating less of a new food, sampling)?
2. Is pi learned across lives sound (Bob's adult learning spans lives), or should it be fixed?
3. Is WARY-FLAT the right control?
4. Survival as the primary: the right choice after V2-30c?
