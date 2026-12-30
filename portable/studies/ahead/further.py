"""Does he learn from things further away when he looks further? (design/portable_brain/look_further_v1.md) PRACTICE BOBS ONLY (62,000,000 to 62,000,023), a look, never counted. Bob himself is not changed.
The land with holes, the exam and the lines are those of ahead.py, word for word; only the Bobs are new: all of them count more or less for later, nothing else differs.
  python further.py check        python further.py run workers [learners]        python further.py show
own .97 a step (Bob himself), far .99, far5 .995, far9 .999. Beside it, for each: Snake, Button World, Snake again (own_eyes.worlds), as a guard."""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

import ahead as H

H.COUNTS.update(far5=.995, far9=.999)
H.OUT = H.HERE.parents[1] / "output" / "further"
WHO, BOBS, T23 = ("own", "far", "far5", "far9"), range(62_000_000, 62_000_024), 2.069
plain = H.born
guard = lambda who, i: H.OUT / who / "worlds" / f"{i}.json"


def born(who, seed):
    if who == "own":
        return plain(who, seed)
    was = H.COUNTS["far"]
    H.COUNTS["far"] = H.COUNTS[who]
    try:
        return plain("far", seed)
    finally:
        H.COUNTS["far"] = was


H.born = born


def old_worlds(who, i):
    import own_eyes as O
    was = O.V.born
    O.V.born = lambda name, seed: born(who, seed)
    try:
        r = O.V.one("own", i, 0)
    finally:
        O.V.born = was
    p = guard(who, i)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.with_suffix(".part").write_text(json.dumps(r))
    p.with_suffix(".part").replace(p)
    return (who, "worlds", 0, i), r["seconds"]


def job(j):
    return old_worlds(j[0], j[3]) if j[1] == "worlds" else H.job(*j)


def line(v):
    v = np.asarray(v, float)
    h = T23 * v.std(ddof=1) / len(v) ** .5
    return f"{v.mean():+.1f} [{v.mean() - h:+.1f}, {v.mean() + h:+.1f}]", v.mean() - h > 0, v.mean() + h < 0


def show():
    into = lambda r: 100 * np.mean([e[1] for e in r["exams"] if e[0] >= 6_000]) / 6
    X, S = {}, {}
    for who in WHO:
        S[who] = [i for i in BOBS if all(H.file(who, k, d, i).exists() for k in H.KINDS for d in H.WAYS)]
        if len(S[who]) < 3:
            continue
        print(f"\n{who} ({H.COUNTS[who]:g} a step), {len(S[who])} practice Bobs. Of 100 moments beside a hole, steps 6,000 to 8,000, his first move takes him in")
        for d in H.WAYS:
            R = {k: {i: json.loads(H.file(who, k, d, i).read_text()) for i in S[who]} for k in H.KINDS}
            x = {k: np.array([into(R[k][i]) for i in S[who]]) for k in H.KINDS}
            X[who, d] = {i: x["meal"][n] - x["plain"][n] for n, i in enumerate(S[who])}
            a, b, c = (line(x[p] - x[q]) for p, q in (("meal", "empty"), ("meal", "plain"), ("warm", "plain")))
            w = [np.mean([q[1] for q in R["meal"][i]["worth"]]) for i in S[who]]
            print(f"  meal after {d:2d}: " + " ".join(f"{k} {v.mean():.0f}" for k, v in x.items()) + f" | meal - empty {a[0]}, meal - plain {b[0]}, warm - plain {c[0]} | worth to him {np.mean(w):+.2f}, above zero in {sum(np.array(w) > 0)} | {'ACCEPTS THE HURT' if a[1] and b[1] else 'not shown'}")
    print("\nThe direct question: meal - plain, the same Bob number, minus Bob himself; the mean of 20 and 60 steps, then each")
    for who in WHO[1:]:
        if (who, 20) in X and ("own", 20) in X:
            both = [i for i in S[who] if i in S["own"]]
            f = lambda ds: line([np.mean([X[who, d][i] - X["own", d][i] for d in ds]) for i in both])
            m = f((20, 60))
            print(f"  {who:5s} {m[0]} {'FURTHER THAN BOB HIMSELF' if m[1] else 'not shown'} | 20: {f((20,))[0]} | 60: {f((60,))[0]} | 1 and 5: {f((1, 5))[0]}")
    print("\nThe guard, his old worlds: apples a life in Snake, the same again after Button World, hunger in the last 1,000 steps of Button World (less is better); minus Bob himself")
    get = {w: {i: json.loads(guard(w, i).read_text()) for i in BOBS if guard(w, i).exists()} for w in WHO}
    ap = lambda r, k: float(np.mean([q[1] for q in r[k]]))
    for who in WHO:
        both = [i for i in get[who] if i in get["own"]]
        if len(both) > 2:
            f = [[ap(get[who][i], "exam") for i in both], [ap(get[who][i], "exam again") for i in both], [get[who][i]["buttons"][-1] for i in both]]
            o = [[ap(get["own"][i], "exam") for i in both], [ap(get["own"][i], "exam again") for i in both], [get["own"][i]["buttons"][-1] for i in both]]
            d = [line(np.subtract(p, q)) for p, q in zip(f, o)]
            print(f"  {who:5s} {len(both)} Bobs: {np.mean(f[0]):.1f} / {np.mean(f[1]):.1f} / {np.mean(f[2]):.1f}" + ("" if who == "own" else f" | {d[0][0]} / {d[1][0]} / {d[2][0]}   {'WORSE' if d[0][2] or d[1][2] or d[2][1] else 'not shown to be worse'}"))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        for who in a[1:] or WHO:
            x, y = (H.live(who, "meal", 20, 31_000_001, 800, 400, True) for _ in range(2))
            print(who, "counts", born(who, 31_000_001).cfg.gamma, "the same life twice:", all(x[q] == y[q] for q in ("book", "trips", "sums", "exams", "worth")), f"{x['seconds']:.0f} s for 800 steps", flush=True)
    elif a[0] == "run":
        who = a[2].split(",") if len(a) > 2 else WHO
        jobs = [(w, k, d, i) for i in BOBS for w in who for k, d in [("worlds", 0)] + [(k, d) for d in H.WAYS for k in H.KINDS]]
        jobs, t = [j for j in jobs if not (guard(j[0], j[3]) if j[1] == "worlds" else H.file(*j)).exists()], time.time()
        print(len(jobs), "lives to go", flush=True)
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=8) as ex:
            for n, q in enumerate(as_completed([ex.submit(job, j) for j in jobs]), 1):
                j, sec = q.result()
                if n % 34 == 0:
                    print(f"{time.strftime('%H:%M:%S')} {n} of {len(jobs)}, the last one {sec:.0f} s, about {(time.time() - t) / n * (len(jobs) - n) / 60:.0f} min to go", flush=True)
        print("FURTHER DONE", flush=True)
    else:
        show()
