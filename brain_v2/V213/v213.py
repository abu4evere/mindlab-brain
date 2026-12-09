"""V2-13: V2-12 with the record ("watermark") learning-progress signal (questions.md, V213-frozen).

Everything is V2-12's code (../V212/v212.py) with one change: Curio.event. Per key, the smoothed error is the mean of
the key's last 3 errors; at the 3rd event the record is set to it (no reward); afterwards reward = max(0, record -
smoothed - 0.05) and record = min(record, smoothed). Outputs go to V213/output. Arm names inside the code and files
stay V2-12's (LP, BOTH, SHAM-LP), standing for LP-R, BOTH-R and SHAM-R. STALE, ERROR and FROZEN are not rerun.
  python v213.py calib | train ARM SEED [STEPS] | testPN ARM SEED [TAG] | battery ARM SEED [TAG]
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

HERE = Path(__file__).parent
os.environ.setdefault("V212_OUT", str(HERE / "output"))
sys.path.insert(0, str(HERE.parent / "V212"))
import v212  # noqa: E402

WINDOW, MARGIN = 3, 0.05


def record_event(self, key, err):
    st = self.s.get(key)
    if st is None:
        st = self.s[key] = {"n": 0, "last": [], "rec": None}
    st["n"] += 1
    st["last"] = (st["last"] + [err])[-WINDOW:]
    if st["n"] < WINDOW:
        return 0.0
    sm = sum(st["last"]) / WINDOW
    if st["rec"] is None:
        st["rec"] = sm
        return 0.0
    r = max(0.0, st["rec"] - sm - MARGIN)
    st["rec"] = min(st["rec"], sm)
    return r


v212.Curio.event = record_event

if __name__ == "__main__":
    a = sys.argv
    if a[1] == "calib":
        v212.calib()
    elif a[1] == "train":
        v212.train(a[2], int(a[3]), int(a[4]) if len(a) > 4 else 1_000_000)
    elif a[1] == "testPN":
        v212.test_pn(a[2], int(a[3]), a[4] if len(a) > 4 else "")
    elif a[1] == "battery":
        v212.battery(a[2], int(a[3]), a[4] if len(a) > 4 else "")
