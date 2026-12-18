# V2-30e: mixed food (a slow poison and a fast bad food in one world), DRAFT v2

**Draft v2, 17 Dec 2026.** History: v1 (`questions_draft_v1.md`, after the creator's question "can current Bob survive in
a world with food, poisoned food, and bad food which affects instantly?" and "why don't you start mixed food now?") ->
round 1 (ChatGPT, Gemini, DeepSeek; `roundtable_v230e_2026-12-17.md`) -> v2. Not frozen: frozen only on the creator's
yes (tag `V230e-frozen`).

## Why
V2-30d gave the first YES of the delay-wall line: Bob with HAZ's memory, blame on the map (MEAN) and a fading caution
with new food (WARY) avoids a poison whose harm comes 14 or 42 steps after the bite and survives as well as Bob without
blame. But every study so far had **one** harmful food. Real foods differ: some burn at once (a bitter or spoiled
taste), some sicken hours later. The roadmap's rule says each new part must be retested in the situations of earlier
studies on the combined Bob, so the parts stay one brain. This is that check for the delay-wall line: **does the
combined Bob handle a fast harm and a slow harm in the same world?**

## Question
In a world with ordinary food, a safe new food, a **slow poison** (harm D steps after the bite) and a **fast bad food**
(the same harm 1 step after the bite: **fast (1-step) harm**, not instant), does WARY still survive better than MEAN, as well as HAZ, and avoid both
harmful foods?

## The world (MIX)
V2-30d's world plus one more new food patch, the **bad food**: a 2 x 2 block like the others, its own colour (the third
of the four free colour codes), and, exactly like the poison, +30 energy at the bite and harm H = 50 later, but **one step after the bite** instead of D
steps. So the two harmful foods differ only in when the harm comes. Placed after the existing
patches with its own random stream, so each land's walls, ordinary food, safe food and poison stay exactly as in
V2-30d. "Instant" is one step rather than the same step, because HAZ links a bite to harm only at gaps of 1 or more;
one step is effectively at once for Bob (his reward for that step already shows it).

## Arms (16 seeds; delays 14 and 42 for the poison; all trained in MIX from the same home brains)
- **HAZ-MIX:** HAZ's memory, no blame, no caution (reference).
- **MEAN-MIX:** + blame on the map (V2-30c).
- **WARY-MIX:** + the fading caution with new food, pi learned as in V2-30d (the combined Bob; MEAN's blame kept).
- **SURE-MIX** (a diagnostic, not in the verdict): SURE's blame on the bite move (V2-30b), which may suit fast harm.
128 jobs, one adult phase (1M steps) and the tests each.

## Primary
**Survival, WARY-MIX - MEAN-MIX, per delay**, paired by seed, one-sided exact sign-flip (WARY higher), bootstrap,
Holm over the two delays (V2-30d's primary, in the mixed world).
**YES** only if, in addition (one-sided 95% bounds, paired by seed, all against HAZ-MIX):
1. survival: lower bound above -0.03;
2. slow poison per 1,000: upper bound below 0, and the cut at least 10% of HAZ-MIX's mean;
3. fast bad food per 1,000: upper bound below +10% of HAZ-MIX's mean (not worse; the fast harm is expected to be
   learned by every arm);
4. all meals per 1,000: lower bound above -20% of HAZ-MIX's mean (appetite kept);
5. harmless food (safe + ordinary) per 1,000: lower bound above -20% of HAZ-MIX's mean (no blanket caution toward
   harmless food hiding inside all meals).
Every guard is judged per delay. No NOT TESTABLE rule: pi is reported, and caution vanishing would be a finding.

## Secondaries
- **Cross-blame matrix:** for each sickness, its real cause (poison or bad food) against the colour blame landed on (all
  four foods: poison, bad, safe, ordinary), MEAN-MIX and WARY-MIX; raw counts.
- **Each harmful food is learned:** bites of the bad food and of the poison before and after their first harm in a life,
  every arm, raw counts (the fast-food guard only says "not worse").
- **Time to trust per colour:** first bite to the next bite of the same colour, for all four foods (does one caution rule
  give different waiting for fast and slow harm?).
- Cause of death (poison, bad food, starvation: the harm in the 50 steps before death, by which food caused it); first
  bites; first 300 steps; pi (expected higher, 2 of 4 food colours harmful); safe food taken when offered; SURE-MIX on
  every measure; WARY-MIX against V2-30d's WARY (a different world: descriptive only); home survival; raw counts beside
  every rate.

## Expected before data (the creator fills in; Claude's guesses)
WARY-MIX survives better than MEAN-MIX: 70%. WARY-MIX survives as well as HAZ-MIX: 55%. All arms avoid the bad food
quickly: 80%. WARY-MIX eats noticeably less than in V2-30d (pi higher): 65%. The appetite guard (4) is the most likely
to fail.

## Prior work
- **Taste aversion and the fast/slow difference:** Garcia & Koelling 1966 (10.3758/BF03342209, DOI checked): rats link
  illness to taste even after long delays, and pain to sights and sounds at once. Rozin & Kalat 1971, *Specific hungers
  and poison avoidance as adaptive specializations of learning*, *Psychological Review* (DOI to check): animals learn
  from immediate and delayed consequences of food by different routes. Bob's two routes: ordinary reward learning for
  the fast harm, HAZ and blame for the slow one.
- **Neophobia:** Barnett 1958; Birch & Marlin 1982 (in V2-30d).
- **Machine work on delayed credit:** TVT (Hung et al. 2019), RUDDER (`D:/mindlab/PRIOR_WORK.md`, section 2). None
  that we found tests fast and slow harms of different foods together in one small agent (to search before freezing).

## Compute
128 jobs on Google (until the shutdown, about 19 Dec 1-2 AM) and Azure, about 1-2 hours; build and checks about 3 hours.
