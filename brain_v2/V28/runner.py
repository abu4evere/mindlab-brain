"""V2-8's job runner (Linux and Windows): runs `v28.py job ARM SEED` for each line of a job list, N at once, at low
priority; output/main_jobs.log gets "done ARM SEED" or "FAILED ARM SEED", and "all finished" at the end.
  python runner.py JOBLIST N
A line "test AGENT SEED" runs only `v28.py test AGENT SEED` (the tests of a finished run; a job would train again).
"""
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / "output"


def run(line):
    parts = line.split()
    cmd, (arm, seed) = (parts[0], parts[1:]) if len(parts) == 3 else ("job", parts)
    log = OUT / f"log_{'' if cmd == 'job' else 'test_'}{arm}_{seed}.out"
    kw = {}
    if sys.platform == "win32":
        kw["creationflags"] = 0x00004000                       # BELOW_NORMAL_PRIORITY_CLASS
    else:
        kw["preexec_fn"] = lambda: __import__("os").nice(5)
    with open(log, "a") as f:
        rc = subprocess.call([sys.executable, str(HERE / "v28.py"), cmd, arm, seed], stdout=f, stderr=subprocess.STDOUT,
                             cwd=str(HERE), **kw)
    ok = rc == 0 and (cmd == "test" or "job done" in log.read_text())
    with open(OUT / "main_jobs.log", "a") as m:
        m.write(f"{'done' if ok else 'FAILED'} {arm} {seed}\n")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    jobs = [l.strip() for l in Path(sys.argv[1]).read_text().splitlines() if l.strip()]
    with ThreadPoolExecutor(int(sys.argv[2])) as ex:
        list(ex.map(run, jobs))
    with open(OUT / "main_jobs.log", "a") as m:
        m.write(f"all finished {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
