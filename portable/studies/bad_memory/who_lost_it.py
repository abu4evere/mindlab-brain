"""Why does NEW still eat 40% less after Button World? (Council, round 3: all three suspect the scorer.) Spare Bobs 1900 up, the same lives as in try_again.py; nothing new is learned and no part of him is changed for good.
A. The exam after the trip again, with parts of the day he left school put back (as which_part.py did for today's Bob):
     away     nothing put back          scorer   only his old scorer             know   old predictor, need head and scorer        senses   only his old senses part
     broken   everything old, except that the scorer is the one from after the trip            (everything old must be the exam after school: checked on the first Bobs)
B. The same recorded school days, his brain of before and of after the trip (each with the inner states its own senses part gives): does he choose the apple beside him, does he choose a crash?
C. The same days: can apples and crashes beside him still be read from his inner state (a straight-line reader, learned on the odd lives, tested on the even ones; 0.5 = chance, 1 = perfect)?
D. The same days: does his scorer still follow what really came (relief of hunger later in that life)?
E. What goes wrong in the exam: how long he lives, how he dies, how often he takes an apple beside him, apples per 100 steps.
Curiosity plays no part in the exam: with learning off its pull is zero.
WHAT EACH RESULT WOULD MEAN, written before the run. Lost = apples after school minus apples after the trip.
  "It is mainly the scorer"          `scorer` wins back at least half of the lost apples, and its gain has the whole 95% interval above 0
  "It is mainly the senses part"     the same for `senses`
  "It is his know-how as a whole"    the same for `know`, and not for `scorer`
  none of them                       no single part explains it. If `broken` loses at least half, the scorer did change, but together with the other parts: parts that learned to fit each other, not one broken part
  A warning: an old part put beside new ones may fail only because they no longer fit. So a "no" for the scorer is weaker than a "yes".
My guesses: mainly the scorer 20%, mainly the senses 10%, know-how as a whole 15%, none 55%.
The same for the bigger shared brain (b_fresh), because a tie would make it Bob; read by the same words.
Size, fixed before: all 96 spare Bobs (1900-1995) for both. Tried on one Bob first, for the checks only.
python who_lost_it.py 6 96 o_fresh b_fresh ; python who_lost_it.py 0 96 only prints"""
import try_big_fresh as tb  # first: it sets the threads
import copy  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

import which_part as w  # noqa: E402
from run_forget import _DIRS, EXAM, LONG, SCHOOL, ButtonWorld, Config, SnakeWorld, board, check_obs, fates  # noqa: E402
from portable.body import felt  # noqa: E402

o, OUT = tb.o, Path("D:/mindlab/portable/output/who_lost_it.json")
ARMS = {"o_fresh": ("own", 1), "b_fresh": ("big", 1)}
SWAPS = {"scorer": ["value"], "know": ["model", "value", "head"], "senses": ["gru"], "broken": ["gru", "model", "head", "body"]}
WHY = ("wall", "self", "starved", "survived")


def apples(world):
    """For each move: is there an apple in that cell?"""
    r, c = world.snake[0]
    return [(r + _DIRS[(world.heading + t) % 4][0], c + _DIRS[(world.heading + t) % 4][1]) in world.apples for t in (-1, 0, 1)]


def auc(x, y):
    """The chance that a day with it gets a higher value than a day without it."""
    r = np.empty(len(x))
    r[np.argsort(x, kind="stable")] = np.arange(1, len(x) + 1)
    n = y.sum()
    return (r[y].sum() - n * (n + 1) / 2) / (n * (len(y) - n)) if 0 < n < len(y) else np.nan


