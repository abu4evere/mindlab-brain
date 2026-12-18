# V2-30f analysis (frozen script)

## Delay S (14): **NO**

- PRIMARY safe food per 1,000 (pooled), TRUSTX - WARYX: +0.660 [+0.132, +1.210] (11+/5-); sign-flip p 0.01894; Holm True
- learned window w (TRUSTX): mean 15.0; per seed [15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15]
- practical size (share of WARYX's deficit vs HAZ-MIX recovered): 0.119
- guard 1 survival TRUSTX-WARYX: -0.0000 (one-sided 95%: [-0.0250, +0.0250])
- guard 2 poison TRUSTX-1.25 WARYX: -0.2745 (one-sided 95%: [-0.3639, -0.1844])
- guard 2 bad TRUSTX-1.25 WARYX: -0.4079 (one-sided 95%: [-0.5332, -0.2832])
- guard 3 survival TRUST-WARY: -0.0038 (one-sided 95%: [-0.0213, +0.0150])
- guard 3 poison TRUST-1.25 WARY: -0.3895 (one-sided 95%: [-0.5059, -0.2720])
- guard 4 safe taken TRUSTX-WARYX: +0.0309 (one-sided 95%: [+0.0157, +0.0466])
- guard 6 low share TRUSTX-1.25 WARYX: -0.0010 (one-sided 95%: [-0.0016, -0.0004])
- guard 6 starvation deaths TRUSTX-WARYX: +0.1250 (one-sided 95%: [-0.2500, +0.5000])
- guards ok: {'1': True, '2': True, '3': True, '4': True, '5': False, '6': True}

| brain | survival | safe | poison | bad | meals | safe taken | low share | starvation | home |
|---|---|---|---|---|---|---|---|---|---|
| TRUSTX | 0.719 | 7.06 | 0.99 | 1.20 | 49.04 | 0.187 | 0.004 | 0.38 | 0.971 |
| WARYX | 0.719 | 6.40 | 1.01 | 1.29 | 48.25 | 0.156 | 0.004 | 0.25 | 0.974 |
| TRUST | 0.920 | 10.04 | 1.51 | 0.00 | 51.45 | 0.312 | 0.004 | 0.75 | 0.980 |
| WARY | 0.924 | 9.70 | 1.52 | 0.00 | 50.72 | 0.292 | 0.003 | 0.94 | 0.983 |
| HAZX | 0.490 | 11.93 | 7.94 | 9.50 | 67.01 | 0.352 | 0.000 | 1.38 | 0.960 |

## Delay L (42): **NO**

- PRIMARY safe food per 1,000 (pooled), TRUSTX - WARYX: +0.135 [-0.579, +0.854] (8+/8-); sign-flip p 0.36195; Holm False
- learned window w (TRUSTX): mean 43.0; per seed [43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43]
- practical size (share of WARYX's deficit vs HAZ-MIX recovered): 0.026
- guard 1 survival TRUSTX-WARYX: +0.0400 (one-sided 95%: [+0.0050, +0.0775])
- guard 2 poison TRUSTX-1.25 WARYX: -0.3251 (one-sided 95%: [-0.4582, -0.2040])
- guard 2 bad TRUSTX-1.25 WARYX: -0.4538 (one-sided 95%: [-0.6588, -0.2611])
- guard 3 survival TRUST-WARY: -0.0113 (one-sided 95%: [-0.0313, +0.0087])
- guard 3 poison TRUST-1.25 WARY: -0.3151 (one-sided 95%: [-0.4377, -0.1971])
- guard 4 safe taken TRUSTX-WARYX: +0.0048 (one-sided 95%: [-0.0144, +0.0246])
- guard 6 low share TRUSTX-1.25 WARYX: -0.0011 (one-sided 95%: [-0.0019, -0.0003])
- guard 6 starvation deaths TRUSTX-WARYX: +0.0625 (one-sided 95%: [-0.2500, +0.4375])
- guards ok: {'1': True, '2': True, '3': False, '4': False, '5': False, '6': True}

| brain | survival | safe | poison | bad | meals | safe taken | low share | starvation | home |
|---|---|---|---|---|---|---|---|---|---|
| TRUSTX | 0.724 | 6.88 | 0.95 | 1.12 | 48.77 | 0.170 | 0.004 | 0.31 | 0.964 |
| WARYX | 0.684 | 6.74 | 1.02 | 1.26 | 48.54 | 0.165 | 0.004 | 0.25 | 0.974 |
| TRUST | 0.921 | 9.99 | 1.53 | 0.00 | 51.05 | 0.305 | 0.004 | 0.75 | 0.991 |
| WARY | 0.932 | 9.71 | 1.48 | 0.00 | 50.57 | 0.295 | 0.003 | 0.50 | 0.986 |
| HAZX | 0.343 | 11.98 | 9.45 | 10.79 | 69.75 | 0.346 | 0.000 | 1.31 | 0.971 |

Reuse check (reruns = reused WARY brains): {'WARYX-S_1': True, 'WARYX-S_2': True, 'WARYX-L_1': True, 'WARYX-L_2': True, 'WARY-S_1': True, 'WARY-S_2': True, 'WARY-L_1': True, 'WARY-L_2': True}
