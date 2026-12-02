# Round-table: the V2-8 draft (Bob from his best parts), 2 December 2026, round 1

The creator: "yes go ahead" (draft the plan for the council and sign-off). The same neutral question
(`council_question_r1.txt`) went to GPT (Instant), Gemini, DeepSeek and Grok (Fast), each in a new chat. Opinions, not
sign-off.

## Votes
| member | right build? | biggest risk | extra arm | margin −0.03 | P(both pass) |
|---|---|---|---|---|---|
| GPT | yes, approve | the movement filter may be corrupted by immature colour beliefs in childhood; "one package change", not one variable | MoveVIN without bump lessons only if compute allows; not the surprise rule in training | reasonable; also report survival with and without the surprise rule; a tiny detour gain would be disappointing | 50% (A 85, B 60) |
| Gemini | yes, the cleanest consolidation | early childhood: an empty colour table gives no goal gradient, starving the filter of balanced bumps; or a non-stationary input as meanings change | no extra arm (W3p already showed bumps matter; protect the 16 seeds) | right metric, slightly tight; −0.04 or −0.05 safer for 16 seeds | 50% (A 80, B 60) |
| DeepSeek | yes, natural integration | semantic/filter mismatch: the filter was validated with true kinds; checks test code paths, not the integration | **yes: MoveVIN without bump lessons in the colour world** (the key ablation); colour swap as a secondary | mostly right; a policy choice, pre-register, paired CIs | about 45% |
| Grok | yes, correct single change | interaction failure: the filter too conservative, or no stable boundary as colour statistics shift | **yes: MoveVIN without bump lessons, same world** (is the filter load-bearing?); drop training with the surprise rule | right; keep both | 48% |

## Shared points
- All four approve the build and the single change, and all four advise **not** training with the surprise rule on
  (keep it a test-time switch).
- The shared risk: the bump filter was learned with the true kinds; in the colour world it must work through learned,
  early-unreliable meanings.
- The extra no-bump arm: two for (DeepSeek, Grok), one "if compute allows" (GPT), one against (Gemini, on compute; the
  credits in fact last until about 15 Dec for downloads, about 13 days).
- Report survival with and without the surprise rule, and the mid-life colour swap, as secondaries (GPT, DeepSeek).
