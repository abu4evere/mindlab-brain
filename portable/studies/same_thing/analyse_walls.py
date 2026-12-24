"""The result of the test "the same food behind other walls", exactly as study_same_thing_frozen.md says. Written before any new Bob was born.   python analyse_walls.py [spare]"""
import sys
import numpy as np
import run_walls as Q

ARMS = Q.ARMS
folder, seeds = (Q.OUT / "spare", (4000, 4001)) if "spare" in sys.argv else (Q.OUT, Q.SEEDS)
D = {a: [np.load(folder / f"{a}_{s}.npz") for s in seeds] for a in ARMS}


def iv(x):
    x = np.asarray(x, float)
    b = np.random.default_rng(0).integers(0, len(x), (10_000, len(x)))
    return x.mean(), *np.percentile(x[b].mean(1), (2.5, 97.5))


def show(v):
    return f"{v[0]:.1f} [{v[1]:.1f}, {v[2]:.1f}]"


def life(arm, road, col, t):
    return np.array([d[road][:t, col] for d in D[arm]])


def hunger(arm, road, t):
    return 100 * life(arm, road, 0, t).mean(1)


def count(arm, road, col, t):
    return life(arm, road, col, t).sum(1)


def balance(arm, road, j):
    """j: 0 at home when grown up, 1 there on the first day, 2 after 300, 3 after 1,000 steps, 4 at home again."""
    x = np.array([d[road + "_exams"][j, :, 0] for d in D[arm]])
    return 100 * ((x == 1).mean(1) - (x == 0).mean(1))


def verdict(name, ok, text):
    print(f"{name:52s}{'YES' if ok else 'NO ':4s} {text}")
    return ok


print(f"{len(seeds)} Bobs, {seeds[0]} to {seeds[-1]}\n")
k, m = iv(balance("today", "same", 1)), iv(balance("today", "same", 0) - balance("today", "same", 1))
verdict("1a knows the foods behind the other walls", k[1] > 0, show(k))
verdict("1b loses by moving", m[1] > 0, show(m))
h, d = iv(hunger("fades", "same", 300) - hunger("today", "same", 300)), iv(count("fades", "same", 1, 300) - count("today", "same", 1, 300))
two = verdict("2 fading wires feed him", h[2] < 0 and h[0] <= -5 and d[0] <= 0, f"hunger {show(h)}; deaths {d[0]:.2f} [{d[1]:.2f}, {d[2]:.2f}]" + ("   yes, but small" if h[2] < 0 and h[0] > -5 else ""))
p = iv(balance("fades", "same", 0) - balance("today", "same", 0))
three = verdict("3 no price at home", p[1] > -6, show(p))
a, b = (iv(hunger("fades", "same", 300) - hunger(x, "same", 300)) for x in ("decay", "small"))
four = verdict("4 more than the simple ways", a[2] < 0 and b[2] < 0, f"against decay {show(a)}; against small {show(b)}")
t = iv(hunger("fades", "turned", 1_000) - hunger("today", "turned", 1_000))
five = verdict("5 no price when the rule is turned", t[2] < 5, show(t) + ("   HARM" if t[1] > 0 and t[0] >= 5 else ""))
print("\nFADES goes into the toolbox:", "YES" if two and three and four and five else "NO")

print("\nWithout a verdict")
for road in ("same", "turned"):
    print(f"\n{road} rule" + " " * 33 + "".join(f"{x:22s}" for x in ARMS))
    for n in (300, 1_000):
        print(f"{f'hunger, first {n}':42s}" + "".join(f"{show(iv(hunger(x, road, n))):22s}" for x in ARMS))
        for col, name in ((1, "deaths"), (2, "good bites"), (3, "bad bites")):
            print(f"{f'{name}, first {n}':42s}" + "".join(f"{show(iv(count(x, road, col, n))):22s}" for x in ARMS))
        print(f"{f'stood still, in 100 steps, first {n}':42s}" + "".join(f"{show(iv(count(x, road, 4, n) * 100 / n)):22s}" for x in ARMS))
    for j, name in enumerate(("exam at home, grown up", "exam there, first day", "exam there, after 300", "exam there, after 1,000", "exam at home again")):
        print(f"{name:42s}" + "".join(f"{show(iv(balance(x, road, j))):22s}" for x in ARMS if x != "random"))
print("\nFADES minus ...")
for road in ("same", "turned"):
    for n in (300, 1_000):
        print(f"{f'{road} rule, hunger, first {n}':42s}" + "".join(f"{x + ' ' + show(iv(hunger('fades', road, n) - hunger(x, road, n))):30s}" for x in ARMS if x != "fades"))
