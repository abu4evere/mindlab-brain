"""One Bob in each way, to see that everything runs (Bob 4100, used before, not in this look).   python quick.py"""
import time
from concurrent.futures import ProcessPoolExecutor
import context_look as C
if __name__ == "__main__":
    t = time.time()
    jobs = [(w, 4100, k, False) for w in ("SOFTENS 400", "GROWS 400", "spare 400") for k in (0, 1)]
    with ProcessPoolExecutor(6) as ex:
        for j, e in zip(jobs, ex.map(C.one, jobs)):
            print(j[0], "turned" if j[2] else "moves", e.round(1).tolist())
    print(round(time.time() - t), "seconds")
