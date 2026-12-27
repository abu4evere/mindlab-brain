# Our Bobs in Crafter, look 64 (27 Dec 2026)

**Asked by the creator, 27 Dec, about 18:04:** "i want to test inside crafter our Bob versions to see which one will do the best". A look on old Bobs; nobody becomes the main Bob by it.

**Crafter** (Hafner 2021) is a small Minecraft-like game nobody of us wrote: a map of 64 x 64, water, cows, trees, night, zombies, tools. Bob's older brothers were there before through a translator written by us, and did about as badly as random moves (`exam_crafter/CX1` to `CX3`, Nov and Dec 2026). **This is the first time without a translator:** the portable Bob gets a body and has to find out everything himself.

## The body (`portable/studies/crafter_bob/crafter_body.py`), with care
- The game is not changed; only its picture is not drawn, and its worlds are made once by its own code and kept (400 of them).
- **He feels 150 numbers without names:** eight lines of sight as far as the game shows, each says what it hits first and how near (as in Snake); the ground in front of him; which way he looks; health and what he carries; daylight; asleep or not.
- **He needs what the game's body needs:** food, drink, energy. Dead = all three at their worst, the same law as a crash in Snake. Health is only a number to him (that being hurt feels bad would be pain; not added).
- **17 moves without names.** The game's points are counted for us, he never gets them.
- What is ours: the lines of sight instead of the game's picture. Checked against the game's own map on 60 random lives.

## Who
old main Bob (until 26 Dec), main Bob, worm Bob, one Bob (look 63, "told"), random moves. The same settings as everywhere, nothing fitted to Crafter. 24 old Bobs of every kind, 4120-4143, **30,000 steps each**. All meet the same worlds in the same order.

**Told before:** 30,000 steps are few. The published learners for this game live 1,000,000 steps and are paid for every point. And with 17 moves our Bob thinks less far ahead than elsewhere (his 60 thoughts a step are used up after one to two moves).

## What "best" means, written before the first of these lives
**The Bob who lives longest:** steps lived for every death in the last 10,000 steps. A difference between two of them counts only if its whole 95% interval is on one side of 0; if none is clear, I say "no winner". Beside it: hunger, thirst, tiredness; what he found out; Crafter's own score (random moves: published 1.6%, 1.54% in our CX1).

## Guesses (18:14, one practice Bob of every kind seen for 2,000 steps)
- Steps for every death at the end: random 170, old main 180, main 190, worm 185, one Bob 190. No clear winner among the four Bobs: 70%.
- At least one Bob clearly longer than random moves: 50%.
- They are less thirsty than random moves at the end: 80%.
- Crafter's score: random moves highest (60%), because it pays for doing many different things once.

Prior work: the older entries in `exam_crafter/CX1/questions.md`; the game's paper and its published scores are named there. Nothing new is claimed.
