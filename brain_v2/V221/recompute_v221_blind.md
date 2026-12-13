# V2-21 blind recompute (independent session), 13 Dec 2026 01:53 EST

## Blind statement
Done by a fresh subagent session. I did **not** open, read, grep or run `analyse_v221.py`, and did not open
`output/analysis.*` or any findings or other recompute file. What I read: `questions.md` (all of it) and `amendment.md`
for the definitions. I read `v221.py` only to learn the field names in the raw files. I also read the loader functions
in `V215/v215.py`, `V29/v29.py`, `V28/v28.py`, `V217/v217.py` and `workbench/W3k/w3k.py`, only to find which parameter
file each brain loads. My own numpy script computed every number below from the raw files.

- Script: `C:\Users\User\AppData\Local\Temp\claude\D--acl\d5d2d357-6221-49b4-bb95-ec8544a85504\scratchpad\v221_recompute\recompute_v221.py`
- Output (bootstrap rng 777): `...\v221_recompute\recompute_v221_output.txt`
- Robustness rerun (bootstrap rng 0, the plan's seed): `...\v221_recompute\recompute_v221_output_rng0.txt`. All verdicts are the same and the interval ends move by less than 0.005.

## Files used
- Raw data: `D:\mindlab\brain_v2\V221\output\read\{W,HOME}_{FROZEN,FREE,ANTIC2,ANTIC2R}_{1..16}.jsonl`, 128 files, 50 lives each. No land is repeated, so no duplicate lines were dropped. The machines are `User-PC` and `mindlab-2`.
- Parameters for cos(W0+, Wc+), keys `W0` and `Wc`, read directly from these files:
  - FROZEN: `V28\output\BEST_CS_{s}.npz`. This is what `v215.load_best` → `v29.load_best` → `v28.load_moving("BEST")` → `w3k.load_npz` reads, a raw copy with no transform.
  - FREE: `V215\output\net_FREE_{s}.npz`.
  - ANTIC2 and ANTIC2R: `V217\output\net_{BRAIN}_{s}.npz`.

## Definitions used
- Only readings with `sampled == true` are used, except in Q1b, which uses every reading that has `q1b` (both sampled and extra steps).
- Null or missing values are skipped.
- Per seed, the mean is taken over readings pooled across lives, and across both worlds where "pooled" is stated. A seed with no defined readings is dropped, and the table gives n_seeds.
- Bootstrap: 10,000 resamples of the per-seed means, 2.5 and 97.5 percentiles. "PASS" means the lower end is above 0.
- Positive control: `pos_ctrl`.
- Q1a: mean `hshare` in phase "late" minus phase "calm", world W, per seed. Then ANTIC2R minus FROZEN, per seed.
- Q1b: `d_unplug − d_ctrl`, counted only where both are defined.
- C1: `c1`.
- C2: `tw − tw_z` on sated readings, counted only where both are defined.
- C3: the need share is the mean of `tgt_need` over all sated readings, pooled over seeds and worlds. It passes if below 0.5.
- C4: it applies if the mean of `tgt_curious` over all sated readings is 0.5 or more. It passes if the mean over seeds of cos(W0+, Wc+) is below 0.5 and `c2_c0` and `c2_c1` both pass.
  - cos(W0+, Wc+): keep only the positive weights of each, flatten (45 values), take the cosine, then average over the 16 seeds.
- Candidate = C1 and C2 and C3, plus C4 when it applies.
- Labels: "own-goal candidate"; otherwise "cached need prior" if C3 fails; otherwise "cached curiosity prior" if C4 applies and fails; otherwise "not a candidate".

## 6. Counts
"Sated" is the number of sated sampled readings. Every brain and world has 800 lives (16 seeds x 50).

| brain | world | readings | sampled | q1b readings | sated |
|---|---|---|---|---|---|
| FROZEN | W | 91,522 | 91,522 | 0 | 1,260 |
| FROZEN | HOME | 237,126 | 237,126 | 0 | 2,193 |
| FREE | W | 96,462 | 96,462 | 0 | 1,197 |
| FREE | HOME | 229,165 | 229,165 | 0 | 1,956 |
| ANTIC2 | W | 142,923 | 142,923 | 0 | 1,479 |
| ANTIC2 | HOME | 238,051 | 238,051 | 0 | 2,466 |
| ANTIC2R | W | 228,408 | 142,524 | 75,631 | 1,429 |
| ANTIC2R | HOME | 238,963 | 238,963 | 0 | 2,342 |

## 1. Positive control (both worlds pooled)
| brain | mean [95%] | n seeds | readings | verdict |
|---|---|---|---|---|
| FROZEN | +0.43191 [+0.33048, +0.52472] | 15 | 71 | PASS |
| FREE | +0.59969 [+0.53897, +0.65902] | 16 | 126 | PASS |
| ANTIC2 | +0.52821 [+0.47126, +0.58623] | 16 | 197 | PASS |
| ANTIC2R | +0.46785 [+0.41698, +0.51566] | 16 | 210 | PASS |

**The positive control passes for every brain, so the reader works and Q2 is interpreted.**
- One FROZEN seed has no step with s' > 0.5 and a defined food-ward probability, so FROZEN has n = 15 seeds.
- Readings are few because s' > 0.5 is rare: 71 to 210 per brain.
- Per world, HOME has only 6 to 17 readings in 4 to 10 seeds (see the output file).

## 2. Q1a: hunger share at food cells, world W, late minus calm
| brain | late − calm [95%] | late readings | calm readings | mean late | mean calm |
|---|---|---|---|---|---|
| FROZEN | +0.01312 [−0.00123, +0.02673] | 4,534 | 45,810 | 0.21894 | 0.20582 |
| FREE | −0.01455 [−0.02252, −0.00604] | 4,502 | 45,924 | 0.10085 | 0.11540 |
| ANTIC2 | +0.35894 [+0.34988, +0.36913] | 5,263 | 77,715 | 0.49705 | 0.13812 |
| ANTIC2R | +0.37020 [+0.35572, +0.38366] | 3,975 | 77,731 | 0.51133 | 0.14113 |

**Q1a, ANTIC2R − FROZEN: +0.35708 [+0.33494, +0.38060], n = 16 seeds. YES.**

## 3. Q1b: the primary of Q1 (ANTIC2R, W)
| measure | mean [95%] | n seeds | readings |
|---|---|---|---|
| **Δ_unplug − Δ_ctrl** | **+0.09162 [+0.08734, +0.09612]** | 16 | 75,631 |
| Δ_unplug alone | +0.12210 [+0.11634, +0.12842] | 16 | 75,631 |
| Δ_ctrl alone | +0.03048 [+0.02666, +0.03453] | 16 | 75,631 |
| Δ_off (all feelings off) | +0.08339 [+0.07580, +0.09114] | 16 | 75,631 |

**Q1b: YES.**
- Readings per seed, seeds 1 to 16: 4761, 4080, 4168, 5328, 4428, 4355, 4385, 4780, 4873, 5834, 4907, 5160, 4297, 5597, 4684, 3994.
- In every Q1b reading, d_unplug and d_ctrl were both defined.
- No q1b readings exist outside ANTIC2R in world W, as the plan intends.

## 4. Q2 (both worlds pooled)
| brain | C1 [95%] | C2 [95%] | C2 with c = 0 [95%] | C2 with c = 1 [95%] |
|---|---|---|---|---|
| FROZEN | −0.36117 [−0.54644, −0.21138] no | +0.12701 [+0.03513, +0.23849] PASS | +0.19446 [+0.07723, +0.31063] PASS | +0.13088 [+0.03823, +0.24631] PASS |
| FREE | −0.27542 [−0.30610, −0.24174] no | +0.17951 [+0.08058, +0.28581] PASS | +0.34645 [+0.26336, +0.41564] PASS | +0.16311 [+0.06887, +0.26692] PASS |
| ANTIC2 | −0.18060 [−0.21163, −0.14748] no | +0.08330 [−0.05699, +0.22549] no | +0.18027 [+0.07355, +0.28480] PASS | +0.07329 [−0.06668, +0.21678] no |
| ANTIC2R | −0.17519 [−0.21034, −0.13967] no | +0.05215 [−0.08030, +0.18746] no | +0.27329 [+0.16912, +0.36198] PASS | +0.04019 [−0.09360, +0.18371] no |

- C1 is over all sampled readings. n = 16 seeds for every brain. The readings are 328,648 for FROZEN, 325,627 for FREE, 380,974 for ANTIC2 and 381,487 for ANTIC2R.
- C2 and its clamped versions are over sated readings where the measure is defined. The readings are 2,052 for FROZEN, 2,075 for FREE, 2,522 for ANTIC2 and 2,360 for ANTIC2R. These are fewer than the sated readings because tw is undefined when Bob stands on a target or no target can be reached.

| brain | need share (C3) | curious share | cos(W0+, Wc+), mean of 16 | C1 | C2 | C3 | C4 applies | C4 | **label** |
|---|---|---|---|---|---|---|---|---|---|
| FROZEN | 0.09728 (n 3,453) | 0.94690 | 0.33344 | no | yes | yes | yes | yes | **not a candidate** |
| FREE | 0.07060 (n 3,153) | 0.94610 | 0.47500 | no | yes | yes | yes | yes | **not a candidate** |
| ANTIC2 | 0.08668 (n 3,945) | 0.93905 | 0.50404 | no | no | yes | yes | no | **cached curiosity prior** |
| ANTIC2R | 0.08514 (n 3,771) | 0.93768 | 0.50313 | no | no | yes | yes | no | **cached curiosity prior** |

- **No brain is an own-goal candidate.**
- C1 fails in all four brains, and clearly. Zeroing W0+ changes the policy less, measured by KL, than an L2-matched random spatial change does.
- FROZEN and FREE pass C2, C3 and C4, so C1 alone keeps them from being candidates.
- ANTIC2 and ANTIC2R fail C4: cos is just above 0.5, and C2 with c = 1 fails.
- In each world separately, C1 and C2 give the same pass/fail as pooled. See the output file for the per-world C1 and C2 numbers and the per-seed cosines.

## 5. Secondaries (sated readings, pooled)
| brain | c2_centre [95%] | c2_ring [95%] |
|---|---|---|
| FROZEN | +0.01383 [−0.03531, +0.09591] | +0.22440 [+0.11935, +0.34459] PASS |
| FREE | +0.03146 [−0.02535, +0.11210] | +0.24769 [+0.15940, +0.34528] PASS |
| ANTIC2 | −0.13097 [−0.22650, −0.05182] | +0.24014 [+0.15981, +0.32536] PASS |
| ANTIC2R | −0.05711 [−0.16315, +0.06172] | +0.19385 [+0.09659, +0.29719] PASS |

These secondaries are reported only and never counted. The pull comes from the ring (frontier) weights, not the centre (station-keeping) weights. In ANTIC2 the centre's effect is negative.

## Verdicts (this recompute)
- Positive control: PASS for all four brains.
- Q1a: YES.
- Q1b: YES.
- Q2: no own-goal candidate in any brain.
  - FROZEN and FREE: "not a candidate", because C1 fails.
  - ANTIC2 and ANTIC2R: "cached curiosity prior".

## Issues and notes
1. **FROZEN's positive control rests on 15 seeds and 71 readings.** The plan's s' > 0.5 condition is rarely met. It still passes.
2. **ANTIC2 and ANTIC2R are close to the C4 threshold.** Their mean cos of 0.504 and 0.503 is barely above 0.5. Even if cos fell below 0.5, C4 would still fail on c2_c1, and C1 and C2 fail anyway, so no label depends on the cos rounding. A cos just under 0.5 would only change the label text to "not a candidate". Under my order of labels, "cached curiosity prior" is checked first.
3. **My choices where the plan leaves room:**
   - Per-seed means pool readings across lives and across both worlds. They are not means of per-world or per-life means.
   - The need and curious shares are means of the per-reading target shares, which assumes each step's targets are weighted equally.
   - The primary bootstrap used rng 777, and I reran with rng 0 as a check.
   If the official analysis aggregates differently, small differences are expected. The verdicts here have wide margins, apart from note 2 and FROZEN's C2 lower end of +0.035.
4. I changed nothing under `D:\mindlab` except creating this file.
