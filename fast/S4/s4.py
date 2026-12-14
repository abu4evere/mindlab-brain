"""Step 4's runs: V2-23 repeated with the C++ engine (questions.md, CPP4-frozen).
  python s4.py job ARM SEED      train 1M (skipped if the brain exists), then every V2-23 test and the arm's clamps
  python s4.py pc PARALLEL SEEDS [idle]   jobs on a Windows PC (MULTI first)
All files in fast/S4/output/ (snapshots in output/snaps). Each test row names its machine; jobs_<host>.log keeps times.
"""
from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
OUT = HERE / "output"


def job(arm, seed):
    from ctrain import ctrain
    from ctest import ctest
    import v223
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    if not (OUT / f"net_{arm}_{seed}.npz").exists():
        ctrain(arm, seed, out=OUT, snap_dir=OUT / "snaps")
    t1 = time.time()
    for cond in v223.CONDS:
        ctest(arm, seed, cond, out=OUT)
    for c in v223.CLAMPS.get(arm, ()):
        for cond in v223.CLAMP_CONDS:
            ctest(arm, seed, cond, clamp=c, out=OUT)
    t2 = time.time()
    with open(OUT / f"times_{socket.gethostname()}.log", "a") as f:
        f.write(f"{arm} {seed} train {t1 - t0:.0f} s, tests {t2 - t1:.0f} s\n")


def pc(parallel, seeds, idle):
    from concurrent.futures import ThreadPoolExecutor
    jobs = [(a, s) for a in ("MULTI", "SLOW", "ONE") for s in seeds]
    OUT.mkdir(parents=True, exist_ok=True)
    log = OUT / f"jobs_{socket.gethostname()}.log"
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")

    def one(j):
        a, s = j
        with open(OUT / f"job_{a}_{s}.out", "w") as f:
            rc = subprocess.run([sys.executable, str(HERE / "s4.py"), "job", a, str(s)], cwd=str(HERE), stdout=f,
                                stderr=subprocess.STDOUT, creationflags=0x40 if idle else 0, env=env).returncode
        with open(log, "a") as f:
            f.write(f"{'done' if rc == 0 else 'FAILED'} {a} {s} {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
    with ThreadPoolExecutor(parallel) as ex:
        list(ex.map(one, jobs))
    with open(log, "a") as f:
        f.write(f"all finished {time.strftime('%Y-%m-%d %H:%M:%S')}\n")


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "job":
        job(a[2], int(a[3]))
    elif a[1] == "pc":
        pc(int(a[2]), [int(x) for x in a[3].split(",")], len(a) > 4 and a[4] == "idle")
