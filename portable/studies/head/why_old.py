"""Why did "old head" add nothing for a Bob on his own (door_look.py try)? When was the head of his old rule last written, counted from the day he moved?   python why_old.py"""
import ctypes as C
from concurrent.futures import ProcessPoolExecutor
import head as E


def one(seed):
    L = E.bob(seed, "separate", head=E.OLD, fair=1, settle=1, glance=1)
    f = L.L.pb_written
    f.restype, f.argtypes = C.c_int64, [C.c_void_p, C.c_int]
    L.go((0,), 0, 3_000)
    L.go((1,), 1, 1_000)
    a = int(f(L.ag._c, 0)) - 3_000
    L.go((1,), 1, 2_000)
    return a, int(f(L.ag._c, 0)) - 3_000


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex:
        x = list(ex.map(one, range(4048, 4072)))
    print("steps after moving at which the head of the old rule was last written, looked at after 1,000 and after 3,000 steps away (below 0: still at home):")
    print(sorted(a for a, _ in x)), print(sorted(b for _, b in x))
