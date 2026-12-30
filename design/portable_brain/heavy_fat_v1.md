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
