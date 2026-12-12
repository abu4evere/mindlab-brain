# V2-16 blind recompute (12 Dec 2026)

A fresh subagent that never opened `analyse_v216.py`, `output/analysis.*` or any findings file recomputed the key
numbers from the frozen plan and the raw files (V2-16's ANTIC and ANTIC-U; V2-15's FROZEN and FREE) with its own script
(`recompute_v216_blind.py`; bootstrap seed 20261212, 10,000 resamples). Every file had 50 lives.

| measure | frozen analysis | blind recompute | match |
|---|---|---|---|
| P1 ANTIC - FROZEN | +11.2 [+7.9, +14.4] (15+/1-) | +11.24 [+7.75, +14.51] (15/1) | yes |
| P2 ANTIC - ANTIC-U | -0.001 [-0.022, +0.020] | -0.0011 [-0.0213, +0.0201] | yes |
| P3 ANTIC - FROZEN | +0.056 [+0.034, +0.076] | +0.0562 [+0.0325, +0.0762] | yes |
| P4 ANTIC - FREE | -0.0 [-1.8, +1.8] | -0.0017 [-1.863, +1.808] | yes |
| AO / WO vs FROZEN | +10.9 / +9.9; AO - WO +0.9 | +10.88 / +9.94; +0.94 | yes |
| 1M - 750k | +1.3 [-0.9, +3.4] | +1.27 [-0.85, +3.53] | yes |
| home / A5s vs FROZEN | -0.068 / -0.160 | -0.0675 / -0.160 | yes |
| home / A5s vs FREE | -0.013 / -0.021 | -0.0125 / -0.0213 | yes |
| predictor weight on a, W / U | -6.25 / -5.24 | -6.247 / -5.238 | yes |
| h(a=1) - h(a=0), W / U | -0.0161 / -0.0146 | -0.01611 / -0.01459 | yes |
| h before winter - other | -0.0183 | -0.0183 | yes |
| lifespan vs FROZEN / FREE | +73 / +12 | +73.3 / +11.7 | yes |
| W means onsetE FROZEN / FREE / ANTIC | 153.8 / 165.0 / 165.0 (seed means) | 154.07 / 165.07 / 165.10 (all lives) | yes |

Every mean agrees (the plain means differ only in pooling: seed means vs all lives); intervals differ only in the last
digits (different bootstrap seeds). Verdicts agree: no YES (P1, P2, P4 fail; P3 passes); no anticipation by probes; the
no-loss gate fails vs FROZEN and holds vs FREE. **The findings are final.**
