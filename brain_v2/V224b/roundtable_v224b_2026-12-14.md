# V2-24b round-table (14 December 2026): Bob against an off-the-shelf library agent

Each answer is the model's opinion, not sign-off. Members: GPT (new chat "Evaluate RecurrentPPO Baseline"), Gemini,
DeepSeek; Grok's free tier was still used up (not upgraded, per the creator's rule). Question: `council_question_r1.txt`.
Libraries installed beforehand at the creator's word ("yes go ahead install it and ask the council"): stable-baselines3
2.9.2, sb3-contrib 2.9.2, gymnasium 1.4.0 on the PC and the Uzbekistan PC. Answers condensed faithfully.

## Round 1

### GPT (opinion, not sign-off)
- Untouched defaults as the primary arm; add a lightly tuned arm if the default fails the home criterion, tuned on home
  performance only (never winter results).
- Flattened MLP-LSTM primary; a custom CNN as a secondary arm if affordable; say plainly that Bob has a spatial-planning
  inductive bias the flat MLP lacks.
- Keep the reflexes; expose the previous executed action with an override flag. Learning from the chosen action is not
  wrong (the reflex is part of the transition), but Bob gets more direct information. Never put executed actions into
  PPO's buffer (it breaks the probability ratios).
- Keep V2-24's primary; survival secondary.
- Safeguards: a rival that fails home makes the comparison inconclusive, not a decisive failure; include 0.995 beside the
  default discount; report steps and compute, match childhood experience or disclose it; seeds are the replicates.
- Claim if Bob wins against a home-competent rival at both discounts: a compact predictive-drive architecture showed
  stronger learned anticipation than a much larger standard recurrent RL agent under these conditions; not that standard
  RL cannot anticipate. "A competent rival that fails winter preparation is much more valuable than a weak rival that
  dies."

### Gemini (opinion, not sign-off)
- Untouched defaults, no grid (a grid reopens "you missed the right setting"; V2-24's PPO-LSTM covers the tuned side);
  1-2 seeds only to check stability and runtime.
- Flattened MlpLstmPolicy (a custom extractor reintroduces our choices; V2-24 already tests conv encoders).
- Accept the reflex mismatch as a named limit; do not add the executed action unless Bob gets it too (input parity): an
  overridden choice has no causal effect, so its gradient averages to noise while the critic still learns.
- Keep V2-24's primary; Bob minus RecurrentPPO survival past the last winter as the key secondary.
- Checks: does the rival get Bob's scripted parent? Are all inputs on a [0, 1] scale (no VecNormalize by default)? Flag
  (not change) the default gamma 0.99: a ~100-step horizon against a 200-step autumn (0.99^200 = 0.13).
- Claim if Bob wins: an off-the-shelf recurrent RL baseline (~3.3M numbers), with the same observations, reflexes,
  reward and budget, does not acquire predictive seasonal stockpiling where Bob's 281-number planner does; not that no
  deep RL agent could with tuning, auxiliary losses or shaping.

### DeepSeek (opinion, not sign-off)
- Untouched defaults as the pre-registered primary; any 2x2 tuning only as a labelled sensitivity check.
- MlpLstmPolicy primary; a small conv extractor only as a pre-registered secondary.
- Expose the override (executed action and a flag in the next observation) for all agents; otherwise a named limit with
  the override frequency reported; no-reflex only as a sensitivity control.
- Keep V2-24's preparation endpoints primary, contrasted Bob minus library; survival secondary (it is confounded by home
  competence: a rival that never reaches the home criterion cannot support a preparation claim).
- Fairness: equal observations, actions, reflexes, reward, phases, lives, seeds and steps (not wall-clock); report all
  seeds; **give the library Bob's childhood parent, or treat the parent explicitly as part of Bob's system**.
- Claim if Bob wins: under this frozen regime, a 281-number structured planner with reflexes and parent scaffolding beats
  an untuned off-the-shelf RecurrentPPO on winter preparation; not general superiority.

## Claude's checks (code)
- RecurrentPPO defaults (read from the installed library): lr 3e-4, n_steps 128, batch 128, 10 epochs, gamma 0.99, GAE
  0.95, clip 0.2, ent_coef 0, vf 0.5, grad clip 0.5, normalised advantages. The policy is exactly **3,342,982 numbers**
  (two LSTM(1354, 256), 64-64 tanh heads).
