# The land where fat is heavy (30 December 2026)

*A look with practice Bobs, not a counted test. Written before the first Bob was born in this land (the time of the commit is the proof). The creator's yes, 30 December: "yes build the land where fat is heavy, ask council first". Bob himself and the land of the people stay as they are.*

## The question
The winter copy taught nothing, because whoever eats when he is a little hungry gets fat by himself and lives through the winter. So: a land where being fat has a price. What does it teach, and does a Bob learn it in his own life?

## The law (`portable/worlds/winter.py`, `weight`)
- A step in which he **walks** costs his hunger 1 + .5 x his fat. Standing still costs no more than before, fat or thin.
- Fat makes his hunger rise more slowly and is used up in 400 steps. The year has 800 steps, at midwinter fruit ripens at a quarter of the speed.
- It is the same for everybody, all year. No sense tells him how fat he is (checked). Nobody tells him that walking costs.
- **Said openly:** heavy only when walking was chosen because "heavy at every step" gave no lesson about winter in any of 144 sums (`one_body_out.txt`). The weight .5, the winter and the 400 steps were fixed before the 40 lands of walkers; the other weights are shown (`council_heavy.txt`).

## What the land teaches: not what I had hoped
Walkers written by us, 40 lands, 8 years (`walkers_heavy_out.txt`). Hunger felt = mean of hunger squared x 1,000, less is better.

| What he does when he is full | weight 0 | .25 | **.5** | 1 |
|---|---|---|---|---|
| walks on | **28** | 117 | 244 | 378 |
| stands still | 98 | 113 | 143 | **181** |
| walks only if a ripe fruit is near | 80 | 113 | **133** | 205 |
| walks while he gets more, rests while he gets less | 57 | **88** | 173 | 277 |
| best calendar, against the best without one, on lands not used to choose it | 41 : 27 | 98 : 93 | 139 : 128 | 228 : 175 |

- **Knowing the time of year gives nothing, at any weight.** My sum with one body had said it would (89 against 133 and more); in the real land, with others and with food that is somewhere, it does not.
- **What it does teach: do not walk for nothing when you are full.** The best habit turns round between weight 0 and .5.
- **Is that loud enough?** (`worth_heavy_out.txt`, 192 moments: full, nothing near; standing still in such moments from now on, against walking on; the relief that follows, by how far he looks)

| looks | .97 | .99 | .995 | .999 |
|---|---|---|---|---|
| weight .5 | +.26 (error .03) | +.58 (.08) | +.75 (.11) | +.83 (.23) |
| weight 0 | +.06 (.01) | +.09 (.02) | +.11 (.04) | +.12 (.09) |

A fruit when hungry is worth about 1.2. In the winter copy nothing was half as loud. (My first 16 moments had said +.89 at .99 and +1.37 at .995: too high.)

So this look is **not about winter any more**. It asks something simpler: *does a Bob learn to rest when he needs nothing and nothing is near?* Until now a full Bob goes round in small circles (`stays_full_v1.md`).

## The look (`portable/studies/winter/bob_heavy.py`)
- **8 new lands (1116 to 1123), each once light (weight 0) and once heavy (.5).** All else the same: the same 12 newborns, the same dice at birth, 8,000 steps. Children are of the same kind. Who starves is gone, and his brain with him.
- **Four kinds:** Bob himself (looks .97), the same with .99 and with .995, and the copy that learns straight from relief (.9). One kind in one land.
- **The exam,** when he is 2 steps old and then every 400 steps: a copy of him that learns nothing stands in an empty land, nothing ripe, nobody else, in 12 places, with hunger 0, .3 and .6. Is his first move a walking one, or does he stay? He answers from himself; how fat he is changes nothing there, for he cannot sense it.

## The lines, written before (first count `look_heavy.py`, second `second_heavy.py`; both tried on made-up numbers)
"Old" = exams at 2,000 steps of age or more. "Young" = 200 to 600. Mean over the Bobs of a land, then over the 8 lands, 95 of 100.
1. Old Bobs walk less often **at hunger 0** in the heavy land than in the light one.
2. **The same Bobs** fell more since they were young in the heavy land than in the light one. (Who stands still lives longer there: line 1 alone could be that.)
3. The difference is larger at hunger 0 than at .6. (All three of the council: else he has only learned to walk less.)

