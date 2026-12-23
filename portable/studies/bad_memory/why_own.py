"""Why does a Bob with his own Snake predictor still lose more than half of his game? A look inside, on spare Bobs; every number is described, nothing is decided here.
He relives a school moment in two steps: he takes the inner state he had in that moment, as it was written down that day, and reads the moment with today's senses part.
In a real life the inner state comes from today's senses part too. If the senses part has changed, the two are not the same, and he would practise in a head he no longer has.
  relived way   the codes as he meets them when he relives his school moments
  living way    the codes he would have if he lived the whole school again today, moment by moment, with the same moves
For both: how wrong Snake's own predictor is about the next code and about the change in hunger; after school and after Button World.
Then the exam with parts of school put back:  gru   his senses part of school      know   the predictor, scorer and need head of school      both   must be the school exam exactly (check)
python why_own.py 6 16 own ; python why_own.py 0 16 own only prints"""
import try_own as o  # first: it sets the threads
import copy  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
import sys  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402

import numpy as np  # noqa: E402

import try_own2 as o2  # noqa: E402
import which_part as w  # noqa: E402
from run_forget import EXAM, LONG, SCHOOL, ButtonWorld, Config, SnakeWorld, board, check_obs, fates  # noqa: E402

OUT = "D:/mindlab/portable/output/why_own.json"


def one(job):
    arm, seed = job
    if arm == "copy":
        o.new_parts = o2.copied
    o.pilot("own")
    snake, buttons = SnakeWorld(size=10, n_apples=2, life=600), ButtonWorld()
    ag = (o.FastAgent if arm == "even" else o.Own)(Config(), np.random.default_rng(seed))
    ag._L = o.t.Even(ag._L)
    ag._L.on = True
    ag.attach(snake)
    tape = []

    def live(phase, k, world):
        obs, n = check_obs(world.reset(board(seed, phase, k)), world), 0
        while not obs.done:
            a = ag.act(obs)
            nxt = check_obs(world.step(a), world)
            if phase == 0:
                q = ag._pending
                tape.append((np.array(obs.senses, float), q["prev"], q["dneeds"].copy(), q["h_prev"].copy(), a, np.array(nxt.senses, float), np.array(nxt.needs, float) - np.array(obs.needs, float)))
            ag.learn(obs, a, nxt)
            obs, n = nxt, n + 1
        return n

    for k in range(SCHOOL):
        live(0, k, snake)
    st = {k: copy.deepcopy(getattr(ag, k)) for k in w.STATE}, copy.deepcopy(ag.rng.bit_generator.state)
    b = ag._bundles[0]

    def parts():
        m, v = (ag.model, ag.value)  # body 0 keeps the parts he was born with
        return {"gru": [ag.encoder.gru.params], "know": [m.params, v.params, b.head.params], "body": [b.adapter.params]}

    def exam():
        keep = {k: copy.deepcopy(getattr(ag, k)) for k in w.STATE}, copy.deepcopy(ag.rng.bit_generator.state)
        for k, v in st[0].items():
            setattr(ag, k, copy.deepcopy(v))
        ag.rng.bit_generator.state = copy.deepcopy(st[1])
        ag.learning, r = False, np.zeros(6)
        for i in range(EXAM):
            obs = check_obs(snake.reset(board(seed, 2, i)), snake)
            while not obs.done:
                a = ag.act(obs)
                if i >= 2:
                    f = fates(snake)
                    safe = 0 in f
                    r += [safe and 1 in f, safe and f[a] == 1, safe and 2 in f, safe and f[a] == 2, 0, 1]
                obs = check_obs(snake.step(a), snake)
            if i >= 2:
                r[4] += snake.apples_eaten
        ag.learning = True
        for k, v in keep[0].items():
            setattr(ag, k, v)
        ag.rng.bit_generator.state = keep[1]
        return r.tolist()

    def look():
        """Errors over the last 2,000 school moments, reading them the relived way and the living way."""
        E, A = ag.encoder, b.adapter
        h, codes = tape[0][3], []
        for s, prev, d, *_ in tape:
            h = E.peek(A, s, prev, d, h)
            codes.append(h)
        out = []
        for i in range(len(tape) - 2000, len(tape) - 1):
            s, prev, d, h0, a, s2, dn = tape[i]
            z = E.peek(A, s, prev, d, h0)
            row = [float(np.mean((h0 - codes[i - 1]) ** 2)), float(np.mean((z - codes[i]) ** 2))]
            for x, x2 in ((z, E.peek(A, s2, a, dn, z)), (codes[i], E.peek(A, s2, a, dn, codes[i]))):
                p, pn = ag.model.predict(x, A.act_emb[a], b.head)
                row += [float(np.mean((p - x2) ** 2)), float(np.mean((x - x2) ** 2)), float(np.mean((pn - dn) ** 2)), float(ag.value.v(x))]
            out.append(row)
        x = np.array(out)
        return [*x.mean(0), float(np.corrcoef(x[:, 5], x[:, 9])[0, 1])]

    res = {"twin": exam(), "look0": look()}
    school = {k: [{n: a.copy() for n, a in p.items()} for p in ps] for k, ps in parts().items()}
    ag.attach(buttons)
    n = k = 0
    while n < LONG:
        n, k = n + live(1, k, buttons), k + 1
    ag.attach(snake)
    res |= {"away": exam(), "look1": look()}
    now = {k: [{n: a.copy() for n, a in p.items()} for p in ps] for k, ps in parts().items()}

    def put(names, src):
        for g in names:
            for p, q in zip(parts()[g], src[g]):
                for n_, a in p.items():
                    a[...] = q[n_]

    for name, back in (("gru", ["gru"]), ("know", ["know"]), ("both", ["gru", "know"])):
        put(back, school)
        res[name] = exam()
        put(back, now)
    res["body_same"] = all(np.array_equal(a, school["body"][0][n_]) for n_, a in b.adapter.params.items())
    return arm, seed, res


