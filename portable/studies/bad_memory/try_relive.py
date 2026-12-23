"""Another way to relive, on spare Bobs. A relived moment starts from the inner state that was written down on the day itself, by a senses part that has changed since.
Known trouble in machines that learn from a store with a recurrent part (Kapturowski et al. 2019, R2D2: "recurrent state staleness"). Two repairs, in a copy of the engine:
  fresh   whenever he relives a moment, the inner state he ends up with is written into the next moment, if he still has it. No extra memory, no extra work.
  run     before he relives a moment he runs through the 16 moments before it with today's senses part (R2D2's "burn-in"). Needs a diary of everything he lived,
          so it is not a fair cure as it stands; it shows what a perfect repair could give.
Each with EVEN, shared (e_) or with an own predictor and scorer per body that starts empty (o_). From birth. No world is named, nothing is told.
python try_relive.py build ; python try_relive.py check ; python try_relive.py run 6 48 e_fresh o_fresh ; python try_relive.py show"""
import try_own as o  # first: it sets the threads
import ctypes as C  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

DIR, OUT = Path("D:/mindlab/portable/output/pilot_relive"), Path("D:/mindlab/portable/output/try_relive.json")
MORE = (
    ("struct Win { Vec s, d; int a; };", "struct Win { Vec s, d; int a; };\nstruct Day { Vec s, d, h; int prev, body; };\nstatic int RUN = 0, FRESH = 0;\nAPI void pb_relive(int run, int fresh) { RUN = run; FRESH = fresh; }"),
    ("    Vec z, za; int pb = 0;", "    std::vector<Day> diary; std::vector<int> where;                                                             // where: moment `seq` -> its place in the store\n    Vec z, za; int pb = 0;"),
    ("c->relM.push_back(0); c->relV.push_back(0);", "c->relM.push_back(0); c->relV.push_back(0); c->where.push_back(e); if (RUN) c->diary.push_back({x.s, x.d, x.h, x.prev, x.body});"),
    ("auto enc = [&](const Entry &e) -> Body & { Body &b = *c->bodies[e.body]; peek(*c, b, e.s.data(), e.prev, e.d.data(), e.h.data(), zt.data());",
     "auto enc = [&](const Entry &e) -> Body & { Body &b = *c->bodies[e.body]; Vec h = e.h;\n"
     "        if (RUN) { long long q = e.seq; for (int k = 0; k < RUN && q > 0 && c->diary[q - 1].body == e.body; k++) q--; h = c->diary[q].h; Vec y(c->Z); for (; q < e.seq; q++) { const Day &w = c->diary[q]; peek(*c, b, w.s.data(), w.prev, w.d.data(), h.data(), y.data()); h = y; } }\n"
     "        peek(*c, b, e.s.data(), e.prev, e.d.data(), h.data(), zt.data());\n"
     "        if (FRESH && e.seq + 1 < (long long)c->where.size()) { Entry &n = c->pool[c->where[e.seq + 1]]; if (n.seq == e.seq + 1 && n.body == e.body) n.h = zt; }"))
ARMS = {"e_fresh": ("even", 0, 1), "o_fresh": ("own", 0, 1), "e_run": ("even", 16, 0), "o_run": ("own", 16, 0)}


def make():
    o.DIR, o.CHANGES = DIR, o.CHANGES + MORE
    o.make()


def pilot(run, fresh):
    o.DIR = DIR
    o.pilot("own")
    L = o.engine.lib()
    L.pb_relive.restype, L.pb_relive.argtypes = None, [C.c_int, C.c_int]
    L.pb_relive(run, fresh)


def one(job):
    arm, seed = job
    kind, run, fresh = ARMS[arm]
    pilot(run, fresh)
    _, _, out = o.one((kind, seed))
    return arm, seed, out


class Slow(o.SlowOwn):
    """The same two repairs in the slow Python brain, written apart."""
    run = fresh = 0

    def learn(self, obs, a, nxt):
        p = self._pending
        self.book = getattr(self, "book", [])
        self.book.append(dict(s=np.array(obs.senses, float), prev=p["prev_action_in"], d=np.array(p["dneeds_in"], float), h=np.array(p["h_prev"], float), body=p["body_id"]))
        self.nr = len(self.book) - 1
        add = self.replay.add

        def tagged(step, priority):
            step["nr"] = self.nr
            add(step, priority=priority)
        self.replay.add = tagged
        super().learn(obs, a, nxt)
        self.replay.add = add

    def _replay_encode(self, step):
        if self.run:
            q = step["nr"]
            for _ in range(self.run):
                if q > 0 and self.book[q - 1]["body"] == step["body"]:
                    q -= 1
            h, A = self.book[q]["h"], self._bundles[step["body"]].adapter
            for i in range(q, step["nr"]):
                x = self.book[i]
                h = self.encoder.peek(A, x["s"], x["prev"], x["d"], h)
            step = step | {"h_prev": h}
        if self.fresh:
            step = step | {"h_prev": self.book[step["nr"]]["h"]}
        out = super()._replay_encode(step)
        if self.fresh and step["nr"] + 1 < len(self.book) and self.book[step["nr"] + 1]["body"] == step["body"]:
            self.book[step["nr"] + 1]["h"] = out[1].copy()  # a moment he no longer has is changed too, but nobody reads it again
        return out


