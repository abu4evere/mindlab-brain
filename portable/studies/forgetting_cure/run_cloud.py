"""The same runner as run_cure.py, with a pool of workers that does not stop by itself.

  python run_cloud.py run 4
  python run_cloud.py again 4

run_cure.py lets every worker retire after 40 runs. In Python 3.12 the pool can then forget to hire new ones and wait for ever:
on 24 Dec 2026 the test stood still after 160 runs (4 workers x 40). Here the workers stay. What a Bob lives is not touched:
the same function, the same seeds, the same files, and runs that are done are skipped."""
import sys
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context

import run_cure as r


def pool(n, max_tasks_per_child=None):
    return ProcessPoolExecutor(n, mp_context=get_context("spawn"))  # spawn, as before


if __name__ == "__main__":
    r.ProcessPoolExecutor = pool
    what, n = sys.argv[1], int(sys.argv[2])
    if what == "run":
        r.work([(a, s) for s in r.SEEDS for a in r.ARMS], n)
    elif what == "again":
        jobs, twice = [(a, s) for s in r.lot() for a in r.ARMS], r.OUT.with_name("forgetting_cure_again")
        assert all(r.done(r.path(r.OUT, *j)) for j in jobs), "first the whole run"
        r.work(jobs, n, twice)
        bad = [j for j in jobs if not r.same(r.path(r.OUT, *j), r.path(twice, *j))]
        print(f"lived again: {len(jobs)} runs of {len(r.lot())} Bobs, different: {bad or 'none'}")
    elif what == "try":  # one Bob who is done lives again in another folder: the same life?
        jobs, there = [(a, r.SEEDS[0]) for a in r.ARMS], r.OUT.with_name("forgetting_cure_try")
        r.work(jobs, n, there)
        print("different:", [j for j in jobs if not r.same(r.path(r.OUT, *j), r.path(there, *j))] or "none")
