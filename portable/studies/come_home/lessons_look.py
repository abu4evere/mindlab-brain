"""Look 2 (23 Dec 2026): he leaves home half grown (1,000 steps), is away for 5,000 steps, and comes home. What could make him better than he left? Old Bobs 4024-4047. Not a test, no rule.
  python lessons_look.py 6

"Sees" = a written-down life goes past him: he learns how the view changes after each move (senses part, predictor), nothing about needs and values; his own home days stay in his memory and teach him everything.
"Dreams" = his own 1,000 steps at home, in order, again and again, with everything in them."""
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import home as H

LEAVE, AWAY = 1_000, 5_000
ARMS = ("as he left", "today's Bob, back from B", "stayed at home", "senses + predictor of the one from B", "only the predictor of the one from B", "relives his home days (know-how only)",
        "dreams his home days", "sees the days in B", "sees new days at home", "new days at home, only need head + scorer learn", "dreams + sees B", "dreams + sees new days at home")


def bob(seed):
    films, out = {}, {}

    def new():
        L = H.Life(seed)
        own = L.live(0, 0, LEAVE, exactly=True)
        return L, own

    def put(arm, L, w=None):
        out[arm] = L.exam(w or L.self_now(), L.day())

    L, own = new()
    young = L.self_now()
    put(0, L)
    films["home"] = L.live(0, 2, AWAY, exactly=True)
    put(2, L)
    L, _ = new()
    films["B"] = L.live(1, 1, AWAY, exactly=True)
    put(1, L)
    w = L.self_now()
    put(3, L, w | {q: young[q] for q in ("need head", "scorer")})
    put(4, L, young | {"predictor": w["predictor"]})
    L, _ = new()
    L.rehearse(AWAY)
    put(5, L)
    L, _ = new()
    L.shown(own, True, AWAY)
    put(6, L)
    for arm, film in ((7, "B"), (8, "home")):
        L, _ = new()
        L.L.pb_ways(L.ag._c, 0, 1), L.L.pb_lesson(L.ag._c, 1, 0)
        L.shown(films[film], False, AWAY)
        put(arm, L)
    L, _ = new()
    L.L.pb_lesson(L.ag._c, 0, 1)
    L.shown(films["home"], True, AWAY)
    put(9, L)
    for arm, film in ((10, "B"), (11, "home")):
        L, _ = new()
        L.L.pb_ways(L.ag._c, 0, 1)
        for i in range(0, AWAY, 100):  # a hundred steps of dream, a hundred of seeing, in turns
            L.L.pb_lesson(L.ag._c, 0, 0), L.shown([own[j % LEAVE] for j in range(i, i + 100)], True, 100)
            L.L.pb_lesson(L.ag._c, 1, 0), L.shown(films[film][i:i + 100], False, 100)
        put(arm, L)
    return seed, np.array([out[a] for a in range(len(ARMS))])


if __name__ == "__main__":
    got = {}
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        for f in as_completed([ex.submit(bob, s) for s in range(4024, 4048)]):
            s, x = f.result()
            got[s] = x
            print(len(got), "of 24", file=sys.stderr, flush=True)
    X = np.array([got[s] for s in sorted(got)])  # Bob, arm, room, (first bite, steps)
    B = np.array([[H.balance(a) for a in x] for x in X])
    print(f"{len(X)} old Bobs. Exam at home, 40 rooms. Balance = good minus bad first bites per 100 rooms.")
    for i, name in enumerate(ARMS):
        r = X[:, i, :, 0]
        print(f"   {name:48s} {H.show(H.interval(B[:, i])):22s} good {100 * np.mean(r == 1):3.0f} bad {100 * np.mean(r == 0):3.0f} none {100 * np.mean(r == -1):3.0f}   minus 'as he left' {H.show(H.interval(B[:, i] - B[:, 0]))}")
    print("   dreams + sees B, minus dreams                    ", H.show(H.interval(B[:, 10] - B[:, 6])))
    print("   dreams + sees new days at home, minus dreams     ", H.show(H.interval(B[:, 11] - B[:, 6])))
