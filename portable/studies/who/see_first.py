"""How often can somebody eat who does NOT know who is who, but watches which fruit is gone and then goes to the other? All first moves tried, the shortest way afterwards. (who_is_who_v1.md)"""
import itertools
G = ((-1, 0), (0, 1), (1, 0), (0, -1))


def go(s, a):
    r, c, h = s
    h = (h + a - 1) % 4
    return r + G[h][0], c + G[h][1], h


def way(s, to, most=12):
    front, n = {s}, 0
    while n <= most:
        if any(x[:2] == to for x in front):
            return n
        front, n = {go(x, a) for x in front for a in range(3)}, n + 1
    return 99


def best(ahead, aside, scene, eats):
    top = 0
    for path in itertools.product(range(3), repeat=max(eats)):
        ok = 0
        for e in eats:
            for good in (-1, 1):
                s, got = (0, 0, 0), False
                for a in path[:e]:
                    s = go(s, a)
                    got |= s[:2] == (-ahead, good * aside)
                ok += got or e + way(s, (-ahead, good * aside)) <= scene
        top = max(top, ok / 2 / len(eats))
    return 100 * top, way((0, 0, 0), (-ahead, aside))


for q in ((2, 3, 8, (2, 3)), (0, 4, 8, (2, 3)), (0, 4, 7, (2, 3)), (0, 4, 6, (2, 3)), (0, 4, 6, (1, 2, 3)), (1, 4, 7, (2, 3)), (0, 5, 8, (2, 3, 4)), (0, 5, 7, (1, 2, 3, 4))):
    b, w = best(*q)
    print(f"fruits {q[0]} ahead, {q[1]} aside ({w} moves away), scene of {q[2]}, eaten after {q[3]}: at best {b:.0f} of 100 without knowing who")
