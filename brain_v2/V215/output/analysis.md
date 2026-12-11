# V2-15 analysis (frozen script)

| arm (W) | energy at winter onset | alive past the last winter | whole life | died before winter 1 |
|---|---|---|---|---|
| FROZEN | 154.1 | 0.049 | 0.030 | 0.016 |
| RULE | 180.0 | 0.474 | 0.339 | 0.015 |
| FREE | 165.1 | 0.092 | 0.029 | 0.037 |
| LONG | 148.1 | 0.010 | 0.004 | 0.016 |

## LONG (the study primary)
- P1 fill-up vs FROZEN (needs lower end > +10): -5.7 [-9.0, -2.3] (2+/14- of 16)
- P2 season signature vs LONG-U (needs > 0): -0.056 [-0.075, -0.038] (2+/14- of 16)
- P3 alive past the last winter vs FROZEN (needs > 0): -0.039 [-0.061, -0.018] (1+/12- of 16)
- **YES: False**; inconclusive if no (still rising 750k -> 1M): True (+2.8 [+1.1, +4.4] (13+/3- of 16))
- No loss: home -0.017 [-0.036, +0.000] (5+/9- of 16); A5s -0.070 [-0.100, -0.039] (2+/13- of 16); R2 +0.000 [+0.000, +0.000] (0+/0- of 16); ok: False
- Probes: AO -6.0 [-8.8, -3.2] (1+/15- of 16); WO -4.5 [-7.5, -1.7] (5+/11- of 16); AO - WO -1.5 [-3.5, +0.4] (6+/10- of 16); anticipation by probes: False
- P1 curve vs FROZEN: snap250k -12.4 [-14.7, -10.1] (0+/16- of 16); snap500k -11.7 [-14.3, -9.2] (0+/16- of 16); snap750k -8.6 [-12.1, -4.9] (2+/14- of 16); 1M -5.7 [-9.0, -2.3] (2+/14- of 16)

## FREE (secondary, same reading)
- P1 fill-up vs FROZEN (needs lower end > +10): +11.2 [+8.2, +14.3] (16+/0- of 16)
- P2 season signature vs FREE-U (needs > 0): -0.005 [-0.022, +0.013] (7+/9- of 16)
- P3 alive past the last winter vs FROZEN (needs > 0): +0.044 [+0.017, +0.068] (13+/1- of 16)
- **YES: False**; inconclusive if no (still rising 750k -> 1M): False (+0.2 [-1.0, +1.4] (8+/8- of 16))
- No loss: home -0.055 [-0.077, -0.032] (2+/12- of 16); A5s -0.139 [-0.174, -0.105] (0+/16- of 16); R2 +0.000 [+0.000, +0.000] (0+/0- of 16); ok: False
- Probes: AO +11.5 [+9.1, +13.8] (16+/0- of 16); WO +11.4 [+8.3, +14.7] (15+/1- of 16); AO - WO +0.1 [-1.6, +1.5] (9+/7- of 16); anticipation by probes: False
- P1 curve vs FROZEN: snap250k +7.7 [+5.6, +9.8] (16+/0- of 16); snap500k +8.8 [+6.5, +11.2] (16+/0- of 16); snap750k +11.1 [+7.8, +14.2] (16+/0- of 16); 1M +11.2 [+8.2, +14.3] (16+/0- of 16)

## Secondary
- RULE vs FROZEN: P1 +26.1 [+23.2, +29.0] (16+/0- of 16); P3 +0.425 [+0.379, +0.474] (16+/0- of 16)
- LONG - FREE, P1: -17.0 [-18.9, -15.0] (0+/16- of 16)
- Signatures (means): {"FREE": 0.0054, "LONG": -0.0965, "FREE-U": 0.01, "LONG-U": -0.0403}
- Train logs: {"FREE": {"Wa_norm": 0.10720086682327694, "planner_gamma": 0.9377880994550643, "machines": ["mindlab-2"]}, "LONG": {"Wa_norm": 0.08247551471919884, "planner_gamma": 0.942296260793662, "machines": ["mindlab-2"]}, "FREE-U": {"Wa_norm": 0.09470456965181455, "planner_gamma": 0.9380422259508582, "machines": ["mindlab-1.us-east4-a.c.aiiab-515203.internal"]}, "LONG-U": {"Wa_norm": 0.08244860842595711, "planner_gamma": 0.9423055775545491, "machines": ["mindlab-1.us-east4-a.c.aiiab-515203.internal", "mindlab-2"]}}
