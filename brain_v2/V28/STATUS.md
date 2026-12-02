# V2-8 status (2026-12-02 13:53 EST)
- Frozen (tag V28-frozen, "go ahead"), built (v28.py), checks 5/5 PASS, amendment A1, frozen analyse_v28.py committed
  before data (123c7c92).
- Running (runner.py, one job = train 4M steps then V2-7's battery): Oracle ~/mindlab/brain_v2/V28 (jobs_oracle.txt,
  16 at once), Google same path (jobs_google.txt, 4), second PC desktop-b9pa260 (Tailscale 100.97.127.29, user selim)
  E:\mindlab\brain_v2\V28 (jobs_pc.txt, 4, below-normal priority, started detached with wmic). Logs
  output/main_jobs.log ("all finished" at the end), output/log_ARM_SEED.out; test files output/tests/.
- Then: gather the three machines' output/ here; python analyse_v28.py; blind recompute; findings; tag V28-done.
