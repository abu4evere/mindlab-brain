# Fixing four broken pieces: fair swap, real small memory, and a cleaner recipe (v17, 29 Dec 2026)

**Status: done and counted twice (30 Dec 2026); see the end. Plan, lines, and guesses above were never changed.**

## Why
Reading the code of v1 to v16 turned up four real problems:
1. **`swap` was broken on `self` and `blind` eyes.** In `rivals.py` (line 129), `swap` only takes an old net off the shelf when `score[best] >= 0.7` (70 of 100 right on the last 40 moments). On CIFAR, `self` tops out near 59 and `blind` near 50, so a stored net can almost never reach 70. On `blind` in v6, `swap` saw 52.9 signs and kept 53.0 nets—it almost never swapped back once. Even on `named` eyes (ceiling ~78), a 0.70 threshold on 40 samples rejects a matching old net by noise alone. So "one net is as good as a net per situation" was not fairly tested on CIFAR.
2. **Small memory (`catch1k`, v3 to v5) was not an even sample.** In `rivals.py` (line 161), whenever `n > 1000`, it dropped 2 random moments out of 1,002 at every step. That gives exponential decay: after 5,000 steps an old world has less than 1% of its moments left. So `catch1k` turned into a noisy recency buffer.
3. **`long` misses changes at 3+ worlds and poisons new worlds.** Requiring `>50%` of *all* old days to flip is mathematically impossible when entering a new 4th world, and breaks at 4 equal worlds. And when a sign fires, the unfinished 100-moment day (plus `fits[-1] |= ...`) can hold up to 99 wrong old-world moments during the 300 extra lessons.
4. **Unmatched old days (`cnt < 4`) defaulted to "fits"**, and scanning all stored moments every 10 steps made INSECTS 24 times slower (340 s vs 14 s).

## Prior work (search summaries and `PRIOR_WORK.md`; none of the parts are claimed as new)
- **Reservoir sampling for continual experience replay:** Vitter 1985; Isele & Cosgun 2018 (arXiv 1802.10269); Chaudhry et al. 2019, *On Tiny Episodic Memories in Continual Learning* (arXiv 1902.10486, search summary: experience replay with reservoir sampling).
- **Drift detection & active-window / multi-model switching:** Gama et al. 2004 (DDM), Bifet & Gavaldà 2007 (ADWIN, search summary), Gonçalves & Barros 2013 (RCD), Alegre et al. 2021 (MBCD), Bach & Maloof 2008 (Paired Learners).
- None of the parts are new. This step repairs our own bugs and tests whether fixing them changes our earlier conclusions or fixes `long`'s known weak spots.

## The three pieces tested (`portable/studies/outside/clean_v17.py`)
1. **Piece 1 — Fair `swap` (`swapfair`, `swapfair_long`):** Same signs and memory as `long`, except at a sign we compare the best shelved net `score[best]` against the **current net's** score `cur` on the last 40 moments: reload `best` if `score[best] >= cur + margin` (no hardcoded `0.7`). Practice picks `margin` in `(0.00, 0.05, 0.10)` **in favour of `swapfair_long`** (best mean whole-time accuracy across all 3 eye types and both worlds). We also record reload counts (`reloads`) so we verify swaps actually happen.
2. **Piece 2 — Real reservoir sampling (`res1k`, `allres1k`):** Capacity `1,000` moments total (`900` uniform reservoir over finished days plus up to `100` intact moments of the current open day; `2,000` total = `1,900 + 100` on INSECTS). Each finished moment at global closed count `closed_seen` enters the reservoir with probability `res_room / (closed_seen + 1)` (when full, evict one uniform random slot and append at the end so `md` stays sorted; same thin-day merging rule as `catch1k`). Directly compared against old `catch1k` (exponential decay) and `allres1k` (even replay over the same reservoir buffer + same extra lessons).
3. **Piece 3 — Three clean fixes to `long` (`active`, `cut`, `soft`) + fast bounded version (`res2k`):**
   - `active`: Fix the 3+ world change detector: fire when `len(old) >= 5`, cooldown of `20` steps (`HEAR // NEW`) passed since last sign, AND either (a) `len(act) >= 3` previously-fitting old days exist and `>50%` of `act` stopped fitting, OR (b) `>= 3` previously-skipped old days woke up (`fits[slp].sum() >= 3`).
   - `cut`: `active` + on a change sign, cut the current open day at `n - 20` (closing older moments of that boundary day into a finished day marked `False` if we left an active world, leaving only the last 20 fresh moments in the new open day) + remove the forced `fits[-1] |= ...` override.
   - `soft`: `cut` + replace binary block replay with smooth compatibility weights per finished day: if `cnt >= 4`, `excess = max(0, bad/cnt - usually) / max(1 - usually, 1e-6)`, weight `max(0, 1 - excess / 0.25)^2`; if `cnt < 4` (far/unmatched input distribution), weight `0.0`. Current open day gets weight `1.0`. Inside `judge()`, require `cnt >= 4` for `fits` (`fits = (cnt >= 4) & (bad <= bar * cnt)`) so distant unmatched days do not count as fitting.
   - On INSECTS, also test the winning clean variant with a `2,000`-moment uniform reservoir (`<winner>_res2k`) to measure both accuracy and wall-clock speedup vs `long`'s 340 s.