def check():
    """The copy with the repairs is the slow brain with the repairs; with both off it is the copy of try_own.py. (Draws by priority here, as in the real brain; EVEN is the same line as before.)"""
    def life(cls, run, fresh, steps=(150, 260, 90)):
        pilot(run, fresh)
        ag, rows, worlds = cls(o.Config(), np.random.default_rng(3)), [], [o.SnakeWorld(life=60), o.ButtonWorld()]
        ag.run, ag.fresh = run, fresh
        for k, n in enumerate(steps):
            wd = worlds[k % 2]
            ag.attach(wd)
            obs, j = o.check_obs(wd.reset(o.board(3, 0, k)), wd), 0
            for _ in range(n):
                a = ag.act(obs)
                nxt = o.check_obs(wd.step(a), wd)
                ag.learn(obs, a, nxt)
                rows.append((a, ag.region or 0, ag.last_err_m, ag.last_lp_sig, *ag.z, *ag.h_slow))
                obs = nxt
                if obs.done:
                    j += 1
                    obs = o.check_obs(wd.reset(o.board(3, 1 + k, j)), wd)
        return ag, np.array(rows)

    base = None
    for run, fresh in ((0, 0), (0, 1), (16, 0)):
        (f, x), (s, y) = life(o.Own, run, fresh), life(Slow, run, fresh)
        d = max(np.abs(p.params[k] - q.params[k]).max() for i in f.mine for p, q in zip(f.mine[i], s.mine[i]) for k in p.params)
        base = x if base is None else base
        print(f"run {run:2d} fresh {fresh}: same choices {np.array_equal(x[:, :2], y[:, :2])}, largest difference in codes {np.nanmax(np.abs(x - y)):.1e}, in know-how {d:.1e} | different from no repair: {not np.array_equal(x, base, equal_nan=True)}")


def show(res):
    first, birth, own = json.load(open("D:/mindlab/portable/output/which_part.json")), json.load(open(o.b.OUT)), json.load(open("D:/mindlab/portable/output/try_own.json"))
    src = {"today": {s: dict(twin=x["twin"], away=x["away"], life=x["away_life"]) for s, x in first.items()}, "even": birth["even"] | own["even"], "own": own["own"]} | {a: x for a, x in res.items() if x}
    S = sorted(set.intersection(*(set(x) for x in src.values())))
    D = np.random.default_rng(0).integers(0, len(S), (10_000, len(S)))
    X = {a: [np.array([x[s][e] for s in S], float) for e in ("twin", "away")] for a, x in src.items()}
    L = {a: np.array([x[s]["life"] for s in S], float) for a, x in src.items()}
    risk, ap, sv = (lambda x: 1000 * x[..., 1].sum(-1) / x[..., 0].sum(-1)), (lambda x: x[..., 4].mean(-1) / (o.EXAM - 2)), (lambda x: 100 * x[..., 1].sum(-1) / x[..., 0].sum(-1))
    ci = lambda v, k=1: "[%+.*f, %+.*f]" % sum(((k, q) for q in np.nanpercentile(v, [2.5, 97.5])), ())  # noqa: E731
    print(f"{len(S)} Bobs; 95% intervals")
    for a, (p, q) in X.items():
        print(f"  {a:8s} wall {risk(p):5.1f} -> {risk(q):5.1f}, body {1000 * p[:, 3].sum() / p[:, 2].sum():5.1f} -> {1000 * q[:, 3].sum() / q[:, 2].sum():5.1f}, apples {ap(p):4.2f} -> {ap(q):4.2f} = {100 * ap(q) / ap(p):.0f}% kept {ci(100 * ap(q[D]) / ap(p[D]), 0)}, Button World {sv(L[a]):.1f}%")
        for r in ("today", "even", "own"):
            if a in ARMS:
                P, Q = X[r]
                print(f"           minus {r:5s}: after school apples {ap(p) - ap(P):+.2f} {ci(ap(p[D]) - ap(P[D]), 2)}, wall {risk(p) - risk(P):+.1f} {ci(risk(p[D]) - risk(P[D]))} | after Button World apples {ap(q) - ap(Q):+.2f} {ci(ap(q[D]) - ap(Q[D]), 2)}, wall {risk(q) - risk(Q):+.1f} {ci(risk(q[D]) - risk(Q[D]))}"
                      f" | Button World {sv(L[a]) - sv(L[r]):+.1f} {ci(sv(L[a][D]) - sv(L[r][D]))}")


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "build":
        make()
    elif mode == "check":
        check()
    else:
        res = json.load(open(OUT)) if OUT.exists() else {}
        if mode == "run":
            for a in sys.argv[4:]:
                res.setdefault(a, {})
            o.OUT = OUT
            with ProcessPoolExecutor(int(sys.argv[2]), max_tasks_per_child=1) as ex:
                for f in as_completed([ex.submit(one, (a, s)) for s in list(o.w.SEEDS)[:int(sys.argv[3])] for a in sys.argv[4:] if str(s) not in res[a]]):
                    a, s, r = f.result()
                    res[a][str(s)] = r
                    o.save(res)
        show(res)
