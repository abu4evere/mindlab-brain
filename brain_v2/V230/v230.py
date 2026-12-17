"""V2-30: blame the bite (questions.md, V230-frozen).

V2-29b's HAZ (world, memory, loop, tests), plus the blame step at each sickness (fast/adult.cpp, blame_mode). Arms (the
delay after the dash: S = 14, L = 42):
  HAZ-S / HAZ-L       V2-29b's HAZ (reused if seeds 1-2 rerun bit-exact; `repro`)
  BLAME-S / BLAME-L   HAZ + blame with HAZ's weights
  RAND-S / RAND-L     HAZ + blame with the same weights shuffled among the candidates
  OLD-S / OLD-L       HAZ + blame with the old meal trace's weights
  python v230.py job ARM SEED     adult phase (1M) and tests on the C++ engine -> output/adult, output/test
  python v230.py repro HAZ-S 1    HAZ's adult phase again on this build -> output/repro (compare with V2-29b)
  python v230.py test HAZ-S 1     re-test a reused V2-29b HAZ brain on this build (adds V2-30's test measures)
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "V229b"))
import v229b  # noqa: E402  (patches v229's configure and test_lives with HAZ)
from v229b import v229, v228, W, np  # noqa: E402

v228.OUT = HERE / "output"                      # output/pilot/choice.json: V2-28b's (D 14 / 42, H 50), copied
BLAME = {"mode": "NONE"}
_v229b_configure = v229.configure                 # v229b's configure (HAZ, HAZF, MEM, FELT)


def configure(arm, seed, bumps):
    kind, dl = arm.split("-")
    if kind in ("BLAME", "RAND", "OLD"):
        _v229b_configure(f"HAZ-{dl}", seed, bumps)
        BLAME["mode"] = kind
    else:
        _v229b_configure(arm, seed, bumps)
        BLAME["mode"] = "NONE"


v229.configure = configure
_new_adult = v229.new_adult


def new_adult(net, arm, seed, rng, steps, bumps):
    A = _new_adult(net, arm, seed, rng, steps, bumps)
    A.set_v230(BLAME["mode"])
    return A


v229.new_adult = new_adult
_test_lives = v229.test_lives                     # v229b's (with the gap HAZ found)


def test_lives(A, lands, safe_mode=False, sick_on=True):
    """v229b.test_lives one land at a time, plus V2-30's test measures (bands, own vs reflex)."""
    out = []
    for ls in lands:
        r = _test_lives(A, [ls], safe_mode, sick_on)[0]
        r.update(A.v230_stats()[0])
        out.append(r)
    return out


v229.test_lives = test_lives


def hurt_weights(net):
    """The planner's reward-map weights on the hurt channel (channel 5), per body-level map: W0, Ws, Wf, Wc."""
    return {k: net.p[k][0, 5].reshape(-1).tolist() for k in ("W0", "Ws", "Wf", "Wc")}


def adult_c(arm, seed, steps=v228.ADULT_STEPS, out=None):
    """v229.adult_c with V2-30's training log: blame measures and the hurt weights at every curve point."""
    out = Path(out or v228.OUT / "adult")
    out.mkdir(parents=True, exist_ok=True)
    if (out / f"{arm}_{seed}.npz").exists():
        return None
    net = v228.home_brain(seed)
    A = new_adult(net, arm, seed, np.random.default_rng([v228.SEED0, seed, 7]), steps, True)
    total, life, bp, bs, t0, log, nxt = 0, 0, 0, 0, time.time(), [], v229.CURVE
    while total < steps:
        life += 1
        pw = W.World(W.make_land(v228.ADULT_LANDS + 1000 * seed + life), v228.R3.regrowth())
        A.start(pw, sick_on=True)
        A.run()
        info = A.get()
        total = int(info[0])
        bp += int(info[7])
        bs += int(info[8])
        if total >= nxt or total >= steps:
            A.get(net)
            log.append({"step": total, "life": life, "bites_p": bp, "bites_s": bs, "seconds": round(time.time() - t0),
                        "blame": A.v230_stats()[1], "hurt_w": hurt_weights(net)})
            print(json.dumps({k: v for k, v in log[-1].items() if k != "hurt_w"}), flush=True)
            while nxt <= total:
                nxt += v229.CURVE
    A.get(net)
    np.savez(out / f"{arm}_{seed}.npz", **net.p)
    (out / f"trainlog_{arm}_{seed}.json").write_text(json.dumps({
        "log": log, "lives": life, "D": v228.SICK["D"], "H": v228.SICK["H"], "felt": v229.FELT["mode"],
        "gamma": v229.FELT["gamma"], "blame": BLAME["mode"], "machine": v228.host(), "engine": "C++"}))
    print("adult done", arm, seed, flush=True)
    return net


def repro(arm, seed):
    """HAZ's adult phase again on this build (output/repro), to compare with V2-29b's brain bit for bit."""
    v229.adult_c(arm, seed, out=HERE / "output" / "repro")
    print("repro done", arm, seed, flush=True)


def job(arm, seed):
    adult_c(arm, seed)
    v229.test_c(arm, seed)
    print("job done", arm, seed, flush=True)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "job":
        job(a[2], int(a[3]))
    elif a[1] == "test":                         # HAZ: V2-29b's brain, re-tested here (output/test)
        v229.test_c(a[2], int(a[3]), adult_dir=HERE.parent / "V229b" / "output" / "adult" if a[2].startswith("HAZ") else None)
    elif a[1] == "repro":
        repro(a[2], int(a[3]))
