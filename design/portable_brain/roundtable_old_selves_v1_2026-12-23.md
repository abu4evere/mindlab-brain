# Round table on "old selves", draft v1 (23 Dec 2026, 23:22-23:26): ChatGPT (6.3 Astra Extra High), DeepSeek (DeepThink, Search on), Gemini (Auto)

Question: `council_old_selves_v1.txt`. Opinions only; the creator decides. Grok not asked. ChatGPT called the creator by name again: less independent.

**All three say the same about the main point: as drafted this is mostly two brains with a switch, and it will probably pass.** The interesting question is what the selves share.

| go on with draft 1? | |
|---|---|
| ChatGPT | yes, with changes: full copies as the yardstick, then find out how much of each self can be left out |
| DeepSeek | only as a control; the main test should be the shared part |
| Gemini | skip the 48 Bobs; go straight to a smaller draft about sharing |

## The most important find: this test has been done
**Erden, Gasmi & Faltings 2025** ([arXiv 2505.09003](https://arxiv.org/abs/2505.09003)), named by ChatGPT [whole text read for me, not the figures]. One whole network per place; a small second network per place says "I know this"; it looks **once, at the start of every episode**, takes the most familiar one if it is familiar enough, and otherwise begins a new one. No labels. Coming back works (Minigrid 0.91 against 0.32 for one ordinary network; Atari 0.95 against 0.31).
**That is our idea, almost step by step.** Ours has an album in place of the second network.
**Alegre, Bazzan & da Silva 2021, MBCD** [text read by me, not every formula]: an own predictor and an own policy per situation. It notices a change **in the middle of life**, by its own prediction errors, within a few steps, and takes an old one back when the situation returns. One shared brain (MBPO) forgets there. So this one is ahead of our draft: it needs no waking up.
Its older relative RL-CD (2006) still could not be opened (four addresses tried); only its summary was read.

**What neither of them has, as far as read:** a wrong self opened on purpose, one brain as big as all selves together, a home that looks the same and has changed. Erden et al. start every new network from nothing and share nothing. **Both papers name the same thing as future work: letting what is learned in one place help in another.**

## What the three found in the draft
1. **The clock is a gift, and a trap (ChatGPT, the best find).** Our stays end at 15,000 steps and copies are made every 1,000. Move him after 14,500, and one album is half home, half B. I worked it out: such an album is still about 0.7 alike to home, far above the limit of 0.3. So the mixed Bob would *replace* the good one from home. **He is right, the draft as written would break itself.** Repair: put himself away at the end of every life and not by the clock, since a life is lived in one house.
2. **He looks only when he wakes up (all three call it a gift).** If the house changed in the middle of a life he would stay the wrong self. MBCD shows how it is done better: by being surprised.
3. **The missing rival (ChatGPT, Gemini): one shared senses part, own know-how per place.** It asks whether all 9,292 numbers must be copied.
   Our first look answers a part of it: with his old know-how but new senses he had +47, with all of him +82. But there the senses had changed freely. If they changed more slowly it may be different.
4. **DICE and TOLD must open the same stored selves as SELVES in the exam (ChatGPT).** Otherwise different lives are compared, not different choices. Right.
5. **Two small changes of the world (ChatGPT):** other walls with the same food rule (does he make a self he does not need?), and the same walls with the opposite rule (can he notice that his first look was wrong?). DeepSeek and Gemini: make the walls more alike; then the 99% will fall.
6. Count a changed home in steps too, not only in lives (ChatGPT). Right: who eats well lives longer.

## What should the selves share?
| | shared | own |
|---|---|---|
| ChatGPT | a small predictor of how the view changes after each move | senses, need, value |
| DeepSeek | a small, slow predictor of what a move does, about a tenth of him | need, value, memory |
| Gemini | the senses part, slowed down | predictor with need head, scorer |

**I would follow ChatGPT and DeepSeek.** How the world moves when he moves is the same in both houses; which food is good is not. Gemini's way shares the part that cost us most in look 1.

## Guesses
| | me | ChatGPT | DeepSeek | Gemini |
|---|---|---|---|---|
| 1. comes home and knows it | 85% | 80% | 70% | 85% |
| 2. finds the right self himself | 80% | 85% | 75% | 80% |
| 3. more than a bigger brain | 75% | 75% | 50% | 75% |
| 4. the other house does not pay | 65% | 60% | 70% | 70% |
| 5. a changed home costs him more | 85% | 90% | 65% | 85% |

## What I propose
**Do not run draft 1 with 48 new Bobs.** We would mostly repeat Erden et al. in a smaller world. Keep the old selves as a yardstick, and write a new draft with one question:

**"Can he come home better than he left?"** A short childhood at home, so that he leaves half grown. Then a long stay in B. Then home again.
- Today's Bob comes home worse: he forgets.
- Old selves come home exactly as they left: nothing is lost, nothing is won.
- **Old selves that share how the world moves could come home better,** because they went on learning that part in B.

It needs no change of the body or the world, and it has a clear number: his score on the day he comes home minus his score on the day he left. Above 0 has to be earned; no copy can give it.
**The risk, said now:** perhaps half grown Bobs do not lack movement knowledge at all, only the food rule. Then sharing has nothing to give in two such simple houses. One cheap look with old Bobs can tell us before anything is locked: give a young Bob from home the grown-up predictor from B, and see whether he plays better.
