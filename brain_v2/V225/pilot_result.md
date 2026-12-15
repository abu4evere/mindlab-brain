# V2-25 pilot result (the DENSE gate): FAIL (14-15 Dec 2026, Google)

Frozen rule (`choose_cost.py`, committed before the pilot): the cost is the largest of {4, 6, 10} at which DENSE gains
>= +0.30 DARK survival over its home brain; the full study runs only if DENSE then also loses >= 0.25 home survival.
Pilot seeds 101-104, 50 test lives per world per brain (`output/pilot/choice.json`).

| cost | DARK survival: home brain -> after 1M in DARK | home survival: before -> after |
|---|---|---|
| 4 | 0.09 -> 0.10 (gain +0.01) | 0.97 -> 0.97 (loss +0.01) |
| 6 | 0.01 -> 0.01 (gain +0.00) | 0.97 -> 0.30 (loss +0.68) |
| 10 | 0.00 -> 0.00 (gain +0.00) | 0.97 -> 0.58 (loss +0.40) |

**No cost qualifies, so the gate fails and, as the plan says, the study returned to the creator.**

Why (descriptive, from the logs): DARK as amended (A1: a step that brings never-seen ground into view costs the energy)
is nearly lethal at these costs. A life starts with almost everything unseen, so early steps almost all pay; a fresh
test life in DARK ends after about 30-250 steps (cost 4), before food is found. In training, DENSE died in 88-93% of
its DARK lives at cost 4 and in nearly all of them at 6 and 10. Learning cannot help when no behaviour survives: the
world gives no learnable path. Half of the positive control did appear: at cost 6 and 10 DARK training wrecked home
survival (0.97 -> 0.30 and 0.58), the forgetting the study wants to fix.

The creator's decision (15 Dec 2026, "yes ... we can go ahead with your recommendation"): a second pilot at lower costs
{1, 2, 3} with the same rule (amendment A2).
