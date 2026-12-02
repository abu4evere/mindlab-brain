# V2-6 findings: can Bob learn to use a signal? (1-2 December 2026)

**Plan:** `questions.md` (frozen 1 Dec 2026, tag V26-frozen, the creator's sign-off), implementation notes `amendment.md`
(A1, before data), checks `checks_v26.log` (26/26 PASS), pilot (5.6 flash meals per life: flash food kept at 60 steps),
frozen analysis `analyse_v26.py` (committed before data).
- **Runs:** 64 adult fine-tunings of 1M steps (4 arms x 16 seeds) with tests: Oracle 43 jobs, Google 21, 0 failures
  (`output/main_jobs_oracle.log`, `output/main_jobs_google.log`). Data complete: 320 test files of 50 lives each.
- **Blind recompute** by a fresh subagent that never saw the analysis script or its outputs (`recompute_v26_blind.md`):
  every number below agrees exactly (3 decimals).

## Answer: NO. Bob did not learn to use the signal, even though it pointed at food close by. The test was fair.

| arm (CW2 test lands, 16 seeds x 50 lives) | flash meals / 1,000 steps | survival |
|---|---|---|
| SIGNAL (the goal channel marks the flash food) | 1.676 | 0.826 |
| SHAM (a wrong cell at the same distance) | 1.680 | 0.814 |
| NO-SIGNAL | 1.591 | 0.796 |
| FOODMARK (the flash food on the food map he already uses) | 1.828 | 0.816 |
| SIGNAL-OFF (SIGNAL's walker, signal switched off at test) | 1.673 | 0.845 |

1. **The test works:** FOODMARK − NO-SIGNAL **+0.237 [+0.119, +0.363]** (14 of 16 seeds up; unseen lands +0.281
   [+0.191, +0.366]). Given through an input he already uses, the information helps.
2. **Primary, SIGNAL − NO-SIGNAL: +0.085 [+0.013, +0.156]** (10 up, 6 down): a narrow gain on the test lands, but not on
   the unseen lands (+0.075 [−0.010, +0.170]).
3. **The gain is not from using the signal:** SIGNAL − SIGNAL-OFF **+0.002 [−0.071, +0.076]** (switching the signal off
   at test changes nothing) and SIGNAL − SHAM **−0.004 [−0.121, +0.114]** (a wrong mark does as well). Verdict by the
   frozen rule: **primary gain only; "learned to use the signal": NO.** Unseen lands: not learned either.
4. **Moving toward the mark:** SIGNAL 0.444 vs SHAM 0.424 (+0.020, 16 of 16), but the blind recompute showed this is a
   general pull toward flash food in every arm (0.438-0.444), not following the mark (toward the real flash, SIGNAL −
   SHAM +0.003 [−0.003, +0.009]).
5. **Inside the brain (exploratory):** with the signal on, the planner values the marked cell no higher than with it off
   (−0.059 [−0.141, +0.013]).

## Exploratory (labelled)
- **Snapshots:** SIGNAL − SIGNAL-OFF at 250k −0.021, 500k −0.036, 1M +0.002: no sign of the signal being used at any
  point. FOODMARK's advantage is there from the start (250k +0.283).
- **Training:** flash meals per 1,000 training steps fell slowly in every arm over the million steps (SIGNAL 2.01 to
  1.78; FOODMARK 2.26 to 1.96): adult fine-tuning made all walkers slightly worse at catching flash food. The new
  weights grew (norm about 0.18) without helping.

**The priors** (frozen): primary above 0, about 45%: narrowly yes, but not from the signal. "Learned", about 35%: no.
FOODMARK works, about 80%: yes. Council: GPT and Gemini 75%, DeepSeek and Grok about 45% (for a clear positive): no.

## What it means (the assistant's reading)
1. **Five negatives, and this one removes the easy explanation.** V2-2 to V2-5 could be blamed on the reward (following
   the goal paid nothing, or paid too far away). Here the signal pointed at food 8-14 steps away, inside Bob's time
   horizon, and the same information given through a known input did help. Bob's adult brain still did not learn to
   use the new input. By the frozen plan's own reading: **the brain cannot learn a new input even when it pays; fix the
   learning rule, or the way new inputs enter the brain, before adding more parts.**
2. **One honest limit:** the payoff was real but small. Flash food was about 4.5% of Bob's meals (1.7 of about 38 per
   1,000 steps), and FOODMARK's whole advantage was about 0.24 meals per 1,000 steps. A slow learner with a noisy
   actor-critic may simply not detect a gain that small in 1M steps. Either way, the learning, not the input, is the
   bottleneck.
3. **Next, in the creator's order:** the Levin test (V2-7, tests only), then Bob from his best parts, then **fixing adult
   learning** (candidate: stress-gated plasticity, learning switched on where the error is) before any goal study.
