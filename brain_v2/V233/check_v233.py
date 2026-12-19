"""V2-33 build checks:  python check_v233.py [STEPS] [PREV_BUILD_DIR]
1 the old view unchanged: with the eye off, a 30k-step childhood and the adult engine's tests equal the build before
  V2-33 bit for bit.
2 the rays: the C++ receptors equal the Python reference (eye_ref.py, written from the rule) at every open cell of 5
  lands, for fog 5, 1.5 and none (hits, colours, corners; distances to 1e-9); every hit within the fog; Bob's own cell
  never hit.
3 the map-builder: from an empty memory, one look marks exactly Bob's cell, the cells light passed (clear: no wall, no
  food, no shelter) and the hit cells (their kind from the colour), nothing else.
4 the map while living: world-only steps with the eye; after every step the cells just seen agree with the land (eaten
  food cleared, walls and food and the shelter right).
5 blind: a look changes only Bob's own cell.
6 determinism: a 30k-step childhood with the eye, twice.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import v233  # noqa: E402
import eye_ref  # noqa: E402
from v233 import W, R3, S5, adultcore  # noqa: E402

N = 15
RES, LOG = [], []


def check(name, ok, info=""):
    RES.append(bool(ok))
    LOG.append(("PASS " if ok else "FAIL ") + name + (f"  ({info})" if info else ""))
    print(LOG[-1], flush=True)


def child_params(prev_fast, steps, eye, out):
    code = f"""
import sys, numpy as np
sys.path.insert(0, r'{prev_fast}')
sys.path.append(r'{HERE.parent / "V28"}'); sys.path.append(r'{HERE.parent / "V215"}')
import lifecore
import cchild
kw = {{}} if {eye!r} is None else {{'eye': {eye!r}}}
cchild.train(1, r'{out}', name='K', steps={steps}, test_snaps=False, **kw)
"""
    subprocess.run([sys.executable, "-c", code], check=True)
    with np.load(Path(out) / "K_1.npz") as z:
        return {k: z[k].copy() for k in z.files}


def adult_tests(prev_fast, out):
    code = f"""
import sys, json, numpy as np
sys.path.insert(0, r'{prev_fast}')
sys.path.insert(0, r'{HERE.parent / "V228"}')
import adultcore, v228
from v228 import W, R3
from v226 import MoveVIN6
with np.load(r'{S5 / "C_CS_1.npz"}') as z:
    net = MoveVIN6.from5({{k: z[k].copy() for k in z.files}})
v228.configure('NOW-S', 1, False); v228.SICK.update(on=False, new=False)
A = adultcore.Adult(net, 'NOW', v228.SICK['D'], v228.SICK['H'], np.random.default_rng(0), np.random.default_rng(1), 0, False)
res = []
for ls in range(910001, 910011):
    A.start(W.World(W.make_land(ls), R3.regrowth()), sick_on=False); A.set_rng(np.random.default_rng(ls))
    r = A.test_life(); r.update(A.v230d_stats()); res.append(r)
