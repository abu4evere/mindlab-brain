"""The check of "told small" on 96 other old Bobs, 4168-4263 (design/portable_brain/one_bob_looks_v1.md, the last part; rules word for word from quiet_wires/rules.py).
  python check96.py run 6         lives that are done are skipped
  python check96.py show"""
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

import repair  # noqa: F401  (it teaches night.py to make "told small")
from one import N, one
from portable.studies.quiet_wires import own_work as O

ARM, SEEDS = "told small", range(4168, 4264)


def live(job):
    kind, what, seed = job
    one((what, ARM, seed)) if kind == "part" else O.one((ARM, what, seed))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        jobs = [("part", p, s) for s in SEEDS for p in N.PARTS if not N.file(p, ARM, s).exists()] + [("own", q, s) for s in SEEDS for q in O.ARMS if not O.file(ARM, q, s).exists()]
        t = time.time()
        print(len(jobs), "lives to go", flush=True)
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            for i, f in enumerate(as_completed([ex.submit(live, j) for j in jobs]), 1):
                f.result()
                if i % 48 == 0:
                    print(time.strftime("%H:%M:%S"), i, "of", len(jobs), f"in {(time.time() - t) / 60:.0f} min", flush=True)
        print("ALL DONE", flush=True)
    else:
        import rules as R
        R.rules(ARM, SEEDS)
        R.harm(ARM, SEEDS)
        I = R.draw(len(SEEDS))
        him = N.numbers(ARM, SEEDS)
        for other, lines in (("soft big long", "nose"), ("now", ("Snake", "Button", "eyes"))):
            his = N.numbers(other, SEEDS)
            for n, (x, way) in him.items():
                if n.startswith(lines) and n in his:
                    m, lo, hi = R.ci(x - his[n][0], I)
                    word = "clearly worse" if hi * way < 0 and lo * way < 0 else "clearly better" if lo * way > 0 and hi * way > 0 else ""
                    print(f"  against {'worm Bob' if lines == 'nose' else 'main Bob'}: {n:44s} {x.mean():6.1f} against {his[n][0].mean():6.1f}   {m:+.1f} [{lo:+.1f}, {hi:+.1f}] {word}")