- All observations are already in [0, 1] (Gemini's scale check passes).
- Bob does not get the executed action as an input either, but his update learns from it (as V2-24's agents did); only
  the library learns from an overridden choice.
- Bob's season learning uses A2C returns at 0.97; his preparation comes with the slow felt-hunger memory (TD at 0.995)
  and the planner. V2-24 ran its rivals at 0.97 and 0.995.
- **The parent point is real:** V2-24's rivals learned home from scratch; Bob's childhood had the scripted parent until
  2.4M steps. A parent for RecurrentPPO would need custom imitation code.

## Round 2 (question: `council_question_r2.txt`; condensed faithfully)
- **GPT:** default only, no tuning grid (agrees with Gemini and DeepSeek); a rival that fails home is a real failure of
  the baseline under the budget, but it makes the anticipation comparison inconclusive. Withdraws the observation change:
  keep input parity; learning from the chosen action is valid when the reflex is part of the environment; disclose the
  difference. Discount: 8 + 8 "definitely" (0.97: 0.23% of a reward 200 steps away; 0.99: 13.4%; 0.995: 36.7%). The
  parent is the biggest remaining confound: disclose; compare complete developmental systems; a Bob-without-parent
  ablation later. Safeguards: LSTM state reset between lives and in frozen tests; pre-register how the two discount arms
  enter the statistics; the budget must include the W and U branches.
- **Gemini:** default only; adopt GPT's interpretation rule (home-incompetent under defaults, not "cannot learn"). Keep
  observation parity (to GPT and DeepSeek: override fields give the rival telemetry Bob lacks, and PPO cannot put the
  executed action in its buffer). 8 at 0.99 (primary) + 8 at 0.995 (secondary), provided W and U fork from the same home
  checkpoints; otherwise 8 at 0.99 only; never 4 + 4. Parent: disclose as part of Bob's developmental system. Checks:
  terminated vs truncated at the end of life; entropy collapse under ent_coef 0 (watch the first seeds; report it as a
  default failure mode if it happens); checkpoint fork hygiene (load into the W/U env, zero LSTM state per life).
  (Gemini also cited the SB3 maintainer on RecurrentPPO's defaults; not checked, so not used.)
- **DeepSeek:** default only; pre-register the home-competence gate (home-incompetent: preparation inconclusive, not
  failed); adopts Gemini on the override (an observation flag does not relabel PPO's action; a real fix is custom code);
  log the override rate. 8 at 0.99 primary + 8 at 0.995 secondary if 16 runs are truly affordable; under deadline or
  compute risk drop 0.995, never shrink the primary. Parent: disclose; the claim is system-level. Fatal only if the primary
  is switched after seeing results or preparation is read from a home-incompetent rival.

## Claude's checks after round 2
- **Terminated vs truncated (Gemini):** in this world a life really ends at step 3,000 (nothing comes after), and Bob and
  V2-24's agents bootstrap 0 there; so the end of life is `terminated`, as for them. Gemini's point holds for time-limit
  cut-offs, not for a true end; recorded as a decision.
- **Speed (measured on the PC, one thread, the library's defaults, 1,354 inputs): 24.7 ms per training step**, so about 69
  hours for a 10M-step home phase and about 7 hours per 1M season steps: roughly 80 hours per seed, not the draft's 8-20.
  Eight seeds at 0.99 take about 3-4 days on the Uzbekistan PC; the 0.995 arm doubles that.

## Summary (what survived)
All three converged: untouched RecurrentPPO defaults with the flattened MlpLstmPolicy; no tuning; observation parity (no
override telemetry; the chosen-action learning is a named limit, with the override rate logged); V2-24's primary
(fill-up >= +10 and the W-minus-U signature) on the default arm, survival past the last winter as the key secondary;
a pre-registered home-competence gate (a rival that never reaches home survival 0.9 makes the preparation comparison
inconclusive, not a failure to prepare); the parent disclosed as part of Bob's developmental system, the claim
system-level; 8 seeds at the default 0.99 as primary, 8 at 0.995 as a secondary if compute allows (never 4 + 4). Grok
did not take part (free tier used up).