## Practice rules & gates (before any race)
- **CIFAR practice:** Eyes `900` (`named`, `self`, `blind`), dice `920–923` (already used for practice in v10–v15), worlds `turned` and `many`.
  - `swapfair` margin chosen in `(0.00, 0.05, 0.10)` by best mean whole-time accuracy of `swapfair_long` across all 6 `(eyes, world)` cells (in favour of the rival).
  - Pick at most ONE winner from `(active, cut, soft)` to take to the race: must beat `long` on `named` eyes by `>= 2.0` in a new world in BOTH `turned` and `many` (OR `>= 2.0` back in a known world in `many`), while NOT losing `> 0.5` vs `long` on whole time or back-in-known on `named`, and NOT losing `> 1.0` on any of (whole, back, new) on `self` or `blind`. If more than one passes, pick highest mean gain across `(named new turned, named new many, named back many)`.
- **INSECTS practice (`abrupt_balanced`, seed `1190`):** Check `long`, `active`, `cut`, `soft`, `active_res2k`, `cut_res2k`, `soft_res2k`, `recent` (1,000) to see speed and accuracy before the INSECTS look.
- **Always raced regardless of whether `(active, cut, soft)` passes:** the two bug-fix audits (`swapfair`/`swapfair_long` vs `long`; `res1k` vs `catch1k` & `allres1k`).

## Counted race & exact lines
- **CIFAR race:** Eyes `0–7` (`named`, `self`, `blind`), **brand-new unused dice `500–507`**, worlds `turned` and `many`. Arms: `long`, `swapfair`, `swapfair_long`, `catch1k`, `res1k`, `allres1k`, `recent_best` (`recent20` for named/self, `recent10` for blind, with borrowed signs like v14), `recent_plain` (same best length with **zero** extra lessons, for honesty), plus the winning `clean` variant if one passed practice (and `swapfair_clean` if `clean` passes, giving fair `swap` the cleaner signs too).
- **"Clear"** = 99% bootstrap interval (0.5 to 99.5 percentile, 10,000 resamples over the 8 nets) that does not cross zero.
- **Line 1 ("One net still matches fair swap")** — per eye type: `long` is not clearly worse than `swapfair` nor `swapfair_long` in any of the 4 numbers (whole time & back in a known world, `turned` & `many`). If `long` IS clearly worse, we say openly that v5/v7/v8's swap claim did not survive fixing the 0.7 bug.
- **Line 2 ("Real reservoir sampling fixes small memory")** — per eye type: `res1k` is clearly better than `catch1k` back in a known world in both worlds, and clearly better than `allres1k` in all 4 numbers.
- **Line 3 ("Fixed recipe beats `long`")** — only if a candidate passed practice; per eye type: clearly better than `long` in a new world in both worlds (or back in `many`), and not clearly worse on whole time or back in either world. Also report directly against `recent_best`, `recent_plain`, and `swapfair_long`.
- **INSECTS look (`incremental_reoccurring_balanced`, fresh net seeds `1300–1307`; explicitly marked a look, not a fresh dataset, since this file was seen in v12 and v16):** `long`, winning `clean` (or `soft` if none passed CIFAR practice, labeled as exploratory), `<clean>_res2k`, `all`, `plain`, `recent` (1,000). Report accuracy (whole, new, known again, with/without rows >= 20) AND wall-clock seconds per life.
  - **Line 4 ("Fast bounded clean recipe matches `recent` on INSECTS"):** clearly faster than `long` (at least 5× faster), clearly better than `plain` and `all`, and not clearly worse than `recent` (1,000) on whole or known-again (both over 8 nets and over 2,000-moment stretches).

## Guesses (written 29 Dec 2026, before any run)
| | named | self | blind |
|---|---|---|---|
| Line 1: `long` still matches fair `swap` (`swapfair_long`) | 35% | 20% | 25% |
| Line 2: `res1k` beats `catch1k` on return & beats `allres1k` | 85% | 80% | 70% |
| Practice: one of `(active, cut, soft)` passes gate | 65% | — | — |
| Line 3: winning `clean` beats `long` in race | 70% | 55% | 35% |

