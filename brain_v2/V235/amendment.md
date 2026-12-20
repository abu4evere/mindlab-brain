# V2-35 amendments (before any data)

A1 (19 Dec 2026 22:31 EST, at the start of the build). **LONG's discount.** The frozen text says LONG has
"discount 0.995 (in the learner and the planner)". The planner's own look-ahead factor is not a setting: it is a learned
number (gamma_p = sigmoid(g), one of the brain's 281), the same in every arm, as in V2-15. So LONG's 0.995 is the
learner's discount (the returns of the actor-critic updates), exactly as V2-15's LONG; the planner's factor stays
learned in every arm. (In the C++ adult loop the learner's discount was a fixed 0.97; it becomes a setting, 0.97 for
every arm but LONG.)
