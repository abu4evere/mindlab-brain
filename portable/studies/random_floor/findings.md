# Random floor: what do purely random moves score on Bob's lands? (22 Dec 2026)

**Status:** a simple check after the fact, not a frozen study. No learning and no Bob: uniformly random actions on the
same lands as finished studies (`random_floor.py buttons | snake | snake3d`). It was run because no portable-brain
study had a random arm. Bob's numbers below come from those studies' own blind-recomputed records.

| world and lands | random moves | Bob |
|---|---|---|
| **Button World**, Candidate B's frozen check (seeds 300..459, 800 lives): survival | **100%** | 79.9% (74.4% before the fix) |
| the same: felt hunger (mean of hunger squared) | **0.004** | 0.094 (0.113) |
| **Button World**, curiosity v1.2 check (seeds 400..431, 160 lives): survival | **100%** | 79.4% (v1.1), 83.8% (v1.2) |
| the same: meals per life | **214.7** | 182.5, 190.0 |
| **Snake**, Candidate B's validation (seeds 200..215, lives 51-80): apples per life | 0.33 | **7.83** (0.85 before the fix) |
| **3D Snake**, main study (seeds 600..647, 120 lives per board): lives that reach an apple, same / other layer | 2.7% / 3.9% | **52-55% / 42-49%** (three arms) |

## What it shows
- **Button World: random beats Bob.** In the curiosity check, v1.1 Bob minus random: survival -0.206 [-0.269, -0.144],
  meals -32 [-53, -11], and Bob is hungrier in 32 of 32 seeds (10,000-draw bootstrap over seeds, `default_rng(0)`). The
  random arm there is the study's own SHAM arm: `checks._ShamBody` replaces every press with a uniformly random one.
- **Why is not known.** Bob's survival does not rise over his five lives (v1.1: 0.88, 0.75, 0.72, 0.78, 0.84), and he
  does not press one button more before a death than in other lives.
- **Snake and 3D Snake: Bob is far above random.**

## What it changes
- Comparisons between arms in Button World still stand. **Button World survival or coverage must not be read as an
  ability:** a random presser lives through every life and tries every button.
- The build review of 20 Dec 2026 noted "button world easy for random" and nobody followed it up.

## Checks
A second, separately written version with another random generator gives 0.28-0.38 apples (5 streams) and 2.5-2.8% /
3.4-3.8% (2 streams). "Reaches an apple" counts any apple, so it is an upper bound on the study's "reaches an initial
apple". The Button World number is confirmed by the curiosity check's blind recompute (SHAM survival 1.000, meals
214.7).
