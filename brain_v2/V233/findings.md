# V2-33 findings: a 1D eye for a 2D world

**Status: FINAL (19 Dec 2026). The blind recompute matches every number (`recompute_v233_blind.md`).** Numbers from the
frozen analysis (`analyse_v233.py`, `findings_numbers.md`). 64 jobs on 19 Dec 2026: seeds 1-11 on the Uzbekistan PC
(DESKTOP-B9PA260) and seeds 12-16 on the creator's PC (Isroil), both Windows, each after 6/6 checks on that machine
(amendments A2, A4). 16 brains per arm, 50 lives each on Bob's fresh lands (910001-050) and 50 on W3's test lands.

## The answer
**Adopted.** Bob, grown with a ring of 32 receptors that see only the colour and distance of the first thing along
each line (fog 5 cells) instead of a perfect 3 x 3 picture from above, survives **0.855** of his fresh-land lives
(mean of 16 brains; 95% bootstrap interval **[0.814, 0.895]**, lower bound above the plan's 0.80). From V2-34 on, every
Bob sees with this eye.

## What else the numbers say (fresh lands, kept copies, paired by seed; 95% intervals)
- **The honest eye costs about an eighth of the lives:** EYE - OLD = **-0.125 [-0.165, -0.086]** (OLD, the 3 x 3 view,
  0.980). All of EYE's deaths are starvation (116 of 116 deaths in 800 lives; OLD 16 of 16).
- **The fog is most of that cost:** EYECLEAR (no fog) - EYE = **+0.094 [+0.057, +0.134]**; EYECLEAR survives 0.949.
- **Seeing farther did not help:** EYE - EYENEAR (fog 1.5, about the old footprint) = **-0.032 [-0.085, +0.019]**
  (EYENEAR 0.887); within noise, and if anything the near eye did slightly better.
- **Sight carries Bob completely:** with sight switched off at test, every life of both EYE's and OLD's brains ended
  (EYE - EYE-BLIND = +0.855, OLD - OLD-BLIND = +0.980). Blind, Bob's map held about 18 cells, he ate 8-9 meals per
  1,000 steps against 33-38, and he starved after a median of 150 steps. This answers the plan's check ("are the parent
  and the reflexes carrying Bob?"): the reflexes walk to food only on what sight has put on the map.
- **The map the eye builds is accurate:** cells seen at least once, mean over a life's samples: EYE 211.6 (right 210.1),
  OLD 220.9 (219.5), EYECLEAR 215.4 (214.3), EYENEAR 210.9 (208.8); ghost food (eaten food still remembered) 0.11 cells
  for EYE, 0.07 without fog.
- **The kept copy vs the final brain:** EYE kept - EYE final = +0.035 [-0.016, +0.099] (final 0.820).
- Test lands agree: EYE 0.840, EYENEAR 0.856, EYECLEAR 0.916, OLD 0.974.
- Spread across brains (EYE, fresh): 0.68 to 1.00; 4 of 16 brains below 0.80.

## Against the guesses before data
Claude guessed EYE adopted 65% (it was) and EYECLEAR at least as good as EYE 70% (it was, clearly).

## What it means
The 1D eye works: a Bob who must look along lines, whose sight stops at walls, food and the shelter, and who sees
nothing beyond 5 cells still lives in most of his lives. The price is real (about 12 points), and it is mostly the fog:
with fog Bob sometimes cannot find food in time. Seeing farther than the old 3 x 3 footprint gave nothing, so the cost is
not "seeing less" but seeing differently (lines that stop at the first thing, gaps between rays), and the brain, grown
with the same parent and reflexes as BEST, uses it a little less well. Sight is everything for this Bob: without it his
learned brain and the reflexes are useless. The eye still keeps named gifts (exact distance, a fixed compass, the land's
grid as the map frame, path integration from his true position; A1), and Bob still has the parent, the walking
reflexes and the kind memory: V2-34 removes those.

## For V2-34
V2-34's condition (EYE at least "weaker but used") is met; V2-34 is built on this eye (fog 5). Both the fog's cost and
the eye's spread across brains are worth carrying into V2-34's reading: EYE (0.855, with every gift kept) is the
ceiling to compare CLEAN against.
