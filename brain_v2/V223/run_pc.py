"""V2-23 on a Windows PC: python run_pc.py PARALLEL SEEDS [idle]. One job = one arm and seed (python v223.py job ARM
SEED); MULTI first (the longest). Normal priority unless 'idle' is given."""
import os, socket, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).parent
seeds = [int(x) for x in sys.argv[2].split(",")]
flags = 0x40 if len(sys.argv) > 3 and sys.argv[3] == "idle" else 0
jobs = [(a, s) for a in ("MULTI", "SLOW", "ONE") for s in seeds]
(HERE / "output").mkdir(exist_ok=True)
log = HERE / "output" / f"jobs_{socket.gethostname()}.log"
env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
def one(j):
    a, s = j
    with open(HERE / "output" / f"job_{a}_{s}.out", "w") as f:
        rc = subprocess.run([sys.executable, str(HERE / "v223.py"), "job", a, str(s)], cwd=str(HERE), stdout=f,
                            stderr=subprocess.STDOUT, creationflags=flags, env=env).returncode
    with open(log, "a") as f:
        f.write(f"{'done' if rc == 0 else 'FAILED'} {a} {s} {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
with ThreadPoolExecutor(int(sys.argv[1])) as ex:
    list(ex.map(one, jobs))
with open(log, "a") as f:
    f.write(f"all finished {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
