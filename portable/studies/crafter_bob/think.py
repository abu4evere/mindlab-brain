"""Look 67 (design/portable_brain/crafter_looks_v1.md): three Bobs in Crafter, with the creator's yes of 27 Dec 2026. Is it pain that he lacks, or thinking far enough?
  python think.py try                       one practice Bob of every kind, 1,500 steps
  python think.py run 6 4120 4168           lives that are done are skipped
  python think.py show 4120 4168
  now      the main Bob
  far      the main Bob with 120 thoughts a step instead of 60: enough for three moves ahead with 17 moves (17 + 3 x 17 + 3 x 17 = 119). In his other worlds (3 to 5 moves) 60 are more than he can use, so there he stays the same Bob, move for move
  pain     the main Bob in a body where lost health is a need like hunger. ONLY for comparison: the creator does not want pain put into Bob
  random   random moves
As in live.py, and for every step: is a zombie beside him, does he face it; for every death: what took the last health."""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import live as L
import crafter_body as B
from crafter import objects
from portable.body import Obs, check_obs
from portable.config import Config
from portable.studies.quiet_wires import brain

OUT, STEPS = B.HERE.parents[1] / "output" / "crafter_think", 30_000
ARMS = ("now", "far", "pain", "random")
file = lambda arm, seed: OUT / arm / f"{seed}.json"
HIT = {}


def watched(cls, name):
    was = cls.update

    def update(self):
        p = HIT["p"]
        h = p.health
        was(self)
        if p.health < h:
            HIT["by"] = name + (", asleep" if HIT["slept"] else ", awake")
    cls.update = update


watched(objects.Zombie, "zombie")
watched(objects.Arrow, "arrow")


class Hurts(B.CrafterBody):
    """The same body, but lost health is a fourth need."""
    n_needs = 4

    def _obs(self):
        o = super()._obs()
        return Obs(o.senses, np.r_[o.needs, 1.0 if self.why == "dead" else (9 - self.p.inventory["health"]) / 9], o.done)


def born(arm, seed):
    return None if arm == "random" else brain.Bob(seed, cfg=brain.replace(Config(), budget=120)) if arm == "far" else brain.Bob(seed)


