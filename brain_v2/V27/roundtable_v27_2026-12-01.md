# Round-table: the V2-7 draft (the Levin test), 1 December 2026, round 1

The creator: "can you ask V2-7 draft from council right now?" The same neutral question (`council_question_r1.txt`)
went to GPT (chatgpt.com, Instant), Gemini, DeepSeek and Grok (Fast), each in a new chat. Opinions, not sign-off.

## Votes
| member | verdict | biggest weakness | single change | P(changes what we build) |
|---|---|---|---|---|
| GPT | approve with revisions | robustness is not goal-directedness; a flexible script could pass | devaluation with an alternative goal to redirect to (and reversed, plus a sham) | 85% |
| Gemini | sound, low surprise | hand-written modules pass for the brain (surprise rule, drive levels fed to the planner) | move the hands test inside the ~23-step horizon (e.g. eating needs two actions, movement keys rotate mid-life); crafting's near-zero baseline makes "kept" noise | 25% |
| DeepSeek | worth running as a diagnostic | "kept" measures retention, not new means; unstable when undisturbed success is low | extend the reach probe to ~5-200 steps (bigger lands or mazes), devaluation at the far goal | about 35% |
| Grok | sound but narrow | only recovery of built-in drives; does not touch new or long-horizon goals | graded devaluation at near and far distances (turn-away and residual commitment) | about 55% |

## Shared points (all four)
- **The 0.80 "kept" rule alone is arbitrary.** Level 2 should be a conjunction: undisturbed success above a floor;
  disturbed success above the best non-planning control (max of reflexes-only and greedy) by a margin fixed before data
  (Grok: 0.15; Gemini: recovery = (disturbed − control) / (undisturbed − control)); evidence that the **means changed**
  (a different path or action), not only that success persisted; sham perturbations; replicated in at least two
  perturbations per space (DeepSeek).
- **Name what passes by construction:** devaluation and conflicting needs can be solved by drive levels fed straight to
  the planner, and the belief swap by the written surprise rule (Gemini). Report these as body or module competence,
  separately from planner competence.
- **Do not merge the detour planner automatically** if it wins the map: check it does not cost other spaces (GPT, Grok).
- The study diagnoses; it does not fix the horizon or create new goals (Grok, DeepSeek, Gemini).

Note: GPT read the draft's "hands about 70%" as a retention value; it is the assistant's probability of passing.
