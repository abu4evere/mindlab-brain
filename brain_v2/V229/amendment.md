# V2-29 amendments and build notes

## Build notes (16 Dec 2026, before any data)
- Engine: `fast/adult.cpp` gains the ledger (`World::felt`, `ledger`, `felt_E`, `s_felt`, `felt_drive`, `felt_p`), the
  A2C discount setting (`Adult::gamma`), the death rule (`d1 = max(2, d0)` at death: identical to before when nothing
  is felt, since the drive is below 2 then) and V2-29's measures (`vst`); new C calls `ad_set_v229`,
  `ad_v229_stats`, `ad_felt_E`, `ad_ledger_n`. With the felt mode off, every V2-28b path is unchanged (checked:
  V2-28b's 9 engine checks re-run on this build).
- `v229.py`: the Python reference world (`FeltWorld`, V2-28's `SickWorld.step` with the ledger in the same order) and
  loop (`adult_py`, `test_life_py`) used only by `check_v229.py`; the study runs `adult_c` / `test_c` on the C++ engine.
- **Adult lands:** 88,000,000 + 1,000 x seed + life (never used before; V2-28b used 87,000,000; about 350 lives per seed,
  so no two seeds share a land). Test lands 910001-050, home lands 900001-050, as V2-28b. Childhood brains: the same
  `home_brain(seed)` as V2-28b. D 14 / 42 and H 50: V2-28b's pilot choice (`output/pilot/choice.json`, copied).
- "Ordinary food colour" for BLIND = the land's food colour code (`codes0[1]`), as the engine's `code[1]`.
- **Definitions fixed in `analyse_v229.py` (committed before data):** per brain, the poison share = all poison bites /
  all new-food bites over its 50 lives; rates per 1,000 steps, survival and sicknesses = means over its lives
  (V2-28's way); the learning curve = the poison share of training bites between consecutive log points (logged at the
  first life end after each 100,000 steps); "unconverged" = the mean over seeds of (last window - third-last window) / 2
  has a 95% bootstrap upper end below 0.
- **Wording fix (the plan's "V2-27's immediate-harm poison share as the ceiling"):** V2-27's world had the poison only
  (no safe food), so it has no poison share. Reported instead: V2-27's poison bites per 1,000 for HURT against NOHARM
  (the size of the effect immediate harm had), as the reference. Home survival is compared with V2-27's HURT brains of
  the same seeds, as planned.
