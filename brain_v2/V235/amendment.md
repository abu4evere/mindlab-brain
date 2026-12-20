# V2-35 amendments (before any data)

A1 (19 Dec 2026 22:31 EST, at the start of the build). **LONG's discount.** The frozen text says LONG has
"discount 0.995 (in the learner and the planner)". The planner's own look-ahead factor is not a setting: it is a learned
number (gamma_p = sigmoid(g), one of the brain's 281), the same in every arm, as in V2-15. So LONG's 0.995 is the
learner's discount (the returns of the actor-critic updates), exactly as V2-15's LONG; the planner's factor stays
learned in every arm. (In the C++ adult loop the learner's discount was a fixed 0.97; it becomes a setting, 0.97 for
every arm but LONG.)

A2 (19 Dec 2026 22:40 EST, during the build; no data). **Build choices the frozen text left open:** the two forecast
traces (time constants 30 and 100) are scaled by 1/sqrt(2), as V2-23 scaled three by 1/sqrt(3); the gates' FROZEN
lives use the kept copies of brains 1-4 on the 50 pilot lands; the eye-matched scripts are CC2's oracle acting on their
own eye-built memory (eat at E < 150; the informed one also at E < 175 while the calendar says autumn; CC2's rest rule
on the remembered shelter; with no remembered target, the nearest unseen cell, else the stalest), coded in
fast/life.cpp (`tr_script_act`); the detectability classifier is a plain logistic regression (standardised inputs,
400 gradient steps, L2 0.001), 5 folds by land. The dark spells of U are drawn from their own random stream per land
(default_rng([V215_SEED, land, 35])). The trained brain's tests use learning off and actions seeded by the land.
