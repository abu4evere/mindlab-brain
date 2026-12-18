"""V2-30d: caution with new food (questions.md, V230d-frozen).

V2-30c's MEAN plus the novelty term (fast/adult.cpp, wary): a food colour's hurt on the map is max(HAZ's hurt,
pi / (1 + n_c)), n_c this life's bites of the colour whose outcome has been seen. Arms (S = delay 14, L = 42):
  WARY-S / WARY-L     MEAN + the fading suspicion; pi learned across training lives, frozen in tests
  FLAT-S / FLAT-L     MEAN + max(HAZ's hurt, pi), never fading; pi yoked to the same seed's WARY schedule
  FIXED-S / FIXED-L   WARY with pi fixed at 1/3 (a diagnostic, not in the verdict)
Reused: HAZ and SURE (V2-30b), MEAN (V2-30c; seeds 1-2 rerun bit-exact here).
  python v230d.py pair S 1      WARY-S then FLAT-S (FLAT needs WARY's pi schedule), adult phase (1M) and tests
  python v230d.py job FIXED-S 1 adult phase and tests -> output/adult, output/test
  python v230d.py repro MEAN-S 1  MEAN's adult phase again on this build -> output/repro (compare with V2-30c)
  python v230d.py retest HAZ-S 1  a reused HAZ or MEAN brain tested on this build -> output/retest (new measures)
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "V230c"))
import v230c  # noqa: E402  (patches v229 with HAZ, the V2-30, V2-30b and V2-30c blame arms)
from v230c import v230, v229, v228  # noqa: E402
from v230 import W, np  # noqa: E402

v228.OUT = HERE / "output"                      # output/pilot/choice.json: V2-28b's (D 14 / 42, H 50), copied
WARY = {"mode": "NONE", "pi": 0.0, "kind": None}
FIXED_PI = 1.0 / 3.0
_v230c_configure = v229.configure


def configure(arm, seed, bumps):
    kind, dl = arm.split("-")
    if kind in ("WARY", "FLAT", "FIXED"):
        _v230c_configure(f"MEAN-{dl}", seed, bumps)
        WARY["mode"] = "FLAT" if kind == "FLAT" else "WARY"
        if kind == "FIXED":
            WARY["pi"] = FIXED_PI
    else:
        _v230c_configure(arm, seed, bumps)
        WARY["mode"], WARY["pi"] = "NONE", 0.0
    WARY["kind"] = kind


v229.configure = configure
_new_adult = v229.new_adult


def new_adult(net, arm, seed, rng, steps, bumps):
    A = _new_adult(net, arm, seed, rng, steps, bumps)
    A.set_wary(WARY["mode"], WARY["pi"])
    return A


v229.new_adult = new_adult
_test_lives = v229.test_lives                     # v230's (with V2-30's test measures)


def test_lives(A, lands, safe_mode=False, sick_on=True):
    """V2-30's test lives one land at a time, plus V2-30d's measures (cause of death, first meal, early bites...)."""
    out = []
    for ls in lands:
        r = _test_lives(A, [ls], safe_mode, sick_on)[0]
        r.update(A.v230d_stats())
        out.append(r)
    return out


v229.test_lives = test_lives


def trainlog(arm, seed, out=None):
    return json.loads((Path(out or v228.OUT / "adult") / f"trainlog_{arm}_{seed}.json").read_text())


def adult_c(arm, seed, steps=v228.ADULT_STEPS, out=None, sched=None):
    """v230.adult_c with pi: WARY updates it at the end of each finished life; FLAT takes WARY's pi life by life
    (`sched`, WARY's pi at the start of each life; its last value after that); FIXED keeps 1/3."""
    out = Path(out or v228.OUT / "adult")
    out.mkdir(parents=True, exist_ok=True)
    if (out / f"{arm}_{seed}.npz").exists():
        return None
    kind = arm.split("-")[0]
    WARY["pi"] = sched[0] if kind == "FLAT" else 0.0
    net = v228.home_brain(seed)
    A = new_adult(net, arm, seed, np.random.default_rng([v228.SEED0, seed, 7]), steps, True)
    total, life, bp, bs, t0, log, nxt, pis = 0, 0, 0, 0, time.time(), [], v229.CURVE, []
    while total < steps:
        life += 1
        if kind == "FLAT":
            A.set_wary("FLAT", sched[min(life - 1, len(sched) - 1)])
        pis.append(A.wary_state()["pi"])            # pi in force during this life
        pw = W.World(W.make_land(v228.ADULT_LANDS + 1000 * seed + life), v228.R3.regrowth())
        A.start(pw, sick_on=True)
        A.run()
        if kind == "WARY":
            A.wary_life_end()                       # only a finished life moves pi
        info = A.get()
        total = int(info[0])
        bp += int(info[7])
        bs += int(info[8])
        if total >= nxt or total >= steps:
            A.get(net)
            log.append({"step": total, "life": life, "bites_p": bp, "bites_s": bs, "seconds": round(time.time() - t0),
                        "pi": A.wary_state()["pi"], "blame": A.v230_stats()[1], "hurt_w": v230.hurt_weights(net)})
            print(json.dumps({k: v for k, v in log[-1].items() if k != "hurt_w"}), flush=True)
            while nxt <= total:
                nxt += v229.CURVE
    A.get(net)
    np.savez(out / f"{arm}_{seed}.npz", **net.p)
    (out / f"trainlog_{arm}_{seed}.json").write_text(json.dumps({
        "log": log, "lives": life, "D": v228.SICK["D"], "H": v228.SICK["H"], "felt": v229.FELT["mode"],
        "gamma": v229.FELT["gamma"], "blame": v230.BLAME["mode"], "wary": WARY["mode"], "pi_life": pis,
        "pi_final": A.wary_state()["pi"], "machine": v228.host(), "engine": "C++"}))
    print("adult done", arm, seed, flush=True)
    return net


def test(arm, seed):
    """The tests with pi frozen at the brain's final value (FIXED: 1/3; configure keeps WARY and FLAT's pi)."""
    configure(arm, seed, False)
    if WARY["kind"] in ("WARY", "FLAT"):
        WARY["pi"] = trainlog(arm, seed)["pi_final"]
    v229.test_c(arm, seed)


def job(arm, seed, sched=None):
    adult_c(arm, seed, sched=sched)
    test(arm, seed)
    print("job done", arm, seed, flush=True)


def pair(dl, seed):
    job(f"WARY-{dl}", seed)
    job(f"FLAT-{dl}", seed, sched=trainlog(f"WARY-{dl}", seed)["pi_life"] + [trainlog(f"WARY-{dl}", seed)["pi_final"]])


def retest(arm, seed):
    """A reused HAZ (V2-29b) or MEAN (V2-30c) brain tested again on this build, for V2-30d's new measures."""
    src = Path(__file__).parent.parent / ("V229b" if arm.startswith("HAZ") else "V230c") / "output" / "adult" / f"{arm}_{seed}.npz"
    configure(arm, seed, False)
    v229.test_c(arm, seed, adult_dir=src.parent, test_dir=HERE / "output" / "retest")


def repro(arm, seed):
    v230.adult_c(arm, seed, out=HERE / "output" / "repro")
    print("repro done", arm, seed, flush=True)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "pair":
        pair(a[2], int(a[3]))
    elif a[1] == "job":
        job(a[2], int(a[3]))
    elif a[1] == "test":
        test(a[2], int(a[3]))
    elif a[1] == "retest":
        retest(a[2], int(a[3]))
    elif a[1] == "repro":
        repro(a[2], int(a[3]))
