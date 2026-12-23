"""Before the results were read (the plan, "How it runs"): one Azure seed per world run again on this PC. 23 Dec 2026, 00:13: in all 18 runs
the step rows are the same byte for byte and every life is the same; only the run time and the 15th digit of `max_felt` differ."""
import os, sys
os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import analyse_wake as A, run_test as T
SP = Path("C:/Users/User/AppData/Local/Temp/claude/s/466714105921/scratchpad/az_rerun"); AZ = Path("D:/mindlab/portable/output/curiosity_wake_test")
if __name__ == "__main__":
    SP.mkdir(exist_ok=True)
    jobs = [("new", 858, str(SP)), ("same", 858, str(SP)), ("snake", 1072, str(SP))]
    with ProcessPoolExecutor(3) as ex: list(ex.map(T.one, jobs))
    bad = n = 0
    for w, s, _ in jobs:
        for arm in A.ARMS[w]:
            a, b = (np.load(d / f"{w}_{arm}_{s}.npz", allow_pickle=True) for d in (AZ, SP))
            keys = sorted(set(a.files) | set(b.files)); diff = []
            for k in keys:
                if k not in a.files or k not in b.files: diff.append(k + " missing"); continue
                x, y = a[k], b[k]
                same = x.shape == y.shape and (np.array_equal(x, y, equal_nan=True) if x.dtype.kind in "fc" else np.array_equal(x, y))
                if not same: diff.append(k)
            n += 1; bad += bool(diff); print(w, arm, s, "same" if not diff else f"DIFFERENT {diff}", f"({len(keys)} arrays)")
    print(f"{n - bad} of {n} the same")
