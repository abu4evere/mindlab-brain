"""Third look at eyes + nose, same 32 spare Bobs (1800-1831). What we know: without eyes he does use the nose (1.95 apples against 0.50 with a ghost nose, 32 of 32 Bobs, when quiet senses are turned
up), beside eyes he does not. My guess: the eyes teach him faster, so he never learns the nose. Puppies and kittens are born with closed eyes and find their mother by smell; the eyes open later.
  late        eyes closed in lives 1-40, open (2 cells of fog) from life 41 on; the nose has two tips all his life
  gain, raw   as in pilot2.py: quiet senses turned up, or Bob as he is today
Nothing is told to him about when or why. Read: lives 81-120, when his eyes have been open for 40 lives, and beside it lives 41-60, right after they open.
THE RULE, before any run: the nose counts as used beside open eyes if late minus late ghost has its 97.5% interval above 0 (two ways are tried) in lives 81-120. This is the third look at the same 32 Bobs,
so a yes is not a finding: it only earns a repeat on 96 new spare Bobs (2100-2195) with the same rule. A no ends tonight's looks: then no big test of eyes + nose is proposed.
Shown beside: does he pay for the closed eyes (late against always open, same nose, same lives)?
python pilot3.py 6 32 ; python pilot3.py 0 32 only prints"""
import pilot2 as q  # first: it sets the threads
import json  # noqa: E402
import sys  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402

import numpy as np  # noqa: E402

p, CLOSED = q.p, 40
ARMS = {f"late{g}{h}": ((2, "two", int(bool(g))), h.strip() or "raw") for h in (" gain", "") for g in ("", " ghost")}


class Late(q.Hearing):
    def reset(self, seed):
        self.sight = 0 if seed % 1000 < CLOSED else 2
        return super().reset(seed)


def one(job):
    arm, seed = job
    p.ARMS[arm], Late.way = ARMS[arm]
    p.EyesNoseSnake = Late
    return p.one((arm, seed))


def show(seeds):
    names = list(ARMS) + ["fog+two gain", "fog+two ghost gain", "fog+two", "fog+two ghost"]
    R = {a: {s: json.load(open(f))["lives"] for s in seeds if (f := p.OUT / f"{a}_{s}.json").exists()} for a in names}
    R = {a: x for a, x in R.items() if x}
    S = sorted(set.intersection(*(set(x) for x in R.values())))
    D = np.random.default_rng(0).integers(0, len(S), (10_000, len(S)))
    ci = lambda v, w=95: "%+.2f [%+.2f, %+.2f]" % (v.mean(), *np.percentile(v[D].mean(1), [50 - w / 2, 50 + w / 2]))  # noqa: E731
    ap = lambda a, i, j: np.array([np.mean([x[1] for x in R[a][s][i:j]]) for s in S])  # noqa: E731
    pull = lambda a, i: (lambda t: 100 * (t[:, 0, 1] - t[:, 0, 2]) / np.maximum(t[:, 0, 0], 1))(np.array([np.sum([x[3] for x in R[a][s][i:]], 0) for s in S]))  # noqa: E731
    print(f"{len(S)} Bobs; 95% intervals over Bobs unless it says 97.5%")
    for a in R:
        d = [x[2] for s in S for x in R[a][s][80:]]
        print(f"  {a:20s} apples: lives 21-40 {ap(a, 20, 40).mean():5.2f} | 41-60 {ap(a, 40, 60).mean():5.2f} | 81-120 {ap(a, 80, 120).mean():5.2f} | " + ", ".join(f"{k} {100 * d.count(k) / len(d):.0f}%" for k in ("wall", "self", "starved", "survived")) + f" | nearer moves with no apple seen, 81-120 {ci(pull(a, 80))}")
    ok = {}
    for h in (" gain", ""):
        for what, i, j in (("lives 41-60 ", 40, 60), ("lives 81-120", 80, 120)):
            v = ap(f"late{h}", i, j) - ap(f"late ghost{h}", i, j)
            print(f"  late{h or ' raw'}: nose minus ghost nose, {what} 97.5% {ci(v, 97.5)} ({(v > 0).sum()} up, {(v < 0).sum()} down)")
        ok[h.strip() or "raw"] = bool(np.percentile(v[D].mean(1), 1.25) > 0)
        print(f"    nearer moves with no apple seen, lives 81-120 {ci(pull(f'late{h}', 80) - pull(f'late ghost{h}', 80))}")
        if f"fog+two{h}" in R:
            print(f"    late minus always open, same nose, lives 81-120 {ci(ap(f'late{h}', 80, 120) - ap(f'fog+two{h}', 80, 120))}; ghost {ci(ap(f'late ghost{h}', 80, 120) - ap(f'fog+two ghost{h}', 80, 120))}")
    print("RULE:", ok, "->", "goes on" if any(ok.values()) else "no; the looks end here")


if __name__ == "__main__":
    seeds = range(2100, 2196) if "new" in sys.argv else p.SEEDS[:int(sys.argv[2])]
    if int(sys.argv[1]):
        with ProcessPoolExecutor(int(sys.argv[1]), max_tasks_per_child=1) as ex:
            for f in as_completed([ex.submit(one, (a, s)) for s in seeds for a in ARMS if not (p.OUT / f"{a}_{s}.json").exists()]):
                f.result()
    show(seeds)
