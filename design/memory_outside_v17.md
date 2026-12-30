# Fixing four broken pieces: fair swap, real small memory, and a cleaner recipe (v17, 29 Dec 2026)

**Status: plan, lines, code, and second count written and committed before any life ran. Waits for Azure.**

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
