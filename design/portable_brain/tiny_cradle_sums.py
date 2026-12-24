"""Paper sums for photo_tiny_cradle_draft_v2.md and v3: no Bob in here, only players with fixed rules, and the fixed key of the photo.
House look 0: X feeds. House look 1: Y feeds. python tiny_cradle_sums.py"""
import sys
import numpy as np
D4 = ((-1, 0), (0, 1), (1, 0), (0, -1)); D8 = ((-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1))

class House:
    def __init__(s, look, size=7, n=2, life=600, rate=1/200, meal=.35, bad=.2):
        s.look, s.size, s.n, s.life, s.rate, s.meal, s.bad = look, size, n, life, rate, meal, bad   # look 0: X feeds; look 1: Y feeds
    def reset(s, seed):
        s.g = np.random.default_rng(seed); s.at = (s.size // 2,) * 2; s.head = int(s.g.integers(4)); s.things = {}; s.h, s.t = .3, 0; s.right = s.wrong = 0
        for k in (0, 1):
            for _ in range(s.n): s.put(k)
        return s.view()
    def put(s, k):
        free = [(r, c) for r in range(s.size) for c in range(s.size) if (r, c) not in s.things and (r, c) != s.at]; s.things[free[int(s.g.integers(len(free)))]] = k
    def view(s):
        v = np.zeros(33); v[32] = s.h; s.hits = []
        for k in range(8):
            dr, dc = D8[(s.head * 2 + k) % 8]; r, c = s.at; d = 0
            while True:
                d += 1; r += dr; c += dc
                if not (0 <= r < s.size and 0 <= c < s.size): v[k * 4 + s.look] = 1 / d; s.hits.append((None, d)); break
                if (r, c) in s.things: v[k * 4 + 2 + s.things[(r, c)]] = 1 / d; s.hits.append((s.things[(r, c)], d)); break
        return v
    def step(s, a):
        s.head = (s.head + a - 1) % 4; r, c = s.at[0] + D4[s.head][0], s.at[1] + D4[s.head][1]; s.t += 1; s.h += s.rate
        if 0 <= r < s.size and 0 <= c < s.size:
            s.at = (r, c)
            if s.at in s.things:
                k = s.things.pop(s.at); ok = k == s.look
                if ok: s.right += 1; s.h = max(0, s.h - s.meal)
                else: s.wrong += 1; s.h += s.bad
                s.put(k)
        return s.view(), s.h >= 1 - 1e-9 or s.t >= s.life

def player(kind, w, g):
    if kind == "random": return int(g.integers(3))
    want = {"knows": {w.look}, "wrong": {1 - w.look}, "any": {0, 1}}[kind]
    front = {0: w.hits[6], 1: w.hits[0], 2: w.hits[2]}
    ok = [a for a in range(3) if not (front[a][1] == 1 and front[a][0] not in want)]
    best = None
    for k, (what, d) in enumerate(w.hits):
        if what in want:
            a = {0: 1, 1: 1, 2: 2, 3: 2, 4: 2, 5: 0, 6: 0, 7: 1}[k]
            if a not in ok: a = {1: 2, 7: 0}.get(k, a)
            if a in ok and (best is None or d < best[0]): best = (d, a)
    if best: return best[1]
    return int(g.choice(ok)) if ok else 1

def main():
    for size, n, bad in ((7, 2, .2), (7, 2, .1), (7, 2, .05), (7, 1, .2), (9, 2, .2), (7, 2, .35)):
        print(f"room {size}x{size}, {n} of each, a wrong one costs {bad}")
        for kind in ("random", "any", "wrong", "knows"):
            R = []
            for look in (0, 1):
                w = House(look, size, n, bad=bad)
                for k in range(150):
                    g = np.random.default_rng([k, 9]); w.reset(1000 + k); end = False
                    while not end: _, end = w.step(player(kind, w, g))
                    R.append((w.t, w.h < 1 - 1e-9, w.right, w.wrong))
            R = np.array(R, float); print(f"  {kind:7s} steps {R[:,0].mean():5.0f}  survives {100*R[:,1].mean():4.0f}%  right {R[:,2].mean():5.2f} wrong {R[:,3].mean():5.2f}  right share {100*R[:,2].sum()/max(1,R[:,2:].sum()):4.0f}%")

    # does the fixed key find the same house, and the same kind of moment?
    g = np.random.default_rng(0); V, H, F = [], [], []
    for look in (0, 1):
        w = House(look)
        for k in range(60):
            v = w.reset(5000 + k); end = False
            while not end:
                V.append(v); H.append(look); F.append([(-1 if w.hits[j][1] > 1 or w.hits[j][0] is None else w.hits[j][0]) for j in (6, 0, 2)]); v, end = w.step(player("random", w, g))
    V, H, F = np.array(V), np.array(H), np.array(F); keep = g.permutation(len(V))[:5000]; V, H, F = V[keep], H[keep], F[keep]
    Wire = np.zeros((33, 480)); 
    for j in range(480): Wire[g.choice(33, 6, replace=False), j] = 1
    def key(X):
        a = X @ Wire + 1e-9 * np.arange(480); K = np.zeros_like(a, bool); np.put_along_axis(K, np.argsort(-a, 1)[:, :24], True, 1); return K.astype(np.float32)
    K = key(V); q = g.permutation(len(V))[:400]; S = K[q] @ K.T; S[np.arange(400), q] = -1; top = np.argsort(-S, 1)[:, :50]
    print("key: of the 50 most alike moments, share from the same house", (H[top] == H[q][:, None]).mean().round(3), "| any moment", (H == 0).mean().round(2))
    near = (F[q] >= 0).any(1); same = (F[top] == F[q][:, None]).all(2)
    print("   a thing beside him: same thing on the same side in the alike ones", same[near].mean().round(2), "| in any moment of the same house", np.mean([(F[H == H[i]] == F[i]).all(1).mean() for i in q[near]]).round(2))
    # one look from the door, then the most alike moments and the 7 that followed each of them
    def dose(look, amount, wrong=False, n=60):
        out = []
        for i in range(n):
            k = key(House(1 - look if wrong else look).reset(9000 + i)[None])[0]; start = np.argsort(-(K @ k))[:amount // 8]
            out.append((H[start] == look).mean())
        return np.mean(out)
    for amount in (248, 1000, 10000):
        print(f"   from one look at the door, {amount} moments ({amount//8} starts, each with the 7 after it): right house {np.mean([dose(0, amount), dose(1, amount)]):.2f} | wrong photo {np.mean([dose(0, amount, True), dose(1, amount, True)]):.2f}")

if __name__ == "__main__":
    main()
