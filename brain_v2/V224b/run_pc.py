"""V2-24b jobs on a Windows PC: python run_pc.py PARALLEL "SEEDS" GAMMA [idle]."""
import os
import socket
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
par, seeds, g = int(sys.argv[1]), sys.argv[2].split(), sys.argv[3]
flags = 0x40 if len(sys.argv) > 4 and sys.argv[4] == "idle" else 0
(HERE / "output" / "logs").mkdir(parents=True, exist_ok=True)
try:
    HOST = socket.gethostname()
except OSError:
    HOST = os.environ.get("COMPUTERNAME", "pc")
log = HERE / "output" / f"jobs_{HOST}.log"
env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")


def one(s):
    with open(HERE / "output" / "logs" / f"job_{s}_{g}.out", "a") as f:
        rc = subprocess.run([sys.executable, str(HERE / "v224b.py"), "job", s, g], cwd=str(HERE), stdout=f,
                            stderr=subprocess.STDOUT, creationflags=flags, env=env).returncode
    with open(log, "a") as f:
        f.write(f"{'done' if rc == 0 else 'FAILED'} job {s} {g} {time.strftime('%Y-%m-%d %H:%M:%S')}\n")


with ThreadPoolExecutor(par) as ex:
    list(ex.map(one, seeds))
