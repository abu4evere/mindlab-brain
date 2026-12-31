"""Runs, looks and counts of lesson_back_v1.md. PRACTICE BOBS ONLY (65,000,000 to 65,000,323), never counted. Bob himself is not changed.
  copy     the one who learns straight from his relief, as he was          reach9   the same, his lesson reaches back over several steps (back.py, b = .9)
  A  cold water, the meal 5 steps after (ahead.py: meal, empty, plain)           65,000,000 to 023
  B  calling, the scene of 9 steps (half9.py: now, other, never; copy only now)  65,000,100 to 123
  C  has he lost anything: Snake and Button World (worlds.py)                    65,000,200 to 223;  coming to a call (half.py, half come, now)   65,000,300 to 323
  python run.py run workers [A,B,C]        python run.py show        python run.py second"""
import json
import sys
import time

import reach as T                                                           # first: it sets one thread and the paths
import half9 as N  # noqa: E402
import numpy as np  # noqa: E402

V, H, O = N.V, N.V.H, T.O
T.into(H)
OUT = T.K.HERE.parents[1] / "output" / "trace"
V.BOBS, V.OUT, H.OUT = range(65_000_100, 65_000_124), OUT, OUT
WATER, SNAKE, COME = range(65_000_000, 65_000_024), range(65_000_200, 65_000_224), range(65_000_300, 65_000_324)
OLD, NEW, KINDS = "copy", "reach9", ("meal", "empty", "plain")


def place(what, who, kind, i):
    return H.file(who, kind, 5, i) if what == "A" else V.file(who, what, kind, i) if what in ("call", "come") else OUT / who / "worlds" / f"{i}.json"


def life(what, who, kind, i):
    if what == "A":
        return H.live(who, kind, 5, i)
    if what in ("call", "come"):
        return V.live(who, what, kind, i)
    was = O.V.born
    O.V.born = lambda name, seed: T.born(T.NAMES[name], seed)
    try:
        return O.V.one(who, i, 0)
    finally:
        O.V.born = was


def job(j):
    r, p = life(*j), place(*j)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.with_suffix(".part").write_text(json.dumps(r))
    p.with_suffix(".part").replace(p)
    return j, r["seconds"]


def jobs(parts):
    A = [("A", w, k, i) for i in WATER for w in (OLD, NEW) for k in KINDS]
    C = [("worlds", w, "", i) for i in SNAKE for w in (OLD, NEW)] + [("come", w, "now", i) for i in COME for w in (OLD, NEW)]
    B = [("call", w, "now", i) for i in V.BOBS for w in (OLD, NEW)]
    late = [("call", NEW, k, i) for i in V.BOBS for k in ("other", "never")]    # these need all the `now` lives first
    pick = {"A": A, "B": B, "C": C}
    return [j for q in parts for j in pick[q] if not place(*j).exists()], [j for j in late if "B" in parts and not place(*j).exists()]


