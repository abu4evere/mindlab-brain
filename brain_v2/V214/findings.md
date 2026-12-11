# V2-14 findings: does Bob keep closing the gap? (10 Dec 2026)

Plan `questions.md` (V214-frozen, the creator's go-ahead of 10 Dec). Analysis `analyse_v214.py` (before data). Runs:
Oracle, 16 jobs, 0 failures. **Blind recompute** (`recompute_v214_blind.md`): every number identical.

## Answer: no. Two more million steps of the same learning did not raise survival. Bob has plateaued.

| H survival (16 seeds) | 1M (V2-9's FREE) | 2M | 3M |
|---|---|---|---|
| mean | 0.698 | 0.635 | 0.675 |

- **Primary, 3M − 1M: −0.022 [−0.070, +0.023]: not still learning** (7 seeds up, 2 equal, 7 down). A dip at 2M
  (−0.062 [−0.106, −0.019]), back to the 1M level at 3M. Lifespan unchanged (about 2,540 steps).
- **Brain share against CC2's oracle** (survives 1.000): 0.70 / 0.64 / 0.68. The last third of the gap is not closed
  by more of the same learning.
- **No loss at home: home survival kept (+0.004), detours kept (0.000), but survival with reflexes off slipped
  (A5s −0.031 [−0.064, +0.004]), just past the −0.05 margin.**
- Limit: the 2M and 3M runs ran on Oracle, the 1M nets on Google (named in the plan).

## What it means
Bob's adult learning in the hungry world has reached its limit at about two-thirds of the oracle. More training of the
same brain won't close the rest; a new ability is needed. The oracle's advantage is that it eats before it is
desperate and always knows where the next meal is: planning ahead. This points to the creator's "tomorrow test" next.
