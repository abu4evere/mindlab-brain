# V2-24: would a standard AI agent prepare for winter too? (PLAN, ready to freeze; not frozen)

**Status: revised after the round-table (`roundtable_v224_2026-12-14.md`, 2 rounds, 4 members), 14 Dec 2026.
It waits for the creator's yes, then is tagged `V224-frozen`.** Changes after freezing go into `amendment.md`.
For paper 1 (`D:/mindlab/papers/paper1_winter/outline.md`).

## Question
Bob (281 numbers, a learned planner) fills up before warned winters only when a slow memory of his own hunger is felt
and enters his drive (V2-17 ANTIC2R); a longer discount alone failed (V2-15). Would a standard model-free recurrent
agent with the same senses, reward and reflexes learn to prepare without that memory? And does the memory help it too?

## Why the memory might matter (the mechanism to test)
Hunger is 0 above energy 150, while energy caps at 200. So for a plain agent, storing more before winter brings no
immediate reward; the only payoff is not starving in winter, about 200 steps later. Bob's memory makes missing stores
feel like hunger now, so storing is rewarded at once: learned motivational shaping, not better planning.

## The standard agent
- **Senses (exactly Bob's):** the remembered 5-channel map (15 × 15), body levels (hunger, tiredness, curiosity, the
  season sense), its position. The same reflexes (sleep, hunger), the same world (V2-17's W and U; the C++ engine,
  once step 4 passes; otherwise the Python world).
- **Network:** a conv encoder (2 layers), a GRU (128 units), actor and critic heads (about 30-50k numbers).
- **Learning:** A2C, segments of 64 steps (as Bob), the hidden state carried across segments within a life (gradients
  cut at segment ends, the tail bootstrapped by the critic), reset at birth. The same drive reward as Bob's plain
  learners (10 × fall in hunger² + tiredness², + 0.05 × curiosity; drive 2 at death).
- **Hyperparameters:** a pilot before data on 4 pilot seeds (not used later): learning rate × entropy, 2 × 2, chosen by
  home survival at 1M home steps (rule fixed before the pilot); the same values for every arm and discount.

## Phases
1. **Home** (no seasons), per seed and discount, trained once: at least 4M steps, and on until fresh-land home survival
   (Bob's own measure, BEST 0.99) reaches 0.9, at most 10M. The result is **GRU-HOME**, the fill-up baseline (as Bob's
   FROZEN). Its steady-state energy is reported beside its survival.
2. **Season**: every season arm starts from its seed's GRU-HOME (shared checkpoints). 1M steps (the fixed budget,
   primary); then up to 5M under a frozen plateau rule (onset energy changes < 2% over the last 1M), reported apart.

## Arms
| arm | seeds | what |
|---|---|---|
| GRU-0.97-W, GRU-0.97-U | 16 + 16 | the standard agent at Bob's discount, warned world and sham world |
| GRU-0.995-W, GRU-0.995-U | 16 + 16 | the same at the long discount |
| GRU-HOME (both discounts) | 16 + 16 | home-trained, no season learning: the fill-up baseline, tested in W and U |
| GRU-MEM-HURTS | 16 | GRU-0.97-W plus V2-17's memory (V2-17's exact 11 inputs, learned online from zeros in the 1M season steps, felt and in the drive as ANTIC2R; frozen in tests) |
| PPO-LSTM-W | 8 | a secondary check (gamma 0.995, GAE 0.95, 256-step rollouts), its own home phase; its U arm only if it fills up |
| Bob (reference) | 16 | ANTIC2R retrained in the same pipeline: V2-23's ONE arm |
Follow-ups (not here): GRU-MEM-FELT (memory as input only; Bob's ANTIC2 already separates felt from hurts),
transformer or world-model agents.

## Tests (V2-17's, unchanged)
50 lives per brain on V2-17's test lands: W, U, AO (autumn without winter), WO (winter without autumn). Energy at
winter onset (pooled over winters reached alive; deaths before onset reported), survival past the last winter.

## Primary
**"A standard configuration prepares"** for a discount d only if both hold, with Holm's correction over the two
discounts (bootstrap over seeds, 10,000, seed 0):
- fill-up: GRU-d-W − GRU-HOME-d (onset energy in W, paired by seed) lower end > 0 **and** mean ≥ +10 (V2-15's line);
- signature: GRU-d-W − GRU-d-U (the season signature as V2-17 defines it) lower end > 0.
"Standard agents fail" only if neither discount prepares **and** both fill-up intervals exclude +10 (upper end < +10);
otherwise "inconclusive".

## Secondaries
- Bob against the standard agent: ANTIC2R − GRU-d-W on onset energy and survival past the last winter (each d).
- GRU-MEM-HURTS − GRU-0.97-W (does the felt memory help a standard agent too?).
- Probes: AO gain − WO gain for each W arm.
- Equal experience (5M total) and competence-matched (after the home criterion) reported apart; learning curves.
- PPO-LSTM-W against its own home baseline (exploratory, 8 seeds).

## Expected (the assistant, before data)
GRU reaches the home criterion: 75%. A standard configuration prepares: 35%. Bob beats GRU on survival: 65%.
GRU-MEM-HURTS beats GRU-0.97-W on fill-up: 55%.

## Compute and machines
About 32 home runs × 4-10M + 80 season runs × 1-5M + PPO; the world in C++ (step 4 permitting), the network in
PyTorch on CPU; the PC, Oracle, Google and the Uzbekistan PC (cloud credits end ~19-20 Dec: download as runs end).
Each record names its machine.

## Method
Checks before data (the GRU's world matches the Python world step for step; the hidden-state carry; the MEM inputs
equal V2-17's; a tiny job end to end); the analysis committed before data; the blind recompute; findings appended.

## Limits (named)
One world; two model-free recurrent agents, not every architecture; a CPU budget; the pilot tunes only two numbers.