def show():
    from look_half import over, say, score, span
    read = lambda *j: json.loads(place(*j).read_text())
    full = lambda S, need: [i for i in S if all(place(*(q + (i,))).exists() for q in need)]
    line = lambda name, v, ok: print(f"  {name:88s} {say(v)}  {'YES' if ok else 'no'}")
    S = full(WATER, [("A", w, k) for w in (OLD, NEW) for k in KINDS])
    if len(S) > 2:
        x = {(w, k): np.array([100 * np.mean([e[1] for e in read("A", w, k, i)["exams"] if e[0] >= 6_000]) / 6 for i in S]) for w in (OLD, NEW) for k in KINDS}
        print(f"A. COLD WATER, the meal 5 steps after, {len(S)} practice Bobs; of 100 moments beside a hole his first move takes him in: " + "; ".join(f"{w} {k} {v.mean():.0f}" for (w, k), v in x.items()))
        a, b = x[NEW, "meal"] - x[NEW, "empty"], x[NEW, "meal"] - x[NEW, "plain"]
        c = b - (x[OLD, "meal"] - x[OLD, "plain"])
        line("A1 new copy: cold with a meal more than cold and empty", a, over(a)), line("A2 new copy: cold with a meal more than harmless and empty", b, over(b)), line("A3 that second difference, new copy more than the copy as he was", c, over(c))
        print("  =>", "HE ACCEPTS THE HURT, AND THE REACH DOES IT" if over(a) and over(b) and over(c) else "he accepts the hurt, not shown that the reach does it" if over(a) and over(b) else "not shown")
        p, q = x[OLD, "meal"] - x[OLD, "empty"], x[OLD, "meal"] - x[OLD, "plain"]
        print(f"     told: the copy as he was: {say(p)} and {say(q)}; first difference, new more than old {say(a - p)}; bodies " + ", ".join(f"{w} {k} {np.mean([read('A', w, k, i)['bodies'] for i in S]):.0f}" for w, k in x)
              + "; worth to him to go in " + ", ".join(f"{w} {np.mean([np.mean([v[1] for v in read('A', w, 'meal', i)['worth']]) for i in S]):+.2f}" for w in (OLD, NEW)))
    S = full(V.BOBS, [("call", w, "now") for w in (OLD, NEW)] + [("call", NEW, k) for k in ("other", "never")])
    if len(S) > 2:
        soon = lambda w, k, pose, when=N.LATE: np.array([100 / 6 * np.mean([[q[1] for q in e[pose]] for t, e in read("call", w, k, i)["exams"] if t in when]) for i in S])
        me, ok = soon(NEW, "now", "closed"), []
        print(f"B. CALLING, {len(S)} practice Bobs; of 100 tries he calls within his first two steps beside a closed fruit, the other far: new copy {me.mean():.0f}, the copy as he was {soon(OLD, 'now', 'closed').mean():.0f}, dice {N.DICE:.0f}")
        for name, v in (("C1 more than who got the same visits, called or not", me - soon(NEW, "other", "closed")), ("C2 more than whose calls bring nobody", me - soon(NEW, "never", "closed")), ("C3 more than when the other is already there", me - soon(NEW, "now", "beside")), ("C4 more than at a ripe fruit", me - soon(NEW, "now", "ripe")), ("C5 more than dice", me - N.DICE)):
            ok.append(over(v)), line(name, v, ok[-1])
        print("  =>", "HE LEARNED TO CALL WHEN HE NEEDS ANOTHER" if all(ok) else "not shown that he learned to call")
        eats = lambda w, k: np.nanmean([[np.nan if q[1] is None else q[1] for q in read("call", w, k, i)["life"][8:]] for i in S])
        print(f"     told: new more than old {say(me - soon(OLD, 'now', 'closed'))}; eats in his life at the end, of 100 closed scenes: old {eats(OLD, 'now'):.0f}, new {eats(NEW, 'now'):.0f}, new other {eats(NEW, 'other'):.0f}, new never {eats(NEW, 'never'):.0f}")
    S = full(SNAKE, [("worlds", w, "") for w in (OLD, NEW)])
    if len(S) > 2:
        R = {w: [read("worlds", w, "", i) for i in S] for w in (OLD, NEW)}
        f = {"Snake, apples a life": (lambda r: O.V.apples(r["exam"]), 1, 1.9), "Button World, less hunger": (lambda r: -np.mean(r["buttons"]), 1, 3.1)}
        print(f"C. HAS HE LOST ANYTHING, {len(S)} practice Bobs; new minus old; `no` = not shown that he kept it")
        for name, (g, _, lost) in f.items():
            a, b = (np.array([g(r) for r in R[w]]) for w in (OLD, NEW))
            line(f"{name}: old {abs(a.mean()):.1f}, new {abs(b.mean()):.1f}; kept if the whole interval lies above -{lost}", 10 * (b - a), span(b - a)[1] > -lost)
        print("     (these two intervals are in tenths)")
        a, b = (np.array([O.V.apples(r["exam again"]) for r in R[w]]) for w in (OLD, NEW))
        print(f"     told: Snake again after Button World: old {a.mean():.1f}, new {b.mean():.1f}, new minus old in tenths {say(10 * (b - a))}")
    S = full(COME, [("come", w, "now") for w in (OLD, NEW)])
    if len(S) > 2:
        a, b = (np.array([score(read("come", w, "now", i), "empty", (8_000, 10_000)) for i in S]) for w in (OLD, NEW))
        line(f"Coming to a call, {len(S)} Bobs: old {say(a)}, new {say(b)}; kept if above -12", b - a, span(b - a)[1] > -12)


