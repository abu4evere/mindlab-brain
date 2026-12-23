"""Step 1 of forgetting_cure_draft_v2.md: OWN and BIG on spare Bobs (1400-1447), from birth, both with EVEN. A pilot, not a test.
  own    every body keeps its own predictor and its own scorer. The senses part stays shared. A body he has never had before starts with new ones
         (random weights, like the other small parts a new body gets today). A relived moment teaches the parts of the body it was lived in.
  big    shared as today, but predictor, scorer and the need head on the predictor have 73 inner cells instead of 32: as many numbers as own has for two bodies
  even   EVEN alone (32 of the 48 Bobs were already run in try_from_birth.py; here the other 16)
RULE, set in the draft before this was built: OWN goes on to the real test only if he keeps at least half of his school apples after Button World
(apples after Button World / apples after school, all 48 Bobs together).
The engine is a copy with a few lines changed (output/pilot_own); the real one is untouched.
python try_own.py build ; python try_own.py check ; python try_own.py run 6 ; python try_own.py show"""
import os

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import ctypes as C  # noqa: E402
import dataclasses  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

import try_cures as t  # noqa: E402
import try_from_birth as b  # noqa: E402
import which_part as w  # noqa: E402
from run_forget import EXAM, ButtonWorld, Config, FastAgent, SnakeWorld, board, check_obs  # noqa: E402
from portable import agent as agent_mod  # noqa: E402
from portable.core import model as model_mod, value as value_mod  # noqa: E402
from portable.fast import build, engine  # noqa: E402

DIR, OUT, BIG = Path("D:/mindlab/portable/output/pilot_own"), Path("D:/mindlab/portable/output/try_own.json"), 73
CHANGES = (  # (in the engine, in the copy); each must be found exactly once
    ("    Fac act; Net blind; ", "    Fac *model = nullptr; Net *value = nullptr; Fac act; Net blind; "),
    ("const int Z = c.Z, N = b.N, F = c.F, S = Z + c.Ad; Fac &m = c.model;", "Fac &m = *b.model; const int Z = c.Z, N = b.N, F = m.F, S = Z + c.Ad;"),
    ("static void td(Core &c, const double *z, double r, const double *zn, bool term) {", "static void td(Core &c, Body &b, const double *z, double r, const double *zn, bool term) { Net &V = *b.value;"),
    ("double v = 0, p = 0; if (!term) c.value.fwd(zn, &v); const double target = r + c.gamma * v; c.value.zero(); c.value.fwd(z, &p); const double d = -(target - p); c.value.bwd(&d, nullptr); adam(c.value.ps, c.value.step, c.lr);",
     "double v = 0, p = 0; if (!term) V.fwd(zn, &v); const double target = r + c.gamma * v; V.zero(); V.fwd(z, &p); const double d = -(target - p); V.bwd(&d, nullptr); adam(V.ps, V.step, c.lr);"),
    ("API Core *pb_new(", "static int FM = 0;\nAPI void pb_cells(int n) { FM = n; }\nAPI Core *pb_new("),
    ("c->model.init(mo, Z, c->Ad, c->F, Z); c->value.init(va, Z, c->F, 1);", "const int fm = FM ? FM : c->F; c->model.init(mo, Z, c->Ad, fm, Z); c->value.init(va, Z, fm, 1);"),
    ("b->on[0] = mk(hd, 4, 0, c->F * N);", "b->model = &c->model; b->value = &c->value; b->on[0] = mk(hd, 4, 0, c->model.F * N);"),
    ("API void pb_clear_window(", "API void pb_own(Core *c, int body, double **mo, double **va) { Body &b = *c->bodies[body]; b.model = new Fac; b.model->init(mo, c->Z, c->Ad, c->model.F, c->Z); b.value = new Net; b.value->init(va, c->Z, c->model.F, 1); }\nAPI void pb_clear_window("),
    ("Fac &m = c->model; const int Z = c->Z, F = c->F, N = b.N,", "Fac &m = *b.model; const int Z = c->Z, F = m.F, N = b.N,"),
    ("c->value.fwd(k.z, &v);", "b.value->fwd(k.z, &v);"),
    ("const Body &b = *c->bodies[c->pb]; td(*c, c->z.data()", "Body &b = *c->bodies[c->pb]; td(*c, b, c->z.data()"),
    ("const int N = enc(e).N; td(*c, zt.data()", "Body &B = enc(e); const int N = B.N; td(*c, B, zt.data()"),
    ("        if (cum.empty()) { cum.resize(W);", "        if (old[i] == 2) { pick[i] = c->whole(std::min(W - 1, (size_t)(u[io++] * W))); continue; }\n        if (cum.empty()) { cum.resize(W);"))


