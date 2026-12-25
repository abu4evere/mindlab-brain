"""Checks before any reading.   python check_smell.py"""
import numpy as np
import smell as S


def say(ok, what, more=""):
    print("ok  " if ok else "WRONG", what, more, flush=True)
    assert ok


def walk(w, seed, n=300):
    d, o, out = np.random.default_rng(seed), w.reset(seed), []
    while not o.done and len(out) < n:
        out.append((o.senses, o.needs[0], w.ate, w.at))
        o = w.step(int(d.integers(3)))
    return out


T, A, F = S.TwoHouses(), S.SmellRooms(), S.SmellFoods()
A.smell = np.array([0, 1.5])
a, b, c = walk(T, 7), walk(A, 7), walk(F, 7)
say(len(a) == len(b) == len(c) and all((x[0] == y[0][:32]).all() and (x[0] == z[0][:32]).all() and x[1:] == y[1:] == z[1:] for x, y, z in zip(a, b, c)), "the old numbers, foods and hunger are the old world's, number by number", f"{len(a)} steps")
say(all((y[0][32:] == [0, 1.5]).all() for y in b), "the smell of a room is the same everywhere in it, all the time")
L = S.rooms(4100, "nose")
w, seen = L.world, []
for i in (0, 1):
    L.set(w, i)
    seen.append((w.look, w.good, *w.smell))
say(seen[0][0] == seen[1][0] and seen[0][1] != seen[1][1] and seen[0][2:] != seen[1][2:], "nose: same walls, other good food, other smell", seen)
L = S.rooms(4100, "both")
seen = []
for k in (dict(i=0), dict(i=1), dict(i=0, smell=1), dict(i=0, smell=-1)):
    L.set(L.world, **k)
    seen.append((L.world.look, L.world.good, *map(float, L.world.smell)))
say(seen[0][0] != seen[1][0] and seen[2][0] == seen[0][0] and seen[2][2:] == seen[1][2:] and seen[3][2:] == (0, 0), "both: walls and smell belong together, and can be set against each other", seen)
F.alike = True
for nose, same in ((None, True), ("wrong", True), ("true", False)):
    F.nose, F.twin = nose, False
    x = walk(F, 11, 1)
    F.twin = True
    y = walk(F, 11, 1)
    say((x[0][0] == y[0][0]).all() == same, f"foods look alike, nose {nose}: the room and its twin (foods exchanged) " + ("cannot be told apart" if same else "smell different"))
F.nose, F.twin = "true", False
F.reset(3)
F.at, F.heading, F.food = (3, 3), 0, {(3, 5): 0, (1, 3): 1}
n = F._obs().senses[32:]
say(n[2] > n[0] and abs(n[1] - n[3]) < 1e-12 and abs(n[3] - 1 / np.hypot(1.5, .5)) < 1e-12, "a food on his right smells stronger on the right, one ahead the same on both sides", n.round(2))
F.heading = 2
say(F._obs().senses[32] > F._obs().senses[34], "turned round, it is on his left")

X = S.M.life(4100, "fly")                                                  # the Bob of look 6 against mine, in the old world, both houses in turn
X.go((0, S.M.X.T.TURNED), 0, 1_200)
old = [X.test_in(h)[:, 0] for h in (0, S.M.X.T.TURNED)]
look, good = S.R.homes(4100)[0]
def two(w, i): w.look, w.good = abs(look - i), abs(good - i)
Y = S.Life(4100, "eyes", S.TwoHouses, two)
Y.go(1_200)
new = [Y.exam(lambda w: two(w, i)) for i in (0, 1)]
say(all((o == np.where(n < 0, -1, n == abs(good - i))).all() for i, (o, n) in enumerate(zip(old, new))), "my life and my exam are those of look 6: the same first bite in every room", f"{(np.array(old) == 1).mean():.2f} right")
again = Y.exam(lambda w: two(w, 0))
say((again == new[0]).all(), "an exam changes nothing in him")
N = S.rooms(4100, "nothing")
N.go(1_200)
a, b = (N.exam(lambda w: N.set(w, i)) for i in (0, 1))
say((a == b).all(), "nothing tells the rooms apart: he bites the same food in both")
Z = S.foods(4100, "nothing tells")
Z.go(1_200)
a = Z.exam(lambda w: Z.set(w)).reshape(-1, 2)
say(all(x == -1 and y == -1 or x == 1 - y for x, y in a), "nothing tells the foods apart: in a room and its twin he goes to the same spot, so once good, once bad")
