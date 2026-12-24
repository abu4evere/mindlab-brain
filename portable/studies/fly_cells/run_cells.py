"""Runs the test "the fly's cells" (design/portable_brain/study_fly_cells_frozen.md).
  python run_cells.py run 6      the 96 new Bobs, 4192-4287; goes on where it stopped
  python run_cells.py again 6    the first 6 Bobs once more: every number must be the same
  python run_cells.py spare 6    tries everything on two old Bobs (4000, 4001), into another folder
One file per Bob, arm and life."""
import hashlib
import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import numpy as np  # noqa: E402
import cells_test as T  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "output" / "fly_cells"
ARMS = ("today", "big", "all speak", "learned", "fly", "one rule", "random")
SEEDS = range(4192, 4288)


def name(seed, arm, life):
    return f"{arm.replace(' ', '_')}_{life}_{seed}.npz"


def job(a):
    seed, arm, life, folder, compare = a
    if life == "A":
        got = dict(zip(("steps", "exams"), T.life_a(seed, arm)))
    else:
        got = dict(zip(("home", "steps", "exams", "same"), T.life_b(seed, arm)))
    got = {k: v.astype(np.float32 if k in ("steps", "home") else np.int16) for k, v in got.items()}
    f = folder / name(seed, arm, life)
    if compare:
        with np.load(f) as old:
            return f.name, set(old.files) == set(got) and all(np.array_equal(old[q], got[q]) for q in got)
    tmp = f.with_suffix(".part.npz")
    np.savez_compressed(tmp, **got)
    tmp.replace(f)
    return f.name, True


if __name__ == "__main__":
    what, n = sys.argv[1], int(sys.argv[2])
    folder = OUT / "spare" if what == "spare" else OUT
    folder.mkdir(parents=True, exist_ok=True)
    seeds = {"run": SEEDS, "again": SEEDS[:6], "spare": (4000, 4001)}[what]
    jobs = [(s, a, q, folder, what == "again") for s in seeds for a in ARMS for q in ("AB" if a != "one rule" else "A") if what == "again" or not (folder / name(s, a, q)).exists()]
    bad = 0
    with ProcessPoolExecutor(n) as ex:
        for i, f in enumerate(as_completed([ex.submit(job, j) for j in jobs]), 1):
            who, ok = f.result()
            bad += not ok
            if not ok or i % 64 == 0 or i == len(jobs):
                print(i, "of", len(jobs), "" if ok else f"DIFFERENT: {who}", flush=True)
    if what == "again":
        print("files that differ:", bad)
    for q in (T.__file__, T.M.__file__, T.X.__file__, T.X.HERE / "core.cpp"):
        print("script", hashlib.sha256(Path(q).read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:16], Path(q).name)