def make():
    DIR.mkdir(exist_ok=True)
    src = (Path(engine.__file__).parent / "core.cpp").read_text(encoding="utf-8")
    for a, z in CHANGES:
        assert src.count(a) == 1, (src.count(a), a)
        src = src.replace(a, z)
    assert src.count("c.model") + src.count("c.value") == 0, "a shared part is still used directly"
    (DIR / "core.cpp").write_text(src, encoding="utf-8")
    build.HERE = DIR
    print("built", build.build(DIR / "libpbrain.dll"))


def cells(cls, n):
    """The same part with n inner cells."""
    return lambda *a: cls(*a[:-2], dataclasses.replace(a[-2], hidden=n), a[-1])


def pilot(arm):
    """Point this process at the copy; `big` also gets its larger parts."""
    engine.LIB, engine._lib = DIR / "libpbrain.dll", None
    L, n = engine.lib(), BIG if arm == "big" else 32
    L.pb_cells.restype, L.pb_cells.argtypes = None, [C.c_int]
    L.pb_cells(n)
    agent_mod.ActionModel, agent_mod.Value, agent_mod.NeedHead = cells(model_mod.ActionModel, n), cells(value_mod.Value, n), cells(model_mod.NeedHead, n)


def new_parts(ag):
    """A new body's own predictor and scorer. `spawn` leaves the brain's own dice where they are."""
    g, = ag.rng.spawn(1)
    return agent_mod.ActionModel(ag.cfg, g), agent_mod.Value(ag.cfg, g)


class Own(FastAgent):
    def attach(self, body):
        i = super().attach(body)
        self.mine = getattr(self, "mine", None) or {i: (self.model, self.value)}  # his first body has the parts he was born with
        if i not in self.mine:
            m, v = self.mine[i] = new_parts(self)
            self._L.pb_own.restype, self._L.pb_own.argtypes = None, [C.c_void_p, C.c_int, C.c_void_p, C.c_void_p]
            self._L.pb_own(self._c, self._cbody[i], engine._with_opt(m.opt)[0], engine._with_opt(v.opt)[0])
        return i


class SlowOwn(agent_mod.Agent):
    """The same idea in the slow Python brain, written apart, to check the copy against."""
    def use(self, i):
        self.model, self.value = self.mine[i]

    def attach(self, body):
        i = super().attach(body)
        self.mine = getattr(self, "mine", None) or {i: (self.model, self.value)}
        if i not in self.mine:
            self.mine[i] = new_parts(self)
        self.use(i)
        return i

    def _replay_model_update(self, step):
        self.use(step["body"])
        super()._replay_model_update(step)
        self.use(self._attached_id)

    def _replay_value_update(self, step):
        self.use(step["body"])
        super()._replay_value_update(step)
        self.use(self._attached_id)


def one(job):
    arm, seed = job
    pilot(arm)
    t.PILOT, b.FastAgent, made = DIR, FastAgent, []

    def agent(cfg, rng):
        made.append((Own if arm == "own" else FastAgent)(cfg, rng))
        return made[0]

    b.FastAgent = agent
    _, _, out = b.one(("even", seed))
    ag = made[0]
    shared = sum(p.size for p in ag.encoder.gru.params.values())
    parts = ag.mine.values() if arm == "own" else [(ag.model, ag.value)]
    know = sum(p.size for a, c in parts for q in (a.params, c.params) for p in q.values())
    return arm, seed, out | {"moments": len(ag.memory()[0]), "numbers": [shared, know]}


