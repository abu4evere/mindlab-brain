# V2-30d: caution with new food (neophobia), DRAFT v1

**Draft, 17 Dec 2026, after the creator's "ok do it" (following V2-30c's findings).** Not frozen. Next: the advisers'
round 1, then the creator's yes, then freeze (tag `V230d-frozen`).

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

## The change: WARY (one change, no hand-set number)
HAZ's hazard for a colour at a gap is (S + h0) / (E + 1): one pseudo-observation at the base rate h0, so a food never
eaten has no hurt. WARY sets that one pseudo-observation at **pi, the share of new colours that turned out harmful in
Bob's own past lives**, instead of h0: (S + pi) / (E + 1). A colour never eaten this life then has hurt pi - h0 on the
map; each bite without a following sickness at that gap adds to E and lets it fade; a colour that does make him sick
keeps rising as before. **pi is learned by Bob across lives** (at the end of each adult life, the share of food colours
whose hurt ended at 0.5 or more; a running mean over his lives, starting at 0 in the first life), not set by us. In
this world about one food colour in three is the poison, so pi should settle near 1/3.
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
- **HAZ** and **MEAN**: reused (V2-30b's HAZ tests, V2-30c's MEAN tests; MEAN seeds 1-2 rerun bit-exact on the new build).
- **WARY**: MEAN + the prior above.
- **WARY-FLAT** (a control): the same prior hurt pi on every colour, but **it never fades** (the pseudo-observation is
  not overtaken by experience: hurt = max(pi - h0, the ordinary hazard)). Separates "caution that learns" from "a
  general fear of all food".

## Primary
**Survival, WARY - MEAN, per delay** (the thing to fix), paired by seed, one-sided exact sign-flip (WARY higher),
bootstrap, Holm over the two delays.
**YES** only if, in addition (one-sided 95% bounds, paired by seed):
1. survival, WARY - HAZ: lower bound above -0.03 (back to HAZ's level);
2. poison per 1,000, WARY - HAZ: upper bound below 0, and the cut at least 10% of HAZ's mean (avoidance kept);
3. all meals per 1,000, WARY - HAZ: lower bound above -20% of HAZ's mean (appetite kept);
4. safe food taken when offered, WARY - SURE: lower bound above 0 (no general "don't bite" back);
5. survival, WARY - WARY-FLAT: lower bound above 0 (the fading matters, not a general fear).
NOT TESTABLE at a delay where pi stays below 0.05 at the end of training on average (the prior never formed).

## Secondaries
Poison bites in the first 300 steps of a life and before the first sickness (where MEAN died); time to the first bite
of each new food; deaths by the step they happen; pi over training; the map's reward of a never-eaten food (fixed-map
check as V2-30c); smart or rigid by energy band; home survival.

## Expected before data (the creator fills in; Claude's guesses)
WARY survives better than MEAN: 70%. WARY reaches HAZ's survival: 50%. WARY keeps at least half of MEAN's poison cut:
65%. WARY-FLAT starves more than WARY: 70%.

## Compute
64 new jobs (WARY, WARY-FLAT x 2 delays x 16 seeds) + 4 MEAN reruns; Azure and the PCs (the clouds stop about 19 Dec
1-2 AM; Google may still take part of it).

## Questions for the advisers (round 1)
1. Is "the pseudo-observation at a learned pi instead of the base rate" a clean neophobia, or should caution act on
   behaviour directly (eating less of a new food, sampling)?
2. Is pi learned across lives sound (Bob's adult learning spans lives), or should it be fixed?
3. Is WARY-FLAT the right control?
4. Survival as the primary: the right choice after V2-30c?
