# V2-6 status (2026-12-01 09:23 EST)
- Frozen (tag V26-frozen, the creator's sign-off), built (v26.py), checks 26/26 PASS (checks_v26.log), pilot done
  (5.6 flash meals per life: flash food stays 60 steps; settings.json), implementation notes A1 (amendment.md),
  frozen analysis analyse_v26.py committed before data (commit 0dd94e50).
- Running since 09:20 EST (14:20 UTC): Oracle (ubuntu@129.80.176.86, ~/mindlab/brain_v2/V26, jobs_oracle.txt: 43 jobs, 16 at
  once) and Google (mindlab-cloud@35.221.60.73, same path, jobs_google.txt: 21 jobs, 8 at once). Python: ~/venv/bin/python
  (PY=$HOME/venv/bin/python). Each job: fine-tune 1M steps, then tests (test + unseen lands, 250k/500k snapshots;
  SIGNAL also SIGNAL-OFF). Job log output/main_jobs.log ("all finished" at the end). Key ~/.ssh/mindlab_cloud. Never
  edit run_arm.sh while jobs run. A stopped job resumes from its checkpoint: rerun the same job list.
- Then: gather both machines' output/ here; python analyse_v26.py; blind recompute; findings.md; tag V26-done.

## 2 Dec 2026, 00:00 EST
Both machines finished (Oracle 43, Google 21, 0 failures); outputs merged; frozen analysis run; blind recompute agrees exactly; findings.md written; tag V26-done. Result: NOT LEARNED (the test worked: FOODMARK +0.237; SIGNAL = SIGNAL-OFF = SHAM).
