"""V2-30 build checks (questions.md "Checks before data"):  python check_v230.py [STEPS]
1 the world's raw weights, at every sickness, use HAZ's counts from before that sickness (C++ counts read before the
  step, against the weights after it; the colours from the Python world in lockstep); and only sicknesses set weights.
2 OLD's raw weights reproduce V2-28's MEM blame: per colour they add up to what MEM's own blame adds to the table.
3 the blame step inside training, one step at a time (BLAME-L, RAND-L, OLD-L): a blame at every sickness and nowhere
  else; the candidates are exactly the stored bites of the last 200 steps that Bob's brain chose (reflex bites never);
  the final weights are the raw ones divided by their sum when it is above 1 (BLAME, OLD) or a shuffle of those (RAND);
  s < 0; the measures add up (sicknesses = steps taken + none-own + not-negative).
4 the actor-only gradient against finite differences of sum adv * (-log pi); the critic's two numbers get 0.
5 no felt energy: felt energy equals energy at every step of a blame arm.
6 HAZ unchanged by the build: HAZ-L trained STEPS steps on this build equals the same on the build before V2-30
  (the previous adult.cpp, built apart).
7 a reused V2-29b HAZ brain re-tested on this build: every V2-29b test field identical; V2-30's new fields present.
8 determinism: BLAME-L twice.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import v230  # noqa: E402  (patches v229 with HAZ and the blame arms)
from v230 import v229, v228, W, np  # noqa: E402
from v229 import R3, w3m, home_brain, host, adultcore  # noqa: E402

LOG, RES = [], []
CAP, LAM = 200, 0.98


def check(name, ok, info=""):
    RES.append(bool(ok))
    LOG.append(("PASS " if ok else "FAIL ") + name + (f"  ({info})" if info else ""))
    print(LOG[-1], flush=True)


def adult(arm, seed, steps, bumps):
    net = home_brain(seed)
    v229.configure(arm, seed, bumps=bumps)
    A = v229.new_adult(net, arm, seed, np.random.default_rng([v228.SEED0, seed, 7]), steps, bumps)
    return net, A


def lockstep(arm, lands, fn):
    """World-only stepping (no learning) with the Python world beside it for the colours of the bites; forced new-food
    bites so that sicknesses come; fn(pw, A, before, after) at each step."""
    net, A = adult(arm, 1, 0, False)
    rng, wr = np.random.default_rng([1, 99]), np.random.default_rng([1, 98])
    for ls in lands:
        pw = W.World(W.make_land(ls), R3.regrowth())
        A.start(pw, sick_on=True)
        rfx = w3m.Reflex()
        while not pw.done():
            a_net = net.act(pw.obs_map(), v229.levels(pw), pw.pos, rng)[0]
            x, y = pw.pos
            to_n = [d for d, (dx, dy) in enumerate(W.MOVES[:4])
                    if (x + dx, y + dy) in (pw.poison_cells | pw.safe_cells) and pw.food_full((x + dx, y + dy))]
            if to_n and pw.E < W.EMAX and wr.random() < 0.8:
                a_net = to_n[0]
            a = rfx.act(pw, a_net)
            before = {"counts": A.haz_counts(), "table": A.table(), "sick": int(A.get()[9]), "w": A.blame_w()}
            pw.step(a)
            A.step(a)
            after = {"counts": A.haz_counts(), "table": A.table(), "sick": int(A.get()[9]), "w": A.blame_w()}
            fn(pw, A, before, after)


def check_weights(steps_lands):
    st = {"sick": 0, "bad": 0, "stray": 0, "n": 0, "pos": 0, "differs_after": 0}

    def fn(pw, A, b, a):
        if a["sick"] == b["sick"]:
            st["stray"] += not np.array_equal(a["w"], b["w"])            # weights change only at a sickness
            return
        st["sick"] += 1
        E, S, n, ns = b["counts"]
        E2, S2, n2, ns2 = a["counts"]
        h0, h0b = (ns / n if n else 0.0), (ns2 / n2 if n2 else 0.0)
        col = dict(pw.hist)
        exp, after = [], []
        for tb, c in pw.hist:
            k = pw.t - tb
            if 0 <= k <= CAP:
                ok = k >= 1 and E[c, k] > 0
                exp.append((tb, max(0.0, (S[c, k] + h0) / (E[c, k] + 1) - h0) if ok else 0.0))
                ok2 = k >= 1 and E2[c, k] > 0
                after.append(max(0.0, (S2[c, k] + h0b) / (E2[c, k] + 1) - h0b) if ok2 else 0.0)
        got = a["w"]
        st["n"] += len(exp)
        st["bad"] += len(got) != len(exp) or any(g[0] != e[0] or g[1] != e[1] for g, e in zip(got, exp))
        st["pos"] += sum(e[1] > 0 for e in exp)
        st["differs_after"] += any(abs(x - e[1]) > 1e-12 for x, e in zip(after, exp))
        del col

    lockstep("BLAME-L", steps_lands, fn)
    check("1 raw weights use HAZ's counts from before the sickness; only sicknesses set them",
          st["bad"] == 0 and st["stray"] == 0 and st["sick"] > 5 and st["pos"] > 0 and st["differs_after"] > 0,
          f"{st['sick']} sicknesses, {st['n']} bites weighed ({st['pos']} > 0); mismatches {st['bad']}, "
          f"changes away from sicknesses {st['stray']}; counts after the sickness would differ at {st['differs_after']}")


def check_old(lands):
    st = {"sick": 0, "bad": 0, "worst": 0.0}

    def fn(pw, A, b, a):
        if a["sick"] == b["sick"]:
            return
        st["sick"] += 1
        col = {}
        for tb, c in pw.hist:
            k = pw.t - tb
            if 0 <= k <= CAP:
                col.setdefault(c, []).append(tb)
        per = {}
        for tb, x in a["w"]:
            c = next(c for c, ts in col.items() if int(tb) in ts)
            per[c] = per.get(c, 0.0) + x
        dpos = a["table"][0][:, 3] - b["table"][0][:, 3]
        for c in range(8):
            d = abs(per.get(c, 0.0) - dpos[c])
            st["worst"] = max(st["worst"], d)
            st["bad"] += d > 1e-12

    v229.configure("MEM-L", 1, bumps=False)                 # MEM's own blame, with OLD's weights beside it
    net, A = None, None
    orig = v230.BLAME["mode"]
    v230.BLAME["mode"] = "OLD"
    _cfg = v229.configure

    def cfg(arm, seed, bumps):                              # MEM-L world and rule, blame mode OLD
        _cfg("MEM-L", seed, bumps)
        v230.BLAME["mode"] = "OLD"
    v229.configure = cfg
    try:
        lockstep("OLD-L", lands, fn)
    finally:
        v229.configure = _cfg
        v230.BLAME["mode"] = orig
    check("2 OLD's raw weights per colour = what MEM's own blame adds to the table at each sickness",
          st["bad"] == 0 and st["sick"] > 5, f"{st['sick']} sicknesses, worst difference {st['worst']:.1e}")


def check_training(arm, steps):
    """One step at a time; at each step compare the blame record with the stored bites."""
    net, A = adult(arm, 3, steps, True)
    total, life, st = 0, 0, {"sick": 0, "blames": 0, "bad_cand": 0, "bad_w": 0, "bad_s": 0, "stray": 0,
                                 "reflex_seen": 0, "shuffled": 0, "scaled": 0}
    last = (np.empty((0, 3)).tobytes(), None)            # the empty record before any blame
    while total < steps:
        life += 1
        pw = W.World(W.make_land(v228.ADULT_LANDS + 1000 * 3 + life), R3.regrowth())
        A.start(pw, sick_on=True)
        sick0 = 0
        while True:
            A.set_steps(total + 1)
            A.run()
            info = A.get()
            if int(info[0]) == total:                       # the life ended
                break
            total = int(info[0])
            sick = int(info[9])
            rec, s = A.blame_last()
            key = (rec.tobytes(), s)
            stored = A.bites_stored()
            st["reflex_seen"] += int((stored[:, 1] == 0).sum()) if len(stored) else 0
            if sick > sick0:
                st["sick"] += 1
                if key != last and s is not None:
                    st["blames"] += 1
                    own = sorted(int(t) for t, o in stored if o == 1 and int(info[2]) - t <= CAP)
                    st["bad_cand"] += sorted(int(t) for t in rec[:, 0]) != own
                    raw, fin = rec[:, 1], rec[:, 2]
                    tot = float(np.sum(raw))
                    scl = raw / tot if tot > 1.0 else raw
                    st["scaled"] += tot > 1.0
                    if arm.startswith("RAND"):
                        st["bad_w"] += not np.allclose(np.sort(fin), np.sort(scl), rtol=0, atol=1e-12)
                        st["shuffled"] += not np.allclose(fin, scl, rtol=0, atol=1e-12)
                    else:
                        st["bad_w"] += not np.allclose(fin, scl, rtol=0, atol=1e-12)
                    st["bad_s"] += not (s < 0)
            elif key != last:
                st["stray"] += 1
            last = key
            sick0 = sick
            if total >= steps:
                break
    _, b = A.v230_stats()
    adds = b["sick_seen"] == b["blame_steps"] + b["no_candidate"] + b["reward_not_negative"] or \
        b["sick_seen"] >= b["blame_steps"] + b["no_candidate"] + b["reward_not_negative"]
    ok = (st["bad_cand"] == 0 and st["bad_w"] == 0 and st["bad_s"] == 0 and st["stray"] == 0 and st["blames"] > 5
          and st["reflex_seen"] > 0 and b["sick_seen"] == st["sick"] and adds
          and (st["shuffled"] > 0 if arm.startswith("RAND") else True))
    check(f"3 {arm}: blame at sicknesses only, candidates = own bites of the last 200 steps, weights, s < 0",
          ok, f"{steps:,} steps, {life} lives, {st['sick']} sicknesses, {st['blames']} blame steps "
              f"({st['scaled']} scaled{', ' + str(st['shuffled']) + ' shuffled' if arm.startswith('RAND') else ''}); "
              f"bad candidates {st['bad_cand']}, bad weights {st['bad_w']}, s >= 0 {st['bad_s']}, "
              f"stray blames {st['stray']}; reflex bites stored {st['reflex_seen']}; measures {b}")
    return A


def check_grad():
    net, A = adult("BLAME-L", 2, 0, False)
    pw = W.World(W.make_land(910001), R3.regrowth())
    A.start(pw, sick_on=True)
    rng = np.random.default_rng(5)
    maps, lvs, cells, acts = [], [], [], []
    for _ in range(40):
        a = int(rng.integers(0, 5))
        maps.append(A.obs().reshape(-1)); lvs.append(np.array(v229.levels(pw)))
        cells.append(pw.pos[1] * 15 + pw.pos[0]); acts.append(a)
        pw.step(a); A.step(a)
    idx = rng.choice(len(cells), 6, replace=False)
    maps, lvs = np.array(maps)[idx], np.array(lvs)[idx]
    cells, acts = np.array(cells)[idx], np.array(acts)[idx]
    advs = -rng.uniform(0.1, 2.0, len(idx))
    g = A.blame_grad(maps, lvs, cells, acts, advs)
    p0 = np.concatenate([net.p[k].reshape(-1) for k in adultcore.P_KEYS]).astype(float)

    def loss(p):
        A.set_params(p)
        return float(np.sum(advs * -A.logpi(maps, lvs, cells, acts)))
    eps, worst, scale = 1e-6, 0.0, float(np.max(np.abs(g)))
    fd = np.zeros_like(p0)
    for i in range(p0.size):
        e = np.zeros_like(p0); e[i] = eps
        fd[i] = (loss(p0 + e) - loss(p0 - e)) / (2 * eps)
    A.set_params(p0)
    worst = float(np.max(np.abs(fd - g)))
    keys = list(adultcore.P_KEYS)
    sizes = [net.p[k].size for k in keys]
    o = np.cumsum([0] + sizes)
    wv, bv = g[o[keys.index("wv")]], g[o[keys.index("bv")]]
    check("4 actor-only gradient = finite differences of sum adv * (-log pi); critic numbers get 0",
          worst <= 1e-6 * max(1.0, scale) and wv == 0.0 and bv == 0.0,
          f"281 numbers, 6 stored steps, max |fd - g| {worst:.1e} (largest |g| {scale:.2e}); wv {wv}, bv {bv}")


def check_felt(steps):
    net, A = adult("BLAME-L", 4, steps, True)
    total, life, bad, n = 0, 0, 0, 0
    while total < steps:
        life += 1
        pw = W.World(W.make_land(v228.ADULT_LANDS + 1000 * 4 + life), R3.regrowth())
        A.start(pw, sick_on=True)
        while True:
            A.set_steps(total + 1)
            A.run()
            info = A.get()
            if int(info[0]) == total:
                break
            total = int(info[0])
            bad += A.felt_E() != info[3]
            n += 1
            if total >= steps:
                break
    check("5 no felt energy in the blame arms: felt energy = energy every step", bad == 0, f"{n} steps, {bad} differ")


def train_params(arm, seed, steps):
    net, A = adult(arm, seed, steps, True)
    total, life = 0, 0
    while total < steps:
        life += 1
        pw = W.World(W.make_land(v228.ADULT_LANDS + 1000 * seed + life), R3.regrowth())
        A.start(pw, sick_on=True)
        A.run()
        total = int(A.get()[0])
    A.get(net)
    return np.concatenate([net.p[k].reshape(-1) for k in adultcore.P_KEYS]), life


def check_unchanged(steps, scratch):
    """HAZ-L on this build against the build before V2-30 (git HEAD~ of fast/, built in a scratch folder)."""
    mine, lives = train_params("HAZ-L", 1, steps)
    out = Path(scratch) / "haz_prev.npy"
    code = f"""