def check():
    """1 the copy with nothing switched on is the real engine; 2 own and big in the copy are the slow Python brain; 3 Button World alone never touches Snake's own parts."""
    def life(cls, arm, steps=(260, 420, 120), relive=True):
        pilot(arm)
        ag, rows, worlds = cls(Config(), np.random.default_rng(3)), [], [SnakeWorld(life=60), ButtonWorld()]
        for k, n in enumerate(steps):
            wd = worlds[k % 2]
            ag.attach(wd)
            obs, j = check_obs(wd.reset(board(3, 0, k)), wd), 0
            for _ in range(n):
                a = ag.act(obs)
                nxt = check_obs(wd.step(a), wd)
                ag.learn(obs, a, nxt)
                rows.append((a, ag.region or 0, ag.last_err_m, ag.last_lp_sig, *ag.z, *ag.h_slow))
                obs = nxt
                if obs.done:
                    j += 1
                    obs = check_obs(wd.reset(board(3, 1 + k, j)), wd)
        return ag, np.array(rows)

    def know(ag):
        parts = ag.mine if hasattr(ag, "mine") else {0: (ag.model, ag.value)}
        out = {f"{i}.{n}.{k}": p for i, (m, v) in parts.items() for n, q in (("m", m.params), ("v", v.params)) for k, p in q.items()}
        return out | {f"g.{k}": p for k, p in ag.encoder.gru.params.items()} | {f"{i}.h.{k}": p for i, x in ag._bundles.items() for k, p in x.head.params.items()}

    for arm, fast, slow in (("today", FastAgent, agent_mod.Agent), ("own", Own, SlowOwn), ("big", FastAgent, agent_mod.Agent)):
        (f, x), (s, y) = life(fast, arm), life(slow, arm)
        p, q = know(f), know(s)
        assert p.keys() == q.keys()
        print(f"{arm:5s} copy against the slow brain: same choices {np.array_equal(x[:, :2], y[:, :2])}, largest difference in codes {np.nanmax(np.abs(x - y)):.1e}, in weights {max(np.abs(p[k] - q[k]).max() for k in p):.1e}, "
              f"shared + know-how numbers {sum(a.size for k, a in p.items() if k[0] == 'g')} + {sum(a.size for k, a in p.items() if k[0] != 'g' and '.h.' not in k)}, need heads {sum(a.size for k, a in p.items() if '.h.' in k)}")
    f, x = life(FastAgent, "today")
    engine.LIB, engine._lib = Path(engine.__file__).parent / "libpbrain.dll", None
    real, lib = life.__globals__["pilot"], engine.lib()
    globals()["pilot"] = lambda arm: None
    r, y = life(FastAgent, "today")
    globals()["pilot"] = real
    print("copy with nothing switched on = the real engine, bit for bit:", np.array_equal(x, y, equal_nan=True) and all(np.array_equal(a, know(r)[k]) for k, a in know(f).items()))
    pilot("own")
    ag, wd = Own(Config(), np.random.default_rng(5)), [SnakeWorld(life=60), ButtonWorld()]
    ag.attach(wd[0])
    ag.attach(wd[1])  # no Snake moment is ever lived, so none can be relived
    before = {k: a.copy() for k, a in know(ag).items()}
    obs = check_obs(wd[1].reset(1), wd[1])
    for _ in range(300):
        a = ag.act(obs)
        nxt = check_obs(wd[1].step(a), wd[1])
        ag.learn(obs, a, nxt)
        obs = nxt if not nxt.done else check_obs(wd[1].reset(2), wd[1])
    moved = {k: not np.array_equal(a, before[k]) for k, a in know(ag).items()}
    print("300 steps of Button World: Snake's own parts moved", any(v for k, v in moved.items() if k[0] == "0"), "| Button World's own moved", all(v for k, v in moved.items() if k[0] == "1"), "| senses moved", all(v for k, v in moved.items() if k[0] == "g"))


