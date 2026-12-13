# V2-22 analysis (frozen script)

**PRIMARY: sated frontier-ward probability at B250, EDGE − RANDOM-FOOD: +0.0166 [-0.0210, +0.0524] (9+/7- of 16) -> not retained**

- Sensitivity (adjusted for phase-B exposure, slope +0.01494): +0.0166 [-0.0126, +0.0457] (10+/6- of 16)

## The ladder (EDGE − RANDOM-FOOD unless named)
| checkpoint | frontier pull | EDGE − HOME | RANDOM − HOME | blocked route | natural detour | cost 0.25 | cost 0.5 | cost 1.0 |
|---|---|---|---|---|---|---|---|---|
| A500 | -0.0358 [-0.0743, +0.0049] (3+/13- of 16) | -0.0018 [-0.0334, +0.0292] (7+/9- of 16) | +0.0340 [-0.0019, +0.0664] (13+/3- of 16) | -0.0235 [-0.0720, +0.0255] (7+/9- of 16) | -0.7138 [-0.7138, -0.7138] (0+/1- of 1) | -3.3013 [-12.5418, +5.7799] (8+/8- of 16) | -4.5849 [-14.0649, +4.8088] (7+/9- of 16) | -4.3397 [-13.8845, +5.6125] (6+/10- of 16) |
| B50 | -0.0226 [-0.0569, +0.0103] (6+/10- of 16) | +0.0014 [-0.0422, +0.0504] (6+/10- of 16) | +0.0240 [-0.0231, +0.0707] (10+/6- of 16) | -0.0183 [-0.0548, +0.0129] (7+/9- of 16) | +0.3775 [+0.3775, +0.3775] (1+/0- of 1) | -0.6039 [-9.3538, +11.8760] (6+/10- of 16) | -0.9392 [-12.1634, +14.6195] (6+/9- of 16) | -4.3968 [-13.5540, +6.5129] (6+/10- of 16) |
| B150 | -0.0091 [-0.0562, +0.0334] (9+/7- of 16) | -0.0448 [-0.0986, +0.0001] (7+/9- of 16) | -0.0357 [-0.0697, -0.0027] (6+/10- of 16) | -0.0051 [-0.0543, +0.0373] (10+/6- of 16) | n/a | +1.8362 [-6.8206, +11.4457] (9+/7- of 16) | +1.1485 [-7.6553, +10.6423] (9+/7- of 16) | -1.8941 [-10.1017, +6.6713] (7+/9- of 16) |
| B250 | +0.0166 [-0.0210, +0.0524] (9+/7- of 16) | -0.0361 [-0.1002, +0.0240] (7+/9- of 16) | -0.0527 [-0.1056, -0.0058] (3+/13- of 16) | -0.0083 [-0.0508, +0.0315] (8+/8- of 16) | -0.2581 [-0.3797, -0.1365] (0+/2- of 2) | +3.3293 [-3.4697, +9.7462] (9+/7- of 16) | +5.5420 [-1.7745, +13.2931] (9+/7- of 16) | +4.3338 [-4.1828, +14.0249] (9+/7- of 16) |

## Means per arm
- EDGE A500: frontier_ward 0.5215, blocked 0.6358, n_sated 76.7500, cost 0.25 41.0380, cost 0.5 40.5545, cost 1.0 40.9316
- EDGE B50: frontier_ward 0.5491, blocked 0.6686, n_sated 70.8750, cost 0.25 45.0564, cost 0.5 46.1748, cost 1.0 43.2959
- EDGE B150: frontier_ward 0.5125, blocked 0.6260, n_sated 83.6250, cost 0.25 38.1774, cost 0.5 37.6881, cost 1.0 37.0690
- EDGE B250: frontier_ward 0.5479, blocked 0.6497, n_sated 75.7500, cost 0.25 40.8700, cost 0.5 42.9174, cost 1.0 42.6199
- RANDOM-FOOD A500: frontier_ward 0.5573, blocked 0.6593, n_sated 66.7500, cost 0.25 44.3393, cost 0.5 45.1394, cost 1.0 45.2713
- RANDOM-FOOD B50: frontier_ward 0.5716, blocked 0.6868, n_sated 65.9375, cost 0.25 45.6603, cost 0.5 47.1139, cost 1.0 47.6927
- RANDOM-FOOD B150: frontier_ward 0.5217, blocked 0.6312, n_sated 80.5000, cost 0.25 36.3411, cost 0.5 36.5397, cost 1.0 38.9631
- RANDOM-FOOD B250: frontier_ward 0.5313, blocked 0.6580, n_sated 71.7500, cost 0.25 37.5407, cost 0.5 37.3754, cost 1.0 38.2861
- HOME A500: frontier_ward 0.5233, blocked 0.6242, n_sated 78.1875, cost 0.25 39.1180, cost 0.5 41.0896, cost 1.0 40.0762
- HOME B50: frontier_ward 0.5476, blocked 0.6565, n_sated 69.1875, cost 0.25 46.0340, cost 0.5 46.0383, cost 1.0 46.6098
- HOME B150: frontier_ward 0.5574, blocked 0.6602, n_sated 72.8750, cost 0.25 47.4794, cost 0.5 46.1377, cost 1.0 46.4811
- HOME B250: frontier_ward 0.5840, blocked 0.6674, n_sated 65.8125, cost 0.25 53.9308, cost 0.5 59.3738, cost 1.0 56.3953