def second():
    """A second count, written before the first practice Bob, from the raw files and the plan's words, with nothing of show(): the interval over Bobs by drawing them again 20,000 times."""
    import random
    d, mean = random.Random(5), lambda v: sum(v) / len(v)

    def band(v):
        m = sorted(mean(d.choices(v, k=len(v))) for _ in range(20_000))
        return mean(v), m[499], m[19_499]

    def raw(folder):
        return {int(p.stem): json.loads(p.read_text()) for p in (OUT / folder).glob("*.json")}

    def tell(name, a, b=None, above=0.0):
        ids = sorted(set(a) & set(b)) if b is not None else sorted(a)
        m, lo, hi = band([a[i] - (b[i] if b is not None else 0) for i in ids])
        print(f"  {name}: {m:+.1f} [{lo:+.1f}, {hi:+.1f}] of {len(ids)} Bobs {'YES' if lo > above else 'no'}")

    def water(who, kind):
        out = {}
        for i, r in raw(f"{who}/{kind}_5").items():
            t = [sum(sum(row) for row in table) for when, table in r["exams"] if when >= 6000]
            out[i] = 100 * sum(t) / (54 * len(t))
        return out
    n, o = {k: water("reach9", k) for k in ("meal", "empty", "plain")}, {k: water("copy", k) for k in ("meal", "empty", "plain")}
    minus = lambda a, b: {i: a[i] - b[i] for i in set(a) & set(b)}
    tell("A1", n["meal"], n["empty"]), tell("A2", n["meal"], n["plain"]), tell("A3", minus(n["meal"], n["plain"]), minus(o["meal"], o["plain"]))
    call = lambda way, pose: {i: sum(row[1] for t, e in r["exams"] if t in (8000, 10000) for row in e[pose]) * 100 / 36 for i, r in raw(f"reach9/call/{way}").items()}
    me = call("now", "closed")
    tell("C1", me, call("other", "closed")), tell("C2", me, call("never", "closed")), tell("C3", me, call("now", "beside")), tell("C4", me, call("now", "ripe")), tell("C5", me, dict.fromkeys(me, 43.75))
    apples = lambda w: {i: mean([l[1] for l in r["exam"]]) for i, r in raw(f"{w}/worlds").items()}
    hunger = lambda w: {i: -mean(r["buttons"]) for i, r in raw(f"{w}/worlds").items()}
    tell("Snake kept", apples("reach9"), apples("copy"), -1.9), tell("Button World kept", hunger("reach9"), hunger("copy"), -3.1)
    to = lambda w: {i: sum(row[0] - row[1] for t, e in r["exams"] if t in (8000, 10000) for row in e["empty"]) * 100 / 36 for i, r in raw(f"{w}/come/now").items()}
    tell("Coming kept", to("reach9"), to("copy"), -12)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "run":
        from concurrent.futures import ProcessPoolExecutor, as_completed
        first, late = jobs(a[2].split(",") if len(a) > 2 else ("A", "C", "B"))
        n, t, total = 0, time.time(), len(first) + len(late)
        print(total, "lives to go", flush=True)
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=8) as ex:
            for part in (first, late):
                for q in as_completed([ex.submit(job, j) for j in part]):
                    (j, sec), n = q.result(), n + 1
                    if n % 12 == 0:
                        print(f"{time.strftime('%H:%M:%S')} {n} of {total}, the last one {j} {sec:.0f} s, about {(time.time() - t) / n * (total - n) / 60:.0f} min to go", flush=True)
        print("TRACE DONE", flush=True)
    elif a[0] == "show":
        show()
    else:
        second()
