"""V2-30b build checks:  python check_v230b.py [STEPS] [PREV_BUILD_DIR]
1 SURE-L and SRAND-L, one step at a time: a blame only at sicknesses; the candidates are the stored own bites of the
  last 200 steps; SURE's final weights = the raw weights >= 0.5 (others 0), divided by their sum when above 1; SRAND's
  nonzero weights = exactly SURE's kept weights (same count, same values) on candidates drawn at random (not always the
  same places); s < 0.
2 SURE never blames the first sickness of a life (one exposure and one sickness stay under 0.5).
3 the measures add up: sicknesses seen = the stepwise count; blame steps on later sicknesses <= later sicknesses.
4 the V2-30 modes unchanged: HAZ-L, BLAME-L, RAND-L and OLD-L trained STEPS steps on this build = on the build before
  V2-30b (the previous adult.cpp, built apart).
5 determinism: SURE-L twice.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import v230b  # noqa: E402,F401  (patches v229 with SURE and SRAND)
sys.path.insert(0, str(HERE.parent / "V230"))
import check_v230 as cv  # noqa: E402  (its adult(), train_params(), check())
from v230b import v229, v228  # noqa: E402
from v229 import W, R3, np, host, adultcore  # noqa: E402

CAP, LINE = 200, 0.5


def check_sure(arm, steps):
    net, A = cv.adult(arm, 3, steps, True)
    total, life = 0, 0
    st = {"sick": 0, "blames": 0, "first_blamed": 0, "bad_cand": 0, "bad_w": 0, "bad_s": 0, "stray": 0, "moved": 0,
          "kept": 0}
    last = (np.empty((0, 3)).tobytes(), None)
    while total < steps:
        life += 1
        pw = W.World(W.make_land(v228.ADULT_LANDS + 1000 * 3 + life), R3.regrowth())
        A.start(pw, sick_on=True)
        sick0 = 0
        while True:
            A.set_steps(total + 1)
            A.run()
            info = A.get()
            if int(info[0]) == total:
                break
            total = int(info[0])
            sick = int(info[9])
            rec, s = A.blame_last()
            key = (rec.tobytes(), s)
            if sick > sick0:
                st["sick"] += 1
                if key != last and s is not None:
                    raw, fin = rec[:, 1], rec[:, 2]
                    keep = np.where(raw >= LINE, raw, 0.0)
                    tot = float(np.sum(keep))
                    exp = keep / tot if tot > 1.0 else keep
                    if np.any(exp > 0):
                        st["blames"] += 1
                        st["first_blamed"] += sick == 1
                    stored = A.bites_stored()
                    own = sorted(int(t) for t, o in stored if o == 1 and int(info[2]) - t <= CAP)
                    st["bad_cand"] += sorted(int(t) for t in rec[:, 0]) != own
                    if arm.startswith("SURE"):
                        st["bad_w"] += not np.allclose(fin, exp, rtol=0, atol=1e-12)
                    else:
                        a, b = np.sort(fin[fin > 0]), np.sort(exp[exp > 0])
                        st["bad_w"] += not (len(a) == len(b) and np.allclose(a, b, rtol=0, atol=1e-12)
                                            and np.count_nonzero(fin) == np.count_nonzero(exp))
                        st["moved"] += not np.array_equal(fin > 0, exp > 0)
                    st["kept"] += int(np.count_nonzero(exp))
                    st["bad_s"] += not (s < 0)
            elif key != last:
                st["stray"] += 1
            last = key
            sick0 = sick
            if total >= steps:
                break
    _, b = A.v230_stats()
    ok = (st["bad_cand"] == 0 and st["bad_w"] == 0 and st["bad_s"] == 0 and st["stray"] == 0 and st["blames"] > 5
          and b["sick_seen"] == st["sick"] and (st["moved"] > 0 if arm.startswith("SRAND") else True))
    cv.check(f"1 {arm}: blame at sicknesses only, own candidates, {'kept weights >= 0.5' if arm.startswith('SURE') else 'the same kept weights on random candidates'}, s < 0",
             ok, f"{steps:,} steps, {life} lives, {st['sick']} sicknesses, {st['blames']} with blame, {st['kept']} bites "
                 f"blamed; bad candidates {st['bad_cand']}, bad weights {st['bad_w']}, s >= 0 {st['bad_s']}, stray "
                 f"{st['stray']}" + (f", moved to other bites {st['moved']}" if arm.startswith("SRAND") else ""))
    if arm.startswith("SURE"):
        cv.check("2 SURE never blames the first sickness of a life", st["first_blamed"] == 0 and b["blame_steps"] ==
                 b["blame_later"], f"first sicknesses blamed {st['first_blamed']}; blame steps {b['blame_steps']:.0f}, "
                                   f"on later sicknesses {b['blame_later']:.0f}")
    cv.check(f"3 {arm}: the measures add up", b["blame_later"] <= b["sick_later"] <= b["sick_seen"] and
             b["blame_steps"] <= b["sick_seen"], str({k: int(v) for k, v in b.items()}))


def check_unchanged(steps, scratch):
    out = Path(scratch) / "prev_params.npz"
    arms = ("HAZ-L", "BLAME-L", "RAND-L", "OLD-L")
    code = f"""
import sys, numpy as np
sys.path.insert(0, r'{scratch}/fast')
import bobcore, lifecore, adultcore
assert 'prev_build' in adultcore.__file__, adultcore.__file__
sys.path.insert(0, r'{HERE.parent / "V230"}')
import check_v230 as cv
res = {{}}
for i, arm in enumerate({arms!r}):
    res[arm] = cv.train_params(arm, 1 + i, {steps})[0]
np.savez(r'{out}', **{{k.replace('-', '_'): v for k, v in res.items()}})
"""
    subprocess.run([sys.executable, "-c", code], check=True)
    prev = np.load(out)
    bad = []
    for i, arm in enumerate(arms):
        mine = cv.train_params(arm, 1 + i, steps)[0]
        if not np.array_equal(prev[arm.replace("-", "_")], mine):
            bad.append(arm)
    cv.check("4 the V2-30 modes unchanged by the build (HAZ-L, BLAME-L, RAND-L, OLD-L)", not bad,
             f"{steps:,} steps each; differing {bad}")


def check_determinism(steps):
    a, _ = cv.train_params("SURE-L", 2, steps)
    b, _ = cv.train_params("SURE-L", 2, steps)
    cv.check("5 determinism: SURE-L twice", np.array_equal(a, b), f"{steps:,} steps")


if __name__ == "__main__":
    steps = int(sys.argv[1]) if len(sys.argv) > 1 else 20_000
    scratch = sys.argv[2] if len(sys.argv) > 2 else str(HERE / "output" / "prev_build")
    for arm in ("SURE-L", "SRAND-L", "SURE-S"):
        check_sure(arm, steps)
    check_unchanged(steps, scratch)
    check_determinism(steps)
    print(f"{sum(cv.RES)}/{len(cv.RES)} checks pass on {host()}")
    (HERE / f"checks_v230b_{host()}.log").write_text("\n".join(cv.LOG + [f"{sum(cv.RES)}/{len(cv.RES)} pass"]) + "\n")
