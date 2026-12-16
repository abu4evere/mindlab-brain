# V2-28 amendment A1, recorded 15 Dec 2026, after the pilot and before any study data

## The pilot (seeds 101-104, the childhood brains; Oracle; `output/pilot/`)
- Inter-meal interval: median 14.0 steps over 27,227 gaps -> **D_short = 14, D_long = 42**.
- Sickness size at D_long: H = 30 survival 0.990 (poison eaten in every life); H = 60: 0.535; H = 90: 0.015.
  By the frozen rule (largest H with survival >= 0.70 and eaten in >= 0.50 of lives): **H = 30**.
- Named now: H = 30 equals one meal, so a poison bite is energy-neutral overall (+30 now, −30 D steps later); the
  reward barely punishes the poison, and the test is mostly about which colour the hurt sense blames (V2-27 showed
  reward alone teaches no avoidance).

## Build notes
1. Checks 5/5 on the laptop, Oracle and Google. The zero check first failed on the laptop: MEM and SHUF blamed a sickness
   even when it cost nothing (H = 0); fixed before any data (blame only when a sickness costs energy).
2. Jobs: Oracle seeds 1-11 (66 jobs, 16 at once), Google seeds 12-16 (30 jobs, 8 at once).
