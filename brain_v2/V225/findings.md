# V2-25 findings: closed at the gate (no forgetting to prevent in this world)

Plan `questions.md` (tag V225-frozen), amendments A1-A2 (`amendment.md`), pilots `pilot_result.md`. **The study stopped at
its pre-registered gate, twice, and the creator closed it** (15 Dec 2026: "ok we will use that", to the recommendation:
close V2-25 with this finding and move on to learning from others). No FLY / RANDOM-TOPK result exists: the comparison
of codes never ran, so nothing is claimed about the fly's sparse code.

## What was found (Bob's own brain, DENSE = BEST's architecture; pilot seeds 101-104, 50 test lives per world)
| DARK cost | DARK survival: home brain -> after 1M DARK steps | home survival: before -> after |
|---|---|---|
| 1 | 0.67 -> 0.97 (gain +0.31) | 0.97 -> 1.00 |
| 2 | 0.56 -> 0.79 (+0.24) | 0.97 -> 0.99 |
| 3 | 0.29 -> 0.47 (+0.18) | 0.97 -> 0.99 |
| 4 | 0.09 -> 0.10 (+0.01) | 0.97 -> 0.97 |
| 6 | 0.01 -> 0.01 (+0.00) | 0.97 -> 0.30 |
| 10 | 0.00 -> 0.00 (+0.00) | 0.97 -> 0.58 |

- **Where DARK can be learned (costs 1-3), Bob learns it and keeps home** (home survival unchanged or slightly higher).
- **Where Bob loses home (costs 6, 10), DARK cannot be learned at all** (it kills in about 30-250 steps, before food).
- **No cost gave both learning DARK and forgetting home**, the condition the fly code was meant to fix. In this world,
  a new rule on top of home is absorbed without forgetting; the only real forgetting seen so far came with a whole new
  world (Crafter, CX3: home 0.99 -> 0.01).
- Descriptive: 4 pilot seeds, so these are estimates, not tested contrasts; DARK as amended in A1.

## Lessons for the next design
- The frozen cost range (4-10) was set for the original rule (entering never-seen cells, which could never happen); A1
  changed the rule without recomputing the range, and a whole pilot was spent. Check a world's survivability by a quick
  calculation before running it.
- A forgetting study needs a positive control first, which this gate did correctly.

## What was produced (kept)
Home childhoods: DENSE seeds 1-8 and 101-104, RANDOM-TOPK seeds 1-15 (`output/home/*_CS_*.npz`); FLY childhoods were
stopped before 4M (their checkpoints stay on the machines until the clouds stop on 18 Dec); the mechanism measures
(`output/mech.json`); every pilot test file.
