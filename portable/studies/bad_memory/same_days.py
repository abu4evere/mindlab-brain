"""The council's check (round 2, point 3): are old inner states the reason he forgets? The same recorded Snake days, the same predictor; only the inner state he starts from differs.
  written   the inner state as it was written down on the day itself
  store     the inner state that is in his memory now (with FRESH it has been refreshed; without FRESH it is the written one)
  living    the inner state he would have today, had he lived the whole school again with today's senses part and the same moves
  exam      no recorded day: the days he really lives in the exam, so other situations than those of school
why_own.py already compared `written` with `living` on the same 2,000 days (16 Bobs: 0.0019 against 0.0031 after Button World). My notes for the council said it compared different days; that was wrong.
New here: the versions that refresh, the days of the exam, a sample of the whole school instead of its end, 32 other Bobs (1900-1931).
Error = how wrong Snake's predictor is about the next code, as a share of how much the code changes in one step (1 = no better than `nothing changes`), so that brains can be compared.
Only days he still has in memory at the end are counted, and the same days before and after. Described only; no rule hangs on it. What each result would mean, written before it was run:
  living far above store, without FRESH, after Button World      he practises from inner states he no longer has
  with FRESH that gap at most half as large                      refreshing repairs just that
  exam far above living, after Button World                      new situations are a second reason
Every Bob must be the Bob of the repeat: both his exams are compared with the saved ones.
python same_days.py build ; python same_days.py 6 32 own o_fresh e_fresh b_fresh ; python same_days.py 0 32 only prints"""
import try_big_fresh as tb  # first: it sets the threads
import copy  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

import which_part as w  # noqa: E402
from run_forget import EXAM, LONG, SCHOOL, ButtonWorld, Config, SnakeWorld, board, check_obs, fates  # noqa: E402

r, o, OUT, DAYS = tb.r, tb.o, Path("D:/mindlab/portable/output/same_days.json"), 1500
ARMS = {"own": ("own", 0), "o_fresh": ("own", 1), "e_fresh": ("even", 1), "b_fresh": ("big", 1)}
r.DIR = Path("D:/mindlab/portable/output/pilot_same")
r.MORE += (("API int64_t pb_memory(", "API void pb_inner(Core *c, double *h) { for (size_t i = 0; i < c->nrec() + c->heap.size(); i++) { const Entry &e = c->pool[c->whole(i)]; std::copy(e.h.begin(), e.h.end(), h + e.seq * c->Z); } }\n"
            "API int64_t pb_memory("),)  # read-only: the inner state of every moment he still has


def one(job):
    arm, seed = job
    kind, fresh = ARMS[arm]
    tb.switch(fresh)
    o.pilot(kind)
    C = r.C
    snake, buttons = SnakeWorld(size=10, n_apples=2, life=600), ButtonWorld()
    ag = (o.Own if kind == "own" else o.FastAgent)(Config(), np.random.default_rng(seed))
    inner = ag._L.pb_inner
    inner.restype, inner.argtypes = None, [C.c_void_p, C.c_void_p]
    ag._L = o.t.Even(ag._L)
    ag._L.on = True
    ag.attach(snake)
    tape, lived = [], []

    def note(book, obs, a, nxt):
        q = ag._pending
        book.append((np.array(obs.senses, float), q["prev"], q["dneeds"].copy(), q["h_prev"].copy(), a, np.array(nxt.senses, float), np.array(nxt.needs, float) - np.array(obs.needs, float)))

    def live(phase, k, world):
        obs, n, = check_obs(world.reset(board(seed, phase, k)), world), 0
        while not obs.done:
            a = ag.act(obs)
            nxt = check_obs(world.step(a), world)
            if phase == 0:
                note(tape, obs, a, nxt)
            ag.learn(obs, a, nxt)
            obs, n = nxt, n + 1
        return n

    def exam():
        keep = {k: copy.deepcopy(getattr(ag, k)) for k in w.STATE}, copy.deepcopy(ag.rng.bit_generator.state)
        for k, v in st[0].items():
            setattr(ag, k, copy.deepcopy(v))
        ag.rng.bit_generator.state = copy.deepcopy(st[1])
        ag.learning, x = False, np.zeros(6)
        lived.clear()
        for i in range(EXAM):
            obs = check_obs(snake.reset(board(seed, 2, i)), snake)
            while not obs.done:
                a = ag.act(obs)
                if i >= 2:
                    f = fates(snake)
                    safe = 0 in f
                    x += [safe and 1 in f, safe and f[a] == 1, safe and 2 in f, safe and f[a] == 2, 0, 1]
                nxt = check_obs(snake.step(a), snake)
                if i >= 2:
                    note(lived, obs, a, nxt)
                obs = nxt
            if i >= 2:
                x[4] += snake.apples_eaten
        ag.learning = True
        for k, v in keep[0].items():
            setattr(ag, k, v)
        ag.rng.bit_generator.state = keep[1]
        return x.tolist()

    b, E = ag._bundles[0], ag.encoder

    def miss(day, h):
        """How wrong the predictor is from inner state h, how much the code changes, how wrong it is about hunger."""
        s, prev, d, _, a, s2, dn = day
        z = E.peek(b.adapter, s, prev, d, h)
        z2 = E.peek(b.adapter, s2, a, dn, z)
        p, pn = ag.model.predict(z, b.adapter.act_emb[a], b.head)
        return np.mean((p - z2) ** 2), np.mean((z - z2) ** 2), np.mean((pn - dn) ** 2)

    def look(days):
        kept = ag.memory()[2]
        H = np.full((len(kept), ag.cfg.d_z), np.nan)
        inner(ag._c, H.ctypes.data)
        assert np.array_equal(kept, ~np.isnan(H[:, 0])) and len(kept) >= len(tape)
        h, codes = tape[0][3], []
        for s, prev, d, *_ in tape:
            h = E.peek(b.adapter, s, prev, d, h)
            codes.append(h)
        out = [[*miss(tape[i], tape[i][3]), *(miss(tape[i], H[i]) if kept[i] else [np.nan] * 3), *miss(tape[i], codes[i - 1]), np.mean((tape[i][3] - codes[i - 1]) ** 2), np.mean((H[i] - codes[i - 1]) ** 2)] for i in days]
        pick = np.random.default_rng([seed, 78]).permutation(len(lived))[:DAYS]
        return np.array(out), np.mean([miss(lived[i], lived[i][3]) for i in pick], 0).tolist()

    for k in range(SCHOOL):
        live(0, k, snake)
    st = {k: copy.deepcopy(getattr(ag, k)) for k in w.STATE}, copy.deepcopy(ag.rng.bit_generator.state)
    days = np.sort(np.random.default_rng([seed, 77]).permutation(np.arange(1, len(tape)))[:DAYS])
    res = {"twin": exam()}
    a0, res["exam0"] = look(days)
    ag.attach(buttons)
    n = k = 0
    while n < LONG:
        n, k = n + live(1, k, buttons), k + 1
    ag.attach(snake)
    res["away"] = exam()
    a1, res["exam1"] = look(days)
    both = ~np.isnan(a0[:, 3]) & ~np.isnan(a1[:, 3])
    return arm, seed, res | {"days": int(both.sum()), "of": len(days), "look0": a0[both].mean(0).tolist(), "look1": a1[both].mean(0).tolist()}


