# V2-28b amendment and build notes (recorded before any study data)

## Build notes
1. `v228b.py` runs `../V228/v228.py` unchanged, with the output folder, adult lands (87,000,000) and pilot H set
   {40, 45, 50} changed. Delays copied from V2-28's pilot (`output/pilot/delays.json`: IMI 14, D 14 / 42).
2. Checks 7/7 on the PC (`checks_v228b_*.log`).
3. `analyse_v228b.py` smoke-tested on copies of V2-28's records before data: it reproduces V2-28's frozen numbers exactly
   and the V2-28b − V2-28 difference is 0 on identical data.

## A1: the pilot (Oracle, 15 Dec 2026 22:47 EST; seeds 101-104, the untrained childhood brains, at D_long = 42)
- H = 40: survival 0.955; H = 45: 0.925; H = 50: 0.870; the poison eaten in every life at each size.
- By the frozen rule (largest H with survival >= 0.70 and eaten in >= 0.50 of lives): **H = 50**, so a poison bite is
  +30 now and −50 later: a net loss of 20 energy.
- Main jobs launched 22:47-22:50 EST: Oracle seeds 1-11 (66 jobs, 16 at once), Google seeds 12-16 (30 jobs, 8 at once).
