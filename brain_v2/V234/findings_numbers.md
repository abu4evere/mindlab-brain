# V2-34 analysis (frozen script)

**Primary: CLEAN's fresh-land survival 0.768 (95% interval [0.715, 0.821]) -> WEAKER BUT USED**

Learning checks (must be above 0):
- CLEAN - RANDOM: +0.768 [+0.715, +0.821]
- CLEAN - CLEAN_SHUF: +0.768 [+0.715, +0.821]

Contrasts (paired by seed, fresh lands):
- CLEAN - EYE (the price, eye fixed): -0.073 [-0.142, -0.008]
- CLEAN - OLD: -0.210 [-0.261, -0.158]
- parent's part (NOREFLEX - CLEAN): -0.225 [-0.334, -0.119]
- reflexes' part (NOPARENT - CLEAN): +0.202 [+0.149, +0.256]
- interaction (BOTH - NOPARENT - NOREFLEX + CLEAN): +0.059 [-0.075, +0.188]
- BOTH - EYE (colour memory + nursery): -0.036 [-0.104, +0.024]
- BOTH_HARD - EYE (colour memory alone): -0.040 [-0.111, +0.020]
- BOTH - BOTH_HARD (the nursery, with parent and reflexes): +0.004 [-0.087, +0.086]
- CLEAN - CLEAN_HARD (the nursery, clean): -0.051 [-0.117, +0.023]
- EYE reflexes off - on: -0.191 [-0.234, -0.149]
- BOTH reflexes off - on: -0.204 [-0.253, -0.156]
- NOPARENT reflexes off - on: -0.161 [-0.205, -0.122]
- CLEAN kept - final: +0.007 [-0.058, +0.090]

| brain, lands | survival | life | meals /1,000 | starved | never shelter | first shelter | first meal | cells seen |
|---|---|---|---|---|---|---|---|---|
| CLEAN_CS fresh | 0.768 | 2505 | 42.1 | 0.232 | 0.214 | 217 | 39 | 200.7 |
| CLEAN_CS test | 0.751 | 2457 | 42.6 | 0.249 | 0.300 | 217 | 37 | 198.6 |
| RANDOM fresh | 0.000 | 185 | 15.9 | 1.000 | 0.739 | 50 | 20 | 124.3 |
| RANDOM test | 0.000 | 181 | 15.9 | 1.000 | 0.799 | 52 | 17 | 120.2 |
| CLEAN_SHUF_CS fresh | 0.000 | 171 | 6.9 | 1.000 | 0.848 | 29 | 16 | 93.1 |
| CLEAN_SHUF_CS test | 0.000 | 174 | 7.7 | 1.000 | 0.890 | 27 | 16 | 97.2 |
| EYE_CS fresh | 0.840 | 2723 | 33.5 | 0.160 | 0.009 | 83 | 11 | 210.5 |
| EYE_CS test | 0.840 | 2747 | 33.4 | 0.160 | 0.016 | 85 | 17 | 210.8 |
| OLD_CS fresh | 0.977 | 2944 | 37.4 | 0.022 | 0.020 | 77 | 18 | 221.2 |
| OLD_CS test | 0.974 | 2934 | 37.8 | 0.026 | 0.022 | 80 | 18 | 220.8 |
| BOTH_CS fresh | 0.804 | 2656 | 33.4 | 0.196 | 0.020 | 88 | 12 | 207.7 |
| BOTH_CS test | 0.825 | 2695 | 33.5 | 0.175 | 0.023 | 93 | 13 | 208.1 |
| NOPARENT_CS fresh | 0.970 | 2924 | 37.8 | 0.030 | 0.013 | 95 | 24 | 211.2 |
| NOPARENT_CS test | 0.982 | 2962 | 37.8 | 0.018 | 0.007 | 98 | 21 | 210.7 |
| NOREFLEX_CS fresh | 0.542 | 1958 | 37.7 | 0.458 | 0.306 | 92 | 12 | 190.4 |
| NOREFLEX_CS test | 0.483 | 1821 | 38.3 | 0.517 | 0.413 | 128 | 8 | 183.8 |
| CLEAN-HARD_CS fresh | 0.819 | 2567 | 39.4 | 0.181 | 0.171 | 165 | 29 | 201.6 |
| CLEAN-HARD_CS test | 0.802 | 2561 | 40.2 | 0.198 | 0.234 | 178 | 31 | 203.3 |
| BOTH-HARD_CS fresh | 0.800 | 2681 | 33.6 | 0.200 | 0.009 | 93 | 12 | 210.2 |
| BOTH-HARD_CS test | 0.844 | 2751 | 33.5 | 0.156 | 0.010 | 93 | 16 | 210.7 |
| EYE_NOREFLEX_CS fresh | 0.649 | 2238 | 34.1 | 0.351 | 0.134 | 81 | 10 | 204.1 |
| EYE_NOREFLEX_CS test | 0.578 | 2067 | 34.3 | 0.422 | 0.213 | 82 | 14 | 203.2 |
| BOTH_NOREFLEX_CS fresh | 0.600 | 2064 | 34.0 | 0.400 | 0.181 | 89 | 11 | 201.2 |
| BOTH_NOREFLEX_CS test | 0.549 | 1944 | 34.3 | 0.451 | 0.241 | 90 | 10 | 200.1 |
| NOPARENT_NOREFLEX_CS fresh | 0.809 | 2571 | 38.3 | 0.191 | 0.111 | 121 | 21 | 207.5 |
| NOPARENT_NOREFLEX_CS test | 0.756 | 2490 | 38.6 | 0.244 | 0.138 | 141 | 20 | 207.4 |
| CLEAN_final fresh | 0.760 | 2456 | 41.4 | 0.240 | 0.229 | 202 | 41 | 196.1 |
| CLEAN_final test | 0.756 | 2467 | 42.0 | 0.244 | 0.287 | 256 | 37 | 196.9 |
| BOTH_final fresh | 0.745 | 2575 | 33.0 | 0.255 | 0.013 | 95 | 14 | 207.0 |
| BOTH_final test | 0.799 | 2660 | 33.1 | 0.201 | 0.024 | 98 | 16 | 207.7 |
| NOPARENT_final fresh | 0.960 | 2899 | 36.9 | 0.040 | 0.009 | 95 | 25 | 210.4 |
| NOPARENT_final test | 0.973 | 2935 | 36.8 | 0.028 | 0.005 | 99 | 23 | 209.6 |
| NOREFLEX_final fresh | 0.479 | 1789 | 37.2 | 0.521 | 0.380 | 84 | 13 | 185.0 |
| NOREFLEX_final test | 0.422 | 1699 | 38.7 | 0.578 | 0.474 | 107 | 11 | 181.4 |
| CLEAN-HARD_final fresh | 0.766 | 2423 | 38.9 | 0.234 | 0.215 | 175 | 40 | 199.4 |
| CLEAN-HARD_final test | 0.714 | 2290 | 39.6 | 0.286 | 0.290 | 186 | 36 | 198.2 |
| BOTH-HARD_final fresh | 0.758 | 2590 | 33.2 | 0.243 | 0.023 | 95 | 13 | 207.1 |
| BOTH-HARD_final test | 0.801 | 2683 | 33.2 | 0.199 | 0.023 | 97 | 11 | 208.5 |
