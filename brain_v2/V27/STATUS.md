# V2-7 status (2026-12-02 02:26 EST)
- Frozen (tag V27-frozen, the creator's sign-off), built (v27.py), checks 19/19 PASS, amendment A1, frozen analysis
  analyse_v27.py committed before data (f516e19c).
- Running since 02:26 EST: Oracle (ubuntu@129.80.176.86, ~/mindlab/brain_v2/V27, jobs_oracle.txt: 82 jobs, 16 at
  once) and Google (mindlab-cloud@35.221.60.73, same path, jobs_google.txt: 40 jobs, 8 at once). PY=$HOME/venv/bin/python.
  One job = one family, agent and seed; results output/{FAMILY}_{AGENT}_{SEED}.json (resumable test by test); job log
  output/main_jobs.log ("all finished" at the end). The 40 brain files were uploaded and checked identical.
- Then: gather both machines' output/ here; python analyse_v27.py; blind recompute; findings.md; tag V27-done.

## 2026-12-02 09:02
Both machines finished (Oracle 82, Google 40, 0 failures); outputs merged; frozen analysis run; blind recompute agrees on every verdict; findings.md; tag V27-done.
