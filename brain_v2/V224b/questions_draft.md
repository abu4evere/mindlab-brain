# V2-24b (DRAFT, not frozen): Bob against an off-the-shelf agent from a standard library

**Status: draft by the assistant, 14 December 2026**, at the creator's word ("yes add that follow-up check to the
plan"). A follow-up to V2-24 for paper 1. It needs the round-table, a frozen plan and the creator's yes before any
code or data, and the creator's OK to install the libraries (stable-baselines3, sb3-contrib, gymnasium).

## Why
V2-24's standard agent (a conv + GRU network trained with A2C, and PPO-LSTM) is our own implementation of standard
parts. A reviewer may say: "your rival may simply be built badly". The answer is to also run an agent nobody can
accuse us of building: **RecurrentPPO from sb3-contrib (Stable-Baselines3)**, a widely used, tested library, with its
**default settings**, unchanged.

## The off-the-shelf agent
- `sb3_contrib.RecurrentPPO` with `MlpLstmPolicy` and the library's default hyperparameters (named in the frozen plan
  with the version numbers). No tuning, by design: this is the "out of the box" agent.
- Observations: the same as V2-24's agent, flattened into one vector: Bob's 5-channel map plus the position channel
  (6 × 15 × 15) and the 4 body levels. (The library's image network needs images of at least 36 × 36, so the MLP
  policy is the default choice at 15 × 15.)
- The world: V2-24's `Env` (the C++ engine's world, checked identical to the Python step for step), wrapped as a
  Gymnasium environment; one episode = one life; the same reflexes and the same drive reward.
- A named difference from Bob and V2-24: the library learns from the action it chose, not the one the reflexes let
  through (the library cannot see the override).

## Phases and arms (as V2-24, to keep it comparable)
- Home phase on V2-24's home lands, up to 10M steps (Bob's fresh-land home survival measured every 1M from 4M; stop
  at ≥ 0.9). Then 1M steps in W (up to 5M by V2-24's plateau rule), and the same in U (the sham).
- 8 seeds. Tests on V2-17's lands: W, U, AO, WO, 50 lives each.

## Measures and primary (proposed)
The same as V2-24: home survival; fill-up (W onset energy, trained − home-only); season signature (W − U); Bob −
library agent on onset energy and survival past the last winter.

## Expected (the assistant, before data)
The library agent reaches 0.9 home survival: 20%. It prepares because of the warning: 15%. Bob beats it on survival:
80%.

## Compute
About 8 seeds × (10M + 2-10M) steps. A library agent on CPU is likely slower than V2-24's (about 2-4 ms per step):
roughly 8-20 hours per seed. After V2-24, on the PCs (the clouds stop on 18 Dec), so it is planned for the week after.

## Questions for the round-table
1. Is RecurrentPPO with default settings the right "off-the-shelf" rival, or should it be tuned the same light way as
   V2-24 (a 2 × 2 pilot)?
2. Is the flattened MLP policy acceptable, or should a small custom image encoder be allowed (then it is no longer
   purely off the shelf)?
3. Is learning from the chosen action (not the reflex's) acceptable as a named limit?
