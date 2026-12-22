# Why does Bob lose to random presses in Button World? (diagnosis plan, 22 Dec 2026)

**Status:** a diagnosis, not a frozen study, and no change to Bob is proposed or adopted here. This plan, the runner and
the analysis are committed before any probe run. Asked by the creator ("finding out why Bob loses to random"). Gap to
explain: `../random_floor/findings.md` (survival 79% vs 100%).

## Seen already in saved data (curiosity v1.2 check, v11-real, 160 lives; exact replays of its four early deaths in life 1)
- He starves in **ruts**: half of the deaths come at step 210-300, most of those before a first meal. In the fatal stretch
  one button takes 60% of the presses; in 9 of 33 he hardly presses the feeder, in 14 of 33 hardly the food switch.
- **His first guesses are far too big.** At birth his guess of what one press does to hunger is off by 0.20 on average
  (90% within 0.44; largest 0.89), while a real press changes hunger by +0.003, or -0.297 for a meal. A button whose
  guess happens to be bad is avoided, so the guess is never corrected (seed 425 never pressed the feeder in 210 steps;
  seed 427 first at step 180).
- **Nothing pushes him to test a belief then.** Curiosity was exactly 0 for every button in those stretches: the pull to
  the untried equals the strongest progress felt so far, which is 0 for a newborn, and relearning earns nothing by design.

## Probes (one change each; seeds 400..415, 5 lives, same lands as the saved runs)
- **BASE:** the saved v11-real runs; seed 400 is rerun and must match.
- **CALM:** Bob's hunger guesses start at "nothing will change" (the need head's two output layers start at 0). Tests the
  wrong first guesses.
- **TRY:** one press in ten is random. Tests "he never tests his beliefs". A probe only: a forced try acts for Bob, which
  the creator's rule forbids as a real part of him.
- **SAME:** the same land in all five lives. Tests whether re-dealing the buttons every life is the problem.
- **FLOOR:** the saved v11-sham runs (random presses).

## Reading (fixed now)
Per seed over 5 lives: survival (main), felt hunger, meals per 1,000 steps; probe - BASE, paired, 10,000-draw bootstrap
over seeds, `default_rng(0)`, 95%. A probe **explains part of the gap** if its survival interval is above 0, and
**closes it** if its survival is also at least 0.95. Life 1 and lives 2-5 are shown apart, since CALM should act mostly
in life 1 and SAME only in lives 2-5.

**Guesses before data:** TRY explains part 80%, closes it 50%; CALM explains part 50%; SAME explains part 45%.

## Limits
16 seeds; exploratory; one world. A cause found here needs its own frozen study before anything about Bob changes.
