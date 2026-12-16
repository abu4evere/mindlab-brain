# V2-28b analysis (frozen script)

**YES at D_short: False; YES at D_long: False**

- poison bites per 1,000, MEM - NOW, D_S: -0.356 [-1.248, +0.522] (9-/7+ of 16; p 0.2222)
- poison bites per 1,000, MEM - NOW, D_L: +0.336 [-0.405, +1.090] (8-/8+ of 16; p 0.8068)
- Holm: {'S': False, 'L': False}
- safe bites per 1,000, MEM - NOW, D_S: -0.132 [-0.543, +0.289] (10-/6+ of 16; p 0.7296); margin -2.430 -> ok
- safe bites per 1,000, MEM - NOW, D_L: -0.031 [-0.368, +0.313] (8-/8+ of 16; p 0.5853); margin -2.420 -> ok

## Secondaries
- poison bites per 1,000, MEM - SHUF, D_S: +0.318 [-0.399, +1.143] (9-/7+ of 16; p 0.7892)
- poison bites per 1,000, MEM - SHUF, D_L: +0.559 [-0.147, +1.323] (8-/8+ of 16; p 0.9342)
- home survival NOW-S - V2-27 HURT: -0.005 [-0.020, +0.008] (4-/4+ of 16; p 0.7547) no loss True
- home survival MEM-S - V2-27 HURT: -0.005 [-0.015, +0.005] (7-/5+ of 16; p 0.8567) no loss True
- home survival SHUF-S - V2-27 HURT: -0.004 [-0.014, +0.008] (6-/3+ of 16; p 0.7776) no loss True
- home survival NOW-L - V2-27 HURT: -0.004 [-0.014, +0.008] (7-/3+ of 16; p 0.7791) no loss True
- home survival MEM-L - V2-27 HURT: -0.014 [-0.028, +0.001] (9-/3+ of 16; p 0.9703) no loss True
- home survival SHUF-L - V2-27 HURT: -0.013 [-0.028, +0.001] (7-/3+ of 16; p 0.9561) no loss True

## Descriptive: poison bites per 1,000, V2-28b - V2-28, same arm and seed
- NOW-S: +0.374 [-0.275, +1.099] (9-/7+ of 16; p 0.8512)
- MEM-S: +0.171 [-0.488, +0.917] (9-/7+ of 16; p 0.6699)
- SHUF-S: -0.291 [-0.815, +0.259] (9-/7+ of 16; p 0.1442)
- NOW-L: +0.191 [-0.176, +0.552] (6-/10+ of 16; p 0.8499)
- MEM-L: +0.354 [-0.246, +1.009] (8-/8+ of 16; p 0.8606)
- SHUF-L: -0.354 [-0.749, +0.007] (11-/5+ of 16; p 0.0281)

## Means per arm-delay

| arm | poison /1000 | safe /1000 | meals /1000 | survival | sick /1000 | hurt(poison) | hurt(safe) | home | pass-up after sick | pass-up both-safe |
|---|---|---|---|---|---|---|---|---|---|---|
| NOW-S | 12.01 | 12.15 | 61.52 | 0.935 | 11.97 | 0.002 | 0.010 | 0.985 | 0.570 | 0.639 |
| MEM-S | 11.65 | 12.02 | 61.31 | 0.920 | 11.62 | 0.446 | 0.126 | 0.985 | 0.564 | 0.626 |
| SHUF-S | 11.34 | 11.75 | 59.99 | 0.942 | 11.30 | 0.218 | 0.170 | 0.986 | 0.577 | 0.646 |
| NOW-L | 12.15 | 12.10 | 62.17 | 0.899 | 12.00 | 0.004 | 0.012 | 0.986 | 0.556 | 0.644 |
| MEM-L | 12.48 | 12.07 | 63.03 | 0.896 | 12.32 | 0.318 | 0.156 | 0.976 | 0.554 | 0.639 |
| SHUF-L | 11.92 | 11.94 | 61.45 | 0.906 | 11.78 | 0.208 | 0.185 | 0.977 | 0.571 | 0.652 |
