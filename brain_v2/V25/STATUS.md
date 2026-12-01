# V2-5 status (2026-11-29 10:58 EST)
- Frozen (tag V25-frozen, the creator's sign-off), built, checks 4/4 PASS (checks_v25.log), analysis committed before
  data, implementation notes A1 (amendment.md).
- Running: Oracle (ubuntu@129.80.176.86, ~/mindlab/brain_v2/V25, jobs_oracle.txt: 32 childhoods, 16 at once) and
  Google (mindlab-cloud@35.221.60.73, same path, jobs_google.txt: 16 childhoods, 8 at once). Each job: train (4M
  steps), CW2 tests, snapshots, home lands, the Bob Profile; logs output/main_jobs.log ("all finished" at the end).
  Key ~/.ssh/mindlab_cloud. Never edit run_arm.sh while jobs run.
- Then: gather both machines' output/ and bp_output/ here; python analyse_v25.py; blind recompute; findings; V25-done.

## 1 Dec 2026, 01:15 EST
Oracle: all 32 jobs done, 0 failures; outputs copied to the laptop (output/, bp_output/; job log main_jobs_oracle.log). Google: 8 of 16 done, the rest finishing. Next steps: ACL docs/HANDOFF_2026-12-01.md.

## 1 Dec 2026, 04:10 EST
Google finished (16/16, 0 failures); outputs merged (job log main_jobs_google.log); frozen analysis run; blind recompute agrees exactly; findings.md written; tag V25-done. Result: NEGATIVE (see findings.md).
