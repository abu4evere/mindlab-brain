"""Do three practice Bobs (all eight arms) live the same lives on this machine as on the PC? Then the locked run may start here (point 8 of the plan)."""
import sys, json, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path.home() / "cure/portable/studies/forgetting_cure"))
import run_cure as R
H = Path.home() / "cure"
if __name__ == "__main__":
    jobs = [(a, s) for s in (1900, 1901, 1902) for a in R.ARMS]
    R.work(jobs, 4, H / "practice_here")
    bad = [j for j in jobs if not R.same(R.path(H / "pc_practice", *j), R.path(H / "practice_here", *j))]
    sec = {}
    for a, s in jobs:
        with np.load(R.path(H / "practice_here", a, s)) as f: sec.setdefault(a, []).append(json.loads(str(f["info"]))["seconds"])
    print("runs", len(jobs), "steps", sum(len(np.load(R.path(H / "practice_here", *j))["moves"]) for j in jobs), "different:", bad or "none")
    print("seconds per run", {a: round(sum(v) / len(v), 1) for a, v in sec.items()})
    sys.exit(1 if bad else 0)
