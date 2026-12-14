# V2-24 analysis (frozen script)

**VERDICT: STANDARD AGENTS FAIL**

- gamma 0.97: fill-up (GRU-W - GRU-HOME, W onset) -0.395 [-5.962, +5.058] (7+/9- of 16; p 0.5668); signature (W - U) -0.049 [-0.104, +0.003] (4+/12- of 16; p 0.9675); p 0.9675; prepares False; fill-up excludes +10 True
- gamma 0.995: fill-up (GRU-W - GRU-HOME, W onset) -2.149 [-10.268, +6.895] (6+/10- of 16; p 0.6938); signature (W - U) -0.031 [-0.080, +0.021] (5+/11- of 16; p 0.8821); p 0.8821; prepares False; fill-up excludes +10 True

## Secondaries
- Bob - GRU-0.97-W onset: +57.069 [+50.718, +62.972] (16+/0- of 16; p 0.0000)
- Bob - GRU-0.97-W past last winter: +0.440 [+0.399, +0.483] (16+/0- of 16; p 0.0000)
- GRU-0.97-W probes AO gain: +0.161 [-3.885, +3.839] (8+/8- of 16; p 0.4641)
- GRU-0.97-W probes WO gain: +0.909 [-2.853, +4.860] (8+/8- of 16; p 0.3306)
- GRU-0.97-W anticipation (AO gain - WO gain): -0.747 [-5.245, +3.459] (9+/7- of 16; p 0.6205)
- GRU-0.97-W past last winter - GRU-HOME: +0.004 [-0.004, +0.013] (4+/3- of 16; p 0.2455)
- Bob - GRU-0.995-W onset: +71.787 [+66.806, +77.026] (16+/0- of 16; p 0.0000)
- Bob - GRU-0.995-W past last winter: +0.453 [+0.412, +0.495] (16+/0- of 16; p 0.0000)
- GRU-0.995-W probes AO gain: -1.962 [-9.332, +6.174] (5+/11- of 16; p 0.6973)
- GRU-0.995-W probes WO gain: -0.841 [-8.200, +7.077] (8+/8- of 16; p 0.5967)
- GRU-0.995-W anticipation (AO gain - WO gain): -1.122 [-5.891, +3.240] (8+/8- of 16; p 0.6788)
- GRU-0.995-W past last winter - GRU-HOME: +0.000 [+0.000, +0.000] (0+/0- of 16; p 1.0000)
- GRU-MEM-HURTS - GRU-0.97-W onset: +1.102 [-4.682, +7.185] (7+/9- of 16; p 0.3672)
- GRU-MEM-HURTS - GRU-0.97-W past last winter: +0.000 [-0.010, +0.010] (4+/3- of 16; p 0.4882)
- GRU-MEM-HURTS fill-up vs GRU-HOME-0.97: +0.707 [-5.612, +6.342] (11+/5- of 16; p 0.4025)
- Bob - GRU-MEM-HURTS onset: +55.967 [+47.975, +64.485] (16+/0- of 16; p 0.0000)

## Extended budgets (descriptive)
- GRU-0.97-W final-budget fill-up: +0.129 [-3.458, +3.662] (8+/8- of 16; p 0.4725)
- GRU-0.995-W final-budget fill-up: -3.633 [-12.731, +6.112] (6+/10- of 16; p 0.7736)

## PPO-LSTM (secondary, 8 seeds)
- fill-up PPO-LSTM-W@1M - PPO-HOME (W onset): -12.866 [-16.227, -9.446] (0+/8- of 8; p 1.0000)
- past last winter PPO-LSTM-W@1M - PPO-HOME: -0.075 [-0.098, -0.050] (0+/8- of 8; p 1.0000)
- Bob - PPO-LSTM-W@1M onset (seeds 1-8): +42.609 [+37.204, +48.091] (8+/0- of 8; p 0.0000)

## Home phase
- gamma 0.97: {"n": 16, "reached": 0, "steps_mean": 10000000.0, "survival_mean": 0.37, "meanE_mean": 123.23579557624399}
- gamma 0.995: {"n": 16, "reached": 0, "steps_mean": 10000000.0, "survival_mean": 0.0575, "meanE_mean": 104.44549900646435}

## Means
- GRU-HOME-0.97: {"W onset": 126.098, "W past": 0.009}
- GRU-HOME-0.995: {"W onset": 113.134, "W past": 0.0}
- GRU-0.97-W@1M: {"W onset": 125.703, "W past": 0.013}
- GRU-0.995-W@1M: {"W onset": 110.985, "W past": 0.0}
- GRU-MEM-HURTS@1M: {"W onset": 126.805, "W past": 0.013}
- Bob (V2-23 ONE): {"W onset": 182.772, "W past": 0.453}
