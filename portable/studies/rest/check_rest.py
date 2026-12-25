"""Checks of look 25.   python check_rest.py
1  switched off he lives the life of studies/settle again, number for number (told, settle, Bob 4047)
2  told, settle, rest: his first rule and his senses are exactly the same after 1,000 steps away as on the day he moved; without rest the rule has changed, the senses not
3  the rule he uses goes on learning"""
import sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np

B4 = 4047
sys.path.append(str(Path(__file__).resolve().parents[1] / "settle"))


def parts(L):
    return {(q, n): a.copy() for q, w in L.self_now().items() for n, a in w.items()}


def life(j):
    if j == "settle":
        import settle as E
        L = E.bob(B4, "told", settle=1, glance=0)
    else:
        import rest as E
        L = E.bob(B4, "told", rest=int(j == "rest"), settle=1, glance=0)
    L.go((0,), 0, 3_000)
    a = parts(L)
    e = [L.test_in(0).tolist()]
    L.go((1,), 1, 1_000)
    L.tell(0)
    b = parts(L)
    e += [L.test_in(0).tolist(), L.test_in(1).tolist()]
    return a, b, e, (E.taught(L).tolist() if j != "settle" else None)


if __name__ == "__main__":
    out = {}
    for j in ("settle", "off", "rest"):
        with ProcessPoolExecutor(1) as ex:
            out[j] = ex.submit(life, j).result()
    same = lambda x, y: all(np.array_equal(x[k], y[k]) for k in x)
    a, b, e, _ = out["settle"]
    print("ok " if same(a, out["off"][0]) and same(b, out["off"][1]) and e == out["off"][2] else "NOT", "switched off = studies/settle")
    names = sorted({q for q, _ in a})
    for j in ("off", "rest"):
        a, b, e, t = out[j]
        print(j, "| changed while he was away:", {q: sum(not np.array_equal(a[k], b[k]) for k in a if k[0] == q) for q in names}, "| relived moments, rule in use / another:", t)