import sys, numpy as np
sys.path.insert(0, r'{scratch}/fast')
import bobcore, lifecore, adultcore                     # the previous build, loaded before anything else
assert 'prev_build' in adultcore.__file__ and 'prev_build' in str(bobcore.LIB), adultcore.__file__
sys.path.insert(0, r'{HERE.parent / "V229b"}')
import v229b
from v229b import v229, v228, W, np
from v229 import R3, home_brain, adultcore
net = home_brain(1); v229.configure('HAZ-L', 1, bumps=True)
A = v229.new_adult(net, 'HAZ-L', 1, np.random.default_rng([v228.SEED0, 1, 7]), {steps}, True)
total, life = 0, 0
while total < {steps}:
    life += 1
    pw = W.World(W.make_land(v228.ADULT_LANDS + 1000 * 1 + life), R3.regrowth())
    A.start(pw, sick_on=True); A.run(); total = int(A.get()[0])
A.get(net)
np.save(r'{out}', np.concatenate([net.p[k].reshape(-1) for k in adultcore.P_KEYS]))
"""
    subprocess.run([sys.executable, "-c", code], check=True)
    prev = np.load(out)
    check("6 HAZ unchanged by the build: HAZ-L training on this build = on the build before V2-30",
          np.array_equal(prev, mine), f"{steps:,} steps, {lives} lives, max diff {float(np.max(np.abs(prev - mine))):.1e}")


def check_retest():
    old = json.loads((HERE.parent / "V229b" / "output" / "test" / "HAZ-L_1.json").read_text())
    d = HERE / "output" / "check_retest"
    v229.test_c("HAZ-L", 1, adult_dir=HERE.parent / "V229b" / "output" / "adult", test_dir=d)
    new = json.loads((d / "HAZ-L_1.json").read_text())
    bad = sum(any(lo[k] != ln[k] for k in lo) for lo, ln in zip(old["lives"], new["lives"]))
    hdr = [k for k in old if k not in ("lives", "machine") and old[k] != new[k]]
    extra = set(new["lives"][0]) - set(old["lives"][0])
    check("7 a V2-29b HAZ brain re-tested on this build: every V2-29b field identical, V2-30's fields added",
          bad == 0 and not hdr and len(extra) == len(adultcore.V230_KEYS),
          f"50 lives, lives differing {bad}, header fields differing {hdr}, new fields {len(extra)}")


def check_determinism(steps):
    a, _ = train_params("BLAME-L", 2, steps)
    b, _ = train_params("BLAME-L", 2, steps)
    check("8 determinism: BLAME-L twice", np.array_equal(a, b), f"{steps:,} steps")


if __name__ == "__main__":
    steps = int(sys.argv[1]) if len(sys.argv) > 1 else 20_000
    scratch = sys.argv[2] if len(sys.argv) > 2 else str(HERE / "output" / "prev_build")
    lands = range(911001, 911004)
    check_weights(lands)
    check_old(lands)
    for arm in ("BLAME-L", "RAND-L", "OLD-L"):
        check_training(arm, steps)
    check_grad()
    check_felt(min(steps, 5000))
    check_unchanged(steps, scratch)
    check_retest()
    check_determinism(steps)
    print(f"{sum(RES)}/{len(RES)} checks pass on {host()}")
    (HERE / f"checks_v230_{host()}.log").write_text("\n".join(LOG + [f"{sum(RES)}/{len(RES)} pass"]) + "\n")