- Line 4 (INSECTS, fast bounded `<clean>_res2k` matches `recent` at >=5× speed): **45%**.
- **What I expect to learn:** Fair `swap` will become a much tougher rival on `self` and `blind` once the `0.7` bug is fixed; real reservoir sampling will noticeably improve `1k` return accuracy; cutting the boundary day + soft weights will recover much of the new-world gap without hurting returns.

## Bit-identity check (`clean_v17.py same`)
Before any practice or race runs on Azure, `clean_v17.py same` must verify that `long` in `clean_v17.py` matches existing `outside_cifar_long/turned/catch/100.json` and `outside_insects/incremental_reoccurring_balanced/long/1200.npz` bit-for-bit.

## What it cannot say
Still small nets (128 hidden units), still supervised labels `y`, still 8 shared CIFAR feature extractors (`0–7`), and INSECTS is still one temperature-sorted stream. And this is still replay-based: Step 2 (`v18`) will test a shared brain with inferred context codes so old skills do not have to be destroyed and rebuilt on every switch.

---

## Bit-identity check (30 Dec 2026)
- `CIFAR long bit-identical: True` (matches `outside_cifar_long/turned/catch/100.json`).
- `INSECTS long bit-identical: True` (matches `outside_insects/incremental_reoccurring_balanced/long/1200.npz`).

## Practice results (`v17_practice_out.txt`, 30 Dec 2026; eyes 900, dice 920–923; INSECTS `abrupt_balanced`, seed 1190)
- **Rule A (Fair `swap` margin):** Mean whole-time accuracy of `swapfair_long` across all 6 `(eyes, world)` cells:
  - `m0` (`0.00`): **57.95** (chosen)
  - `m5` (`0.05`): 57.85
  - `m10` (`0.10`): 57.78
  - Reloads worked as intended (`1.8` to `5.5` reloads per life instead of `0`).
- **Rule B (`active`, `cut`, `soft` gate):** **None passed (`clean_way = "none"`).**
  - `soft` gained in `named` new worlds (`59.11` vs `53.56` in `turned`, `56.58` vs `54.47` in `many`), so `ok_named = True`, **but** `active`, `cut`, and `soft` all failed `safe_named` and `safe_poor`.
  - **Why:** `fits[slp].sum() >= 3` over-triggered (`122` to `441` signs per life vs `8` to `19` for `long`), hammering 300 extra lessons every 20 steps and hurting whole-time accuracy by 3 to 10 points.
- **INSECTS practice (`abrupt_balanced`, 1190):** `long` `77.33` (18 signs, 412 s), `recent` (1,000) `78.12` (0 signs, 24.4 s), `active` `74.81` (906 signs, 679 s), `cut` `74.20` (902 signs, 687 s), `soft` `75.42` (899 signs, 853 s), `soft_res2k` `71.70` (807 signs, 188 s). Because `soft` and `soft_res2k` clearly failed practice, the exploratory INSECTS `soft` race was skipped to save Azure hours, and **Line 4 is recorded as NO (failed practice)**.

## Counted race (`v17_cifar_out.txt`, 30 Dec 2026; eyes 0–7, fresh dice 500–507, `margin = 0.0`, `clean_way = none`)
Right of 100 photos never learned from: `whole time / back in a known world (10–100) / in a new world (10–100) | signs, reloads, sec`.

| Eyes & World | `long` | `swapfair` | `swapfair_long` | `catch1k` | `res1k` | `allres1k` | `recent_best` | `recent_plain` |
|---|---|---|---|---|---|---|---|---|
| **named, turned** | 75.52 / 70.48 / 55.91 | 75.69 / 69.38 / 51.71 | 75.61 / 70.50 / 55.24 | 73.85 / 64.40 / 57.33 | 74.07 / 68.48 / 56.40 | 69.79 / 64.31 / 48.92 | 74.34 / 65.76 / 64.01 | 74.20 / 59.99 / 55.91 |
| **named, many** | 74.74 / 63.00 / 55.51 | 74.72 / 61.79 / 51.86 | 74.64 / 61.97 / 55.67 | 73.06 / 57.16 / 57.69 | 73.34 / 60.87 / 55.43 | 66.69 / 57.63 / 48.20 | 73.70 / 58.81 / 60.26 | 73.45 / 53.13 / 54.00 |
| **self, turned** | 55.13 / 49.55 / 34.01 | **56.76** / **51.76** / 33.73 | 55.56 / 50.25 / 34.01 | 52.10 / 39.63 / 35.13 | 52.08 / 45.06 / 33.64 | 49.66 / 42.63 / 33.35 | 54.10 / 40.41 / 36.29 | 53.67 / 36.88 / 34.59 |
| **self, many** | 52.79 / 41.16 / 32.62 | 53.43 / 39.93 / 32.64 | **53.69** / **43.02** / 33.15 | 49.31 / 30.81 / 32.07 | 47.98 / 35.48 / 32.38 | 44.79 / 34.26 / 31.11 | 51.57 / 31.66 / 33.29 | 51.49 / 30.01 / 31.91 |
| **blind, turned** | 46.70 / 41.98 / 28.93 | **48.34** / **44.18** / 28.45 | 47.33 / 42.79 / 28.93 | 43.17 / 33.97 / 29.42 | 42.76 / 37.39 / 28.29 | 41.86 / 36.56 / 28.80 | 45.28 / 33.28 / 29.06 | 45.54 / 32.92 / 28.68 |
| **blind, many** | 43.54 / 35.77 / 28.70 | **45.74** / 35.95 / 28.20 | 44.56 / **36.18** / 28.95 | 40.49 / 27.05 / 27.25 | 38.96 / 30.38 / 27.70 | 37.11 / 29.71 / 27.07 | 43.43 / 27.58 / 28.18 | 43.64 / 27.07 / 27.93 |

