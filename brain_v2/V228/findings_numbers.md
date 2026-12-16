# V2-28 analysis (frozen script)

**YES at D_short: False; YES at D_long: False**

- poison bites per 1,000, MEM - NOW, D_S: -0.153 [-0.454, +0.127] (10-/6+ of 16; p 0.1460)
- poison bites per 1,000, MEM - NOW, D_L: +0.173 [+0.013, +0.326] (4-/12+ of 16; p 0.9831)
- Holm: {'S': False, 'L': False}
- safe bites per 1,000, MEM - NOW, D_S: +0.164 [-0.052, +0.367] (5-/11+ of 16; p 0.0664); margin -2.334 -> ok
- safe bites per 1,000, MEM - NOW, D_L: +0.172 [-0.075, +0.401] (4-/12+ of 16; p 0.0845); margin -2.368 -> ok

## Secondaries
- poison bites per 1,000, MEM - SHUF, D_S: -0.144 [-0.381, +0.081] (8-/8+ of 16; p 0.1100)
- poison bites per 1,000, MEM - SHUF, D_L: -0.148 [-0.398, +0.123] (10-/6+ of 16; p 0.1327)
- home survival NOW-S - V2-27 HURT: +0.000 [-0.011, +0.011] (6-/5+ of 16; p 0.5454) no loss True
- home survival MEM-S - V2-27 HURT: -0.004 [-0.014, +0.006] (4-/2+ of 16; p 0.8048) no loss True
- home survival SHUF-S - V2-27 HURT: +0.000 [-0.008, +0.009] (5-/4+ of 16; p 0.5638) no loss True
- home survival NOW-L - V2-27 HURT: +0.001 [-0.009, +0.011] (3-/5+ of 16; p 0.4375) no loss True
- home survival MEM-L - V2-27 HURT: -0.005 [-0.015, +0.006] (7-/2+ of 16; p 0.8550) no loss True
- home survival SHUF-L - V2-27 HURT: +0.001 [-0.010, +0.013] (5-/5+ of 16; p 0.4551) no loss True

## Means per arm-delay

| arm | poison /1000 | safe /1000 | meals /1000 | survival | sick /1000 | hurt(poison) | hurt(safe) | home | pass-up after sick | pass-up both-safe |
|---|---|---|---|---|---|---|---|---|---|---|
| NOW-S | 11.64 | 11.67 | 60.61 | 0.994 | 11.58 | 0.002 | 0.011 | 0.990 | 0.522 | 0.558 |
| MEM-S | 11.48 | 11.84 | 61.10 | 0.990 | 11.43 | 0.422 | 0.142 | 0.986 | 0.513 | 0.542 |
| SHUF-S | 11.63 | 11.70 | 60.77 | 0.990 | 11.57 | 0.218 | 0.189 | 0.990 | 0.523 | 0.554 |
| NOW-L | 11.96 | 11.84 | 61.42 | 0.992 | 11.78 | 0.005 | 0.011 | 0.991 | 0.509 | 0.555 |
| MEM-L | 12.13 | 12.01 | 62.47 | 0.988 | 11.95 | 0.304 | 0.164 | 0.985 | 0.504 | 0.545 |
| SHUF-L | 12.28 | 12.05 | 62.92 | 0.988 | 12.12 | 0.206 | 0.193 | 0.991 | 0.491 | 0.534 |
