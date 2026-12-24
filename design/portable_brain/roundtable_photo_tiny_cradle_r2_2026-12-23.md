# Round 2 on "two houses", draft v3 (23 Dec 2026, 19:23-19:25): ChatGPT (6.3 Astra Extra High), DeepSeek (DeepThink, Search on), Gemini (Auto)

Question: `council_photo_tiny_cradle_r2.txt`. Opinions only; the creator decides. Grok not asked. ChatGPT called the creator by name again: less independent.

**All three: lock it after one repair. Each named another one. All three accept the first bite as the number.**

## The repairs
1. **Rooms without a bite (ChatGPT, also Gemini and DeepSeek).** Draft 3 did not say how they count. ChatGPT's example: 32 good, 8 bad, 0 none; later 24, 6, 10. If "none" counts as wrong, he falls from 80% to 60%, although he chooses as well as before. Gemini: the other way is a trap too; who stays away from food when unsure looks better than he is.
   **Taken:** the number is good / (good + bad), Bob by Bob, so not eating can never look like forgetting. And if rooms without a bite become more by 10 points or more on average, we may not say "he remembers"; then the answer is "he eats less, unclear". The table good / bad / none, room by room before and after, is always shown.
2. **Is "knows nothing" really 50%? (DeepSeek, also Gemini.)** Only if the rooms are fair. With 40 rooms drawn by dice, a player who eats everything gets 55% when X is good and 45% when Y is good (`tiny_cradle_sums_twins_out.txt`).
   **Taken:** 20 rooms by dice, and each of them a second time with the two foods exchanged. On paper that gives exactly 50% to everyone who does not tell the foods apart.
3. **If he forgets, which part of him forgot? (Gemini.)** His senses part learns only from what he lives now, so it may have moved away from house A.
   **Taken, as a look, not as a rule:** the exam after the trip is taken again by copies who get old parts back from the day he left A: once the senses part with its in-and-out part, once the predictor and the scorer. We did the same with practice Bobs for the big test (`who_lost_it.py`). It showed that a single old part can also make him worse, because the parts no longer fit together; so it is a hint, not proof.
4. **One more number (ChatGPT):** in how many rooms does he choose right in *both* houses after the trip? That shows two rules in one head at once. **Taken, described.**

## Not taken
- Gemini: STAYED is no clean check, because it has 30,000 steps in A. True, but STAYED no longer decides whether he forgot; it only guards the words "the trip did it".
- Gemini would only lock with a frozen senses part inside the main exam. A look is enough: the question of step 1 is *whether* he forgets, not yet *where*.

## Guesses
| | me | ChatGPT | DeepSeek | Gemini |
|---|---|---|---|---|
| learns both houses in the first try | 55% | 45% | 60% | 40% |
| in a new house he first follows his home rule | 70% | 80% | expects about 35% right | 60% |
| today's Bob: forgets / fades / remembers / unclear | 50/20/25/5 | 55/15/20/10 | 50/20/25/5 | 60/20/10/10 |
| NEW: forgets / fades / remembers / unclear | 35/20/40/5 | 40/20/30/10 | 40/20/35/5 | 45/25/20/10 |

All three now expect a little more forgetting than in round 1, because the senses part learns only from the present. My own guesses stay as they were written before I read theirs.
