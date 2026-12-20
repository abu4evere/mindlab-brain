# Round table: curiosity silent in the assembled agent (20 Dec 2026)

Question (round 1): `council_curiosity_r1.txt` (same text to all four, new chats). Every answer below is that model's
opinion, not sign-off; only the creator decides.

## Round 1

### Grok (Fast) — opinion, not sign-off
1. Measure errors in raw next senses + need changes (not the drifting z); keep model vs blind; progress on the gap
   itself: gap = blind_error − model_error (raw space); fast/slow EMA of the gap; progress = max(0, min(slow_gap,
   lowest so far) − fast_gap). [Claude's check: as written this rewards the gap *shrinking*; a growing gap needs
   fast − slow. Flag in round 2.]
2. Credit = progress / running median of positive progress for that key (floor 1e-6), clamp to [0,1], times a fixed
   0.1-0.3.
3. Optimism for untried pairs is a legitimate prior ("I do not yet know whether this is controllable"): fewer than 5
   observations → a fixed bonus equal to the current median positive credit (0.1 if none).
4. Freeze the encoder after a warm-up (or use a fixed random projection of raw senses); 3,000 random-policy steps;
   check the gap progress is positive on controllable buttons, ~0 elsewhere, noise still rejected, scaled curiosity
   within ~10x of relief; then unfreeze and re-measure.

### Gemini — opinion, not sign-off
1. Two causes: the drifting latent target and sample-starved windows (3,000 steps / 40 keys ≈ 75 visits per key
   cannot fill a 500-step slow average or a 200-sample sign test). Use a paired advantage in fixed raw space: decode
   both predictions to next raw senses and need changes, normalised per channel by a slow running variance; per
   transition g_t = e_blind − e_model (noise and uncontrollable change cancel per sample, cutting se); progress =
   max(0, fast(g) − max(slow(g), best slow g)); pay only when fast(e_model) < slow(e_model). Shorter windows
   (fast 0.1, slow 0.02), a 1 x se floor, and drop or shrink the 60% gate (20-30 samples).
2. Dimensionless explained-variance gain ΔR² = progress / max(EMA(e_blind), ε) in [0,1], times the running RMS of
   nonzero relief rewards (1.0 until the first relief); optionally damp by (1 − felt / n_needs).
3. Legitimate curiosity (learnability at n = 0 is undefined, not zero): u(r,a) = scale_r / sqrt(n(r,a) + 1), applied
   across the planned steps (or fed to the value), not only the first action.
4. One 3,000-step closed-loop check, greedy planner, 2-3 seeds, plus a matched control with button outcomes
   randomised; pass: all 5 buttons tried; learnable buttons give nonzero curiosity (e.g. on ≥10% of early learning
   steps) clearly above the control; curiosity on mastered buttons decays to ~0 within the run.

### GPT — opinion, not sign-off
Keep learning progress as the second drive; the problem is measurement, not motivation.
1. Borrow the old-versus-current predictor comparison of Kim et al.'s γ-Progress (2020) plus a controllability check:
   four predictors (current and slow copies of the action-aware and blind models), predicting next raw senses and
   need changes through small auxiliary heads with fixed per-channel scaling; evaluate all four on the same fresh
   transition before training on it. P_M = L_M,old − L_M,new; P_B = L_B,old − L_B,new; C = max(0, min(P_M, P_M − P_B)),
   averaged as paired differences per region-action with uncertainty from those differences. Blind-model
   deterioration alone cannot earn curiosity. "A growing error gap is algebraically equivalent to subtracting
   improvements before clipping. The important change is the common evaluation experience and stationary target."
   Predicting z_next risks rewarding Bob for predicting his own previous-action input.
2. S = rolling median spread between the highest and lowest body-only planner scores; Q = rolling 90th percentile of
   positive supported curiosity (last 1,000 real steps); bonus B = S · min(1, C/Q); zero when a scale is unavailable;
   first action only. "That exchange rate is an explicit design choice. Freeze it before testing."
3. Optimism is a legitimate learning assumption: on visiting a region, uniformly sample an untried available action
   until each has been tried once, then plan as usual; record forced trials separately, no artificial reward.
4. Eight paired seeds, 3,000 random steps, assembled Bob: REAL vs SHAM (button consequences shuffled, marginals kept,
   controllability destroyed). Success: higher supported curiosity in REAL in ≥7 of 8 pairs, REAL curiosity declining
   after mastery, negligible SHAM curiosity; plus the greedy planner in shadow mode counting decisions curiosity
   changes. Do not test survival yet.