## Reader (V2-21) and storage
- EDGE A500: c1 -0.1795, c2 +0.1609, c2_c0 +0.1499, c2_c1 +0.2232, need +0.0790, curious +0.9380, hshare +0.1711 | norms W0+ring 0.611, Wc 2.731, Ws 3.920
- EDGE B50: c1 -0.1708, c2 +0.1270, c2_c0 +0.1043, c2_c1 +0.1545, need +0.0747, curious +0.9382, hshare +0.1675 | norms W0+ring 0.606, Wc 2.733, Ws 3.918
- EDGE B150: c1 -0.1611, c2 +0.0884, c2_c0 +0.1334, c2_c1 +0.1191, need +0.0799, curious +0.9351, hshare +0.1635 | norms W0+ring 0.595, Wc 2.737, Ws 3.911
- EDGE B250: c1 -0.1227, c2 +0.1370, c2_c0 +0.1413, c2_c1 +0.1566, need +0.0745, curious +0.9391, hshare +0.1605 | norms W0+ring 0.587, Wc 2.742, Ws 3.905
- RANDOM-FOOD A500: c1 -0.1461, c2 +0.1227, c2_c0 +0.1432, c2_c1 +0.1360, need +0.0699, curious +0.9418, hshare +0.1744 | norms W0+ring 0.607, Wc 2.731, Ws 3.923
- RANDOM-FOOD B50: c1 -0.1382, c2 +0.1433, c2_c0 +0.1545, c2_c1 +0.1515, need +0.0731, curious +0.9379, hshare +0.1702 | norms W0+ring 0.610, Wc 2.733, Ws 3.920
- RANDOM-FOOD B150: c1 -0.1392, c2 +0.0568, c2_c0 +0.1145, c2_c1 +0.0855, need +0.0837, curious +0.9341, hshare +0.1646 | norms W0+ring 0.604, Wc 2.736, Ws 3.913
- RANDOM-FOOD B250: c1 -0.1197, c2 +0.1328, c2_c0 +0.1290, c2_c1 +0.1262, need +0.0767, curious +0.9430, hshare +0.1582 | norms W0+ring 0.593, Wc 2.741, Ws 3.906
- HOME A500: c1 -0.1502, c2 +0.0495, c2_c0 +0.1397, c2_c1 +0.0722, need +0.0810, curious +0.9344, hshare +0.1664 | norms W0+ring 0.598, Wc 2.733, Ws 3.927
- HOME B50: c1 -0.1263, c2 +0.0824, c2_c0 +0.1912, c2_c1 +0.1003, need +0.0751, curious +0.9399, hshare +0.1700 | norms W0+ring 0.604, Wc 2.735, Ws 3.922
- HOME B150: c1 -0.1224, c2 +0.1482, c2_c0 +0.1987, c2_c1 +0.1439, need +0.0808, curious +0.9384, hshare +0.1659 | norms W0+ring 0.602, Wc 2.738, Ws 3.915
- HOME B250: c1 -0.1482, c2 +0.0863, c2_c0 +0.1756, c2_c1 +0.0976, need +0.0762, curious +0.9461, hshare +0.1595 | norms W0+ring 0.592, Wc 2.744, Ws 3.908
- EDGE − RANDOM A500: C1 -0.0333 [-0.0713, +0.0030] (6+/10- of 16); C2 +0.0383 [-0.0728, +0.1464] (8+/8- of 16); W0+ring +0.0041 [-0.0080, +0.0163] (10+/6- of 16); Wc +0.0006 [-0.0009, +0.0022] (8+/8- of 16); Ws -0.0026 [-0.0050, -0.0003] (5+/11- of 16)
- EDGE − RANDOM B50: C1 -0.0325 [-0.0755, +0.0122] (5+/11- of 16); C2 -0.0163 [-0.1069, +0.0792] (6+/10- of 16); W0+ring -0.0040 [-0.0143, +0.0077] (4+/12- of 16); Wc +0.0002 [-0.0013, +0.0017] (8+/8- of 16); Ws -0.0018 [-0.0047, +0.0012] (7+/9- of 16)
- EDGE − RANDOM B150: C1 -0.0219 [-0.0475, +0.0013] (8+/8- of 16); C2 +0.0315 [-0.0403, +0.1030] (10+/6- of 16); W0+ring -0.0092 [-0.0231, +0.0052] (7+/9- of 16); Wc +0.0010 [-0.0007, +0.0030] (8+/8- of 16); Ws -0.0015 [-0.0047, +0.0021] (6+/10- of 16)
- EDGE − RANDOM B250: C1 -0.0031 [-0.0304, +0.0251] (8+/8- of 16); C2 +0.0042 [-0.0745, +0.0857] (8+/8- of 16); W0+ring -0.0058 [-0.0186, +0.0083] (6+/10- of 16); Wc +0.0010 [-0.0008, +0.0029] (7+/9- of 16); Ws -0.0013 [-0.0040, +0.0014] (6+/10- of 16)

## Training logs
- EDGE: seeds 16, meals_A 22051.5625, eaten_share_A 0.4558664160112251, spawn_stale_A 0.4045046303408737, meals_B 10074.125, exposure_B 83.75, exp_td_B 0.060535139040003544, machines ['User-PC', 'mindlab-1.us-east4-a.c.aiiab-515203.internal', 'mindlab-2']
- RANDOM-FOOD: seeds 16, meals_A 22932.6875, eaten_share_A 0.581928900553588, spawn_stale_A 0.19009572715232106, meals_B 10069.6875, exposure_B 83.625, exp_td_B 0.05787067193133302, machines ['User-PC', 'mindlab-1.us-east4-a.c.aiiab-515203.internal', 'mindlab-2']
- HOME: seeds 16, meals_A 19708.8125, eaten_share_A None, spawn_stale_A None, meals_B 9992.0, exposure_B 83.125, exp_td_B 0.05483752422360401, machines ['User-PC', 'mindlab-1.us-east4-a.c.aiiab-515203.internal', 'mindlab-2']
