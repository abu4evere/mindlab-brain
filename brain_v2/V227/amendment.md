# V2-27 amendment (before any data)

A1 (15 December 2026, before the pilot). Choices the frozen plan left open; nothing in the question, arms, primary or
its rule changes.
- **Childhoods:** C++ step 5's S5 brains (seeds 1-16; pilot seeds 101-104), harm-free, shared by the arms; channel 6
  starts at 0 (V2-26's zero check). The adult phase and tests use V2-26's 6-channel planner.
- **Placement:** the poison and the trap patch are 2 x 2 blocks drawn per land (`default_rng([20261227, land, 5])`), on
  open cells away from the shelter, the food patches and the start; they never move, and food patches never relocate
  onto them. Their colours are two of the four unused colour codes, dealt per land.
- **Poison:** while full it is marked as food in the body's memory (the fooled hunger reflex may walk to it) and shows
  its own colour on the map; eating it (stepping on it full, below the energy cap) gives no meal, costs H_p, and empties
  it for R steps (as food); the table records "did not feed" for its colour (the existing rule) and "hurt".
- **Hurt:** the table's 4th consequence, for the colour of the cell Bob stands on after a step: yes if that step cost
  energy to poison or a trap, no otherwise. Every arm's table learns it; only HURT and HURT-ADAPTIVE (code name ADAPT)
  see it as channel 6. ADAPT's hunger reflex ignores remembered food cells whose colour's predicted hurt is > 0.5.
- **NO-HARM:** trained in the home world (no poison or trap), tested in the harm world like the others.
- **Tests:** fresh lands 910001-050, actions sampled with default_rng(land), learning off (the table learns within each
  life). Encounters for "learn once, then avoid": steps after a life's first poison bite where a full poison cell is next
  to Bob and real food is remembered; avoided = no bite on the next step. Home-land check: survival on 900001-050 with no
  harm. Rates per 1,000 living steps per life, averaged over a seed's 50 lives.
- **The pilot (`choose_harm.py`):** for each hazard alone, on TODAY's childhood brain, seeds 101-104, H in {10, 20, 30}:
  survival and the share of lives that meet the hazard (a bite or a trap step); the largest H with mean survival >= 0.70
  and met >= 0.50. If none qualifies for either hazard, the study returns to the creator.
- Checks before data: `checks_v227_<host>.log`, 4/4 on the PC.
