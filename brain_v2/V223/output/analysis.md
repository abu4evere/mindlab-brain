# V2-23 analysis (frozen script)

**PRIMARY (SHORT onset energy; both must pass): MULTI − SLOW -2.41 [-5.51, +0.57] (6+/10- of 16); MULTI − ONE -2.28 [-4.65, -0.08] (5+/11- of 16) -> not shown**

## Anticipation in SHORT (vs ONE)
- MULTI: AO gain -2.04 [-4.73, +0.53] (6+/10- of 16); WO gain -0.43 [-2.20, +1.30] (10+/6- of 16); AO − WO -1.61 [-4.88, +1.51] (7+/9- of 16) -> anticipation False
- SLOW: AO gain +0.84 [-2.05, +3.65] (9+/7- of 16); WO gain +0.26 [-1.47, +2.02] (9+/7- of 16); AO − WO +0.58 [-2.67, +3.66] (10+/6- of 16) -> anticipation False

## W: MULTI − ONE onset -1.37 [-2.62, -0.02] (4+/12- of 16) (no loss: True); SLOW − ONE -0.97 [-3.00, +0.84] (8+/8- of 16)

## Secondaries
- W past MULTI-ONE: -0.12 [-0.17, -0.06] (2+/14- of 16)
- W past MULTI-SLOW: -0.03 [-0.07, +0.01] (4+/10- of 16)
- SHORT past MULTI-ONE: -0.03 [-0.05, -0.01] (4+/10- of 16)
- SHORT past MULTI-SLOW: -0.01 [-0.04, +0.02] (6+/6- of 16)
- W calm MULTI-ONE: -0.78 [-2.20, +0.61] (9+/7- of 16)
- SHORT calm MULTI-ONE: +0.68 [-0.58, +2.00] (8+/8- of 16)
- SHORT onset SLOW-ONE: +0.13 [-3.07, +3.41] (8+/8- of 16)

## Clamps (full − clamped)
- MULTI − MULTI-no25: SHORT onset +4.87 [+3.63, +6.10] (15+/1- of 16); SHORT h_late +0.01 [+0.01, +0.02] (16+/0- of 16); SHORT-AO aut_end +5.16 [+4.17, +6.11] (16+/0- of 16)
- MULTI − MULTI-no100: SHORT onset +8.00 [+6.45, +9.50] (16+/0- of 16); SHORT h_late +0.04 [+0.03, +0.04] (16+/0- of 16); SHORT-AO aut_end +8.37 [+6.88, +10.03] (16+/0- of 16)
- MULTI − MULTI-no400: SHORT onset +2.95 [+1.88, +4.00] (14+/2- of 16); SHORT h_late +0.01 [+0.01, +0.01] (16+/0- of 16); SHORT-AO aut_end +3.68 [+2.67, +4.69] (16+/0- of 16)
- MULTI − MULTI-swap: SHORT onset +1.74 [+0.78, +2.70] (12+/4- of 16); SHORT h_late +0.00 [+0.00, +0.01] (16+/0- of 16); SHORT-AO aut_end +1.53 [+0.75, +2.33] (13+/3- of 16)
- SLOW − SLOW-no1600: SHORT onset +1.40 [+0.39, +2.35] (12+/4- of 16); SHORT h_late +0.00 [+0.00, +0.01] (16+/0- of 16); SHORT-AO aut_end +1.78 [+0.93, +2.73] (12+/4- of 16)

## Pipeline check: ONE vs V2-17's saved ANTIC2R
- W: ONE 182.77213589696586, saved 182.41571054983035, difference +0.36 [-0.73, +1.58] (3+/3- of 16)
- SHORT: ONE 162.70814274434602, saved 163.9395545379698, difference -1.23 [-3.14, +0.30] (3+/3- of 16)

## Means per arm
- ONE W: onset 182.772, past 0.453, h_late 0.217, h_calm 0.032
- ONE SHORT: onset 162.708, past 0.115, h_late 0.099, h_calm 0.017
- MULTI W: onset 181.402, past 0.334, h_late 0.129, h_calm 0.045
- MULTI SHORT: onset 160.431, past 0.085, h_late 0.050, h_calm 0.018
- SLOW W: onset 181.798, past 0.364, h_late 0.142, h_calm 0.046
- SLOW SHORT: onset 162.836, past 0.095, h_late 0.048, h_calm 0.022

## Memory weights by time constant (mean |w| per trace block): {'MULTI': {'taus': [25.0, 100.0, 400.0], 'abs_weight_by_tau': [43.20082174908788, 133.74860069777966, 88.71692388509351]}, 'SLOW': {'taus': [100.0, 400.0, 1600.0], 'abs_weight_by_tau': [154.36850448681946, 96.18154930908341, 25.205089869189244]}}
