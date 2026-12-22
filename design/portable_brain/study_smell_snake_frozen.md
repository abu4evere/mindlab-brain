# Frozen Study Protocol: Bob without eyes (smell, heat, joint sense)

**Status:** FROZEN BEFORE DATA (`smell-snake-frozen`), 22 Dec 2026, on the creator's "yes go ahead freeze it and build".
**Branch:** `smell-snake` (from merged `master` `4d0ae5b7`: Candidate B + curiosity v1.1; curiosity v1.2 is not used).
History: draft v1 -> round 1 (ChatGPT, DeepSeek; Gemini froze; `roundtable_smell_snake_2026-12-22.md`) -> draft v2
(`study_smell_snake_draft.md`) -> this text, with every sense defined against the Snake code. Any change goes into an
amendment before the data it touches.

## The body: SmellSnake (`portable/worlds/smell_snake.py`), the brain unchanged
The rules of `SnakeWorld` exactly (10 x 10 board, 2 apples placed at random empty cells and replaced when eaten, hunger
+1/200 per step, a meal -0.35, death by leaving the board, by entering the own body, or by hunger reaching 1; 3 actions:
turn left, straight, turn right; life 600 steps). **No eyes.** 13 senses, none labelled:
1. **Smell** (1): `sum over sources of 1 / (1 + d)`, d the straight-line distance between the head's cell and the
   source's cell (through the body; there are no walls inside the board). Sources: the real apples (SMELL, NO-JOINT),
   the ghost apples (SMELL-SHAM), none (NO-SMELL: always 0).
2. **Heat** (1): `1 / d_wall`, d_wall = the number of steps from the head to the board's edge in the nearest direction
   (`min(r + 1, c + 1, 10 - r, 10 - c)`; 1 next to the edge).
3. **Joint sense** (10): for joints k = 1..10 (body segment k, between segment k+1 and segment k-1, counted from the
   head = 0), the bend: +1 turned right, -1 turned left, 0 straight, 0 where the body is shorter (NO-JOINT: all 0).
4. **Length** (1): body length / 100 (kept in every arm).
Hunger is the need, as in Snake.

## Arms (32 paired seeds 700..731; one brain per arm and seed, 120 lives; life seeds `s * 100 + k`)
- **SMELL:** smell from the real apples.
- **SMELL-SHAM:** smell from two **ghost apples**, placed like real apples (random empty cell, not on the body, an
  apple or the other ghost) from their own random stream, still until the head enters their cell, then placed again;
  they give no food and no growth. The real apples are still there, unsmelled.
- **NO-SMELL:** smell always 0.
- **NO-JOINT:** SMELL with the 10 joint bends always 0 (length kept).
The brain is `Agent(Config(), default_rng(seed))`, learning throughout, exactly as in the Snake studies.

## Primary (decided before data; 10,000-draw percentile bootstrap over the 32 seeds, `default_rng(0)`, 95%)
1. **Uses smell:** apples per life over lives 41-120, SMELL - SMELL-SHAM, paired by seed. CI above 0 = Bob learned to
   use smell; spanning 0 = INCONCLUSIVE; below 0 = worse.
2. **Uses the joint sense:** self-collision deaths per 1,000 living steps over lives 41-120, SMELL - NO-JOINT. CI
   below 0 = the joint sense helps; spanning 0 = INCONCLUSIVE; above 0 = worse.

## Secondaries
- **The worm's way** (SMELL and SMELL-SHAM): on each step, whether the smell rose, fell or stayed since the step before,
  and whether Bob then turned (left or right) or went straight; steps right after an apple (or ghost) was eaten or moved
  are left out; split by next to the edge (d_wall = 1) or not; per seed, P(turn | fell) - P(turn | rose), lives 41-120.
- SMELL - NO-SMELL and SMELL-SHAM - NO-SMELL on apples per life (lives 41-120).
- Steps spent next to the edge, deaths by cause (edge, own body, hunger, survived), steps per life, survival, learning
  curves in blocks of 20 lives, self-collisions per 1,000 steps by body length (3-5, 6-9, 10+), all four arms.

## Limits (written before data)
The smell passes through the body (a global beacon, unlike real smell spreading around obstacles); the joint sense is
local (10 joints); two apples smell as one sum.

## Compute
128 runs, started after the curiosity v1.2 check has finished, 7 at a time on this PC.
