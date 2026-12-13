"""V2-20: does preparing for tomorrow hold up? (questions.md, V220-frozen). Tests only, no training.

Saved brains: FROZEN, RULE (V2-15's written autumn rule), FREE (V2-15), ANTIC2, ANTIC2R (V2-17, memories frozen). New
conditions change V2-15's world W through its module settings: LONG (winters 180), THREE (three winters), SPARSE (food
regrowth x 1.5), SHORT (a 100-step warning) and SHORT-AO / SHORT-WO (its probes).
  python v220.py test ARM SEED COND      -> output/test/{COND}_{ARM}_{SEED}.jsonl
  python v220.py job ARM SEED            -> all six conditions for one arm and seed
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
MIND = HERE.parents[1]
sys.path.insert(0, str(MIND / "brain_v2" / "V217"))
import v217  # noqa: E402  (V2-17's memory; it imports V2-15's worlds)
import numpy as np  # noqa: E402
from v217 import v215, W, R3, w3m, machine  # noqa: E402

OUT = HERE / "output"
V215_OUT, V217_OUT = MIND / "brain_v2" / "V215" / "output", MIND / "brain_v2" / "V217" / "output"
V220_SEED = 20261220
LANDS = {"LONG": range(994001, 994051), "THREE": range(993001, 993051), "SPARSE": range(991001, 991051),
         "SHORT": range(992001, 992051), "SHORT-AO": range(992001, 992051), "SHORT-WO": range(992001, 992051)}
CONDS = ("LONG", "THREE", "SPARSE", "SHORT", "SHORT-AO", "SHORT-WO")
BASE = {"L": v215.SEASON["L"], "AUT": v215.AUT, "schedule": v215.schedule, "regrowth": R3.regrowth}


def schedule_three(ls, world, L, probe=None):
    rng = np.random.default_rng([V220_SEED, int(ls), 3])
    w1 = int(rng.integers(300, 801))
    w2 = int(rng.integers(w1 + L + 400, w1 + L + 701))
    w3 = int(rng.integers(w2 + L + 400, W.LIFE - L - 50 + 1))
    wins = [w1, w2, w3]
    return [w - v215.AUT for w in wins], wins


def set_condition(cond):
    """Reset V2-15's world settings to W, then apply one condition."""
    v215.SEASON["L"], v215.AUT, v215.schedule, R3.regrowth = BASE["L"], BASE["AUT"], BASE["schedule"], BASE["regrowth"]
    if cond == "LONG":
        v215.SEASON["L"] = 180
    elif cond == "THREE":
        v215.schedule = schedule_three
    elif cond == "SPARSE":
        r = int(round(1.5 * BASE["regrowth"]()))
        R3.regrowth = lambda: r
    elif cond.startswith("SHORT"):
        v215.AUT = 100


def load(arm, seed):
    """(net, memory or None, rule?)"""
    if arm in ("FROZEN", "RULE"):
        return v215.load_best(seed), None, arm == "RULE"
    if arm == "FREE":
        net = v215.load_best(seed)
        with np.load(V215_OUT / f"net_FREE_{seed}.npz") as z:
            for k in net.p:
                net.p[k] = z[k].copy()
        return net, None, False
    net = v215.load_best(seed)
    with np.load(V217_OUT / f"net_{arm}_{seed}.npz") as z:
        for k in net.p:
            net.p[k] = z[k].copy()
        mem = v217.Mem(z["mem_w"], float(z["mem_vbar"]))
    return net, mem, False


def life(net, mem, rule, ls):
    land, R = W.make_land(ls), R3.regrowth()
    w = W.World(land, R)
    rng, rfx = np.random.default_rng(ls), w3m.Reflex()
    hs, calmE, warnE = {}, [], []

    def pol(w):
        if mem is not None:
            s, s_eff = mem.observe(w)
            hs.setdefault(v217.phase(w), []).append(mem.h(v217.features(w, peek=True)))
            lv = v217.lev(w, s_eff)
        else:
            lv = v215.levels(w)
        if v217.phase(w) == "calm":
            calmE.append(w.E)
        if w.season() > 0:
            warnE.append(w.E)
        a_net = net.act(w.obs_map(), lv, w.pos, rng)[0]
        a = rfx.act(w, a_net)
        if rule and a == a_net and w.season() > 0 and w.E < v215.FILL_E:
            a = v215.fill_rule(w, a)
        return a
    m = v215.life_measures(w, pol)
    if mem is not None:
        mem.prev = None
    m.update({"h_by_phase": {k: float(np.mean(v)) for k, v in hs.items()},
              "calmE": float(np.mean(calmE)) if calmE else None, "warnE": float(np.mean(warnE)) if warnE else None,
              "died_outside_winter": bool(w.dead and not w.in_winter()), "R": int(R)})
    return m


def test(arm, seed, cond):
    set_condition(cond)
    probe = cond.split("-")[1] if "-" in cond else None
    v215.configure(seed, "W", probe=probe)
    net, mem, rule = load(arm, seed)
    d = OUT / "test"
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"{cond}_{arm}_{seed}.jsonl"
    done = set()
    if path.exists():
        done = {json.loads(x)["land"] for x in path.read_text().splitlines() if x.strip()}
    with open(path, "a") as f:
        for ls in LANDS[cond]:
            if ls in done:
                continue
            m = life(net, mem, rule, ls)
            m.update({"land": ls, "arm": arm, "seed": seed, "cond": cond, "machine": machine()})
            f.write(json.dumps(m) + "\n")
            f.flush()
    set_condition("W")
    print("test", cond, arm, seed, flush=True)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "test":
        test(a[2], int(a[3]), a[4])
    elif a[1] == "job":
        for c in CONDS:
            test(a[2], int(a[3]), c)
        print("done", a[2], a[3], flush=True)
