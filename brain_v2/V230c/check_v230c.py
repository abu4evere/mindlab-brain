"""V2-30c build checks:  python check_v230c.py [STEPS] [PREV_BUILD_DIR]
1 MEAN-L and MEAN-S, one step at a time: a blame only at sicknesses; the candidates are the stored own bites of the
  last 200 steps; the final weights are SURE's (raw >= 0.5, others 0, divided by the sum if above 1); s < 0.
2 the MEAN step changes only the hurt channel's 36 reward weights: at every blame step, the change it made to the
  brain's 281 numbers (recorded by the engine) is nonzero only at those 36 places.
3 MEAN never blames the first sickness of a life; the measures add up.
4 the earlier modes unchanged: HAZ-L, BLAME-L, SURE-L and SRAND-L trained STEPS steps on this build = on the build before
  V2-30c (the previous adult.cpp, built apart).
5 determinism: MEAN-L twice.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import v230c  # noqa: E402,F401  (patches v229 with MEAN)
sys.path.insert(0, str(HERE.parent / "V230"))
import check_v230 as cv  # noqa: E402  (adult(), train_params(), check())
from v230c import v229, v228  # noqa: E402
from v229 import W, R3, np, host, adultcore  # noqa: E402

CAP, LINE, HURT = 200, 0.5, 5
SIZES = {"W0": 54, "br": 1, "Ws": 54, "Wf": 54, "Wc": 54, "Wp": 54, "bp": 1, "g": 1, "lb": 1, "bo": 5, "wv": 1, "bv": 1}


def hurt_mask():
    m, o = [], 0
    for k in adultcore.P_KEYS:
        n = SIZES[k]
        m += [k in ("W0", "Ws", "Wf", "Wc") and HURT * 9 <= i < (HURT + 1) * 9 for i in range(n)]
        o += n
    return np.array(m)


def params(A, net):
    A.get(net)
    return np.concatenate([net.p[k].reshape(-1) for k in adultcore.P_KEYS]).copy()


def check_mean(arm, steps):
    net, A = cv.adult(arm, 3, steps, True)
    mask = hurt_mask()
    total, life = 0, 0
    st = {"sick": 0, "blames": 0, "first": 0, "bad_cand": 0, "bad_w": 0, "bad_s": 0, "stray": 0, "pure": 0,
          "leak": 0, "moved": 0}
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
                    stored = A.bites_stored()
                    own = sorted(int(t) for t, o in stored if o == 1 and int(info[2]) - t <= CAP)
                    st["bad_cand"] += sorted(int(t) for t in rec[:, 0]) != own
                    st["bad_w"] += not np.allclose(fin, exp, rtol=0, atol=1e-12)
                    st["bad_s"] += not (s < 0)
                    if np.any(exp > 0):
                        st["blames"] += 1
                        st["first"] += sick == 1
                        d = A.blame_delta()                       # what this blame step added to each number
                        st["pure"] += 1
                        st["leak"] += bool(len(d) != len(mask) or np.any(d[~mask] != 0))
                        st["moved"] += bool(np.any(d[mask] != 0))
            elif key != last:
                st["stray"] += 1
            last = key
            sick0 = sick
            if total >= steps:
                break
    _, b = A.v230_stats()
    ok1 = (st["bad_cand"] == 0 and st["bad_w"] == 0 and st["bad_s"] == 0 and st["stray"] == 0 and st["blames"] > 5
           and b["sick_seen"] == st["sick"])
    cv.check(f"1 {arm}: blame at sicknesses only, own candidates, SURE's weights, s < 0", ok1,
             f"{steps:,} steps, {life} lives, {st['sick']} sicknesses, {st['blames']} blame steps; bad candidates "
             f"{st['bad_cand']}, bad weights {st['bad_w']}, s >= 0 {st['bad_s']}, stray {st['stray']}")
    cv.check(f"2 {arm}: a blame step changes only the 36 hurt-channel weights", st["pure"] > 5 and st["leak"] == 0
             and st["moved"] > 0, f"{st['pure']} clean blame steps checked; changed elsewhere {st['leak']}; moved the "
                                  f"hurt weights {st['moved']}")
    cv.check(f"3 {arm}: no first sickness blamed; the measures add up", st["first"] == 0 and b["blame_steps"] ==
             b["blame_later"] and b["blame_later"] <= b["sick_later"] <= b["sick_seen"],
             f"first sicknesses blamed {st['first']}; {dict((k, int(v)) for k, v in b.items())}")


def check_unchanged(steps, scratch):
    out = Path(scratch) / "prev_params_c.npz"
    arms = ("HAZ-L", "BLAME-L", "SURE-L", "SRAND-L")
    code = f"""
import sys, numpy as np
sys.path.insert(0, r'{scratch}/fast')
import bobcore, lifecore, adultcore
assert 'prev_build' in adultcore.__file__, adultcore.__file__
sys.path.insert(0, r'{HERE.parent / "V230b"}')
import v230b
sys.path.insert(0, r'{HERE.parent / "V230"}')
import check_v230 as cv
res = {{}}
for i, arm in enumerate({arms!r}):
    res[arm] = cv.train_params(arm, 1 + i, {steps})[0]
np.savez(r'{out}', **{{k.replace('-', '_'): v for k, v in res.items()}})
"""
    subprocess.run([sys.executable, "-c", code], check=True)
    prev = np.load(out)
    bad = [arm for i, arm in enumerate(arms)
           if not np.array_equal(prev[arm.replace("-", "_")], cv.train_params(arm, 1 + i, steps)[0])]
    cv.check("4 the earlier modes unchanged by the build (HAZ-L, BLAME-L, SURE-L, SRAND-L)", not bad,
             f"{steps:,} steps each; differing {bad}")


def check_determinism(steps):
    a, _ = cv.train_params("MEAN-L", 2, steps)
    b, _ = cv.train_params("MEAN-L", 2, steps)
    cv.check("5 determinism: MEAN-L twice", np.array_equal(a, b), f"{steps:,} steps")


if __name__ == "__main__":
    steps = int(sys.argv[1]) if len(sys.argv) > 1 else 20_000
    scratch = sys.argv[2] if len(sys.argv) > 2 else str(HERE / "output" / "prev_build")
    for arm in ("MEAN-L", "MEAN-S"):
        check_mean(arm, steps)
    check_unchanged(steps, scratch)
    check_determinism(steps)
    print(f"{sum(cv.RES)}/{len(cv.RES)} checks pass on {host()}")
    (HERE / f"checks_v230c_{host()}.log").write_text("\n".join(cv.LOG + [f"{sum(cv.RES)}/{len(cv.RES)} pass"]) + "\n")
