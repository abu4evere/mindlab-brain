# V2-28b amendment and build notes (recorded before any study data)

## Build notes
1. `v228b.py` runs `../V228/v228.py` unchanged, with the output folder, adult lands (87,000,000) and pilot H set
   {40, 45, 50} changed. Delays copied from V2-28's pilot (`output/pilot/delays.json`: IMI 14, D 14 / 42).
2. Checks 7/7 on the PC (`checks_v228b_*.log`).
3. `analyse_v228b.py` smoke-tested on copies of V2-28's records before data: it reproduces V2-28's frozen numbers exactly
   and the V2-28b − V2-28 difference is 0 on identical data.