### DeepSeek — opinion, not sign-off
1. Track the gap g_t = |ŷ_blind − y|² − |ŷ_model − y|², y = next raw senses and need changes, normalised by a fixed
   per-dimension scale frozen after warm-up; LP = EMA_fast(g) − EMA_slow(g) with the relearning guard (the
   controllability analogue of IAC/R-IAC). Raw space alone is not enough (both models still improve); the slow code
   alone still drifts; ICM error is contaminated by stochasticity and representation learning; RND measures novelty.
2. "The only portable common currency is the body's own scale": compute on the need-change component (already in
   squared-badness units), as a fraction of the maximum possible felt-badness range (n needs), times the same 10 as
   relief. A structural bound, not an observed outcome; caps curiosity at one full relief step. Do not standardise by
   observed return or current error variance (outcome tuning). Sense curiosity would need its own fixed unit.
3. Legitimate if it is uncertainty about learnability, not novelty: an untried key gets the positive noise-floor
   upper bound (or a UCB capped at the ceiling); visit each key once; the bonus decays if no progress appears.
4. Freeze encoder and slow target after 500 random steps; inject a deterministic effect for one key and a random one
   for a matched control; train only the two heads 200 updates; LP > 2 se for the learnable key, ~0 for the control;
   then unfreeze, 100 greedy steps from a fresh life: all five buttons tried within 50 steps.

## Claude's checks after round 1 (against the code and the measurements)
- All four agree: measure against a stationary target (raw next senses and need changes), not the drifting code z;
  compare model and blind on the same transitions; optimism for untried actions is legitimate curiosity, not a
  written meaning; first test = a learnable condition against a sham/random one in the assembled agent.
- GPT's algebra point is right: d(e_blind − e_model) = P_model − P_blind, so "gap growth" (DeepSeek, Grok) is the
  current raw before clipping. What actually changes things is the stationary target, pairing on the same
  transitions, and enough samples per key. Grok's formula as written (max(0, min(slow, best) − fast) on the gap)
  rewards the gap shrinking; it needs the opposite sign.
- GPT's warning is real in the code: z carries the previous action through the GRU (agent.py feeds prev_action into
  encoder.step), so a "blind" model on z is not fully blind.
- Gemini's sample count is right for the button world: 8 regions x 5 actions = 40 keys; a 3,000-step life gives ~75
  visits per key against a slow average of ~500 steps and a 200-entry window.
- Disagreements: the scale rule (DeepSeek: structural bound on need progress only; Gemini: explained-variance gain x
  running RMS of relief; GPT: median planner score spread x min(1, C/Q90); Grok: median-normalised x fixed 0.1-0.3)
  and the exploration rule (GPT: one forced try of each untried action, no reward; Grok: fixed bonus under 5 visits;
  Gemini: scale/sqrt(n+1) through the planned steps; DeepSeek: optimistic prior or UCB, visit once).

## Round 2 (each saw all four round-1 answers and Claude's checks; text: scratchpad r2.txt, same to all)

### DeepSeek — opinion, not sign-off
1) Scale: its own structural bound, r = 10 · n_needs · clip(need-change LP fraction, 0, 1); a parameter-free causal
   running relief RMS is "not forbidden tuning to an outcome", but it is policy-dependent and collapses when relief is
   sparse; GPT's planner spread is worse; Grok's 0.1-0.3 is a free constant. Lamp-only senses: a separate fixed
   per-sense range if in scope, not a running weight. 2) Exploration: optimistic capped UCB, visit each untried key
   once, then measured LP; GPT's forced try is honest but "exploration outside curiosity". 3) Windows: Gemini's
   0.1/0.02, 1 x se, 20-30-sample gate; GPT's snapshot is cleaner for sparse keys if implementable. Agrees with
   Claude's checks. Question to the creator: must curiosity pay for senses that never touch needs (a lamp that only
   lights), or is need-touching progress enough?

### Grok (Fast) — opinion, not sign-off
1) Scale: DeepSeek's structural bound, extended: 10 x explained-variance gain on the joint raw-sense + need-change
   vector, normalised by the number of dimensions; "a running statistic of Bob's own rewards is outcome tuning".
