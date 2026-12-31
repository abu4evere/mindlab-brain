"""Lives of whole_memory.py from a list (a file of [scene, copy, Bob]); the program itself is not touched.  python some.py workers list.json"""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import whole_memory as W

if __name__ == "__main__":
    jobs = [tuple(j) for j in json.load(open(sys.argv[2]))]
    jobs, t = [j for j in jobs if not W.place(*j).exists()], time.time()
    print(len(jobs), "lives to go", flush=True)
    with ProcessPoolExecutor(int(sys.argv[1]), max_tasks_per_child=6) as ex:
        for n, q in enumerate(as_completed([ex.submit(W.job, j) for j in jobs]), 1):
            j, sec = q.result()
            if n % 6 == 0:
                print(f"{time.strftime('%H:%M:%S')} {n} of {len(jobs)}, the last one {j} {sec:.0f} s, about {(time.time() - t) / n * (len(jobs) - n) / 60:.0f} min to go", flush=True)
    print("MEMORY DONE", flush=True)
