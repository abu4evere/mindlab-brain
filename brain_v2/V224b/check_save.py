"""Amendment A1 check: the safety copies change nothing, and a job goes on from its last copy.
  python check_save.py   (small: 2,048-step home phases in a scratch folder; about a minute)
1. Saving every 512 steps gives the same weights as one learn() call to 2,048 (same lands, same seed).
2. A run that dies between its second brain copy and that copy's notes goes on from the first copy (512 steps),
   reaches 2,048 and records the resume.
"""
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np
import torch

import v224b

FIRST = 2_048


def weights(model):
    return np.concatenate([p.detach().cpu().numpy().ravel() for p in model.policy.parameters()])


def run_once(out, save, stop_after=None):
    v224b.OUT, v224b.SAVE = out, save
    calls = {"n": 0}
    orig = v224b.RecurrentPPO.save

    def save_hook(self, path, *a, **k):
        orig(self, path, *a, **k)
        calls["n"] += 1
        if stop_after is not None and "_part" in str(path) and calls["n"] >= stop_after:
            raise KeyboardInterrupt("simulated power cut")
    v224b.RecurrentPPO.save = save_hook
    v224b.home_survival = lambda m: (0.0, 0.0)               # the home test is not part of this check
    try:
        v224b.home(1, "0.99", first=FIRST, step=FIRST, last=FIRST)
    except KeyboardInterrupt:
        return None
    finally:
        v224b.RecurrentPPO.save = orig
    return v224b.RecurrentPPO.load(out / "LIB-0.99_home_1.zip")


def main():
    root = Path(tempfile.mkdtemp(prefix="v224b_save_"))
    ok = True
    try:
        a = run_once(root / "a", save=10 ** 9)
        b = run_once(root / "b", save=512)
        d = float(np.abs(weights(a) - weights(b)).max())
        same = d == 0.0 and a.num_timesteps == b.num_timesteps
        print(f"{'PASS' if same else 'FAIL'}  1 copies every 512 steps = one call: largest weight difference {d:.1e}, "
              f"steps {a.num_timesteps} vs {b.num_timesteps}")
        ok &= same
        assert run_once(root / "c", save=512, stop_after=2) is None       # dies between a brain copy and its notes
        part = v224b.json.loads((root / "c" / "LIB-0.99_home_1_part1.json").read_text())
        c = run_once(root / "c", save=512)
        fin = v224b.json.loads((root / "c" / "LIB-0.99_home_1.json").read_text())
        good = (c is not None and c.num_timesteps >= FIRST and len(fin["resumed"]) == 1
                and fin["resumed"][0]["steps"] == 512 and part["life"] >= 1)
        print(f"{'PASS' if good else 'FAIL'}  2 resume after a simulated power cut: stopped at the first copy "
              f"(life {part['life']}), finished at {c.num_timesteps if c else None} steps, resumes {fin['resumed']}")
        ok &= good
    finally:
        shutil.rmtree(root, ignore_errors=True)
    print("All: PASS" if ok else "Some FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    torch.set_num_threads(1)
    main()
