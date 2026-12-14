# V2-24 amendment (before any data)

A1 (14 December 2026, before the pilot). Choices the frozen plan left open, fixed now; nothing in the questions,
arms, measures or thresholds changes.
- **Network:** conv 6→8 (3 × 3), conv 8→16 (3 × 3, stride 2), a linear layer 1024→24, a GRU cell (24 + 4 → 64), actor
  (5) and critic (1) heads: 44,646 numbers. Inputs: Bob's 5-channel map plus a 6th channel marking the agent's own
  cell (its position), and 4 levels (hunger, or felt hunger for GRU-MEM-HURTS; tiredness; curiosity; the season sense).
  The network reads the map as float32.
- **A2C:** RMSprop (alpha 0.99, eps 1e-5), value-loss weight 0.5, gradient-norm clip 0.5 (the standard A2C settings;
  Bob's own plain SGD with clip 1.0 belongs to his planner). Returns as Bob's: G = r + gamma G over the segment,
  bootstrapped by the critic at the segment's end (0 at death or the end of life). Actions sampled with numpy
  (default_rng([20261224, seed, 7])); the network learns from the action the reflexes let through, as Bob.
- **Pilot (hyperparameters):** learning rate {3e-4, 1e-3} × entropy weight {0.01, 0.03}, pilot seeds 101-104 (never
  used again), 1M home steps at gamma 0.97 each. Rule: the pair with the highest mean fresh-land home survival over
  the 4 pilot seeds; ties within 0.02 go to the lower learning rate, then the lower entropy weight. Written to
  `output/pilot/choice.json` and used by every arm and both discounts.
- **Home phase:** lands 50,000,000 + 100,000 seed + life (never used before); the home world is V2-15's season world
  with no autumns and no winters (W3r's RM world, Bob's own home). Criterion test: Bob's fresh-land lands
  910001-910050 (V2-7's BARE battery), home world, reflexes on, actions sampled with default_rng(land); survival =
  alive at step 3,000. Checked at 4M and after each further 1M; stop at survival ≥ 0.9 or 10M. Steady-state energy =
  mean energy over all steps of those test lives, reported. The optimizer's state carries into the season phase.
- **Season phase:** lands as V2-17 (81,000,000 + 1,000 seed + life) in W, or the same lands with U's calendar;
  snapshots at every 1M; the plateau rule from 2M: stop when the mean onset energy of the training lives over the last
  1M differs from the previous 1M's by less than 2%; at most 5M. The primary reads the 1M snapshots.
- **GRU-MEM-HURTS:** V2-17's memory (11 weights, one trace per body level at time constant 100), from zeros, learning
  online in the season phase; felt hunger max(hunger, h) is the agent's hunger level and enters its drive (as ANTIC2R);
  frozen in tests. Checked equal to `v217.Mem` step by step (check 2).
- **Tests:** V2-17's lands: W 996001-996050, U 995001-995050, AO and WO the W lands with V2-15's probes; 50 lives;
  sampled actions with default_rng(land); learning off. Brains: GRU-HOME-d in W, U, AO, WO; GRU-d-W@1M in W, AO, WO;
  GRU-d-U@1M in U; GRU-MEM-HURTS@1M in W, AO, WO; the same at each arm's final budget (secondary).
- **Statistics:** the season signature exactly as V2-17's `analyse_v217.signature` (share of meals at or above the
  setpoint while warned, minus the same share otherwise, pooled over a seed's 50 lives). Holm over the two discounts
  with one-sided alpha 0.025 (the lower end of a 95% interval): for each discount p = max(p_fill, p_signature)
  (both must hold), where p is the bootstrap share of resampled means at or below 0; the smaller p must be ≤ 0.0125,
  the larger ≤ 0.025; and the fill-up mean must be ≥ +10.
- **PPO-LSTM (secondary, 8 seeds, 1-8):** the same network with an LSTM cell; gamma 0.995, GAE lambda 0.95, rollouts of
  256 steps, 4 epochs over 4 chunks of 64 steps (each chunk from its stored starting state), clip 0.2, Adam 3e-4,
  value weight 0.5, entropy weight from the pilot, gradient-norm clip 0.5; its own home phase with the same criterion.
- **Bob's reference:** V2-23's ONE arm (ANTIC2R retrained in the same pipeline), its W tests.
- **The world:** used through the C++ engine; check 1 shows it equals the Python world step for step in home, W, U
  and AO (0 differences in 7,430 steps). The frozen plan's condition is kept: the pilot (tuning, not data) runs now;
  the main runs start after step 4's verdict.
- Checks before data: `checks_v224.log`, 4/4 on the PC.

A2 (14 December 2026, before any PPO data: all 8 PPO-LSTM runs had stopped during their home phase with "Probabilities
contain NaN", on Oracle, the Uzbekistan PC; no PPO brain, test or result exists). A fault in the code: PPO's
probability ratio exp(log pi_new − log pi_old) overflowed. When a reflex overrode the network, the old probability of
the action taken can be about 0 (log about −100 in float32), the ratio became inf, and inf × 0 in the loss and gradient
gave NaN, which then entered every weight. Fix (standard practice): the log-ratio is capped at ±20, and a non-finite
loss is skipped and counted (`skipped_updates` in the logs), never applied. A demonstration of the fault and the fix is
in the session record (uncapped: ratio inf, gradient inf; capped: finite). The GRU (A2C) arms have no ratio and are
unaffected. All 8 PPO runs restart from the beginning (home phase) on Oracle; nothing else changes.
- With A2, before any PPO data: the frozen analysis gains the plan's PPO secondary, which it lacked: PPO-LSTM-W@1M
  against PPO-HOME (W onset energy, survival past the last winter) and Bob − PPO-LSTM-W@1M, seeds 1-8.

A3 (14 December 2026, during the runs; no effect on any number). On the Uzbekistan PC two jobs (seeds 14 and 15 at
gamma 0.995) stopped while writing test rows: `socket.gethostname()`, used only to label each row with its machine,
raised a spurious Windows error under load ("WinError 19, the media is write-protected"; drive E: checked healthy and
writable). The machine name is now read once at start, with COMPUTERNAME as a fallback. Both jobs resume where they
stopped (their home and season brains were saved; tests resume land by land); nothing is retrained.

A4 (14 December 2026, during the runs; the primary is unaffected). On the Uzbekistan PC the four jobs for seeds 11, 12,
13 and 16 at gamma 0.995 stopped together at 17:42 local time without any error (the processes were gone; the cause is
outside the code: a restart, power or Windows). Their saved brains were intact; the jobs were resumed (tests resume land
by land). For seeds 12, 13 and 16 the GRU-0.995-W season run was cut after its 2M snapshot, before the plateau rule
decided whether to continue; the resumed job takes the last saved snapshot (2M) as that run's final budget. The primary
reads the 1M snapshots and is unaffected; the extended-budget result (descriptive) uses 2M for those three seeds,
reported as such.