def one_life(arm, seed, steps=STEPS):
    t, ag, w, dice, which = time.time(), born(arm, seed), (Hurts if arm == "pain" else B.CrafterBody)(), np.random.default_rng([seed, 99]), np.random.default_rng([seed, 88])
    if ag:
        ag.attach(w)
    rows, lives, k, Z = np.zeros((steps, 7), np.float32), [], 0, [16 * q + B.AT["zombie"] for q in range(8)]
    while k < steps:
        start, o = k, check_obs(w.reset((int(which.integers(L.WORLDS)), int(which.integers(2 ** 31)))), w)
        HIT.clear()
        HIT["p"] = w.p
        while not o.done and k < steps:
            a = ag.act(o) if ag else int(dice.integers(w.n_actions))
            f = w.env._world[(int(w.p.pos[0] + w.p.facing[0]), int(w.p.pos[1] + w.p.facing[1]))][1]
            near, face = o.senses[Z].max() == 1, isinstance(f, objects.Zombie)
            HIT["slept"] = w.p.sleeping
            HIT.pop("by", None)
            x = check_obs(w.step(a), w)
            if ag:
                ag.learn(o, a, x)
            rows[k] = [*(np.array([9 - w.p.inventory[q] for q in ("food", "drink", "energy")]) / 9), w.p.inventory["health"], a, near, face]
            o, k = x, k + 1
        why = None
        if w.why == "dead":
            why = "lava" if w.env._world[w.p.pos][0] == "lava" else HIT.get("by") or ("thirst or hunger" if min(w.p.inventory["drink"], w.p.inventory["food"]) == 0 else "other")
        lives.append([start, k, w.why or "still alive", w.achieved(), why])
    q, last = rows.reshape(-1, min(L.BLOCK, steps), 7), rows[-(steps // 3):]
    M = lambda m: np.bincount(last[m, 4].astype(int), minlength=17).tolist()
    return {"lives": lives, "needs": (100 * q[..., :3].mean(1)).round(2).tolist(), "health": q[..., 3].mean(1).round(3).tolist(),
            "moves": {"beside": M(last[:, 5] == 1), "facing": M(last[:, 6] == 1), "else": M(last[:, 5] == 0)}, "seconds": time.time() - t}


def job(j):
    arm, seed = j
    p = file(arm, seed)
    p.parent.mkdir(parents=True, exist_ok=True)
    r = one_life(arm, seed)
    p.with_suffix(".part").write_text(json.dumps(r))
    p.with_suffix(".part").replace(p)


def show(S):
    D = {a: [json.loads(file(a, s).read_text()) for s in S] for a in ARMS}
    I = np.random.default_rng(0).integers(len(S), size=(10_000, len(S)))
    late = lambda d: [l for l in d["lives"] if l[2] == "dead" and l[1] > STEPS - STEPS // 3]
    share = lambda m, *k: 100 * np.sum(np.array(m)[list(k)]) / max(np.sum(m), 1)
    n = B.ACHIEVEMENTS.index
    LINES = [("steps for every death, LAST third", lambda d: (STEPS // 3) / max(len(late(d)), 1)),
             ("steps for every death, first third", lambda d: (STEPS // 3) / max(sum(l[2] == "dead" and l[1] <= STEPS // 3 for l in d["lives"]), 1)),
             ("killed by a zombie, % of late deaths", lambda d: 100 * np.mean([l[4].startswith("zombie") for l in late(d)])),
             ("killed asleep, % of late deaths", lambda d: 100 * np.mean([l[4].endswith("asleep") for l in late(d)])),
             ("thirst or hunger, % of late deaths", lambda d: 100 * np.mean([l[4] == "thirst or hunger" for l in late(d)])),
             ("lives with a zombie beaten, per 1,000 steps", lambda d: 1_000 / STEPS * sum(l[3][n("defeat_zombie")] for l in d["lives"])),
             ("lives with a drink, per 1,000 steps", lambda d: 1_000 / STEPS * sum(l[3][n("collect_drink")] for l in d["lives"])),
             ("zombie beside him: walks, %", lambda d: share(d["moves"]["beside"], 1, 2, 3, 4)), ("no zombie: walks, %", lambda d: share(d["moves"]["else"], 1, 2, 3, 4)),
             ("he faces a zombie: hits, %", lambda d: share(d["moves"]["facing"], 5)), ("no zombie: hits or takes, %", lambda d: share(d["moves"]["else"], 5)),
             ("health, last third (9 full)", lambda d: np.mean(d["health"][-2:])), ("thirst, last third (100 worst)", lambda d: np.mean(np.array(d["needs"])[-2:, 1])), ("hunger, last third", lambda d: np.mean(np.array(d["needs"])[-2:, 0]))]
    print(f"{len(S)} old Bobs ({S[0]}-{S[-1]}), {STEPS} steps each; in brackets: minus now, 95% interval over Bobs, * the whole interval on one side")
    print(f"{'':46s}{'now':>8s}" + "".join(f"{a:>32s}" for a in ARMS[1:]) + f"{'far minus pain':>28s}")
    def span(d):
        lo, hi = np.percentile(d[I].mean(1), [2.5, 97.5])
        return f"{d.mean():+.2f} [{lo:+.2f}, {hi:+.2f}]" + ("*" if lo > 0 or hi < 0 else " ")
    for name, f in LINES:
        X = {a: np.array([f(d) for d in D[a]], float) for a in ARMS}
        print(f"{name:46s}{X['now'].mean():8.2f}" + "".join(f"{X[a].mean():8.2f} {span(X[a] - X['now']):>23s}" for a in ARMS[1:]) + f"{span(X['far'] - X['pain']):>28s}")


if __name__ == "__main__":
    a = sys.argv[2:]
    if sys.argv[1] == "try":
        for arm in ARMS:
            r = one_life(arm, 1900, 1_500)
            print(f"{arm:8s}{r['seconds'] / 1_500 * 1e6:7.0f} us a step; deaths {[l[4] for l in r['lives']]}; needs {np.round(r['needs'][0])}", flush=True)
    elif sys.argv[1] == "run":
        jobs, t = [(q, s) for s in range(int(a[1]), int(a[2])) for q in ARMS if not file(q, s).exists()], time.time()
        print(len(jobs), "Bobs to go", flush=True)
        with ProcessPoolExecutor(int(a[0])) as ex:
            for i, _ in enumerate(ex.map(job, jobs), 1):
                if i % 20 == 0:
                    print(time.strftime("%H:%M:%S"), i, "done", f"{(time.time() - t) / 60:.0f} min", flush=True)
        print("ALL DONE", flush=True)
    else:
        show(range(int(a[0]), int(a[1])))
