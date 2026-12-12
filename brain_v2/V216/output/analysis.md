# V2-16 analysis (frozen script)

| arm (W) | energy at winter onset | alive past the last winter | lifespan |
|---|---|---|---|
| FROZEN | 153.8 | 0.049 | 1140 |
| FREE | 165.0 | 0.092 | 1201 |
| ANTIC | 165.0 | 0.105 | 1213 |

## Primaries (YES needs all four)
- P1 fill-up vs FROZEN (lower end > +10): +11.2 [+7.9, +14.4] (15+/1- of 16)
- P2 season signature vs ANTIC-U (> 0): -0.001 [-0.022, +0.020] (7+/9- of 16)
- P3 alive past the last winter vs FROZEN (> 0): +0.056 [+0.034, +0.076] (14+/2- of 16)
- P4 fill-up vs FREE (> 0): -0.0 [-1.8, +1.8] (9+/7- of 16)
- **YES: False**; inconclusive if no: False (+1.3 [-0.9, +3.4] (10+/6- of 16))

## Secondaries
- Probes: AO +10.9 [+7.6, +13.9] (15+/1- of 16); WO +9.9 [+6.8, +13.0] (15+/1- of 16); AO - WO +0.9 [-0.4, +2.5] (8+/8- of 16); anticipation by probes: False
- Predictor weight on a: W -6.25 [-6.43, -6.08] (0+/16- of 16); U -5.24 [-5.38, -5.08] (0+/16- of 16); W - U -1.01 [-1.30, -0.75] (0+/16- of 16)
- h(a=1) - h(a=0), calm: W -0.0161 [-0.0179, -0.0136] (0+/16- of 16); U -0.0146 [-0.0167, -0.0121] (0+/16- of 16)
- h before winter minus other times (W test lives): -0.0183 [-0.0187, -0.0179] (0+/16- of 16)
- vs FREE: P3 +0.013 [-0.011, +0.036] (9+/4- of 16); lifespan +12 [-31, +59] (7+/9- of 16)
- No loss vs FROZEN: home -0.068 [-0.086, -0.048] (1+/15- of 16); A5s -0.160 [-0.200, -0.120] (0+/16- of 16); R2 +0.000 [+0.000, +0.000] (0+/0- of 16); ok False
- No loss vs FREE: home -0.013 [-0.038, +0.011] (5+/8- of 16); A5s -0.021 [-0.074, +0.031] (7+/7- of 16)
- P1 curve vs FROZEN: snap250k +5.7 [+3.1, +8.4] (14+/2- of 16); snap500k +8.9 [+5.9, +11.9] (14+/2- of 16); snap750k +10.0 [+7.0, +13.0] (16+/0- of 16); 1M +11.2 [+7.9, +14.4] (15+/1- of 16)
- Signatures (means): {"ANTIC": 0.0093, "ANTIC-U": 0.0104}
