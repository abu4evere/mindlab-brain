"""The frozen test's runs (design/portable_brain/study_curiosity_wake_frozen.md, "How it runs"). All versions of one seed run in one
process, SURPRISE before its sham. Finished runs are skipped, so it can be stopped and started again.
python run_test.py pc|azure OUT WORKERS"""
import os

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402

import analyse_wake as A  # noqa: E402
import run_wake as W  # noqa: E402

PART = {"pc": {"new": range(810, 858), "same": range(810, 858), "snake": range(1000, 1072)},
        "azure": {"new": range(858, 906), "same": range(858, 906), "snake": range(1072, 1144)}}


def one(job):
    world, seed, out = job
    for arm in A.ARMS[world]:
        W.run(world, arm, seed, out=out, quiet=True)
    return world, seed


if __name__ == "__main__":
    part, out, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
    jobs = [(w, s, out) for w in ("new", "same", "snake") for s in PART[part][w]]
    t0 = time.time()
    with ProcessPoolExecutor(n) as ex:
        for i, f in enumerate(as_completed([ex.submit(one, j) for j in jobs]), 1):
            print(time.strftime("%H:%M:%S"), i, "of", len(jobs), *f.result(), f"{(time.time() - t0) / 60:.0f} min", flush=True)
    print("ALLDONE", flush=True)
