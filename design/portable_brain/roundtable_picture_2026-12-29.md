# Round table: how should the copy of Bob learn a better picture of what a step brings? (29 Dec 2026, from 17:59)

The creator, about 17:40: "yes build that copy with new Bobs and test it / also if you do something yourself always ask council". Question of round 1: `council_picture_r1.txt`, the same text to all four; ChatGPT, Gemini, DeepSeek and Grok (Fast) answered. **Everything the council says is opinion, not sign-off.** Shortened from their answers.

## Round 1
My first idea: **A** his picture alone goes over 64 more memories a step; **B** besides, he learns directly what each move adds: reward + gamma V(next) - V(now).

| | would build | how the test fools us | wrong wall if | reaches the fruit more / lives better |
|---|---|---|---|---|
| **ChatGPT** | neither: three steps imagined in a row have to be worth what the real ones were worth to him, besides the picture itself | the planner finds the holes of a better picture; other Bobs live other lives, so compare on the **same recorded lives** too | he foresees worth better and still does not get there; then his picture of the moment lacks what tells the moves apart | 55 / 35 |
| **Gemini** | neither: foresee only what a move **changes**, spend everything on what tells the moves apart; B gives up the three steps that bring 47 to 84 | a better picture may make him wander less; and 24, 25, 29 with an error of 5 are noise | the fruit question climbs to 40 and he eats no more | 75 / 40 |
| **DeepSeek** | B: the picture is the bottle neck, V is good, so go round the picture | B may only be greedier, not wiser | B stays near 14 | 65 / 30 |
| **Grok** | go over badly foreseen moments more often | asked frozen in a made-up place; the life itself may stay the same | the question climbs to 40 or 60 and he eats no more | 55 / 25 |

**Checked against the code**
- Grok's proposal is in him already in part: of the 16 memories a step about half are drawn by how badly they were foreseen and how much they brought (`pb_learn3`, `0.001 + err_m + |reward|`), half from the last 500 steps.
- Gemini: his picture has a straight part beside the product of moment and move, so "nothing changes" is easy for it already; one straight line for each move is the same as foreseeing the change (24 in the check).
- ChatGPT's request, the same recorded lives for everybody, is right and needs no new Bob. Done at once (`blur3.py`, `blur4.py`).

## Round 2 (18:12, question in `council_picture_r2.txt`; opinions, not sign-off)

They got: the comparison on the same recorded lives of 36 old Bobs (`studies/new_acl/blur4.py`), and my plan: a second way of learning, straight from the smells, what each move adds.

| | the logarithm | choosing | fruit from further | lives better |
|---|---|---|---|---|
| ChatGPT | allow it, but say openly that we picked it after looking at this land; keep the raw smells as a control | new part alone | 85 | 50 |
| Gemini | allow it as a property of the body, then for all Bobs, else the new way of learning gets the praise for a better nose | new part alone as a clean arm | 90 | 50 |
| DeepSeek | forbid it in the copy we speak of (it writes the space into his senses); allowed only as an arm that shows the ceiling | new part alone | 70 | 25 |
| Grok | forbid it; let him learn a curve from his own smells | new part alone | 85 | 40 |

To each other: three of them say the numbers speak for DeepSeek's proposal of round 1. ChatGPT takes back its own (three steps in a row, 19 of 100) and adds: from the 24-number picture the same way of learning gives only 19 too, so what goes in matters at least as much as how he learns. Grok takes back its own as well.
To be measured, by all of them: ordinary lives, not the asked question: meals in the first 2,000 steps with those who died early counted, how long they live, children, hunger over life, how much of the land they see, which moves they make; the land is the unit, not the Bob.
ChatGPT's worry: a very good nose for the next step may cost him what lies further off, and his curiosity. Gemini's: he runs up to everything that smells strongly.

What I took from it: (1) the logarithm is not part of the copy we speak of; it stands beside it as "what our hand would add". The copy has to find in his own life how to take in his smells. (2) He chooses by the new part alone. (3) The life is counted as loudly as the asked question.
What I checked: Gemini's "he runs up to every strong smell" can be seen in the land itself: bad fruit eaten is counted beside good. "Nothing there" is asked too.

## Round 3, the last (18:20, question in `council_picture_r3.txt`; opinions, not sign-off)

They got the way he can find the bend in his own life, s / (s + m) with m = the mean of that smell in his own memory (`studies/new_acl/blur6.py`: fruit from 5 steps at 500 / 1,000 / 2,000 steps 29 / 52 / 55, with our logarithm 28 / 49 / 54, as he is 4 / 12 / 20), and the plan with five kinds in one land.

| | the one flaw | same land? | s / (s + m) a gift? | fruit from further | lives better |
|---|---|---|---|---|---|
| ChatGPT | only survivors are asked: say it also per newborn, the dead counted as failure | good for "who wins", bad for "does he live better by himself" | a gift of build, not of knowledge; allow it | 85 | 55 |
| Gemini | "adds" also drops his imagination: log how often the two agree; m only from the past | bad: the better kind starves the other and the gap looks bigger than it is; separate copies of the same lands | no, it is only his own history | 85 | 60 |
| DeepSeek | m must hold nothing of the present or the future, and be frozen while he is asked | mostly bad; add an arm without competition | no, if m is his own past | 70 | 25 |
| Grok | only survivors are asked | bad: separate lands | mildly yes: the form is ours | 80 | 35 |

What I changed: (1) the life line comes from separate lands: each land is lived five times, each time by newborns of one kind, the same brains at birth. The mixed land stays as a second part ("who takes over?"). (2) "Finds it from further away" is said only if it is clear among those alive and also when the dead count as failure. (3) How often the new part and his imagination would take the same move is logged. Gemini's question itself (is it only the missing planner?) is answered by "dice", who drops it too.
What I checked: m holds nothing of the future: it is the mean of his stored moments up to at most 50 steps ago, and nothing is learned or stored while he is asked. "nose" takes the moment he is in into its running mean (one of n moments); that is the present, not the future, and it stays.
Grok is right that the form is ours. It is said so in the plan.
