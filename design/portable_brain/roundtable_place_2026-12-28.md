# Round table: what could Bob guess, so that knowing where he is starts to matter? (28 Dec 2026, 17:35 to 17:49, three rounds)

Asked by the creator ("ask council about this question too"). Questions: `council_place_r1.txt`, `_r2.txt`, `_r3.txt`, the same text to all. ChatGPT, Gemini and DeepSeek answered; Grok was at its free limit. **Everything the council says is opinion, not sign-off.** Shortened from their answers.

| | round 1 | round 2 | round 3 |
|---|---|---|---|
| **ChatGPT** | smells 8, 32 and 128 steps ahead, from his cells and his moves (25%) | withdrawn; guess hunger after using the pouch (30% if a check passes, else under 10%) | first wall: he does not dig. Change neither Bob nor nature yet, look first; then perhaps relive more often what surprised his hunger (20%) |
| **Gemini** | the same, 20 and 50 steps ahead (15%) | withdrawn; guess what a dig brings (35%) | first wall: he does not dig. Make burying and digging two moves (45% when he is near, 10% to come back on purpose) |
| **DeepSeek** | the smell at the end of a 16-step loop (60%) | withdrawn; guess what a dig brings (40%) | first wall: what he does on the spot. Change nothing, look at what he expects from the dig when he stands there (5%) |

(Percent: their chance that he then digs up his own old fruit clearly more often than dice.)

## What the checks said (`portable/studies/reach/worth.py`, `worth_still.py`; checks, no study)
1. **Would places help to guess smells here? Hardly.** Today's Bobs, lands 77 and 78, 2,000 steps each, a strong learner (boosted trees) instead of Bob; only moments when he comes to a cell where he had been 50 steps ago or more. 1 = all, 0 = nothing:

| | smell now and his own moves | the same and a perfect memory of the place |
|---|---|---|
| his land, 20 steps later | 0.25 and 0.21 | 0.28 and 0.22 |
| his land, 50 steps later | 0.08 and 0.05 | 0.13 and 0.07 |
| the same paths, a land that stands still, 20 steps | 0.38 and 0.28 | 0.53 and 0.50 |
| the same, 50 steps | 0.23 and 0.12 | 0.46 and 0.42 |

   So the measuring sees places when there are any. In his land fruits are eaten and ripen, bodies walk about: for a nose almost nothing stays as it was. Both lands say the same (the council saw only the first).
2. **He gets almost no lesson about his own hiding places** (look 72, 16 steps, 3.5 million steps): back next to one of them once in 1,410 steps (a first one lives 2,332), digs one up once in 13,428.
3. **Even there he does not dig:** of 100 such returns 10 end with the fruit dug up, with random moves 12.
4. Round 2's idea (guess what the dig brings) is there already: he guesses the hunger one step after each of his moves, and his nose smells buried food on the spot and in the cells next to it. My first text to the council had left that out; said to them in round 3.

## What I think of it
- The creator's question was right and it led further down: **before places can matter, digging has to matter.** Why learn the way back to something he does not pick up when he stands on it?
- Next, without changing anything: does he use the pouch move more often when buried food lies under him, his pouch is empty and he is hungry? (`nose.py`, running.) If no, that is the first thing to understand. Gemini's two moves and ChatGPT's reliving are changes of nature and of Bob: the creator's to decide, and not before this is known.
- The second wall stays: a land where hardly anything stays put gives a nose no reason for a map. A baby has things that stay.

## Prior work named by the council [from their answers, not read by me]
Tolman 1948; O'Keefe & Dostrovsky 1971; Dayan 1993; Littman, Sutton & Singh 2001; Clayton et al. 2001; Stachenfeld et al. 2017; Banino et al. 2018; Cueva & Wei 2018; Chen et al. 2024.