def one(job):
    arm, seed = job
    kind, fresh = ARMS[arm]
    tb.switch(fresh)
    o.pilot(kind)
    snake, buttons = SnakeWorld(size=10, n_apples=2, life=600), ButtonWorld()
    ag = (o.Own if kind == "own" else o.FastAgent)(Config(), np.random.default_rng(seed))
    ag._L = o.t.Even(ag._L)
    ag._L.on = True
    assert ag.attach(snake) == 0
    tape, res = [], {}  # tape: senses, move before, change of need before, inner state before, need, crash per move, apple per move, life, relief that came

    def live(phase, k, world):
        obs, n = check_obs(world.reset(board(seed, phase, k)), world), 0
        while not obs.done:
            a = ag.act(obs)
            if phase == 0:
                q = ag._pending
                tape.append([np.array(obs.senses, float), q["prev"], q["dneeds"].copy(), q["h_prev"].copy(), np.array(obs.needs, float), [f > 0 for f in fates(world)], apples(world), k, 0.])
            nxt = check_obs(world.step(a), world)
            if phase == 0:
                tape[-1][8] = ag.cfg.reward_scale * float(felt(np.array(obs.needs, float)) - felt(np.array(nxt.needs, float)))
            ag.learn(obs, a, nxt)
            obs, n = nxt, n + 1
        return n

    def exam():
        keep = {k: copy.deepcopy(getattr(ag, k)) for k in w.STATE}, copy.deepcopy(ag.rng.bit_generator.state)
        for k, v in st[0].items():
            setattr(ag, k, copy.deepcopy(v))
        ag.rng.bit_generator.state = copy.deepcopy(st[1])
        ag.learning, x, more = False, np.zeros(6), np.zeros(7)  # more: times an apple was beside him, times he took it, lives ended by wall, body, hunger, time, other
        for i in range(EXAM):
            obs = check_obs(snake.reset(board(seed, 2, i)), snake)
            while not obs.done:
                a = ag.act(obs)
                if i >= 2:
                    f, p = fates(snake), apples(snake)
                    safe = 0 in f
                    x += [safe and 1 in f, safe and f[a] == 1, safe and 2 in f, safe and f[a] == 2, 0, 1]
                    more[:2] += [any(p), p[a]]
                obs = check_obs(snake.step(a), snake)
            if i >= 2:
                x[4] += snake.apples_eaten
                why = str(snake.death_reason)
                more[2 + (WHY.index(why) if why in WHY else 4)] += 1
        ag.learning = True
        for k, v in keep[0].items():
            setattr(ag, k, v)
        ag.rng.bit_generator.state = keep[1]
        return x.tolist() + more.tolist()

    def look():
        """B, C, D on the same recorded days, with the parts he has now."""
        b, h, Z, choice, V = ag._bundles[0], tape[0][3], [], [], []
        for s, prev, d, _, need, *_ in tape:
            h = ag.encoder.peek(b.adapter, s, prev, d, h)
            Z.append(h)
            choice.append(int(np.argmax(ag.scores(h, need, np.zeros(3)))))
            V.append(float(ag.value.v(h)))
        Z, V, choice = np.array(Z), np.array(V), np.array(choice)
        crash, apple, lives = np.array([t[5] for t in tape]), np.array([t[6] for t in tape]), np.array([t[7] for t in tape])
        i, odd = np.arange(len(tape)), lives % 2 == 1
        X = np.column_stack([(Z - Z[odd].mean(0)) / (Z[odd].std(0) + 1e-9), np.ones(len(Z))])
        read = lambda y: auc(X[~odd] @ np.linalg.solve(X[odd].T @ X[odd] + np.eye(X.shape[1]), X[odd].T @ y[odd]), y[~odd])  # noqa: E731
        G, g = np.zeros(len(tape)), 0.
        for j in range(len(tape) - 1, -1, -1):
            g = tape[j][8] + (ag.cfg.gamma * g if j + 1 < len(tape) and lives[j + 1] == lives[j] else 0.)
            G[j] = g
        beside, risky = apple.any(1), crash.any(1) & ~crash.all(1)
        return {"took": float(apple[i, choice][beside].mean()), "crash": float(crash[i, choice][risky].mean()), "read_apple": float(np.nanmean([read(apple[:, m]) for m in range(3)])),
                "read_crash": float(np.nanmean([read(crash[:, m]) for m in range(3)])), "follows": float(np.corrcoef(V, G)[0, 1])}, choice

    for k in range(SCHOOL):
        live(0, k, snake)
    st, old = ({k: copy.deepcopy(getattr(ag, k)) for k in w.STATE}, copy.deepcopy(ag.rng.bit_generator.state)), w.save(ag, 0)
    res["twin"] = exam()
    res["days_before"], c0 = look()
    ag.attach(buttons)
    n = k = 0
    while n < LONG:
        n, k = n + live(1, k, buttons), k + 1
    ag.attach(snake)
    res["away"], now = exam(), w.save(ag, 0)
    res["days_after"], c1 = look()
    res["same_choice"] = {"after": float((c0 == c1).mean())}
    for name, back in SWAPS.items():
        w.put(ag, 0, old, back)
        res[name] = exam()
        res["days_" + name], c = look()
        res["same_choice"][name] = float((c0 == c).mean())
        w.put(ag, 0, now, list(now))
    if seed < 1906:
        w.put(ag, 0, old, list(old))
        res["all"] = exam()
    res["moved"] = {p: float(np.sqrt(sum(((now[p][x] - old[p][x]) ** 2).sum() for x in now[p]) / sum((old[p][x] ** 2).sum() for x in now[p]))) for p in now}
    return arm, seed, res | {"days": len(tape)}


