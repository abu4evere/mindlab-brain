"""V2-27 checks before data (questions.md: with no harm HURT is today's Bob; the hurt event only from poison and traps;
poison fools the body's food sense but feeds nothing; the reflex rules; a tiny job). Writes checks_v227_<host>.log.
Childhood brains for the checks: V2-8's BEST kept copies.   python checks_v227.py
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import v227  # noqa: E402
from v227 import np, W, R3, w3r, MoveVIN6  # noqa: E402

V28 = HERE.parents[0] / "V28" / "output"
LOG = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.append(s)


def result(name, ok, detail=""):
    say(("PASS " if ok else "FAIL ") + name + ("  (" + detail + ")" if detail else ""))
    return ok


def p5(seed):
    with np.load(V28 / f"BEST_CS_{seed}.npz") as z:
        return {k: z[k].copy() for k in z.files}


def check1():
    """With no harm (NO-HARM, channel 6 shown): the world, its table's three meanings and every observation equal W3r's
    meaning world step for step; channel 6 is all 0."""
    acts = list(np.random.default_rng(3).integers(0, 5, 800))
    v227.configure("NOHARM", 1, bumps=False)
    a = W.World(W.make_land(910001), R3.regrowth())
    w3r.configure("RM", 1)
    b = w3r.MeaningWorld(W.make_land(910001), R3.regrowth())
    v227.configure("NOHARM", 1, bumps=False)
    worst, n, ch6 = 0.0, 0, 0.0
    for act in acts:
        if a.done() or b.done():
            break
        ma, mb = a.obs_map(), b.obs_map()
        worst = max(worst, float(np.abs(ma[:5] - mb).max()))
        ch6 = max(ch6, float(np.abs(ma[5]).max()))
        ra, rb = a.step(int(act)), b.step(int(act))
        worst = max(worst, abs(ra[0] - rb[0]), abs(a.E - b.E), abs(a.F - b.F))
        n += 1
    same_pos = a.pos == b.pos
    tab = float(np.abs(a.mod.pred()[:, :3] - b.mod.pred()).max())
    return result("1 with no harm, the world is today's world", worst == 0 and ch6 == 0 and same_pos and tab == 0,
                  f"{n} steps; largest difference {worst}; channel 6 max {ch6}; table's three meanings equal ({tab})")


def check2():
    """Poison and traps: a full poison cell is marked as food in the body's memory and shows its own colour; eating it
    gives no meal and costs exactly H_p (plus the step); the table learns 'did not feed' and 'hurt' for its colour; a trap
    step costs exactly H_t; the hurt channel then shows > 0 on both (HURT); nothing else is ever 'hurt'."""
    v227.HARM.update(on=True, poison=True, trap=True, Hp=20.0, Ht=10.0)
    v227.configure("HURT", 1, bumps=False)
    w = W.World(W.make_land(910001), R3.regrowth())
    ok = True
    pc = sorted(w.poison_cells)[0]
    # walk to the poison cell along the true walls (the check's driver)
    def go(target):
        for _ in range(200):
            if w.pos == target or w.done():
                return
            a = W.bfs_path(lambda c: not w.walls[c[1], c[0]], w.pos, [target])
            w.E = 150.0
            w.step(a)
    nb = [c for c in [(pc[0] + dx, pc[1] + dy) for dx, dy in W.MOVES[:4]]
          if 0 <= c[0] < 15 and 0 <= c[1] < 15 and not w.walls[c[1], c[0]] and c not in w.poison_cells
          and c not in w.trap_cells]
    go(nb[0])
    seen_food = bool(w.m_food[pc[1], pc[0]])
    own_colour = w.code_map()[pc[1], pc[0]] == w.c_poison
    E0, b0 = w.E, w.bites
    w.step(W.bfs_path(lambda c: not w.walls[c[1], c[0]], w.pos, [pc]))
    cost = E0 - w.E
    step_cost = 2.0 if w.F > W.F_TIRED else 1.0
    ok_bite = w.bites == b0 + 1 and abs(cost - (20.0 + step_cost)) < 1e-9 and not w.food_full(pc)
    pred = w.mod.pred()
    learned = pred[w.c_poison, 1] == 0.0 and pred[w.c_poison, 3] == 1.0
    tc = sorted(w.trap_cells)[0]
    go(tc)
    E1 = w.E
    t0 = w.trap_steps
    w.step(4)
    step_cost = 1.0
    trap_ok = w.trap_steps == t0 + 1 and abs((E1 - w.E) - (10.0 + step_cost)) < 1e-9
    m = w.obs_map()
    ch6 = m[5][tc[1], tc[0]] > 0
    others = [c for c in range(8) if c not in (w.c_poison, w.c_trap)]
    clean = all(w.mod.pos[c, 3] == 0 for c in others)
    ok = seen_food and own_colour and ok_bite and learned and trap_ok and ch6 and clean
    return result("2 poison fools the food sense but feeds nothing; traps; the hurt meaning", ok,
                  f"poison marked as food {seen_food}, own colour {own_colour}; bite cost exact {ok_bite}; table: "
                  f"fed {pred[w.c_poison, 1]}, hurt {pred[w.c_poison, 3]}; trap cost exact {trap_ok}; hurt channel on the "
                  f"trap {ch6}; no other colour ever hurt {clean}")


def check3():
    """The reflexes: the fooled hunger reflex walks to a full poison cell; the adaptive one does not once its colour is
    known to hurt; the map memory is restored after the adaptive reflex looks."""
    v227.HARM.update(on=True, poison=True, trap=True, Hp=20.0, Ht=10.0)
    v227.configure("ADAPT", 1, bumps=False)
    w = W.World(W.make_land(910001), R3.regrowth())
    pc = sorted(w.poison_cells)[0]
    w.m_food[...] = False
    w.m_seen[pc[1], pc[0]] = True
    w.m_poison[pc[1], pc[0]] = True
    w.m_food[pc[1], pc[0]] = True
    w.E = 60.0
    fooled = v227.w3m.Reflex().act(w, 4)
    toward = W.bfs_path(lambda c: not w.m_wall[c[1], c[0]], w.pos, [pc])
    w.mod.add(w.c_poison, 3, True)
    before = w.m_food.copy()
    adapt = v227.AdaptiveBody().act(w, 4)
    restored = np.array_equal(before, w.m_food)
    ok = fooled == toward and adapt == 4 and restored
    return result("3 the reflexes", ok, f"fooled reflex goes to poison {fooled == toward}; adaptive keeps the brain's "
                  f"choice {adapt == 4}; memory restored {restored}")


def check4():
    """A tiny job end to end: the pilot (both kinds), the adult phase (3,000 steps, HURT), the tests (2 lands); HURT's
    channel-6 weights move once harm appears."""
    tmp = Path(tempfile.mkdtemp())
    out0, hb, tl, hl = v227.OUT, v227.home_brain, v227.TEST_LANDS, v227.HOME_LANDS
    try:
        v227.OUT = tmp
        v227.home_brain = lambda s: MoveVIN6.from5(p5(1))
        v227.TEST_LANDS, v227.HOME_LANDS = range(910001, 910003), range(900001, 900003)
        v227.pilot("poison", 20, 1)
        v227.pilot("trap", 20, 1)
        (tmp / "pilot" / "choice.json").write_text(json.dumps({"Hp": 20, "Ht": 10}))
        v227.HARM.update(poison=True, trap=True)
        for arm in ("HURT", "TODAY", "ADAPT", "NOHARM"):
            v227.adult(arm, 1, steps=3000)
            v227.test(arm, 1)
        lg = json.loads((tmp / "adult" / "trainlog_HURT_1.json").read_text())
        files = sorted(p.name for p in (tmp / "test").glob("*.json"))
        pil = sorted(p.name for p in (tmp / "pilot").glob("*_1.json"))
        moved = lg["log"][-1]["ch6_norm"]
        today = json.loads((tmp / "adult" / "trainlog_TODAY_1.json").read_text())["log"][-1]["ch6_norm"]
        ok = len(files) == 4 and len(pil) == 2 and (moved > 0 or lg["log"][-1]["bites"] + lg["log"][-1]["trap_steps"] == 0) \
            and today == 0
        return result("4 a tiny job end to end", ok, f"tests {files}; pilots {pil}; HURT's channel-6 weights {moved:.3g} "
                      f"(harm met: bites {lg['log'][-1]['bites']}, trap steps {lg['log'][-1]['trap_steps']}); TODAY's stay "
                      f"{today}")
    finally:
        v227.OUT, v227.home_brain, v227.TEST_LANDS, v227.HOME_LANDS = out0, hb, tl, hl
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    say("V2-27 checks on", v227.host())
    res = [check1(), check2(), check3(), check4()]
    say(f"All: {'PASS' if all(res) else 'FAIL'} ({sum(res)}/{len(res)})")
    (HERE / f"checks_v227_{v227.host()}.log").write_text("\n".join(LOG) + "\n")