open(r'{out}', 'w').write(json.dumps(res))
"""
    subprocess.run([sys.executable, "-c", code], check=True)
    import json
    return json.loads(Path(out).read_text())


def check_old(steps, scratch):
    s = Path(scratch)
    new_fast = HERE.parents[1] / "fast"
    a = child_params(s / "fast", steps, None, s / "child_prev")
    b = child_params(new_fast, steps, None, s / "child_new")
    same_child = a.keys() == b.keys() and all(np.array_equal(a[k], b[k]) for k in a)
    ta = adult_tests(s / "fast", s / "tests_prev.json")
    tb = adult_tests(new_fast, s / "tests_new.json")
    same_tests = ta == tb
    check("1 the old view unchanged: childhood and adult tests equal the build before V2-33", same_child and same_tests,
          f"{steps:,}-step childhood equal: {same_child}; 10 test lives equal: {same_tests}")


def world(ls, eye):
    A = v233.adult_for(v233.load5(S5 / "C_CS_1.npz"), 1)
    if eye == "BLIND":
        A.set_eye("BLIND")
    else:
        A.set_eye("RING", 32, eye)
    pw = W.World(W.make_land(ls), R3.regrowth())
    A.start(pw, sick_on=False)
    return A, pw


def truth(pw, A):
    """The land's walls and shelter, and which food cells are full now (from the C++ world's food clock)."""
    land = pw.land
    walls = np.asarray(land["walls"]).reshape(-1)
    shelter = land["shelter"][1] * N + land["shelter"][0]
    food_t, food_has = A.world_food()
    t = int(A.get()[2])
    full = (food_has > 0) & (food_t <= t)
    return walls, shelter, full


def check_rays():
    st = {"rays": 0, "bad": 0, "beyond_fog": 0, "own_hit": 0, "corners": 0}
    for ls in v233.FRESH[:5]:
        for fog in (5.0, 1.5, 1e9):
            A, pw = world(ls, fog)
            walls, shelter, full = truth(pw, A)
            opaque = lambda c: bool(walls[c] or full[c] or c == shelter)          # noqa: E731
            for pos in range(N * N):
                if walls[pos]:
                    continue
                adultcore.lib.ad_set_pos(A.h, pos)
                got = A.eye_look(32)
                ref, _, hits = eye_ref.look(N, pos, 32, fog, opaque, lambda c: -1)
                for k in range(32):
                    st["rays"] += 1
                    h, d, _, cor = got[k]
                    rh, rd, _, rc = ref[k]
                    st["corners"] += int(cor)
                    if int(h) != rh or int(cor) != rc or (h and abs(d - rd) > 1e-9):
                        st["bad"] += 1
                    if h and d > fog + 1e-9:
                        st["beyond_fog"] += 1
                    if h and hits[k] == pos:
                        st["own_hit"] += 1
    check("2 the rays equal the Python reference (fog 5, 1.5, none; 5 lands, every open cell)",
          st["bad"] == 0 and st["beyond_fog"] == 0 and st["own_hit"] == 0, str(st))


def check_builder():
    st = {"looks": 0, "extra": 0, "missing": 0, "clear_wrong": 0, "hit_wrong": 0}
    for ls in v233.FRESH[:3]:
        A, pw = world(ls, 5.0)
        walls, shelter, full = truth(pw, A)
        opaque = lambda c: bool(walls[c] or full[c] or c == shelter)              # noqa: E731
        for pos in range(N * N):
            if walls[pos]:
                continue
            adultcore.lib.ad_set_pos(A.h, pos)
            adultcore.lib.ad_clear_mem(A.h)
            adultcore.lib.ad_write_view(A.h)
            m = A.mem()
            _, passed, hits = eye_ref.look(N, pos, 32, 5.0, opaque, lambda c: -1)
            exp_clear = {c for p in passed for c in p} - {pos}
            exp_hit = {h for h in hits if h is not None}
            exp = exp_clear | exp_hit | {pos}
            seen = {c for c in range(N * N) if m[c, 0] > 0}
            st["looks"] += 1
            st["extra"] += len(seen - exp)
            st["missing"] += len(exp - seen)
            st["clear_wrong"] += sum(1 for c in exp_clear - exp_hit if m[c, 1] or m[c, 2] or m[c, 3])
            st["hit_wrong"] += sum(1 for c in exp_hit if (m[c, 1] != walls[c]) or (m[c, 2] != full[c])
                                   or (m[c, 3] != (c == shelter)))
    ok = st["extra"] == 0 and st["missing"] == 0 and st["clear_wrong"] == 0 and st["hit_wrong"] == 0
    check("3 the map-builder marks only Bob's cell, the cells light passed and the hits", ok, str(st))


def check_living(steps=3000):
    st = {"steps": 0, "wrong": 0, "eaten_cleared": 0}
    g = np.random.default_rng(5)
    for ls in v233.FRESH[3:6]:
        A, pw = world(ls, 5.0)
        for _ in range(steps):
            a = A.reflex(int(g.integers(5)))
            A.step(a)
            info = A.get()
            if info[6]:
                break
            pos = int(info[5])
            walls, shelter, full = truth(pw, A)
            opaque = lambda c: bool(walls[c] or full[c] or c == shelter)          # noqa: E731
            _, passed, hits = eye_ref.look(N, pos, 32, 5.0, opaque, lambda c: -1)
            m = A.mem()
            seen_now = ({c for p in passed for c in p} | {h for h in hits if h is not None} | {pos})
            for c in seen_now:
                ok = (m[c, 1] == walls[c]) and (m[c, 2] == full[c]) and (m[c, 3] == (c == shelter))
                st["wrong"] += not ok
            st["eaten_cleared"] += sum(1 for p in passed for c in p if not full[c] and m[c, 2] == 0)
            st["steps"] += 1
    check("4 while living, every cell just seen agrees with the land (eaten food cleared)", st["wrong"] == 0, str(st))


def check_blind():
    A, pw = world(v233.FRESH[6], "BLIND")
    before = A.mem().copy()
    pos = int(A.get()[5])
    adultcore.lib.ad_write_view(A.h)
    after = A.mem()
    changed = {c for c in range(N * N) if not np.array_equal(before[c, :4], after[c, :4])}
    check("5 blind: a look changes only Bob's own cell", changed <= {pos}, f"changed cells {sorted(changed)}, own {pos}")


def check_det(steps, scratch):
    s = Path(scratch)
    new_fast = HERE.parents[1] / "fast"
    a = child_params(new_fast, steps, (1, 32, 5.0), s / "det_a")
    b = child_params(new_fast, steps, (1, 32, 5.0), s / "det_b")
    check("6 determinism: a childhood with the eye, twice", all(np.array_equal(a[k], b[k]) for k in a),
          f"{steps:,} steps")


if __name__ == "__main__":
    steps = int(sys.argv[1]) if len(sys.argv) > 1 else 30_000
    scratch = sys.argv[2] if len(sys.argv) > 2 else str(HERE / "output" / "prev_build")
    check_old(steps, scratch)
    check_rays()
    check_builder()
    check_living()
    check_blind()
    check_det(steps, scratch)
    host = v233.host()
    print(f"{sum(RES)}/{len(RES)} checks pass on {host}")
    (HERE / f"checks_v233_{host}.log").write_text("\n".join(LOG + [f"{sum(RES)}/{len(RES)} pass"]) + "\n")