Reloads per life for `swapfair` / `swapfair_long`: `named` 4.0 / 4.1 (`turned`), 3.9 / 4.0 (`many`); `self` 4.1 / 3.1, 4.6 / 4.8; `blind` 3.9 / 2.2, 5.1 / 3.9.

### Exact 99% interval comparisons & verdicts (confirmed identically by blind second count `v17_cifar_second_out.txt`)
- **Line 1 ("One net still matches fair `swap`"): `named` = YES, `self` = NO, `blind` = NO.**
  - `named`: `long` is level with `swapfair_long` everywhere (`-0.09`, `-0.02`, `+0.09`, `+1.03`, all open).
  - `self`: `long` is **clearly worse** than `swapfair_long` on whole time (`-0.44 [-0.91,-0.09]` in `turned`, `-0.90 [-2.05,-0.02]` in `many`) and worse than `swapfair` in `turned` (`-1.63 [-2.95,-0.54]`).
  - `blind`: `long` is **clearly worse** than BOTH `swapfair` (`-1.64 [-2.43,-0.91]` and `-2.20 [-3.19,-1.13]`) and `swapfair_long` (`-0.63 [-1.14,-0.12]` and `-1.02 [-1.53,-0.52]`) on whole time, and worse than `swapfair` on return in `turned` (`-2.20 [-3.79,-0.51]`).
  - **Open correction to v5–v8:** Once the `0.7` bug is fixed, `long` does **not** match a whole net per situation when features are `self` or `blind`.
- **Line 2 ("Real reservoir sampling fixes small memory"): YES across all three eyes (`named`, `self`, `blind`).**
  - `res1k` beats `catch1k` on return in all 6 cells: `named` **+4.08** / **+3.70**, `self` **+5.44** / **+4.68**, `blind` **+3.42** / **+3.32** (all CLEAR).
  - `res1k` beats `allres1k` on whole time and return in all 6 cells (all CLEAR).
  - Nuance: on `self`/`blind` `many`, `res1k` loses `-1.33`/`-1.54` on whole time vs `catch1k` because keeping old days with poor features triggers more false signs (`40.9`/`73.6` vs `28.9`/`51.5`).
- **Line 3 ("Fixed recipe beats `long`"): NO** (none of `active`/`cut`/`soft` passed practice).
- **Line 4 ("Fast bounded clean recipe on INSECTS"): NO** (failed `insects_practice`).

## Blind second count (`v17_cifar_second_out.txt`)
Every mean (to 0.01) and every Line 1 and Line 2 pass/fail verdict matched the primary count `v17_cifar_out.txt`.

## Guess scorecard
- Line 1 (`long` matches `swapfair_long`): guessed 35% / 20% / 25% → actual YES / NO / NO (right on `self` & `blind`, too low on `named`).
- Line 2 (`res1k` fixes small memory): guessed 85% / 80% / 70% → actual YES / YES / YES.
- Practice gate passes: guessed 65% → actual NO (0 passed).
- Line 4 (INSECTS): guessed 45% → actual NO.

## What we learned (in plain words)
1. **Fixing `swap` changed the story on poor features.** Keeping separate shelved nets (`swapfair`) beats `long` by 1.6 to 2.2 points on `self` and `blind` eyes, because `long` has to re-train one shared set of weights through noisy false alarms.
2. **Real reservoir sampling clearly fixes small memory on return** (+3.3 to +5.4 points over `catch1k`), though with poor features it also keeps more old days that trigger false signs.
3. **Rule-based patch fixes (`active`/`cut`/`soft`) are the wrong direction.** Even with boundary cutting and soft weights, one shared set of weights still has to destroy World B to rebuild World A, and noisy features still fool nearest-neighbor block judges. That points directly to Step 2 (`v18`): **one shared brain with a tiny inferred context code** (so old skills switch back without destroying other worlds or running 300 replay jolts).
