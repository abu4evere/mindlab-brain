"""Local queue for W3n's remaining runs (GitHub is banned): keeps at most SLOTS 'w3n.py run' processes alive on this PC,
counting runs started by any earlier queue too. Logs to local_progress.log like the earlier queue."""
import subprocess
import sys
import time
from datetime import datetime

SLOTS = int(sys.argv[1]) if len(sys.argv) > 1 else 7
JOBS = [l.split() for l in open("local_jobs_rest2.txt", encoding="utf-8") if l.strip()]


def running():
    out = subprocess.run(["powershell", "-NoProfile", "-Command",
                          "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | ForEach-Object { $_.CommandLine }"],
                         capture_output=True, text=True).stdout
    return [l for l in out.splitlines() if "w3n.py run" in l]


mine = []
while JOBS or any(p.poll() is None for p, _ in mine):
    for p, (a, s) in list(mine):
        if p.poll() is not None:
            with open("local_progress.log", "a") as f:
                f.write(f"{datetime.now():%H:%M} done {a} {s}\n")
            mine.remove((p, (a, s)))
    while JOBS and len(running()) < SLOTS:
        a, s = JOBS.pop(0)
        out = open(f"local_{a}_{s}.out", "w")
        p = subprocess.Popen([sys.executable, "w3n.py", "run", a, s, "999"], stdout=out, stderr=subprocess.STDOUT)
        mine.append((p, (a, s)))
        time.sleep(5)
    time.sleep(60)
