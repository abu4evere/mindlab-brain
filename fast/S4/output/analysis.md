# Step 4 analysis (frozen script)

**PRIMARY (ONE onset energy, C++ - Python, inside ±5 in W and SHORT): SAME RESULTS**

## Equivalence (C++ - Python, paired by seed)
- ONE W onset: -1.05 [-2.30, +0.14] (n 16), margin ±5 -> inside
- ONE W past: -0.02 [-0.07, +0.02] (n 16), margin ±0.1 -> inside
- ONE SHORT onset: +1.32 [-1.61, +4.40] (n 16), margin ±5 -> inside
- ONE SHORT past: +0.02 [-0.02, +0.07] (n 16), margin ±0.1 -> inside
- MULTI W onset: -0.32 [-1.96, +1.25] (n 16), margin ±5 -> inside
- MULTI W past: +0.01 [-0.04, +0.06] (n 16), margin ±0.1 -> inside
- MULTI SHORT onset: +0.28 [-2.84, +3.22] (n 16), margin ±5 -> inside
- MULTI SHORT past: +0.00 [-0.03, +0.03] (n 16), margin ±0.1 -> inside
- SLOW W onset: +0.15 [-1.60, +2.03] (n 16), margin ±5 -> inside
- SLOW W past: -0.03 [-0.06, -0.00] (n 16), margin ±0.1 -> inside
- SLOW SHORT onset: -2.47 [-5.04, +0.07] (n 16), margin ±5 -> OUTSIDE
- SLOW SHORT past: -0.01 [-0.04, +0.02] (n 16), margin ±0.1 -> inside

Secondaries inside their margins: 9 of 10

## V2-23's contrasts on each engine (descriptive)
- python: SHORT onset MULTI-SLOW -2.41 [-5.51, +0.57] (n 16); SHORT onset MULTI-ONE -2.28 [-4.65, -0.08] (n 16); MULTI AO gain - WO gain -1.61 [-4.88, +1.51] (n 16)
- c++: SHORT onset MULTI-SLOW +0.34 [-3.16, +3.41] (n 16); SHORT onset MULTI-ONE -3.32 [-6.30, +0.01] (n 16); MULTI AO gain - WO gain -5.29 [-8.20, -2.53] (n 16)

## Yardstick: Python against Python
- yardstick python vs python (V2-17 ANTIC2R - V2-23 ONE, W onset): -0.36 [-1.58, +0.73] (n 16)
- yardstick python vs python (V2-17 ANTIC2R - V2-23 ONE, W past): -0.02 [-0.05, +0.01] (n 16)