def show(R, n):
    old = json.load(open(tb.OLD)) | (json.load(open(tb.OUT)) if tb.OUT.exists() else {})
    ci = lambda v: "[%.2f, %.2f]" % tuple(np.percentile(v, [2.5, 97.5]))  # noqa: E731
    G = {}
    for a, x in R.items():
        S = sorted(x)[:n]
        same = [x[s]["twin"] == old[a][s]["twin"] and x[s]["away"] == old[a][s]["away"] for s in S if s in old.get(a, {})]
        print(f"{a}: {len(S)} Bobs; the same Bobs as in the repeat: {sum(same)} of {len(same)}; days counted per Bob {np.mean([x[s]['days'] for s in S]):.0f} of {np.mean([x[s]['of'] for s in S]):.0f}")
        D = np.random.default_rng(0).integers(0, len(S), (10_000, len(S)))
        G[a] = {}
        for e, t in ((0, "after school"), (1, "after Button World")):
            L, X = np.array([x[s][f"look{e}"] for s in S]), np.array([x[s][f"exam{e}"] for s in S])
            m = {"written": L[:, 0] / L[:, 1], "store": L[:, 3] / L[:, 4], "living": L[:, 6] / L[:, 7], "exam": X[:, 0] / X[:, 1]}
            hun = {"written": L[:, 2], "store": L[:, 5], "living": L[:, 8], "exam": X[:, 2]}
            print(f"  {t:18s} error, share of the change: " + ", ".join(f"{k} {v.mean():.2f} {ci(v[D].mean(1))}" for k, v in m.items()) + f" | inner state off by: written {L[:, 9].mean():.4f}, store {L[:, 10].mean():.4f} | hunger error x1000: " + ", ".join(f"{k} {1000 * v.mean():.1f}" for k, v in hun.items()))
            G[a][e] = m["living"] - m["store"], m["exam"] - m["living"], S
            print(f"  {'':18s} living minus store {G[a][e][0].mean():+.3f} {ci(G[a][e][0][D].mean(1))}, exam minus living {G[a][e][1].mean():+.3f} {ci(G[a][e][1][D].mean(1))}")
    if "own" in G and "o_fresh" in G and G["own"][1][2] == G["o_fresh"][1][2]:
        p, q = G["own"][1][0], G["o_fresh"][1][0]
        D = np.random.default_rng(0).integers(0, len(p), (10_000, len(p)))
        print(f"the gap living minus store after Button World: OWN {p.mean():.3f}, NEW {q.mean():.3f}, NEW minus OWN {q.mean() - p.mean():+.3f} {ci((q - p)[D].mean(1))}; at most half: {q.mean() <= p.mean() / 2}")


if __name__ == "__main__":
    if sys.argv[1] == "build":
        r.make()
    else:
        R = json.load(open(OUT)) if OUT.exists() else {}
        for a in sys.argv[3:]:
            R.setdefault(a, {})
        if int(sys.argv[1]):
            o.OUT = OUT
            with ProcessPoolExecutor(int(sys.argv[1]), max_tasks_per_child=1) as ex:
                for f in as_completed([ex.submit(one, (a, s)) for s in range(1900, 1900 + int(sys.argv[2])) for a in sys.argv[3:] if str(s) not in R[a]]):
                    a, s, x = f.result()
                    R[a][str(s)] = x
                    o.save(R)
        show(R, int(sys.argv[2]))
