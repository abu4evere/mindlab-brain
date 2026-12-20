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

G1 (19 Dec 2026 22:44 EST). **Gate 1 (winter length) FAILED; by the frozen rule the study stops here and is
redrafted (the world is not made easier).** No L in {150..210} qualified: the eye-matched informed script survived both
winters in at most 0.22 of the 50 pilot lives (L = 165: informed 0.22, hungry-only 0.00, FROZEN 0.005); its first-onset
energy exceeded the hungry-only script's by 14.8 (< 15). Output: `output/gates/L.json`, `pilot_L*.json`. First look
(read-only): at L = 165 the informed script died mostly between the winters (21 of 50) and in the first winter (11);
some lives spent most steps tired (it finds the shelter late, and tired moves cost double); and the gate's survival
measure (alive at the end of life after the last winter) is stricter than V2-15's "past the last winter". The next step
is a diagnosis and a redraft (v4) with the creator, not a change to this frozen gate.

D1 (19 Dec 2026 23:09 EST). **Gate-1 diagnosis (read-only; no frozen rule changed; `diag_gate1.py`,
`output/gates/diag_gate1.json`).** At L = 165 on the 50 pilot lands: the informed script as built 0.22 by the gate's
measure, 0.28 by V2-15's "past the last winter"; staying still in winter when it remembers no full food (as CC2's oracle
did) 0.38 / 0.52; filling to 195 instead of 175 in autumn makes it worse (0.08; first-onset energy falls to 129: chasing
food in the dark costs more than it gains); the hungry-only script 0.00-0.04. So with an honest 1D eye, fading light and
patches that move, even an informed agent prepares poorly: the old 0.92 came from an oracle that saw all food at once.
The redraft must face this (a world where preparing is possible for an eye-limited agent, or a different gate), with
the council and the creator.
