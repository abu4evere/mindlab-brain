# Round 3 on less forgetting, draft v4 (23 Dec 2026, 13:40-13:44): ChatGPT (6.3 Astra Extra High), DeepSeek (DeepThink, Search on), Gemini (Auto)

Question: `council_forgetting_cure_r3.txt`. Opinions only; the creator decides. Grok not asked.
Gemini showed a source label "ACL & Mind Lab", so it may have used older chats of the creator: its answer is less independent.

**Votes: nobody would freeze v4 as it is. All three would after the same one change.**

## 1. The one change: say now who becomes Bob, NEW or the bigger shared brain
v4 had a hole. If NEW passes all six rules but does not beat BIG + FRESH, nobody knows who wins, and I could pick what looks nicer afterwards.
**All three: a tie goes to the bigger shared brain.** Own know-how must earn its price, because it grows with every body (ChatGPT: 335,907 more numbers for 100 bodies).
They differ on what happens then:

| | if NEW passes but does not beat BIG + FRESH |
|---|---|
| ChatGPT | BIG + FRESH becomes Bob, if it passes all six itself |
| DeepSeek | nobody; BIG + FRESH is tested again on other Bobs |
| Gemini | BIG + FRESH becomes Bob; but NEW may also win with a lead of only 0.15 apples on average |

**My proposal (one rule for every ending, written before the test):**
1. BIG + FRESH passes all six: BIG + FRESH becomes Bob, unless 2.
2. NEW passes all six **and** beats BIG + FRESH (apples after Button World, whole 95% interval above 0): NEW becomes Bob.
3. Only NEW passes all six: NEW becomes Bob.
4. Neither passes: Bob stays as he is.

Why not DeepSeek's second test: the Bobs of this test are new for BIG + FRESH too, and its rules would be written down before. Why not Gemini's 0.15: a lead that may be luck is just what the interval should keep out.
"Not beaten" does not mean "equal". A tie is a choice for the simpler brain, and we must say so (ChatGPT).
How often each ending would come up if our 96 Bobs are typical (`v5_endings.py`, 300 pretend tests): with 960 Bobs NEW wins clearly in 90%, a tie in 6%, NEW fails in 4%. With 576: 59%, 16%, 25%. NEW was picked for looking good, so ties are more likely than this.

## 2. Why does NEW still eat 40% less?
**All three suspect the scorer first:** he may still know what will happen, but no longer how good it is. Also named: errors that add up over three imagined steps, curiosity pulling at the wrong time, rare moments such as a crowded board.
**The cheapest look, the same from all three:** put the scorer from before the trip back into the Bob after the trip, on practice Bobs, and see whether his choices come back. No new way of learning is needed for that. (Run on 23 Dec after the creator's yes, `who_lost_it.py`: his old scorer wins back a third of the lost apples, not half; no single part explains it. See draft v5.)
ChatGPT: look at this before adding any new mechanism.

## 3. A sentence of mine was too strong (ChatGPT)
"NEW's predictor is as good in the exam after the trip as before" (0.37 against 0.41): these are different days, so it is not shown for the same situations.
What can be said: on the same recorded days, which he still relives, his error is the same before and after the trip (0.26 and 0.25, `same_days_out.txt`). On new days it only looks the same.
Also: refreshing "removes most of the measured gap", not "removes the problem".

## 4. 960 Bobs
**All three: honest and sensible,** if fixed before and nobody looks in between. DeepSeek and Gemini: the 94% is too hopeful, because NEW was picked for looking good (v4 says so).
ChatGPT: draw whole Bobs in the bootstrap, and work out the share kept anew in every draw. Both are done that way already.

## 5. Words that claim too much
- "Own know-how helps": too broad for ChatGPT and DeepSeek, because NEW also has more numbers than EVEN + FRESH. Better: "own predictor and scorer for each body help him keep Snake, beside refreshed memories"; the fair comparison of equal size is NEW against BIG + FRESH.
- "He remembers the game": too broad for all three. Better: "he keeps at least three quarters of his school apples", and the lower end of the interval must be above 75% (ChatGPT), not 50%.
- "Refreshing helps": fine, for bodies with their own know-how.
- "Not only a bigger brain": fine, for two bodies and this bigger brain only.

## 6. Guesses

| | me | ChatGPT | DeepSeek | Gemini |
|---|---|---|---|---|
| NEW passes all six | 65% | 75% | 55-60% | 55% |
| NEW beats BIG + FRESH | 65% | 70% | 55-60% | 58% |
| NEW beats OWN | 75% | 85% | 70-75% | 72% |

## What I would take into v5
1. The rule of section 1. 2. The softer words of sections 3 and 5. 3. "Three quarters" needs its lower end above 75%.
4. Before the freeze: the look at the scorer on practice Bobs. It explains; it does not change who is tested, unless the creator wants that.
