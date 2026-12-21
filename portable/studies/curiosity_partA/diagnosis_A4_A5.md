# Read-only Diagnosis of Part A (A4 & A5) from Saved Data

**Source:** [`partA_all.json`](file:///D:/mindlab/portable/output/curiosity_v1_1_partA/partA_all.json) via [`diagnose_A4_A5.py`](file:///D:/mindlab/portable/studies/curiosity_partA/diagnose_A4_A5.py).
**Scope:** Strictly read-only on saved Part A outputs; no code, thresholds, or frozen findings were modified.

---

## 1. What drove A4's late bonus (`0.305 -> 0.806` on mastered switches)?

**Short answer:** Ongoing **lamp-prediction improvement** inside visits `161–200` (not blind-predictor worsening and not `dneeds`), amplified on reshuffled lives `1–4` by cross-life `LearningProgress` carry-over.

1. **The action head itself was still improving steeply into `W_late` (`161–200`):**
   - On the `18` qualifying mastered switches (`lp_early > 0`, `13` seeds, mean total visits `681.1`):
     - `e_action_lamps`: `0.1709` (`1–20`) -> `0.0791` (`41–120`) -> `0.0278` (`161–180`) -> `0.0245` (`181–200`) — a **67% drop** from `W_early` to `W_late`.
     - `lp_sig`: `0.1150` (`1–20`) -> `0.3254` (`41–120`) -> `0.7962` (`161–180`) -> `1.0241` (`181–200`).
   - Across all `124` `V >= 200` switches:
     - Switches with a large early-to-late error drop (`e_early - e_late >= 0.03`, `n = 49`): `e_lamps` fell `0.0938 -> 0.0407` and `lp_sig` **rose** `0.1374 -> 0.4271`.
     - Switches that had already flattened (`e_early - e_late < 0.03`, `n = 75`): `e_lamps` stayed flat (`0.0685 -> 0.0708`) and `lp_sig` **dropped 6x** (`0.1868 -> 0.0317`).
     - Correlations across the `124` switches: `corr(e_early - e_late, lp_late) = +0.3063`, `corr(e_early - e_late, lp_late - lp_early) = +0.3542`, `corr(e_late, lp_late) = -0.3193`.
2. **Not blind-head worsening:**
   - On those exact `48` mastered switches (`18` with `lp_early > 0`), A5 `e_blind_lamps` stayed flat/slightly fell from `step 500` to `2900` (`0.1138 -> 0.1116` on `M48`; `0.1226 -> 0.1220` on `M18`), and `corr(e_blind_late - e_blind_early, lp_late) = -0.0548`.
3. **Not `dneeds`:**
   - On late switch probes, `e_act_dneeds = 0.00344` vs `e_act_lamps = 0.0790` (`explained_full = 0.2776` vs `explained_lamps = 0.2803`).
4. **Secondary factor — cross-life carry-over on reshuffled lives:**
   - On **Life 0** (`n = 23` `V >= 200` switches), `lp_init = 0.0000` (cold keys need `40` visits) and `lp_sig` fell overall (`0.3841 -> 0.1172`).
   - On **Lives 1–4** (`n = 101`), `LearningProgress` keeps its `(region, button)` history across reshuffles, so `lp_init = 0.1090` and `lp_sig` shifts later (`0.3688 -> 1.0915` on the `13` mastered switches in lives `1–4`).
5. **Honest gap in saved data:** `partA_all.json` did not save per-visit `e_blind` on natural visits, per-visit `region` IDs, or switch windows past visit `200` (`201..700+`). At the life level (`n = 67` lives `>= 1000` steps), `lp_quarters` peaked in Q2 and fell slightly: `Q1 = 0.2019`, `Q2 = 0.2230`, `Q3 = 0.1972`, `Q4 = 0.1818`.

---

## 2. Why A5 landed at `0.0794` (vs `< 0.05`) & A4-vs-A5 Comparison

**Short answer:** Your generalization hypothesis is **confirmed**. Bob predicts familiar switch states well (`<= 0.047`) but loses accuracy on less-visited states (`0.064–0.080`), non-enabling switches (`0.100`), and under-visited switches (`0.149`).

1. **Same `48` A4-mastered switches (`A4 e_late = 0.0296` vs `A5 = 0.0534–0.0763`):**
   - On the exact same `48` switches where natural visits in `161–200` achieved `0.0296`, copied-world A5 probes stayed ~`1.8x–2.6x` higher (`0.0763` at `1000–1400`, `0.0689` at `1500–1900`, `0.0582` at `2000–2400`, `0.0534` at `2500–2900`).
2. **Direct proof — familiar vs unfamiliar state split on enabling switches (`step >= 1000`):**
   - When `enabling_lamp_on == False` (familiar state where Bob normally presses the enabling switch):
     - `Mastered48` enabling switches: `e_action_lamps = 0.0470` (`< 0.05`!)
     - All enabling switches: `e_action_lamps = 0.0521`
   - When `enabling_lamp_on == True` (unfamiliar state where Bob normally presses `feeder` instead):
     - `Mastered48` enabling switches: `e_action_lamps = 0.0639` (+36% higher)
     - All enabling switches: `e_action_lamps = 0.0795` (+53% higher)
3. **Enabling vs non-enabling switches & visit counts (`step >= 1000`):**
   - `enabling_switch` (`n = 79`, `mean_V = 666.8`): `e_action_lamps = 0.0641` (reaching `0.0543` at `step 2500–2900`).
   - `other_switch` (`n = 55`, `mean_V = 542.8`): `e_action_lamps = 0.1003` (reaching `0.0814` at `step 2500–2900`).
   - `50 <= V < 200` (`n = 9`): `e_action_lamps = 0.1487`; `V < 50` (`n = 2`): `0.0844`.
4. **Still improving past `step 1000`:** Across all switches, A5 `e_action_lamps` falls steadily from `0.0986` (`1000–1400`) to `0.0840` (`1500–1900`) to `0.0713` (`2000–2400`) to `0.0653` (`2500–2900`).
