# Why does Bob lose to random presses in Button World? (diagnosis, 22 Dec 2026)

**Plan, runner and analysis:** `plan.md`, `run_probe.py`, `analyse_probe.py`, committed before any probe run (`4a357d1e`).
**Runs:** 49 on this PC, 19:09-19:55 EST, no errors; the BASE rerun of seed 400 equals the saved run. A diagnosis with 16
seeds, not a frozen study; nothing about Bob changed. Sections marked *after the data* were not planned.

## Answer
**He does learn what the buttons do. He fails when their jobs change, because he does not test what he believes.** One
random press in ten closes the gap to random. So does leaving the buttons alone between lives. My first suspicion, his
wild first guesses, is **not** shown to matter.

| Bob | survival (life 1 / lives 2-5) | felt hunger | meals per 1,000 steps | survival - BASE | reading |
|---|---|---|---|---|---|
| BASE | 0.825 (0.88 / 0.81) | 0.086 | 69.8 | | |
| CALM: first guesses start at "nothing changes" | 0.812 (0.94 / 0.78) | 0.084 | 74.0 | -0.013 [-0.175, +0.138] | not shown to explain it |
| **TRY: one press in ten is random** | **0.988** (1.00 / 0.98) | 0.014 | 70.1 | **+0.163 [+0.088, +0.250]** | explains part, closes it |
| **SAME: the same buttons in all five lives** | **0.950** (0.88 / 0.97) | 0.035 | 84.9 | **+0.125 [+0.050, +0.200]** | explains part, closes it |
| FLOOR: random presses | 1.000 | 0.004 | 71.6 | +0.175 [+0.100, +0.250] | |

"Closes it" is the plan's rule for survival (at least 0.95). Felt hunger stays above random's in every Bob, also in SAME's
last two lives (0.013 against 0.003, 16 of 16 seeds), although he eats more often there.

## After the data
- **With stable buttons he beats random.** SAME, lives 1 to 5: meals per 1,000 steps 63, 74, 79, 96, 102; survival 0.88,
  0.88, 1, 1, 1. In lives 4-5 he eats 26.5 [+17.1, +37.4] more meals per 1,000 steps than random presses on the same lands
  (72.2). This is the clearest sign so far of real learning in Button World.
- **He does not simply cling to last life's food button.** In the first 210 steps after a change (all 32 seeds of the
  v1.1 runs) it gets 23% of his presses, the new food button 33%, chance 20%.
- **Repeating is his normal style, not a sign of a dying life.** He uses about 3.6 different buttons per 60 presses both
  in lives he survives and just before a death. He dies when what he repeats does not include food and nothing makes him
  try the rest in time (a life starts 210 steps from starvation).
- **Curiosity does not rescue him.** It was exactly 0 in 17 of the 33 fatal stretches. In the four newborn deaths that
  were replayed, its pull was the same for every button through the second half of the life. In the other stretches it was
  not low (above 0 on 14.7% of steps over all fatal stretches, 7.6% in survived lives), so there it may even have held him
  on the wrong buttons. By design it pays nothing for relearning.

## Against the guesses
TRY explains part 80% (yes), closes it 50% (yes); CALM explains part 50% (no); SAME explains part 45% (yes).

## What this does and does not allow
- **TRY is not a fix.** A forced press acts for Bob, which the creator's rule forbids. It only shows what is missing: a
  reason of his own to test a belief that has stopped working.
- **A candidate that fits the rules:** when his own predictions in a situation suddenly become much worse than they were,
  curiosity may pay for relearning there again. It reads only his own errors, so it is the same in every body, and
  nothing is chosen for him. Risk: he could be paid for forgetting, the reason relearning pays nothing today. It needs its
  own draft, council and frozen test, with a random arm.
- Button World deals new jobs every life and tells Bob nothing. That is a fair test of adapting, not of learning: SAME
  belongs beside it from now on.

## Limits
16 seeds; one world; TRY also changes what Bob sees and learns from, not only what he does; CALM's interval is wide, so a
part of the gap in life 1 is not ruled out (life 1 survival +0.06 [-0.13, +0.25]). SAME sits exactly on the plan's 0.95
line (76 of 80 lives): one more death and it would read "explains part" only.

**Blind recompute** (`recompute_blind.md`): every number and reading matches.
