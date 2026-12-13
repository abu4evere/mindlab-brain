"""Run all V2-21 jobs on this PC at Idle priority, 2 at a time (resumable: finished files are skipped by v221 itself)."""
import subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).parent
SEEDS = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else range(1, 17)
jobs = [(b, s, w) for s in SEEDS for b in ("FROZEN", "FREE", "ANTIC2", "ANTIC2R") for w in ("W", "HOME")]
log = HERE / "output" / "jobs_pc.log"
(HERE / "output").mkdir(exist_ok=True)
def one(j):
    b, s, w = j
    out = HERE / "output" / f"job_{w}_{b}_{s}.out"
    with open(out, "w") as f:
        rc = subprocess.run([sys.executable, str(HERE / "v221.py"), "run", b, str(s), w], cwd=str(HERE), stdout=f,
                            stderr=subprocess.STDOUT, creationflags=0x40).returncode
    with open(log, "a") as f:
        f.write(f"{'done' if rc == 0 else 'FAILED'} {w} {b} {s} {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
with ThreadPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as ex:
    list(ex.map(one, jobs))
with open(log, "a") as f:
    f.write(f"all finished {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
