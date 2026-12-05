"""Run LV1's jobs on the second PC: at most 6 at once, below-normal priority (Celtale runs there too).
  python run_pc.py jobs.txt   -> output/pc_jobs.log ("all finished" at the end)"""
import subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).parent
jobs = [l.split() for l in (HERE / sys.argv[1]).read_text().splitlines() if l.strip()]
log = open(HERE / "output" / "pc_jobs.log", "a")
running = []
flags = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)
while jobs or running:
    while jobs and len(running) < 6:
        a, s = jobs.pop(0)
        out = open(HERE / "output" / f"run_{a}_{s}.out", "a")
        p = subprocess.Popen([sys.executable, str(HERE / "lv1.py"), "run", a, s], stdout=out, stderr=subprocess.STDOUT,
                             cwd=str(HERE), creationflags=flags)
        running.append((p, a, s))
    time.sleep(10)
    for item in running[:]:
        p, a, s = item
        if p.poll() is not None:
            log.write(("done" if p.returncode == 0 else "FAILED") + f" {a} {s}\n")
            log.flush()
            running.remove(item)
log.write("all finished\n")
log.close()