- 1, 2 and 3: "he learned to rest when he is full". 1 and 2: "he learned to walk less, not shown: when full". Only 1: "they walk less, but learning is not shown". Else: "not shown that he learned anything about walking".
- **Beside it, told only:** how often he walks in his life when full with nothing near, when full with a fruit near, and else; hunger, fat, fruits, children, who starved; the newborn; dice (75 of 100 moves are walks).
- Four kinds are looked at, so one lucky yes among them is possible. A yes here is a hint for a counted test, no more.

## Guesses that lines 1, 2 and 3 all hold (before; of 100)
| | mine | ChatGPT | Gemini | DeepSeek |
|---|---|---|---|---|
| Bob himself, .97 | 30 | 55 | 55 to 65 | 25 |
| .99 | 40 | 65 | 65 to 75 | 55 |
| .995 | 35 | 60 | 65 to 75 | 70 |
| the relief copy, .9 | 35 | 40 | 45 to 55 | 15 |

(Theirs were given for lines 1 and 2, before line 3 was added.) Why I am lower: a tired walker is a slow lesson spread over many steps, and Bob's own way so far was to walk whenever he does not know better. The copy looks only about 20 steps ahead, but the price of walking comes at once.

## What this is not
Not foresight, not winter, not a wish of his own. If he learns it, he has learned that a needless walk makes him hungrier.

# What came out (30 December 2026, 16:53; nothing above this line was changed after the first Bob)
64 lives of lands, 16:14 to 16:53 on this PC. Both counts agree on every line (`look_heavy_out.txt`, `second_heavy_out.txt`).

**Nobody learned to rest when he is full.** None of the three lines holds for any of the four.

| Of 100 first moves, full, nothing near, Bobs of 2,000 steps or more: he walks | light | heavy | heavy minus light |
|---|---|---|---|
| Bob himself, .97 | 82 | 91 | +9 [-2, +20] |
| .99 | 77 | 77 | 0 [-15, +15] |
| .995 | 81 | 91 | +11 [0, +23] |
| the relief copy | 76 | 79 | +3 [-7, +14] |

A newborn walks 74, dice 75. Where anything moves, it moves the wrong way: since they were young, the walking of Bob himself and of the relief copy rose *more* in the heavy land than in the light one (+19 [-1, +40] and +18 [+6, +31]).

**A mistake of mine in the plan:** the relief copy cannot do it at all. What he expects of a move does not depend on how hungry he is (that is how he is made: `own_eyes.py`, "both alone again held", without "need"). In the exam he answers exactly alike at hunger 0 and .6. For line 3 he was lost before he was born; the one who could have been asked is the copy that knows its hunger. I should have seen that before, and so could the council had I told them.

**It is a weak test for the others.** In the heavy land most starve before they are old: of 100 newborns 20 are left at 2,000 steps (light 29), so a land has one to four old Bobs, and the intervals are wide. A small lesson could have been missed. "Learned it well" can be ruled out.

**Why, as I read it (not tested):** the lesson is loud only when everything that comes later is added up. In the step itself a full Bob feels almost nothing of it: .003 of relief at hunger .05 and with his usual fat, against .26 and more over the time after. The price of a needless walk is paid when he is hungry again. It is the same wall as in the land with holes (he takes a hurt only for a meal that comes at once): **what comes later does not reach him.** Looking further alone (.99, .995) did not help here.

**Told only:** in his life, when full with nothing near, the relief copy walks less in the heavy land (66 against 75 of 100, -9.7 [-12.9, -6.5]), and not so when a fruit is near or when he is hungry. No line asked for this, twelve such numbers were looked at, and the exam does not show it. A hint at most. And: in the heavy land everybody lives worse (hunger felt 60 to 168 against 19 to 86); only the relief copy has children to speak of (14, in the light land 94).

**Guesses:** mine were 30 to 40 of 100, the council's 15 to 75. Nobody was sure, and the answer is no for all four.
