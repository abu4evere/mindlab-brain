"""The whole of run.py (cold water, calling, Snake and Button World, coming to a call) once more for the cut copy (back.py: the lesson reaches back, b = .9, but no further than to where he did not do what he now thinks best), beside the copy as he was. (design/portable_brain/cut_copy_v1.md)
PRACTICE BOBS ONLY, new ones (65,000,500 to 65,000,823), never counted. Bob himself is not changed. Same scenes, same lines, same two counts as run.py; only the name of the new copy and the Bobs are others.
  python cut_all.py check | run workers | show | second"""
import inspect
import sys

import reach as T

born = T.born
T.born = lambda b, seed, cut=False: born(.9, seed, True) if b == "cut9" else born(b, seed, cut)
T.NAMES["cut9"] = "cut9"
import run as R  # noqa: E402

R.NEW = "cut9"
R.V.BOBS, R.WATER, R.SNAKE, R.COME = range(65_000_600, 65_000_624), range(65_000_500, 65_000_524), range(65_000_700, 65_000_724), range(65_000_800, 65_000_824)
R.OUT = R.V.OUT = R.H.OUT = R.T.K.HERE.parents[1] / "output" / "cut_all"
SECOND = inspect.getsource(R.second).replace('"reach9"', '"cut9"').replace("reach9/", "cut9/")
exec(SECOND, R.__dict__)   # the second count of run.py, word for word, for the other name


def job(j):                                                                  # here, so that every worker sets the names above first
    return R.job(j)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        x = {w: R.V.live(w, "call", "now", 31_000_002, 900, 300, True) for w in ("copy", "reach9", "cut9")}
        ag = T.born("cut9", 31_000_002)
        print("three other lives:", len({str(v["life"]) for v in x.values()}) == 3, "| cut, b:", ag.adds.cut, ag.adds.b, "| still named reach9 in the second count:", "reach9" in SECOND)
        first, late = R.jobs(("A", "C", "B"))
        print(len(first), len(late), "lives;", {j[1] for j in first + late}, R.place(*first[0]), R.place(*late[0]))
    elif a[0] == "run":
        from concurrent.futures import ProcessPoolExecutor, as_completed
        import time
        first, late = R.jobs(("A", "C", "B"))
        n, t, total = 0, time.time(), len(first) + len(late)
        print(total, "lives to go", flush=True)
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=8) as ex:
            for part in (first, late):
                for q in as_completed([ex.submit(job, j) for j in part]):
                    (j, sec), n = q.result(), n + 1
                    if n % 12 == 0:
                        print(f"{time.strftime('%H:%M:%S')} {n} of {total}, the last one {j} {sec:.0f} s, about {(time.time() - t) / n * (total - n) / 60:.0f} min to go", flush=True)
        print("CUT DONE", flush=True)
    else:
        getattr(R, a[0])()
