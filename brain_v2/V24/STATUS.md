# V2-4 status (28 Nov 2026, about 12:20 pm EST): main runs part-way, moved off the second computer

- Frozen (tag V24-frozen), built, checks 11/11 PASS (`checks_v24.log`), frozen `analyse_v24.py` committed before data.
- **Running on the cloud, left to finish:** Oracle (ubuntu@129.80.176.86, `~/mindlab/brain_v2/V24`, `jobs_oracle.txt`:
  SLEEP, SLEEP-TAG, SHAM-TAG seeds 1-7) and Google (mindlab-cloud@35.221.60.73, same path, `jobs_google.txt`: seeds
  8-11). Each logs to `output/main_jobs.log` and writes "all finished" at the end. Key: `~/.ssh/mindlab_cloud`.
- **Not run:** `jobs_pc.txt` (the three arms for seeds 12-16, and NOISE20/NOISE76 for seeds 1-16). The second computer's
  share was stopped about 30 minutes in and nothing from it is used (only its notebooks, which are deterministic, were
  kept in `output/`). Run `jobs_pc.txt` anywhere with `xargs -P <cores> -L 1 ./run_arm.sh < jobs_pc.txt`; delete any
  partial `output/train_*_{12..16}.out` first. Never edit `run_arm.sh` while jobs run.
- **Then:** copy every machine's `output/` and `bp_output/` into this folder; V2-3's `net_FREE_*`/`net_SLOW_*` (1-16) are
  in `../V23/output/`; run `python v24.py retention S` for S = 1-16; `python analyse_v24.py`; a blind recompute by a fresh
  agent; `findings.md`; tag V24-done.
- Training speed: about 1 h per 1M-step run on one core of the second computer.
- Early note (audit, chooses nothing): seed 1's notebook needed 100 home lives to collect 5,000 hard states (hard share
  0.250) and holds no R2-like hungry-detour states; the hunger reflex keeps Bob fed at home.

## 28 Nov 2026, the laptop session took over (the second computer is being wiped)
The second computer's share (`jobs_pc.txt`, 47 runs) is queued on the VMs, split by where the walkers live:
`jobs_extra_google.txt` (the three arms for seeds 12-16 and NOISE20/76 for seeds 12-16: 25 runs; Google holds RM_CS
12-16) and `jobs_extra_oracle.txt` (NOISE20/76 for seeds 1-11: 22 runs; Oracle holds RM_CS 1-11). `after_main.sh`
waits for each machine's own "all finished" in `output/main_jobs.log`, then runs its extra list (log:
`output/extra_jobs.log`, ending "all finished"). Every output is gathered to the laptop before the analysis.

## 28 Nov 2026, 19:35 EST: rebalanced
Oracle finished its main share (21 nets); 19 of Google's 25 extra runs moved to Oracle (`jobs_moved_oracle.txt`: the three arms for seeds 14-16 and NOISE20/76 for 12-16; log `output/moved_jobs.log`; Oracle has every RM_CS walker). Google keeps the three arms for seeds 12-13; the moved runs carry `output/skip_*` files there so they never run twice. Expected finish: about 2-3 am EST, 29 Nov.
