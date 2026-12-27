# Telling mixed smells apart (looks, begun 26 Dec 2026)

**Why:** in the worm exam (draft v2) he scores 47 before he leaves home and needs 60. That comes before the forgetting.
**The question to the creator (21:18):** how does a nose pick one smell out of an air full of smells?
**The creator's answer (about 21:20, whole):** "because our nose can feel different smells bro. Like I once smell coffee and it remains my brain next time i will remember that smell. I think it works same as eye because when i see something my brain will remember that automatically even if i do not want it so this is something automatic same thing happens with nose i mean all sensory cells literally all i guess"
**My idea:** a smell that stays the same fades; what changes stands out.

## What is known (PubMed, abstracts)
- For the creator's idea: a review of how the smell part of the brain recognises, separates and completes smells, and so makes "odor objects" out of them ([10.1016/j.neuron.2011.10.027](https://doi.org/10.1016/j.neuron.2011.10.027)).
- For mine: in the smell cortex of rats and mice under anaesthesia, cells filter out a smell that has been there for a while and go on answering to the new one ([10.1152/jn.00812.2005](https://doi.org/10.1152/jn.00812.2005)).
So real brains seem to do both. Neither idea is new.

## Checked without any Bob (`pure.py`)
If one knows the pure smells, the whole air names the nearest food (1 or 2 steps away) right in 92 to 93 of 100 cases, whether smells carry short or far. Only what CHANGED since the last step names it in 76 to 80. **So my idea, taken literally, throws knowledge away, and my explanation of look 38 ("the air is full of all smells at once") was wrong:** the smells can be told apart just as well when they carry far.

## Look 39: why far smells are hard for him (24 old Bobs, one room, home 6,000 steps; guesses written before)
| | score at home | guessed |
|---|---|---|
| mixed, short | 58 [52, 64] | 65 |
| mixed, far | 38 [29, 47] | 25 |
| mixed, far, the same numbers shifted and stretched until they move as much as with short | **64 [56, 71]** | 45 |
| every smell has its own number, short | 83 [78, 88] | 88 |
| every smell has its own number, far | **74 [68, 79]** | 60 |

- **Far smells are hard because the numbers are flat:** they are always high (0.62) and move little (0.18; short: 0.30 and 0.25). Stretching alone gives +25 [16, 35]. Nothing was added to what he can know.
- **Knowing every smell again when he meets it** (its own number) gives +36 [26, 46] with far smells and +25 [18, 34] with short ones. That is the most the creator's idea could bring if it worked perfectly.
- Both are done by us here, from outside. They say where the trouble is; they are not yet something his brain does.
- In Bob's brain nothing measures a sense against its own usual (checked: the raw numbers go in).

## Push back, both ways
- **On the creator's idea:** the remembering is already there. Every moment he feels goes into his memory of 5,000 moments, wanted or not. What is missing is the use of it: nothing tells him "this I have met before".
- **On mine:** getting used to a smell makes differences bigger but does not tell him WHICH smell it is. Short smells are not flat, and he still scores only 58 there.

## Next, if the creator says yes (look 40, old Bobs, practice worlds)
1. **He gets used to things:** every sense is felt against its own usual (its middle and how much it moves lately). For all senses, no word about smells.
2. **He knows things again** (the creator's idea): his brain keeps, by itself, a small set of patterns he has met, and feels how much the present one is like each of them. For all senses, no word about which pattern matters.
3. Both together. Beside them: Bob as he is.
Both parts would be wiring that we write; what is in them is his. Danger to look for: "against its usual" can hide a thing that is always there and matters (hunger is not touched). Whatever helps must also do no harm in Button World, Snake and with eyes, before it goes into the main Bob.

## Look 40: both ideas inside his brain (24 old Bobs, each in his practice world; plan and guesses before the first life; run 26 Dec 21:36 to 21:44)
| | home, before he leaves | home, after living elsewhere | the other place | alone, 30 of 40 before and after |
|---|---|---|---|---|
| Bob as he is | 47 [37, 57] | 28 [19, 38] | 31 [23, 38] | 3 of 24 |
| he gets used to things (mine) | **66 [59, 74]** | 25 [16, 34] | 43 [33, 53] | 1 |
| he knows things again (the creator's) | 55 [44, 66] | 23 [9, 38] | 40 [31, 48] | 4 |
| both | 62 [55, 68] | 14 [5, 23] | 27 [16, 38] | 1 |
| **a third way: senses that always move together are taken apart** | **83 [79, 88]** | **55 [45, 65]** | **75 [69, 81]** | **12** |
| the bar of the exam | 60 | 75% of his twin | 45 | 16 of 24 |

- **Mine** helps him learn (+19 [9, 30]) and he forgets more: nothing is left of the gain when he comes home. As feared before: "his usual" moves when he moves.
- **The creator's**, built as twelve patterns, helps a little and not for sure (+8 [-3, 18]). That is this one way of building it. If he knew every smell perfectly he would score 74 to 83 (look 39), so the idea is worth more than what I built of it.
- **Both together:** after a trip he knows less of home than with either one alone. Two good parts do not add up by themselves.
- **The third way** was only there to compare. Guessed 65 / 34 / 52. What it does: the six receptors nearly always rise and fall together, because every smell wakes all of them. It takes away what they have in common and makes the small differences as loud as the big ones. So the good and the bad smell stop feeling alike. That is close to the first words of the creator's answer: "because our nose can feel different smells". With it, it does not matter any more how far smells carry (83, 82, 86).
- It learns from what comes in, for all senses alike, and sees neither food nor hunger. It is an old and well-known tool (whitening), nothing of ours. Brains seem to do something like it: the first smell station of the brain makes similar smells less alike, and networks can do it by taking channels apart that go together and making them equally loud ([Wick and others 2010](https://doi.org/10.1007/s10827-009-0183-1), a model; [Chow and others 2012](https://doi.org/10.1371/journal.pcbi.1002398), a model). [PubMed, abstracts]
- **Not checked yet:** a newborn and a Bob whose hunger lies with it; Button World, Snake, eyes; new Bobs. It is not in the main Bob.

## Look 41: why does he still lose a third on the way home? (`look41.py`, `diary.py`, `by_away.py`; 24 old Bobs with "white")
| | home, before he leaves | home, after living elsewhere |
|---|---|---|
| he goes away | 83 [79, 88] | 55 [45, 65] |
| his twin who stays home | 83 | 90 [86, 93] |
| he goes away, but "white" stops changing (we tell it when: only to find the reason) | 83 | 56 [43, 67] |

- **Guessed: 65 with "white" held. Wrong: 56.** So the loss is not that home smells different to him when he comes back. His brain loses it.
- Kept against his twin: 61% [50, 72]. The exam wants 75%. Without "white" it was 55% [40, 70], so nearly all of the gain is in learning, not in keeping.
- **The days themselves are not gone** (12 of the 24, `diary.py`): when he comes home he still has 82 of 100 of his bites from there among his stored moments, and while he was away 34 of 100 relived moments were from home.
- Seen afterwards, small groups: away 3,000 to 5,000 steps 67 [57, 77], 6,000 to 7,000 43 [22, 62], 8,000 to 9,000 45 [26, 66].

## Look 42: which part of him loses home? (`look42.py`; parts of the day he left are put back for one exam)
| put back | home |
|---|---|
| nothing | 55 [45, 65] |
| his senses part | 48 [39, 58] |
| his know-how (predictor, need head, scorer) | 57 [48, 65] |
| everything (check: the exam before he left, room by room) | 83 |

- **Guessed: senses 72, know-how 62. Wrong again.** No single part has lost it. The senses part and the know-how changed together, and an old one does not fit beside a new one, like an old key in a new lock.
- As written before the run: a "no" here is weaker than a "yes". It does not say that both parts forgot equally.
- Reliving teaches only his know-how, never his senses part. So while he is away, nothing holds his senses part to home. Letting it relive too was tried once in Snake and Button World (forgetting_cure_draft_v1.md, 15 Bobs: -23 [-73, +36], unclear), not here.

## Look 43: is anything given to him by "white"? (`look43.py`; the rule was written before: GIVEN if one of the first four is above 0 with its whole interval)
| the exam at home | balance |
|---|---|
| newborn, not one step lived | 2 [-3, 7] |
| only his nose has learned (6,000 random steps), the brain is newborn | 2 [-4, 9] |
| his hunger lied to him for 6,000 steps | -7 [-19, 5] |
| he lived only in the other place | 0 [-8, 8] |
| *he himself (look 40)* | *83 [79, 88]* |

- **Nothing is given.** Good bites in 1,000 steps: 60 by his nose, 20 with a nose that smells foods that are not there (difference 41 [35, 46]).
- What WE wrote: a part that takes apart what always moves together. What HE learned: which smell is good.

## Look 44: does "white" do harm in the worlds he already knows? Yes. (`look44.py`; the same 24 old Bobs, words and guesses before the first life)
| | now | with "white" | difference | |
|---|---|---|---|---|
| Snake, apples a life after school | 6.1 | 3.1 | -3.0 [-5.4, -0.9] | HARM |
| Snake, steps a life after school | 204 | 157 | -47 [-85, -9] | HARM |
| Button World, hunger (100 = starving; random moves 4.0) | 10.6 | 12.8 | +2.2 [0.4, 4.0] | HARM |
| Snake, apples a life after Button World | 3.0 | 1.9 | -1.1 [-2.0, -0.3] | HARM |
| Snake, steps a life after Button World | 133 | 94 | -39 [-86, 4] | not clear |
| eyes, house A | 82 | 75 | -6 [-12, -1] | HARM |
| eyes, house A after living in B | 26 | 20 | -6 [-17, 4] | not clear |
| eyes, house B | 61 | 51 | -10 [-20, 2] | not clear |

- **"White" as it is does not go into the main Bob.** My guesses were too hopeful (Snake +0.5, eyes +10; any harm at all 35%).
- What we think, not tested: his nose gives him twelve numbers that all say nearly the same, so taking them apart helps. His eyes give him numbers that each mean something already ("an apple, three steps ahead"). Taking those apart mixes them and makes rare, small things loud.
- It would be a coin to say "use it for noses only": then WE would know what a nose is. He would have to find out himself where it helps.

## Look 45: both, side by side, and he learns which to use (`look45.py`; the same 24 old Bobs, words and guesses before the first life)
| | now | "white" | both beside each other | against now | |
|---|---|---|---|---|---|
| worm, home before he leaves | 47 | 83 | 72 [64, 79] | +24 [15, 34] | HELP |
| worm, home after living elsewhere | 28 | 55 | 36 [24, 46] | +8 [-4, 19] | not clear |
| worm, the other place | 31 | 75 | 67 [60, 75] | +37 [29, 44] | HELP |
| Snake, apples a life after school | 6.1 | 3.1 | 3.9 [3.0, 4.8] | -2.2 [-4.5, -0.4] | HARM |
| Snake, steps a life after school | 204 | 157 | 164 [140, 188] | -41 [-82, -4] | HARM |
| Button World, hunger | 10.6 | 12.8 | 12.9 [11.8, 14.1] | +2.3 [0.7, 3.8] | HARM |
| Snake, apples a life after Button World | 3.0 | 1.9 | 1.6 [1.4, 1.9] | -1.4 [-2.3, -0.6] | HARM |
| Snake, steps a life after Button World | 133 | 94 | 93 [77, 110] | -40 [-84, 1] | not clear |
| eyes, house A | 82 | 75 | 73 [67, 79] | -8 [-16, -1] | HARM |
| eyes, house A after living in B | 26 | 20 | 20 [5, 34] | -6 [-18, 5] | not clear |
| eyes, house B | 61 | 51 | 50 [40, 61] | -10 [-18, -3] | HARM |

Alone, 30 of 40 before and after: 4 of 24 (now 3, "white" 12).
- Guessed right for his nose at home (72), wrong for the rest: the harm is nearly as big as with "white" alone. **He does not learn to leave aside what does not help him.** The fear written before (the loud half drowns the quiet one) fits, but it was not tested by itself.
- It keeps less of home than "white" alone. So it is not better anywhere than one of the two.
- **Not adopted.** The main Bob stays as he is.

## Where this stands, and a stop
Five ways to treat the senses were tried on the same 24 Bobs (used, known, both of them, "white", beside). Trying more until one looks good on these 24 would be fooling ourselves. So no sixth one before there is a reason for it that is written down first. The problem is now a clearer one: **how does a brain find out, by itself and in every world anew, which way of taking in the world helps there?**
Claude's idea (not built; told to the creator at about 23:20): he already guesses at every step what comes next. The way of sensing with which he guesses better, also his own hunger, becomes louder; the other one quieter. General, and it sees no food.

## The creator's answer (26 Dec, about 23:15, asked how a brain finds out which sense to trust in a new place)
"I think a part of brain associated with decision making, memory, and emotion tell us which sense to trust. Also I think brain does not choose one sense to trust all the time too. It changes depends on situation i guess. I feels like brain divide works into these sensors and brain can you any of these as alternative. For example during day if i have to get coffee brain mostly relys on eyes. If this happens night time, brain mostly relys on sounds and smells for example. Also those people who lost eye they hearing and smell abilities go up as brain more relys on those."

**What it changes in Claude's idea:** louder and quieter from moment to moment, not once for a world; and guessing how he will feel (his hunger) counts too.
**What is known [PubMed, abstracts]:** people weigh sight and touch by how sure each is at that moment ([Ernst and Banks 2002](https://doi.org/10.1038/415429a)); monkeys change these weights from trial to trial ([Fetsch and others 2009](https://doi.org/10.1523/JNEUROSCI.2574-09.2009)), and cells of an area that joins the two senses fit that ([Fetsch and others 2011](https://doi.org/10.1038/nn.2983)). So the idea is known for senses; it is not ours. Blind people: several studies found better hearing of places in people blind from early on ([Despres and others 2005](https://doi.org/10.1016/j.neuropsychologia.2005.03.002)), but a review found no difference in smelling ([Sorokowska and others 2019](https://doi.org/10.1007/s00426-018-1035-2)).

## Look 46, with the creator's yes: does the way that guesses better also help him to live? OPEN. (`look46.py`; 24 old Bobs, rule and guesses before the first life)
Share explained (100 = every guess right, 0 = always guessing the average), taken apart minus plain:

| | what helps him | the whole guess (decides) | only the next senses | only his hunger |
|---|---|---|---|---|
| smells | taken apart | **+6.3 [5.4, 7.3]** right | +6.5 [5.7, 7.3] | +6.1 [4.7, 7.8] |
| eyes | plain | **-2.9 [-3.5, -2.3]** right | -1.6 [-2.1, -1.2] | -4.1 [-5.1, -3.2] |
| Snake | plain | -0.7 [-1.7, 0.6] not clear | +0.5 [-0.1, 1.1] | -1.8 [-3.4, 0.2] |
| Button World | plain | -0.5 [-1.2, 0.3] not clear | +0.2 [-0.3, 0.8] | -1.2 [-2.3, 0.0] |

- In no world the wrong way, in two clearly the right way, in two too close to tell. Guessed: falls 65%, open 23%, lives 12%. The fear (a small net guesses better from numbers that are taken apart, everywhere) was wrong.
- **Seen afterwards:** the part about his own hunger points the right way in all four, the part about the next senses does not. That is the creator's "emotion".
- **Whole brains (told, do not decide):** two new brains that had to do what he did guessed the change of hunger WORSE than always guessing the average (-40 to -249), and the difference pointed the wrong way in Button World and with eyes. So his own predictor, as it is, cannot be the judge. Why it guesses hunger so badly was not looked at.
- **A real worm** ([Ghosh and others 2016](https://doi.org/10.1016/j.neuron.2016.10.030)) [PubMed, abstract]: between a smell of food and a dangerous barrier, one cell makes the sense for the danger louder, and hunger turns that down. So hunger as a judge between senses is known in nature.

## Look 47: can his hunger alone be the judge? TOO WEAK, so it is not built. (`look47.py`; 48 other old Bobs, 4000-4047, rule and guesses before the first life)
| | what helps him | share of his hunger explained, taken apart minus plain | right for | |
|---|---|---|---|---|
| smells | taken apart | +5.7 [4.8, 6.8] | 98% of the Bobs | right |
| eyes | plain | -4.5 [-5.2, -3.8] | 98% | right |
| Snake | plain | -2.7 [-3.6, -1.8] | 83% | right, clear now |
| Button World | plain | -0.3 [-1.1, 0.6] | 60% | **not clear** |

- Three of four came again with other Bobs. The fourth did not. The rule said all four, and no third try. **So it is not built.** Guessed: can judge 55%, too weak 43%.
- **Why Button World (seen afterwards):** there both guessers explain almost nothing of his hunger (plain 2.5, taken apart 2.2 of 100; in the other worlds 10 to 24). Who does not understand what fills him cannot use the feeling to choose a sense. It is also the world in which random moves do better than he does.
- Told, not deciding: the guess about the next senses does choose right in Button World here (-0.5 [-0.8, -0.2]), but not in Snake (+0.2 [-0.2, 0.6]). Joining the two now, because it would fit these results, would be the third try we said we would not make.
- **What stays:** the creator's point, that feeling helps to choose the sense, holds in three worlds of four. The open problem is what to do in a world he does not understand yet.
