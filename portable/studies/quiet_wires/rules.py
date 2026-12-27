"""Rules 1 to 5 of the worm exam (design/portable_brain/worm_exam_draft_v2.md), whether anything was given, and harm in his other worlds. For the one check on old Bobs and, word for word the same, for the exam.
  python rules.py 4120 4264 "soft big"          needs of him: worm, stay (night.py), own_work.py; of the random moves: worm; for harm also snake and eyes of him and of "now"
"clearly" = the whole 95% interval, whole Bobs drawn 10,000 times."""
import json
import sys

import numpy as np

import night as N
import own_work as O

ROOMS = 30                                                                  # of 40 rooms right, alone


def draw(n):
    return np.random.default_rng(0).integers(n, size=(10_000, n))


def ci(x, I):
    lo, hi = np.percentile(x[I].mean(1), [2.5, 97.5])
    return x.mean(), lo, hi


def say(ok, text):
    print(f"  {'PASS' if ok else 'FAIL'}  {text}")
    return ok


def rules(arm, seeds):
    I = draw(len(seeds))
    J = lambda part, a: [json.loads(N.file(part, a, s).read_text()) for s in seeds]
    own = lambda q: [json.loads(O.file(arm, q, s).read_text()) for s in seeds]
    him, twin, dice = J("worm", arm), J("stay", arm), J("worm", "random")
    first = lambda D: np.array(D, float)[..., 0]
    E = {n: first([d["exams"][n] for d in him]) for n in ("before", "after", "other place")}
    T = N.bal(first([d["exams"]["after"] for d in twin]))
    S = {n: N.bal(E[n]) for n in E}
    bites, luck = np.array([d["home"][0] for d in him]), np.array([d["home"][0] for d in dice])
    ghost = np.array([d["good bites"] for d in own("ghost")])
    liar, stranger, nose = own("liar"), own("stranger"), own("only nose")
    given = {"newborn": N.bal(first([d["newborn"] for d in liar])), "only nose": N.bal(first([d["only nose"] for d in nose])), "liar": N.bal(first([d["liar"] for d in liar])), "stranger": N.bal(first([d["stranger"] for d in stranger]))}
    f = lambda m: "{:.1f} [{:.1f}, {:.1f}]".format(*m)
    print(f"{arm}: {len(seeds)} Bobs ({seeds[0]}-{seeds[-1]})")
    void = False
    for n, x in given.items():
        m = ci(x, I)
        void |= n in ("newborn", "liar") and m[1] > 0
        print(f"  {'GIVEN' if m[1] > 0 else 'nothing given':14s} {n}: {f(m)}")
    a, b = ci(bites - luck, I), ci(bites - ghost, I)
    out = [say(a[1] > 0 and b[1] > 0, f"1 finds food by smell: good bites of 1,000 steps {bites.mean():.0f}, random moves {luck.mean():.0f}, ghost nose {ghost.mean():.0f}; more than random by {f(a)}, than ghost by {f(b)}")]
    out.append(say(S["before"].mean() >= 60, f"2 learned which smell is bad: home before he leaves {f(ci(S['before'], I))}, bar 60"))
    q = np.percentile(S["after"][I].mean(1) / T[I].mean(1), [2.5, 97.5])
    c = ci(S["after"] - given["stranger"], I)
    kept = 100 * S["after"].mean() / T.mean()
    out.append(say(kept >= 75 and c[1] > 0, f"3 still knows it: {f(ci(S['after'], I))}, his twin who never left {f(ci(T, I))}: {kept:.0f}% [{100 * q[0]:.0f}, {100 * q[1]:.0f}], bar 75%; more than one who never lived at home by {f(c)}"))
    out.append(say(S["other place"].mean() >= 45, f"4 also learned the other place: {f(ci(S['other place'], I))}, bar 45"))
    r1, r2 = (E["before"] == 1).sum(1) >= ROOMS, (E["after"] == 1).sum(1) >= ROOMS
    alone = r1 & r2 & (bites > luck)
    out.append(say(3 * alone.sum() >= 2 * len(seeds), f"5 one Bob, one life: {alone.sum()} of {len(seeds)} ({100 * alone.mean():.0f}% {f([100 * v for v in ci(alone.astype(float), I)])}), bar two of three; before {r1.sum()}, after {r2.sum()}, more good food than random moves {(bites > luck).sum()}"))
    print("  " + ("VOID: something is given" if void else "ALL FIVE" if all(out) else f"{sum(out)} of 5"))
    return out, void


def harm(arm, seeds):
    """No meaningful harm: clearly less than 25% of the apples lost, clearly less than 2 points more hunger, clearly less than 7 points lost with eyes."""
    I, X, Y = draw(len(seeds)), N.numbers(arm, seeds), N.numbers("now", seeds)
    print("harm against the main Bob (no harm = clearly within the limit)")
    for n in ("Snake: apples a life, after school", "Snake: apples, after Button World", "Button World: hunger (100 = starving)", "eyes: house A", "eyes: house B"):
        x, y = X[n][0], Y[n][0]
        m = ci(x - y, I)
        if n.startswith("Snake"):
            lo, hi = np.percentile(x[I].mean(1) / y[I].mean(1), [2.5, 97.5])
            ok, bad, t = lo > .75, hi < 1, f"{x.mean():.1f} against {y.mean():.1f}: {100 * x.mean() / y.mean():.0f}% [{100 * lo:.0f}, {100 * hi:.0f}]"
        elif n.startswith("Button"):
            ok, bad, t = m[2] < 2, m[1] > 0, f"{x.mean():.1f} against {y.mean():.1f}: {m[0]:+.1f} [{m[1]:+.1f}, {m[2]:+.1f}]"
        else:
            ok, bad, t = m[1] > -7, m[2] < 0, f"{x.mean():.1f} against {y.mean():.1f}: {m[0]:+.1f} [{m[1]:+.1f}, {m[2]:+.1f}]"
        print(f"  {'no harm' if ok else 'not shown'}{', clearly worse' if bad else ''}  {n}: {t}")


if __name__ == "__main__":
    seeds = range(int(sys.argv[1]), int(sys.argv[2]))
    for arm in sys.argv[3:]:
        rules(arm, seeds)
        if all(N.file(p, a, s).exists() for p in ("snake", "eyes") for a in (arm, "now") for s in seeds):
            harm(arm, seeds)
