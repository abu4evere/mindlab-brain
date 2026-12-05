# Council check of the email to Levin (4 Dec 2026). Opinions, not sign-off.
Question: `council_message_check.txt` (the same to all four). All four: **fix first**; none found a wrong number.
- **GPT:** disclose that the 11% split is post-hoc; "unprogrammed recovery" implies active compensation (it was
  stochastic action selection without recognising the failure); "did not observe" is technically wrong (2 of 52);
  untrained result is "no convincing evidence", not proof of absence. After fixes: send.
- **Gemini:** pair the 31% with the post-hoc split (~40% of cases had an equally short alternative; most successes came
  from those); mention visible-wall failures in childhood; replace "unprogrammed recovery" with "passive workaround via
  action sampling"; untrained "indistinguishable from random (3% vs 1%)"; keep it under ~180 words; state frozen weights.
- **DeepSeek:** "far more" only holds against random (31 vs 18 is modest); mention visible-wall failures; mark the 11%
  analysis as post-hoc.
- **Grok:** mention visible walls; "unprogrammed recovery" over-claims: "residual goal-directed competence under a frozen
  policy that still highly values the broken action".
Checked against the files: of BEST's 249 successes, about 197 came from the 323 cases with an equally short alternative
(0.61 x 323) and 52 from the 477 that needed a detour (0.109 x 477); 2 of those 52 show the distance strictly rising.