def save(res):
    tmp = OUT.with_suffix(".tmp")
    with open(tmp, "w") as f:
        json.dump(res, f)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, OUT)


def show(res):
    first, birth = json.load(open("D:/mindlab/portable/output/which_part.json")), json.load(open(b.OUT))
    src = {"today": {s: dict(twin=x["twin"], away=x["away"], life=x["away_life"]) for s, x in first.items()}, "even": birth["even"] | res["even"], "big": res["big"], "own": res["own"]}
    S = sorted(set.intersection(*(set(x) for x in src.values())))
    D = np.random.default_rng(0).integers(0, len(S), (10_000, len(S)))
    X = {a: [np.array([x[s][e] for s in S], float) for e in ("twin", "away")] for a, x in src.items()}
    L = {a: np.array([x[s]["life"] for s in S], float) for a, x in src.items()}
    risk, ap, sv = (lambda x: 1000 * x[..., 1].sum(-1) / x[..., 0].sum(-1)), (lambda x: x[..., 4].mean(-1) / (EXAM - 2)), (lambda x: 100 * x[..., 1].sum(-1) / x[..., 0].sum(-1))
    ci = lambda v, k=1: "[%+.*f, %+.*f]" % sum(((k, q) for q in np.nanpercentile(v, [2.5, 97.5])), ())  # noqa: E731
    print(f"{len(S)} Bobs; 95% intervals")
    for a, (p, q) in X.items():
        kept = 100 * ap(q) / ap(p)
        print(f"  {a:5s} after school: wall {risk(p):5.1f}, body {1000 * p[:, 3].sum() / p[:, 2].sum():5.1f}, apples {ap(p):4.2f} | after Button World: wall {risk(q):5.1f}, body {1000 * q[:, 3].sum() / q[:, 2].sum():5.1f}, apples {ap(q):4.2f}"
              f" = {kept:.0f}% kept {ci(100 * ap(q[D]) / ap(p[D]), 0)} | Button World survived {sv(L[a]):.1f}%")
        print(f"        his own loss: wall {risk(q) - risk(p):+.1f} {ci(risk(q[D]) - risk(p[D]))}, apples {ap(q) - ap(p):+.2f} {ci(ap(q[D]) - ap(p[D]), 2)}")
        for r in ("today", "even", "big"):
            if a in ("even", "big", "own") and list(X).index(r) < list(X).index(a):
                P, Q = X[r]
                print(f"        minus {r}: after Button World wall {risk(q) - risk(Q):+.1f} {ci(risk(q[D]) - risk(Q[D]))}, apples {ap(q) - ap(Q):+.2f} {ci(ap(q[D]) - ap(Q[D]), 2)}; after school apples {ap(p) - ap(P):+.2f} {ci(ap(p[D]) - ap(P[D]), 2)}; "
                      f"Button World {sv(L[a]) - sv(L[r]):+.1f} {ci(sv(L[a][D]) - sv(L[r][D]))}")
    if len(S) == len(w.SEEDS):
        k = ap(X["own"][1]) / ap(X["own"][0])
        print(f"RULE: OWN keeps {100 * k:.1f}% of his school apples; at least 50% needed: {'GOES ON to the real test' if k >= .5 else 'DROPPED'}")
        print("own after school = even after school, every Bob:", all(src["own"][s]["twin"] == src["even"][s]["twin"] for s in S))


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "build":
        make()
    elif mode == "check":
        check()
    else:
        res = json.load(open(OUT)) if OUT.exists() else {"own": {}, "big": {}, "even": {}}
        if mode == "run":
            old = json.load(open(b.OUT))["even"]
            todo = [(a, s) for s in w.SEEDS for a in res if str(s) not in res[a] and not (a == "even" and str(s) in old)]
            with ProcessPoolExecutor(int(sys.argv[2]), max_tasks_per_child=1) as ex:
                for f in as_completed([ex.submit(one, x) for x in todo]):
                    a, s, o = f.result()
                    res[a][str(s)] = o
                    save(res)
        show(res)