if __name__ == "__main__":
    res = json.load(open(OUT)) if os.path.exists(OUT) else {}
    for a in sys.argv[3:]:
        res.setdefault(a, {})
    if int(sys.argv[1]):
        with ProcessPoolExecutor(int(sys.argv[1]), max_tasks_per_child=1) as ex:
            for f in as_completed([ex.submit(one, (a, s)) for s in list(w.SEEDS)[:int(sys.argv[2])] for a in sys.argv[3:] if str(s) not in res[a]]):
                a, s, r = f.result()
                res[a][str(s)] = r
                json.dump(res, open(OUT, "w"))
    for a in sys.argv[3:]:
        R = list(res[a].values())
        print(f"{a}: {len(R)} Bobs; everything of school put back = the school exam, every Bob: {all(r['both'] == r['twin'] for r in R)}; the small part of his body did not change while away: {all(r['body_same'] for r in R)}")
        for e, t in (("twin", "after school"), ("away", "after Button World"), ("gru", "  school's senses part back"), ("know", "  school's know-how back")):
            x = np.array([r[e] for r in R]).sum(0)
            print(f"  {t:30s} wall {1000 * x[1] / x[0]:6.1f} | own body {1000 * x[3] / x[2]:6.1f} | apples {x[4] / len(R) / (EXAM - 2):.2f}")
        for e, t in (("look0", "after school"), ("look1", "after Button World")):
            m = np.median([r[e] for r in R], 0)
            print(f"  {t}: inner state written down against today's {m[0]:.4f}, code {m[1]:.4f} | relived way: error next code {m[2]:.5f} (if nothing changed {m[3]:.5f}), hunger {m[4]:.6f}, score {m[5]:+.2f}"
                  f" | living way: next code {m[6]:.5f} (if nothing changed {m[7]:.5f}), hunger {m[8]:.6f}, score {m[9]:+.2f} | scores agree r = {m[10]:.2f}")
