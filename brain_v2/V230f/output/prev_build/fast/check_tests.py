"""Step 3 checks: V2-23's tests in C++ (ctest) against the Python (v223.test), row for row (python check_tests.py).
Brains: V2-17's saved ANTIC2R brain as ONE (as V2-23's check 5), and a MULTI brain trained 30,000 steps here.
Conditions: W, SHORT, SHORT-AO, SHORT-WO, and V2-20's LONG, THREE and SPARSE; clamps: no25, no100, no400, swap.
Every field must be equal; the felt-hunger and energy means within 1e-9 (numpy's dot products may round differently).
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).parent
MIND = HERE.parent
sys.path.insert(0, str(MIND / "brain_v2" / "V223"))
import v223  # noqa: E402
from v223 import v215, v217  # noqa: E402
import bobcore  # noqa: E402
from ctest import ctest  # noqa: E402
from ctrain import ctrain  # noqa: E402

RES = []


def check(name, ok, info=""):
    RES.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f"  ({info})" if info else ""), flush=True)


def compare(a, b):
    """(fields that differ, largest difference among the near-equal floats)"""
    bad, worst = [], 0.0
    for k in a:
        if k == "machine":
            continue
        x, y = a[k], b.get(k)
        if isinstance(x, dict):
            if list(x) != list(y):
                bad.append(k)
                continue
            for kk in x:
                worst = max(worst, abs(x[kk] - y[kk]))
                if abs(x[kk] - y[kk]) > 1e-9:
                    bad.append(f"{k}.{kk}")
        elif isinstance(x, float) and isinstance(y, float):
            worst = max(worst, abs(x - y))
            if abs(x - y) > 1e-9:
                bad.append(k)
        elif x != y:
            bad.append(k)
    return bad, worst


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    bobcore.install(v215.MoveVINA, v215.brain_mv.MoveVIN)
    tmp = Path(tempfile.mkdtemp(dir=str(HERE)))
    py, cc = tmp / "py", tmp / "c"
    for d in (py, cc):
        d.mkdir()
        shutil.copy(v217.OUT / "net_ANTIC2R_1.npz", d / "net_ONE_1.npz")
    ctrain("MULTI", 1, 30_000, out=py, snap_dir=tmp / "snaps")
    shutil.copy(py / "net_MULTI_1.npz", cc / "net_MULTI_1.npz")
    jobs = [("ONE", c, None) for c in ("W", "SHORT", "SHORT-AO", "SHORT-WO", "LONG", "THREE", "SPARSE")]
    jobs += [("MULTI", c, None) for c in ("W", "SHORT", "SHORT-AO", "SHORT-WO")]
    jobs += [("MULTI", c, k) for c in ("SHORT", "SHORT-AO") for k in ("25", "100", "400", "swap")]
    rows = bad_rows = 0
    worst, t_py, t_c, bad_fields = 0.0, 0.0, 0.0, set()
    for arm, cond, clamp in jobs:
        start = {"W": 996001, "LONG": 994001, "THREE": 993001, "SPARSE": 991001}.get(cond, 992001)
        lands = range(start, start + 4)
        t0 = time.time()
        v223.test(arm, 1, cond, clamp=clamp, out=py, lands=lands)
        t_py += time.time() - t0
        t0 = time.time()
        ctest(arm, 1, cond, clamp=clamp, out=cc, lands=lands)
        t_c += time.time() - t0
        tag = arm if clamp is None else (f"{arm}-swap" if clamp == "swap" else f"{arm}-no{clamp}")
        A = [json.loads(x) for x in (py / "test" / f"{cond}_{tag}_1.jsonl").read_text().splitlines()]
        B = [json.loads(x) for x in (cc / "test" / f"{cond}_{tag}_1.jsonl").read_text().splitlines()]
        for a, b in zip(A, B):
            bad, wv = compare(a, b)
            rows += 1
            bad_rows += bool(bad)
            bad_fields |= set(bad)
            worst = max(worst, wv)
        rows += abs(len(A) - len(B))
        bad_rows += abs(len(A) - len(B))
    check(f"1 V2-23's tests, {len(jobs)} condition/clamp jobs x 4 lands: every row the same",
          bad_rows == 0, f"{rows} rows; differing {bad_rows} {sorted(bad_fields)}; largest float difference {worst:.1e}")
    print(f"   tests: Python (C++ planner) {t_py:.1f} s, C++ {t_c:.1f} s ({t_py / t_c:.1f}x)")
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"All: {'PASS' if all(RES) else 'FAIL'} ({sum(RES)}/{len(RES)})")


if __name__ == "__main__":
    main()
