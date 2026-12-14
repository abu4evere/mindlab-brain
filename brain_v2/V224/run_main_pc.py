"""V2-24's main runs on a Windows PC: python run_main_pc.py PARALLEL "SEEDS" "GAMMAS" "PPO_SEEDS" [idle]
Each GRU job = one seed and discount; each PPO job = one seed (as run_main.sh). Normal priority unless 'idle'."""
import os
import socket
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
par, seeds, gammas, ppo = int(sys.argv[1]), sys.argv[2].split(), sys.argv[3].split(), sys.argv[4].split()
flags = 0x40 if len(sys.argv) > 5 and sys.argv[5] == "idle" else 0
jobs = [("job", s, g) for g in gammas for s in seeds] + [("ppo", s, "x") for s in ppo]
(HERE / "output").mkdir(exist_ok=True)
log = HERE / "output" / f"jobs_{socket.gethostname()}.log"
env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")


def one(j):
    kind, s, g = j
    args = [sys.executable, str(HERE / "v224.py"), kind, s] + ([g] if kind == "job" else [])
    with open(HERE / "output" / f"{kind}_{s}_{g}.out", "w") as f:
        rc = subprocess.run(args, cwd=str(HERE), stdout=f, stderr=subprocess.STDOUT, creationflags=flags,
                            env=env).returncode
    with open(log, "a") as f:
        f.write(f"{'done' if rc == 0 else 'FAILED'} {kind} {s} {g} {time.strftime('%Y-%m-%d %H:%M:%S')}\n")


with ThreadPoolExecutor(par) as ex:
    list(ex.map(one, jobs))
with open(log, "a") as f:
    f.write(f"all finished {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
