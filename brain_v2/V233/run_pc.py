"""V2-33 on a Windows PC: P jobs at once from a job file, each at Idle priority (the creator's PC rule).
    python run_pc.py 2 jobs_pc.txt
A line per finished job in output/jobs_<host>.log; each job's output in output/logs/<job>.out.
"""
import socket
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
IDLE = 0x00000040          # IDLE_PRIORITY_CLASS
host = socket.gethostname()
(HERE / "output" / "logs").mkdir(parents=True, exist_ok=True)


def run(line):
    a = line.split()
    with open(HERE / "output" / "logs" / ("_".join(a) + ".out"), "w") as f:
        r = subprocess.run([sys.executable, str(HERE / "v233.py"), *a], stdout=f, stderr=subprocess.STDOUT,
                           cwd=HERE, creationflags=IDLE)
    with open(HERE / "output" / f"jobs_{host}.log", "a") as f:
        f.write(f"{'done' if r.returncode == 0 else 'FAILED'} {line} {time.strftime('%Y-%m-%d %H:%M:%S')}\n")


lines = [x.strip() for x in Path(sys.argv[2]).read_text().splitlines() if x.strip()]
with ThreadPoolExecutor(int(sys.argv[1])) as ex:
    list(ex.map(run, lines))
with open(HERE / "output" / f"jobs_{host}.log", "a") as f:
    f.write(f"all finished {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
