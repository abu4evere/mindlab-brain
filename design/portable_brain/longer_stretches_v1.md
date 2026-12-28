# Longer stretches (look 72, v1, 28 Dec 2026)

**Status: written before its first Bob. A look is a hint, no test. The main Bob and the land are not changed.**
The creator, 28 Dec, about 14:55: "yes test the copy of Bob with longer stretches". It is where the round table on the gardener ended (`roundtable_gardener_2026-12-28.md`).

## The question
Bob buries food, and digs up only about 3 of 100 buried fruits himself after 100 steps or more. He feels each move he makes, but he learns from stretches of 16 steps. **If a mistake may reach further back, does he keep in mind where he has been, does he come back to what he hid, and does he live better for it?**

## What is changed
One number in a copy of the engine (`portable/studies/reach/engine.py`). Today, every 16 steps, his senses part learns from its mistakes of the last 16 steps (it guesses what he will sense next), and a mistake changes only what he did inside those 16 steps. In the copy the same mistakes, counted once each, at the same moments and with the same step, reach back over up to **128** steps. Everything else is the first parent ("told small"): 24 numbers, 5,000 moments. Nobody tells him about places, food, a home or a map.
It costs him nothing in the land. That is said openly: if it helps, the next question is whether it still pays when it has a price.

## The land and who lives there
The growing land of looks 70 and 71, no law changed. 48 first ones: **24 with 16 steps and 24 with 128, side by side in the same land.** All are newborn and know nothing. A child is of its parent's kind and knows nothing either. 48 lands (600-647), 12,000 steps; the oldest a body can get is 10,000, so every first one's whole life is seen.
Beside them, 6 lands each: 48 who never learn, 48 who move by dice. (A Bob whose hunger lies belongs to a real test, not to this look.)

## What is read (`reach.py show 600 648`)
Differences 128 minus 16 inside each land, 99 of 100 intervals over lands.
1. **Does he keep it in mind?** From his 24 numbers, read by a straight line made by us from other stretches of the same life: where was he 100 steps ago, seen from where he stands now? (Also 20, 50, 200.) Beside it the same reading from what he senses just now. Only lives of 2,500 steps or more.
2. **Does he come back?** Of 100 of his hiding places that are still there after 100 steps: how many he digs up himself. How often he comes back there after having been more than 3 cells away; beside it places he passed 25 steps before and after hiding, and the last place he ate.
3. **Does it pay?** Steps lived and children of the first ones. The bodies of each kind at the end.

**The words that go with it:**
- "**He remembers what he hid, and it pays**" only if 2 (dug up himself) and 3 (steps lived or children) are both clear upwards.
- 1 up, 2 not: "he knows better where he has been, and does nothing with it".
- 2 up, 3 not: "he comes back, and it does not feed him". That is the council's end of the storing road.
- 3 up, 2 not: "longer stretches make him live better, but not through hidden food".
- None clear: "we saw nothing". Then this change is wrong, not yet the thought of hidden food.
- 3 down: longer stretches hurt him.

**When nothing may be read:** the check that 16 is today's Bob to the last bit fails; fewer than 40 of the 48 lands are done; the computer's limit of 240 bodies is reached in more than 5 lands. There are about 20 rows in the table, so one of them can look clear by luck; only the four named above (100 steps, dug up himself, steps lived, children) are used for the words.

## Guesses (28 Dec, 15:05, before the first Bob of these lands)
| | clear up | clear down |
|---|---|---|
| where was he 100 steps ago, from his numbers | 40% | 3% |
| of 100 old hiding places, dug up by himself | 12% | 3% |
| steps lived, first ones | 12% | 12% |
| children of a first one | 8% | 6% |

"He remembers what he hid, and it pays": 4%. Bobs of today come back to a hiding place no more often than to where they ate: 80%.
Reason for the low numbers: he learns by guessing what he will sense in the next step, and that hardly asks him where he is.

## What comes after
- If it pays: the same with a price, then the stretch as a fifth number that children inherit. Asked first.
- If not: not longer and longer stretches. The next thought would be what he has to guess, not how far back he learns. That is another change of Bob, and the creator's to decide.

## Checks before the start
16 is today's Bob to the last bit (2,000 steps; and a land of 500 steps against `growing/long.py`, 48 lives the same). 108 slopes of a window with a far reach against tiny pushes of the weights: the same to 4e-10. The reading finds a place that was put into the numbers (1.0) and none in noise. Late digs counted here and by the land are the same (random moves, 39 in three lands). These checks ran in lands 77 to 80, which are not used.

## Prior work
Nothing here is claimed as new. Learning from stretches cut short is truncated backpropagation through time (Williams & Peng 1990) [from memory]. A net that only guesses its next senses can come to hold where it is: Recanatesi et al. 2021, Nature Communications [search summary]. Nets that are taught to keep track of their own moves grow maps of their own: Cueva & Wei 2018, Banino et al. 2018 [from memory]; there the place itself was the lesson, here it is not. Models of birds that hide food: Fang et al. 2025, eLife; a caching model in Nature Communications 2023 [search summaries]; both are built to remember hiding places, Bob is not. Hiding pays only for the one who finds it again more often than others: Andersson & Krebs 1978 [search summary].

## What came out (lives done 17:17, read 17:18)
`portable/studies/reach/show_out.txt`. 48 of 48 lands, the computer's limit never reached. The three numbers of the words were counted a second time with separate code: the same. (The first try of that second count gave 6.7 and 5.1 dug up instead of 8.7 and 7.0. The fault was in the second count: it left out places by the number of steps after they had become old. Counted over all old places it gives 8.73 and 6.98.)

| | 16 steps (today) | 128 steps | difference, 99 of 100 | random moves |
|---|---|---|---|---|
| where was he 100 steps ago, from his numbers (1 = known, 0 = not) | -0.11 | -0.10 | 0.00 [-0.02, 0.03] | - |
| of 100 old hiding places, dug up by himself | 8.7 | 7.0 | -1.8 [-4.1, 0.8] | 8.2 |
| steps lived, first ones | 2,332 | 2,222 | -110 [-332, 112] | 1,137 |
| children of a first one | 0.19 | 0.18 | -0.01 [-0.08, 0.06] | 0 |

- **"We saw nothing."** None of the four is clear. By the words set before: this change is wrong, not yet the thought of hidden food.
- **The more important thing is the left column:** neither Bob holds in his 24 numbers where he was, not even 20 steps ago (-0.05 and -0.04). There is nothing for a longer reach to make longer. He digs his old fruit up about as often as one who moves by dice. He comes back to a hiding place (0.73) no more often than to where he ate (0.93).
- **Guesses:** none clear was the most likely in every row but the first (40% there, did not come); "comes back no more often than to where he ate" 80%: right.
- **So not longer and longer stretches.** As written before: the next thought is *what he has to guess*. He guesses what he will sense in one step, and that never asks him where he is. A change of what he guesses is a change of Bob and the creator's to decide. The main Bob, the land and the big run are as they were.