2) Exploration: GPT's rule, one forced uniform trial of each untried (region, action), then pure measured progress;
   no bonus, no UCB. 3) Keep 0.002/0.02 on the stationary raw gap; raise the gate to 30 observations; keep 2 x se;
   γ-Progress adds hyperparameters. Accepts the sign error and the starvation numbers; disagrees with Gemini's faster
   averages (noise at ~75 visits) and with any scale that inspects realised relief. Question to DeepSeek: does the
   structural bound give any signal when the only controllable effect is a pure sense change?

### Gemini — opinion, not sign-off
1) A running statistic of Bob's own relief is internal calibration, not outcome tuning (the same body-blind rule in
   every world). Disagrees with DeepSeek (need-only ignores neutral physics such as a lamp) and with GPT's C/p90 and
   Grok's median normalisation (tiny denominators inflate noise when nothing is learnable). Keeps ΔR² x RMS(nonzero
   relief), ΔR² = prog / max(L_B(old), ε) in [0,1], 1.0 until the first relief. 2) Drops its decaying bonus; agrees
   with GPT that optimism should stop after one try (decaying tails risk novelty-seeking in sham worlds); prefers a
   planner bonus u = RMS(relief) when n(r,a) = 0, else 0, over a forced override, so acute pain still wins.
3) Switches to GPT's γ-Progress (time averages compare different transitions): prog = (L_M(old) − L_M(new)) −
   max(0, L_B(old) − L_B(new)) in raw space, requiring L_M(new) < L_M(old), clipped at 0, with an initial weight sync.
   Question to GPT: with 16 replay updates per step, how to set γ so replay clustering on one button is not over-paid?

### GPT — opinion, not sign-off
1) Agrees with Gemini against DeepSeek: "A normalization rule fixed before experimentation is not outcome tuning.
   Selecting its parameters after observing survival would be." Revised: B = S · C / (C + Q) (S = rolling median
   positive spread of body-only action scores, Q = rolling 90th percentile of supported curiosity, last 1,000 real
   steps); keeps lamp-only learning; ties broken by curiosity when body scores are equal. 2) Revised: force one
   uniformly chosen untried action per region visit until initial coverage, then U = S/sqrt(n+1) for n < 16, else 0,
   first action only, real visits only, kept separate from measured curiosity and TD reward; against Gemini's all-depth
   bonus (imagined unfamiliar states compound optimism). 3) Snapshots: freeze full reference predictors every 128
   real steps; compare current and reference on identical fresh transitions before training; 16 paired observations
   per key; require model improvement and differential improvement each > 2 se; drop the 200-entry gate; keep 2 x se
   for now (change one thing at a time). Question to Claude: log time-to-first-learning-progress per key? "Bob may
   already master simple action effects before accumulating enough evidence to recognize that he learned them."

## Claude's answer to GPT's question (from the measurements)
Yes, and it already happens: in the final review's run the model's error fell from ~3e-2 to ~1e-4 within the first
~100 steps (17 updates per real step), before any key had 20 observations. So whatever estimator is chosen must see
progress on the scale of the first tens of visits to a key; the snapshot interval and evidence block must be short.
Time-to-first-progress per key will be logged in the test.

## Summary after two rounds (Claude; what survived checking)
- **Agreed by all four:** a stationary target (raw next senses and need changes), the blind prediction made from the
  pre-action state (z carries the previous action), comparison on identical transitions, and trying each untried
  action once. Grok withdrew its sign error.
- **Estimator:** GPT and Gemini (and DeepSeek if implementable) favour γ-Progress snapshots on identical fresh
  transitions with short evidence blocks; Grok prefers the existing averages on the new target with a 30-sample gate.
- **Scale (split 2-2):** DeepSeek and Grok want a fixed structural scale (10 x explained-variance gain, no running
  statistic of Bob's rewards); GPT and Gemini say a running internal calibration fixed before testing is not outcome
  tuning. Grok's extension (gain over all raw senses and needs, per dimension) answers the lamp objection.
- **Exploration:** "once" won: GPT and Grok force one try of each untried action per region; Gemini a one-time planner
  bonus; DeepSeek a capped UCB visited once. GPT also wants a short decaying bonus up to 16 visits.
- **First test:** REAL vs SHAM (consequences shuffled, controllability destroyed) in the assembled agent, paired seeds,
  plus counts of decisions curiosity changes and of buttons tried, and time-to-first-progress per key.
- **For the creator:** (1) should curiosity pay for learning things that never touch Bob's needs (a lamp)?
  (2) fixed structural scale or running internal calibration?