def show(R, n):
    saved = json.load(open(tb.OLD)) | json.load(open(tb.OUT))
    ci = lambda v: "[%+.2f, %+.2f]" % tuple(np.nanpercentile(v, [2.5, 97.5]))  # noqa: E731
    for a, x in R.items():
        S = sorted(x)[:n]
        same = [x[s]["twin"][:6] == saved[a][s]["twin"] and x[s]["away"][:6] == saved[a][s]["away"] for s in S]
        print(f"{a}: {len(S)} Bobs; the same Bobs as in the repeat: {sum(same)} of {len(S)}; everything old put back = the exam after school: {[x[s]['all'] == x[s]['twin'] for s in S if 'all' in x[s]]}")
        D, names = np.random.default_rng(0).integers(0, len(S), (10_000, len(S))), ["twin", "away", *SWAPS]
        E = {e: np.array([x[s][e] for s in S], float) for e in names}
        ap = {e: E[e][:, 4] / (EXAM - 2) for e in names}
        lost = ap["twin"] - ap["away"]
        print(f"  A. apples lost: {lost.mean():.2f} {ci(lost[D].mean(1))}")
        for e in names:
            t, gain = E[e].sum(0), ap[e] - ap["away"]
            print(f"     {e:7s} apples {ap[e].mean():.2f}, wall {1000 * t[1] / t[0]:5.1f}, body {1000 * t[3] / t[2]:5.1f}" + ("" if e == "away" else f" | won back {gain.mean():+.2f} {ci(gain[D].mean(1))} = {100 * gain.mean() / lost.mean():.0f}% of the loss {ci(100 * gain[D].mean(1) / lost[D].mean(1))}")
                  + f" | E. steps per life {t[5] / len(S) / (EXAM - 2):.0f}, apples per 100 steps {100 * t[4] / t[5]:.2f}, takes an apple beside him {100 * t[7] / t[6]:.0f}%, dies by wall {100 * t[8] / t[8:].sum():.0f}%, body {100 * t[9] / t[8:].sum():.0f}%, hunger {100 * t[10] / t[8:].sum():.0f}%, end of time {100 * t[11] / t[8:].sum():.0f}%, other {100 * t[12] / t[8:].sum():.0f}%")
        words = {"took": "B. takes the apple beside him", "crash": "B. chooses a crash when he need not", "read_apple": "C. apple can be read", "read_crash": "C. crash can be read", "follows": "D. scorer follows what came"}
        for k, t in words.items():
            V = {e: np.array([x[s]["days_" + e][k] for s in S]) for e in ("before", "after", *SWAPS)}
            print(f"  {t:36s} " + ", ".join(f"{e} {np.nanmean(v):.3f}" for e, v in V.items()) + f" | after minus before {np.nanmean(V['after'] - V['before']):+.3f} [%+.3f, %+.3f]" % tuple(np.nanpercentile(np.nanmean((V["after"] - V["before"])[D], 1), [2.5, 97.5])))
        print("  B. the same choice as before the trip:", ", ".join(f"{e} {100 * np.mean([x[s]['same_choice'][e] for s in S]):.0f}%" for e in x[S[0]]["same_choice"]), "| parts moved:", ", ".join(f"{p} {np.mean([x[s]['moved'][p] for s in S]):.2f}" for p in x[S[0]]["moved"]), f"| recorded days per Bob {np.mean([x[s]['days'] for s in S]):.0f}")
        good = {e: (ap[e] - ap["away"]).mean() >= lost.mean() / 2 and np.percentile((ap[e] - ap["away"])[D].mean(1), 2.5) > 0 for e in SWAPS}
        print("  MEANING, as written before:", "it is mainly the scorer" if good["scorer"] else "it is mainly the senses part" if good["senses"] else "it is his know-how as a whole" if good["know"] else
              "no single part explains it" + ("; the scorer did change, together with the others" if (ap["twin"] - ap["broken"]).mean() >= lost.mean() / 2 else ""))


if __name__ == "__main__":
    R = json.load(open(OUT)) if OUT.exists() else {}
    for a in sys.argv[3:]:
        R.setdefault(a, {})
    if int(sys.argv[1]):
        o.OUT = OUT
        with ProcessPoolExecutor(int(sys.argv[1]), max_tasks_per_child=1) as ex:
            for f in as_completed([ex.submit(one, (a, s)) for a in sys.argv[3:] for s in range(1900, 1900 + int(sys.argv[2])) if str(s) not in R[a]]):
                a, s, x = f.result()
                R[a][str(s)] = x
                o.save(R)
    show(R, int(sys.argv[2]))
