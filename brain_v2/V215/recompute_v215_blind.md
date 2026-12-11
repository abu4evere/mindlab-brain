# V2-15 blind recompute (11 Dec 2026)

A fresh subagent in the same session that never opened `analyse_v215.py`, `output/analysis.*` or any findings file
recomputed the key numbers from the frozen plan (`questions.md`) and the raw files (`output/test/*.jsonl`,
`output/tests/RMW_*.json`) with its own script (`recompute_v215_blind.py`; bootstrap seed 20261211, 10,000 resamples).
All 288 test files had exactly 50 lives.

| measure | frozen analysis | blind recompute | match |
|---|---|---|---|
| P1 LONG - FROZEN | -5.7 [-9.0, -2.3] (2+/14-) | -5.716 [-8.947, -2.319] (2/14) | yes |
| P1 FREE - FROZEN | +11.2 [+8.2, +14.3] (16+/0-) | +11.239 [+8.147, +14.302] (16/0) | yes |
| P1 RULE - FROZEN | +26.1 [+23.2, +29.0] | +26.087 [+23.118, +29.051] | yes |
| P2 LONG - LONG-U | -0.056 [-0.075, -0.038] | -0.0562 [-0.0757, -0.0369] | yes |
| P2 FREE - FREE-U | -0.005 [-0.022, +0.013] | -0.0046 [-0.0222, +0.0131] | yes |
| P3 LONG - FROZEN | -0.039 [-0.061, -0.018] | -0.0387 [-0.0625, -0.0175] | yes |
| P3 FREE - FROZEN | +0.044 [+0.017, +0.068] | +0.0438 [+0.0175, +0.0663] | yes |
| P3 RULE - FROZEN | +0.425 [+0.379, +0.474] | +0.4250 [+0.3787, +0.4725] | yes |
| AO FREE / LONG - FROZEN | +11.5 / -6.0 | +11.526 / -6.000 | yes |
| WO FREE / LONG - FROZEN | +11.4 / -4.5 | +11.448 / -4.514 | yes |
| LONG 1M - 750k | +2.8 [+1.1, +4.4] | +2.838 [+1.059, +4.465] | yes |
| home FREE / LONG - FROZEN | -0.055 / -0.017 | -0.0550 / -0.0175 | yes |
| A5s FREE / LONG - FROZEN | -0.139 / -0.070 | -0.1387 / -0.0700 | yes |
| R2 | +0.000 | 0.0000 (1.0 for every seed and arm) | yes |
| W means onsetE FROZEN / RULE / FREE / LONG | 154.1 / 180.0 / 165.1 / 148.1 | 154.069 / 179.976 / 165.074 / 148.143 | yes |

Every mean is identical; the intervals differ only in the last digits (a different bootstrap seed). The verdicts agree:
no YES for LONG or FREE; FREE's probes show no anticipation; both fail the no-loss gate; LONG's NO reads "inconclusive"
by the frozen curve rule. **The findings are final.**
