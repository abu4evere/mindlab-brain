"""Checks before any reading.   python check_sound.py"""
import numpy as np
import smell as S
import sound as N


def say(ok, what, more=""):
    print("ok  " if ok else "WRONG", what, more, flush=True)
    assert ok


for arm, want in (("1 in 5", range(0, 60, 5)), ("1 in 20", (0, 20, 40)), ("at the door", (0,))):
    L = N.rooms(4100, arm)
    w, d, heard = L.world, np.random.default_rng(1), []
    L.set(w, 1)
    o = w.reset(5)
    while w.t < 60:
        if o.senses[32:].any():
            heard.append((w.t, *o.senses[32:]))
        o = w.step(int(d.integers(3)))
    say([h[0] for h in heard] == list(want) and len({h[1:] for h in heard}) == 1, f"{arm}: the tone comes when it should", heard[:2])
A, B = N.rooms(4100, "always"), S.rooms(4100, "nose")
x, y = A.go(1_000), B.go(1_000)
a, b = (np.array([L.exam(lambda w: L.set(w, i)) for i in (0, 1)]) for L in (A, B))
say((x == y).all() and (a[..., 0] == b).all(), "a tone that never stops = the nose: the same life and the same exams, every number")
L = N.rooms(4100, "at the door")
L.go(600)
a = L.exam(lambda w: L.set(w, 0))
say((a[:, 1] >= 1).all() and (L.exam(lambda w: L.set(w, 0)) == a).all(), "an exam changes nothing in him; steps to the first bite, middle", int(np.median(a[:, 1])))
