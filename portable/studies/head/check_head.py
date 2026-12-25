"""Checks of look 25.   python check_head.py
1  switched off he lives the life of studies/rest again, number for number (fair, settle, Bob 4047)
2  clear: told Bob, the exam at home 100 steps after moving is number for number the exam of a Bob whose inner numbers we set to zero at the door
3  old head: the same, with the inner numbers of his last step at home
4  how often his head is changed in a life; the longest check: whole lives do not stop"""
import sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor

B4 = 4047
sys.path.append(str(Path(__file__).resolve().parents[1] / "rest"))


def off(new):
    if new:
        import head as E
    else:
        import rest as E
    L = E.bob(B4, "separate", fair=1, settle=1, glance=1)
    e = []
    for h, n in ((0, 3_000), (1, 1_000)):
        L.go((h,), h, n)
        e += [L.test_in(0).tolist(), L.test_in(1).tolist()]
    return e, L.notes().tolist()


def door(j):
    import head as E
    how, switch = j
    L = E.bob(B4, "told", head=how if switch else 0, settle=1, glance=0)
    if how == E.CLEAR:
        E.K.lib().pb_head(0)                                               # the same life; the switch only for the exam
    L.go((0,), 0, 3_000)
    q = L.day()[0]
    old = {k: q[k] * (0 if how == E.CLEAR else 1) for k in ("h", "h_slow")}
    L.go((1,), 1, 100)
    if switch:
        E.K.lib().pb_head(how)
        return L.test_in(0).tolist()
    now, dice = L.day()
    L.day = lambda: (now | old, dice)
    return L.test_in(0).tolist()


def count(j):
    import head as E
    how, house = j
    L = E.bob(B4, "separate", head=how, fair=1, settle=1, glance=1)
    n = []
    for h, steps in ((0, 3_000), (house, 6_000 if house == 1 else 3_000), (0, 1_000)):
        L.go((h,), int(h > 0), steps)
        n.append(E.times(L))
    return n


if __name__ == "__main__":
    def alone(f, x):
        with ProcessPoolExecutor(1) as ex:
            return ex.submit(f, x).result()
    print("ok " if alone(off, 0) == alone(off, 1) else "NOT", "switched off = studies/rest", flush=True)
    for how, name in ((1, "clear = inner numbers set to zero at the door"), (2, "old head = inner numbers of his last step at home")):
        a, b = alone(door, (how, 0)), alone(door, (how, 1))
        print("ok " if a == b else "NOT", name, f"({sum(x[0] == 1 for x in a)} of {len(a)} rooms right)", flush=True)
    for how in (1, 2):
        print(("", "clear", "old head")[how], "| head changed, after home / away / home again: moves", alone(count, (how, 1)), "turned", alone(count, (how, 3)), flush=True)
