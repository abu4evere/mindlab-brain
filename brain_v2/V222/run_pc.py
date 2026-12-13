"""V2-22 on this PC at Idle priority (python run_pc.py PARALLEL SEEDS): train, then the four frozen tests, per job."""
import subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).parent
seeds = [int(x) for x in sys.argv[2].split(",")]
jobs = [(a, s) for s in seeds for a in ("EDGE", "RANDOM-FOOD", "HOME")]
log = HERE / "output" / "jobs_pc.log"
(HERE / "output").mkdir(exist_ok=True)
def run(args, f):
    return subprocess.run([sys.executable, str(HERE / "v222.py")] + args, cwd=str(HERE), stdout=f,
                          stderr=subprocess.STDOUT, creationflags=0x40).returncode
def one(j):
    a, s = j
    with open(HERE / "output" / f"job_{a}_{s}.out", "w") as f:
        ok = run(["train", a, str(s)], f) == 0
        for ck in ("A500", "B50", "B150", "B250"):
            ok = ok and run(["test", a, str(s), ck], f) == 0
    with open(log, "a") as f:
        f.write(f"{'done' if ok else 'FAILED'} {a} {s} {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
with ThreadPoolExecutor(int(sys.argv[1])) as ex:
    list(ex.map(one, jobs))
with open(log, "a") as f:
    f.write(f"all finished {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
