"""Checks of look 24.   python check_settle.py [workers]
1  everything switched off, he lives look 23's life again, number for number (its files, Bob 4048, SEPARATE + glance)
2  told, settle = look 23's "told, still", number for number (there the senses were stopped from outside, here they stop by themselves with the second rule)
3  the senses learn until the second rule is made, and stay exactly as they are afterwards; the rules go on learning
4  the strange house: the same rooms, moves and hunger as in the known one; at home the new numbers are silent, in the strange house the old food numbers are"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import settle as S

K, B4 = S.K, 4048


def lives(j):
    if j in ("off", "told"):
        old = json.loads((S.HERE.parents[1] / "output" / "glance" / f"{'separate_g' if j == 'off' else 'told_still'}_moves_{B4}.json").read_text())
        L, ex = S.bob(B4, "separate" if j == "off" else "told", 0, int(j == "told"), int(j == "off"), each=0), {}
        L.go((K.HOME,), 0, 3_000)
        ex["home, before the change"] = L.test_in(K.HOME).tolist()
        for n in range(3):
            L.go((K.MOVED,), 1, 1_000)
            if n in (0, 2):
                ex[f"home, {n + 1},000 away"], ex[f"there, {n + 1},000"] = L.test_in(K.HOME).tolist(), L.test_in(K.MOVED).tolist()
        return all(ex[n] == old["exams"][n] for n in ex) and L.notes().tolist() == [x for x in old["notes"] if x[0] < 6_000], f"{len(ex)} exams, {len(L.notes())} notes"
    if j == "senses":
        L = S.bob(B4, "separate", 1, 1)
        parts = lambda: {(q, n): a.copy() for q, w in L.self_now().items() for n, a in w.items()}
        a = parts()
        L.go((K.HOME,), 0, 3_000)
        b, rules = parts(), [int(L.now()[2])]
        for _ in range(20):
            L.go((K.MOVED,), 1, 100)
            if L.now()[2] > 1:
                break
        c = parts()
        rules.append(int(L.now()[2]))
        L.go((K.MOVED,), 1, 300)
        d = parts()
        eyes = [k for k in a if k[0] in ("senses", "in-and-out part")]
        same = lambda x, y: [np.array_equal(x[k], y[k]) for k in eyes]
        return not any(same(a, b)) and all(same(c, d)) and rules[0] == 1 and rules[1] > 1, f"rules {rules}; learning at first {sum(not v for v in same(a, b))} of {len(eyes)}, afterwards changed {sum(not v for v in same(c, d))}"
    ok, seen, g = True, set(), np.random.default_rng(1)
    for look in (0, 1, 2, 3):
        for k in range(30):
            a, b = S.Little(look & 1, k % 2), S.Strange(look, k % 2)
            x, y = a.reset(k), b.reset(k)
            while not x.done:
                p, q = x.senses.reshape(8, 4), y.senses.reshape(8, 6)
                food = 2 + (look & 2)
                ok &= np.array_equal(p[:, :2], q[:, :2]) and np.array_equal(p[:, 2:], q[:, food:food + 2]) and not q[:, 4 - (look & 2):6 - (look & 2)].any() and a.hunger == b.hunger and a.ate == b.ate
                seen |= {(look, i) for i in range(6) if q[:, i].any()}
                m = int(g.integers(3))
                x, y = a.step(m), b.step(m)
            ok &= y.done
    return bool(ok), f"numbers used in every house: { {l: sorted(i for m, i in seen if m == l) for l in range(4)} }"


if __name__ == "__main__":
    J = ("off", "told", "senses", "strange")
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 4) as ex:
        for j, r in zip(J, ex.map(lives, J)):
            print("ok " if r[0] else "NOT", j, "|", r[1], flush=True)
