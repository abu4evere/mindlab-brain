# V2-28b analysis (frozen script)

**YES at D_short: False; YES at D_long: False**

- poison bites per 1,000, MEM - NOW, D_S: -0.465 [-1.200, +0.184] (8-/8+ of 16; p 0.0926)
- poison bites per 1,000, MEM - NOW, D_L: +0.193 [-0.705, +1.072] (8-/8+ of 16; p 0.6607)
- Holm: {'S': False, 'L': False}
- safe bites per 1,000, MEM - NOW, D_S: -0.170 [-0.515, +0.219] (10-/6+ of 16; p 0.8209); margin -2.439 -> ok
- safe bites per 1,000, MEM - NOW, D_L: -0.163 [-0.553, +0.225] (9-/7+ of 16; p 0.7951); margin -2.434 -> ok

## Secondaries
- poison bites per 1,000, MEM - SHUF, D_S: -0.030 [-0.629, +0.601] (10-/6+ of 16; p 0.4518)
- poison bites per 1,000, MEM - SHUF, D_L: +0.388 [-0.371, +1.206] (8-/8+ of 16; p 0.8312)
- home survival NOW-S - V2-27 HURT: -0.007 [-0.025, +0.008] (5-/3+ of 16; p 0.8252) no loss True
- home survival MEM-S - V2-27 HURT: -0.001 [-0.014, +0.013] (7-/5+ of 16; p 0.6130) no loss True
- home survival SHUF-S - V2-27 HURT: -0.006 [-0.018, +0.008] (9-/3+ of 16; p 0.8478) no loss True
- home survival NOW-L - V2-27 HURT: -0.001 [-0.015, +0.013] (6-/5+ of 16; p 0.6045) no loss True
- home survival MEM-L - V2-27 HURT: -0.015 [-0.029, -0.001] (9-/2+ of 16; p 0.9833) no loss True
- home survival SHUF-L - V2-27 HURT: -0.009 [-0.020, +0.003] (6-/3+ of 16; p 0.9562) no loss True

## Descriptive: poison bites per 1,000, V2-28b - V2-28, same arm and seed
- NOW-S: +0.259 [-0.437, +1.034] (9-/7+ of 16; p 0.7398)
- MEM-S: -0.053 [-0.552, +0.501] (10-/6+ of 16; p 0.4080)
- SHUF-S: -0.167 [-0.616, +0.273] (8-/8+ of 16; p 0.2257)
- NOW-L: +0.357 [-0.139, +0.919] (6-/10+ of 16; p 0.9155)
- MEM-L: +0.377 [-0.219, +1.030] (8-/8+ of 16; p 0.8795)
- SHUF-L: -0.159 [-0.608, +0.287] (9-/7+ of 16; p 0.2443)

## Means per arm-delay

| arm | poison /1000 | safe /1000 | meals /1000 | survival | sick /1000 | hurt(poison) | hurt(safe) | home | pass-up after sick | pass-up both-safe |
|---|---|---|---|---|---|---|---|---|---|---|
| NOW-S | 11.89 | 12.20 | 61.65 | 0.936 | 11.85 | 0.002 | 0.010 | 0.983 | 0.566 | 0.639 |
| MEM-S | 11.43 | 12.03 | 61.12 | 0.939 | 11.39 | 0.444 | 0.126 | 0.989 | 0.565 | 0.631 |
| SHUF-S | 11.46 | 11.73 | 60.40 | 0.939 | 11.42 | 0.219 | 0.174 | 0.984 | 0.573 | 0.642 |
| NOW-L | 12.31 | 12.17 | 62.57 | 0.905 | 12.19 | 0.005 | 0.012 | 0.989 | 0.553 | 0.638 |
| MEM-L | 12.51 | 12.01 | 62.96 | 0.897 | 12.34 | 0.319 | 0.157 | 0.975 | 0.556 | 0.639 |
| SHUF-L | 12.12 | 12.04 | 62.14 | 0.909 | 11.97 | 0.208 | 0.188 | 0.981 | 0.558 | 0.643 |
