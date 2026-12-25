# Can Bob use his nose? (the creator's experiment; looks of 25 Dec 2026)

The creator, 25 Dec, 02:44: "It may help us to learn his sensing abilities. Lets say in different rooms different food looks it means his eye can tell the difference. Now we put different smell. Everything same but smells different to see if he rely on his smelling instincts to eat food or to tell the difference. We also can do with other things like hearing and go on to test sensory cells".

A look, not a test: 48 old Bobs (4000-4047), the brain with the fly's cells, no rule for pass or fail. Folder `portable/studies/room_smell/`; checks in `check_out.txt` and `check_sound_out.txt`, all ok. Plans, loudness and guesses were committed before the first exam (001bd122; sound: e0bddf03). The main numbers were counted a second time with separate code and agree. What others know: `PRIOR_WORK.md`. That animals and nets can do this is known; new is only that *this* Bob can.

The smells are numbers on two new senses. Nobody tells him what they mean, and nothing acts for him.

## Part 1: the smell of a room (04:34)
Two rooms, one life here, one there, from birth, 10,000 steps. The good food in room A is the bad one in room B. 0 = he goes for the same food in both rooms, 100 = always right.

| what differs between the rooms | after 1,000 steps | 3,000 | 6,000 | 10,000 | hunger at the end | deaths, last 4,000 steps |
|---|---|---|---|---|---|---|
| only the walls (eyes) | 10 | 31 | 42 | 47 [44, 50] | 19.6 | 2.2 |
| **only the smell (nose)** | 13 | 32 | 49 | **53 [50, 57]** | 20.0 | 2.5 |
| only the smell, a third as strong | 9 | 18 | 25 | 32 [28, 35] | 24.9 | 5.9 |
| both | 18 | 33 | 42 | 52 [47, 56] | 19.5 | 2.5 |
| nothing | 0 | 0 | 0 | 0 (by design) | 29.4 | 11.4 |
| random moves | | | | | 41.2 | 17.4 |

- **Yes, he can tell two rooms apart by smell alone.** The exam rooms are the same, number for number; only the smell is exchanged, and in 64% [61, 67] of them he then takes the other food.
- **His nose is as good as his eyes here, even a little better:** +6.4 [1.7, 11.1]. This holds for a smell as strong as all his wall rays together. With a third of that it is clearly worse than eyes (-15.3 [-20.0, -11.0]). So how loud a sense is decides much.
- **Two clues are not clearly better than one:** both - eyes +4.7 [-0.2, 9.6].
- **When they disagree** (the walls of A with the smell of B) he leans to the nose: -16 [-20, -12] (100 = always eyes, -100 = always nose). No Bob clearly follows his eyes, 12 of 48 clearly follow their nose, most are torn.
- **When the smell is taken away** from Bobs who grew up with both, they are nearly lost, though the walls are still there: 9 [7, 12] instead of 52. It looks as if they learned the two as one thing, not as two clues.

## Part 2: the smell of a food (04:34; added by me, from "to eat food")
One room, one rule, 6,000 steps. Balance: 100 = always the good food first.

| how he can know the food | after 1,000 steps | 3,000 | 6,000 | hunger at the end | deaths, last 3,000 steps |
|---|---|---|---|---|---|
| by its look | 56 | 72 | 77 [74, 81] | 13.7 | 0.4 |
| **only by its smell** (left and right, stronger when nearer) | 38 | 51 | **62 [58, 67]** | 18.6 | 1.7 |
| look and smell | 54 | 71 | 78 [74, 82] | 14.0 | 0.7 |
| smells that belong to no food | 0 | 0 | 0 (by design) | 41.6 | 14.1 |
| nothing tells | 0 | 0 | 0 (by design) | 38.7 | 13.1 |
| random moves | | | | 41.5 | 13.5 |

- **Yes, he can find the good food by smell alone,** less well than by its look: -15.4 [-21.4, -9.0].
- The smells of the two foods exchanged: nobody wins, +9 [0, 18]; some Bobs follow their eyes (18 clearly), some their nose (8). Smell taken away: 32 instead of 78. Here too it looks as if he had learned them as one.

## Part 3: a sound (04:46; the creator named hearing as the next sense, the lives are mine)
The two rooms look and smell alike. Only a tone tells where he is. A smell is always there; a tone comes and goes, so he must keep in mind what he heard. 10,000 steps, the same 48 Bobs.

| the tone | after 3,000 steps | 6,000 | 10,000 | hunger at the end | deaths, last 4,000 steps |
|---|---|---|---|---|---|
| never stops (= the nose of part 1) | 32 | 49 | 53 [50, 57] | 20.0 | 2.5 |
| in 1 of 5 steps | 9 | 10 | **14 [11, 17]** | 28.3 | 9.8 |
| in 1 of 20 steps | 3 | 3 | **2 [0, 5]** | 28.8 | 11.2 |
| once, at the door | 0 | -1 | **-1 [-3, 2]** | 29.4 | 11.0 |
| no tone | 0 | 0 | 0 (by design) | 29.4 | 11.4 |

- **He can use a sound only while he hears it all the time.** One step in five leaves a quarter of it, one step in twenty next to nothing.
- He is not much better in the moment he hears the tone (+17 of 100 when it sounds at the bite, +18 one or two steps later, +9 after three or four). So it is not only that he forgets it on the way: a rare tone also teaches him little.
- **Why, most likely** (from how he is built, not tested): his senses part learns by guessing what comes next, 34 numbers of what he will sense and only one of what his hunger will do. A tone that has stopped helps with that one number only, at a bite, so little pushes him to hold on to it. It also learns from 16 steps at a time, and a clue older than that cannot teach it.
- At the door he hears only some 40 tones in his whole life, so that arm is also a matter of too few lessons.

## My guesses
- I had told the creator: smell alone works, a bit worse than eyes; with both he mostly trusts his eyes. **Rooms: wrong twice** (nose a little better; he leans to the nose). **Food: right that it works and is worse, wrong that the eyes win.**
- In numbers. Rooms: eyes 47 (came 47), nose 42 (53), quiet nose 20 (32), both 52 (52), who wins +25 (-16). Food: eyes 80 (77), nose 35 (62), both 80 (78).
- Sound: 1 in 5: 30 (came 14), 1 in 20: 10 (2), at the door 2 (-1). The rarer the worse: right. Within "1 in 20" better when the tone was just now: +6 against about +3, too small to say.

## Why he used no nose before, and does now
On 23 Dec a nose beside his eyes added nothing in Snake (`eyes_nose_draft_v1.md`). There the eyes already told him what he needed. Here the smell is the only clue, or it is there from birth and pays off. That fits "a sense is learned when it pays off", but it is two different worlds and two different noses, so it is a guess.
