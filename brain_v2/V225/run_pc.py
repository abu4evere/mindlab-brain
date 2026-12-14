"""V2-25 jobs on a Windows PC: python run_pc.py PARALLEL JOBFILE [idle]  (one job per line, as run_v225.sh)."""
import os
import socket
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
par, jobfile = int(sys.argv[1]), sys.argv[2]
flags = 0x40 if len(sys.argv) > 3 and sys.argv[3] == "idle" else 0
jobs = [ln.split() for ln in (HERE / jobfile).read_text().splitlines() if ln.strip()]
(HERE / "output" / "logs").mkdir(parents=True, exist_ok=True)
try:
    HOST = socket.gethostname()
except OSError:
    HOST = os.environ.get("COMPUTERNAME", "pc")
log = HERE / "output" / f"jobs_{HOST}.log"
env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")


def one(j):
    with open(HERE / "output" / "logs" / ("_".join(j) + ".out"), "w") as f:
        rc = subprocess.run([sys.executable, str(HERE / "v225.py")] + j, cwd=str(HERE), stdout=f,
                            stderr=subprocess.STDOUT, creationflags=flags, env=env).returncode
    with open(log, "a") as f:
        f.write(f"{'done' if rc == 0 else 'FAILED'} {' '.join(j)} {time.strftime('%Y-%m-%d %H:%M:%S')}\n")


with ThreadPoolExecutor(par) as ex:
    list(ex.map(one, jobs))
with open(log, "a") as f:
    f.write(f"all finished {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
