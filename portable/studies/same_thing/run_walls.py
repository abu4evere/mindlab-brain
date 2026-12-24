"""Runs the test "the same food behind other walls" (design/portable_brain/study_same_thing_frozen.md).
  python run_walls.py run 6      the 96 new Bobs, 4096-4191, eight arms; goes on where it stopped
  python run_walls.py again 6    the first 6 Bobs once more: every number must be the same
  python run_walls.py spare 6    tries everything on two old Bobs (4000, 4001), into another folder
One file per Bob and arm: for each road the 1,000 steps (hunger, died, good bite, bad bite, stood still) and the exams (exam, room, (1 good 0 bad -1 none, steps))."""
import hashlib
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import numpy as np
import walls_test as T

OUT = Path(__file__).resolve().parents[2] / "output" / "same_thing"
ARMS = ("today", "fades", "decay", "small", "surgery", "both", "newborn", "random")
SEEDS = range(4096, 4192)


def bob(seed, arm):
    got = {}
    for name, house in (("same", T.SAME), ("turned", T.TURNED)):
        got[name], got[name + "_exams"] = T.road(seed, arm, house, exams=arm != "random")
    if arm != "random":
        assert np.array_equal(got["same_exams"][0], got["turned_exams"][0]), "not the same grown Bob on both roads"
    return got


def job(a):
    seed, arm, folder, compare = a
    f, got = folder / f"{arm}_{seed}.npz", bob(seed, arm)
    if compare:
        with np.load(f) as old:
            return seed, arm, all(np.array_equal(old[q], got[q]) for q in got) and set(old.files) == set(got)
    tmp = f.with_suffix(".part.npz")
    np.savez_compressed(tmp, **got)
    tmp.replace(f)
    return seed, arm, True


if __name__ == "__main__":
    what, n = sys.argv[1], int(sys.argv[2])
    folder = OUT / "spare" if what == "spare" else OUT
    folder.mkdir(parents=True, exist_ok=True)
    seeds = {"run": SEEDS, "again": SEEDS[:6], "spare": (4000, 4001)}[what]
    jobs = [(s, a, folder, what == "again") for s in seeds for a in ARMS if what == "again" or not (folder / f"{a}_{s}.npz").exists()]
    bad = 0
    with ProcessPoolExecutor(n) as ex:
        for i, f in enumerate(as_completed([ex.submit(job, j) for j in jobs]), 1):
            s, a, ok = f.result()
            bad += not ok
            if not ok or i % 64 == 0 or i == len(jobs):
                print(i, "of", len(jobs), "" if ok else f"DIFFERENT: {a} {s}", flush=True)
    if what == "again":
        print("files that differ:", bad)
    print("script", hashlib.sha256(Path(T.__file__).read_bytes()).hexdigest()[:16])
