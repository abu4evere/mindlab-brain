# V2-31 analysis (frozen script)

## Delay 14: avoid **YES**, trust **NO**

- gate (WATCH lives with a seen poison taste and its cry before Bob's first sickness): 0.586
- P1 WATCH - NOWATCH: -0.485 [-0.573, -0.395] (0+/16-); sign-flip p 0.00002; Holm True
- P2 WATCH - NOWATCH: +0.008 [-0.408, +0.403] (7+/9-); sign-flip p 0.48473; Holm False
- sham P1 WATCH-SHAM: -0.6262 (one-sided 95%: [-0.7262, -0.5263])
- 1 survival WATCH-NOWATCH: +0.0150 (one-sided 95%: [+0.0012, +0.0287])
- 2 poison WATCH-1.25 NOWATCH: -0.7004 (one-sided 95%: [-0.8470, -0.5604])
- 3 meals WATCH-NOWATCH: -0.7748 (one-sided 95%: [-1.6438, +0.1197])
- guards ok: {'sham': True, '1': True, '2': True, '3': True} (meals line -5.072)
- P2 WATCH-SHAM: -0.4965
- safe WATCH-HARM: -0.0785
- safe taken at n_c=0, m_c>=1 (WATCH, pooled): 0.11904029529375577
- safe taken at n_c=0 (WATCH / NOWATCH): [0.20745949659142063, 0.17047241568604954]
- poison taken, harm only watched (WATCH, pooled): 0.001225860322987546
- pi: {"WATCH": 0.198052551616275, "SHAM": 0.28294883393875314, "HARM": 0.1885803095581458, "NOWATCH": 0.23272129579128475}

| brain | P1 | safe | survival | poison | meals | safe taken | early poison | first sick (median) | gate | tastes | home |
|---|---|---|---|---|---|---|---|---|---|---|---|
| WATCH | 1.442 | 9.71 | 0.939 | 1.20 | 49.94 | 0.285 | 1.939 | 72 | 0.586 | 125.1 | 0.986 |
| NOWATCH | 1.927 | 9.70 | 0.924 | 1.52 | 50.72 | 0.292 | 2.085 | 119 | 0.663 | 121.2 | 0.983 |
| SHAM | 2.069 | 10.20 | 0.846 | 1.90 | 51.05 | 0.313 | 1.796 | 167 | 0.745 | 112.6 | 0.953 |
| HARM | 1.526 | 9.79 | 0.934 | 1.23 | 50.21 | 0.290 | 2.062 | 71 | 0.552 | 123.3 | 0.990 |

## Delay 42: avoid **YES**, trust **NO**

- gate (WATCH lives with a seen poison taste and its cry before Bob's first sickness): 0.608
- P1 WATCH - NOWATCH: -0.410 [-0.506, -0.318] (0+/16-); sign-flip p 0.00002; Holm True
- P2 WATCH - NOWATCH: -0.070 [-0.367, +0.246] (6+/10-); sign-flip p 0.66467; Holm False
- sham P1 WATCH-SHAM: -0.5975 (one-sided 95%: [-0.7000, -0.4963])
- 1 survival WATCH-NOWATCH: +0.0050 (one-sided 95%: [-0.0100, +0.0200])
- 2 poison WATCH-1.25 NOWATCH: -0.5351 (one-sided 95%: [-0.6545, -0.4147])
- 3 meals WATCH-NOWATCH: -0.6841 (one-sided 95%: [-1.2958, -0.0399])
- guards ok: {'sham': True, '1': True, '2': True, '3': True} (meals line -5.057)
- P2 WATCH-SHAM: -0.3229
- safe WATCH-HARM: -0.008
- safe taken at n_c=0, m_c>=1 (WATCH, pooled): 0.12043736935198585
- safe taken at n_c=0 (WATCH / NOWATCH): [0.20980446675978373, 0.16500193543527017]
- poison taken, harm only watched (WATCH, pooled): 0.0013877094509227232
- pi: {"WATCH": 0.19925809247584256, "SHAM": 0.2883146883744906, "HARM": 0.20223870509775604, "NOWATCH": 0.23782775973847586}

| brain | P1 | safe | survival | poison | meals | safe taken | early poison | first sick (median) | gate | tastes | home |
|---|---|---|---|---|---|---|---|---|---|---|---|
| WATCH | 1.515 | 9.64 | 0.938 | 1.31 | 49.88 | 0.286 | 2.150 | 102 | 0.608 | 124.3 | 0.994 |
| NOWATCH | 1.925 | 9.71 | 0.932 | 1.48 | 50.57 | 0.295 | 2.058 | 143 | 0.655 | 121.3 | 0.986 |
| SHAM | 2.113 | 9.96 | 0.867 | 1.74 | 50.31 | 0.295 | 1.651 | 218 | 0.752 | 117.6 | 0.945 |
| HARM | 1.566 | 9.65 | 0.915 | 1.36 | 50.57 | 0.287 | 2.190 | 98 | 0.540 | 120.5 | 0.985 |

Reuse check (reruns = V2-30d's WARY brains): {'WARY-S_1': True, 'WARY-S_2': True, 'WARY-L_1': True, 'WARY-L_2': True}
