# V2-17 gate (frozen rule; seeds 1-4, held-out pilot lives, memory frozen)

| seed | W late | W early | W calm | U late | meals above setpoint /1000: plain -> clamped | weight a / a~ (W) | weight a / a~ (U) |
|---|---|---|---|---|---|---|---|
| 1 | 0.0412 | 0.0073 | 0.0156 | 0.0049 | 14.90 -> 36.22 | -8.59 / +51.09 | -9.78 / -10.32 |
| 2 | 0.0296 | 0.0047 | 0.0140 | 0.0008 | 23.47 -> 36.74 | -6.89 / +48.32 | -9.24 / -11.09 |
| 3 | 0.0518 | 0.0129 | 0.0126 | 0.0005 | 10.05 -> 35.59 | -7.03 / +50.85 | -10.70 / -10.64 |
| 4 | 0.0346 | 0.0096 | 0.0167 | 0.0028 | 15.19 -> 35.80 | -7.33 / +47.11 | -9.62 / -10.00 |

- G1 prediction (late > early in W, and W late > U late, all seeds): **True**
- G2 behaviour (clamped h raises meals above the setpoint, all seeds): **True**
- G3 specificity (W calm < W late, all seeds): **True**
- **GATE: PASS: the main runs start**
