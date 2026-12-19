# V2-24b amendments

## A1 (16 Dec 2026): safety copies of the home phase, and a restart (an engineering change; no data had been made)

**What happened.** The Uzbekistan PC lost power (Windows: "rebooted without cleanly shutting down", 13:04 local,
03:04 EST, 16 Dec) while all 8 seeds (gamma 0.99) were in the home phase, at about 2.4-3.2M of the first 4M steps.
The home phase saved its brain only at its end, so nothing was kept: `output/` held only empty job logs. No result of
any kind had been produced or seen.

**Change (v224b.py `home`, nothing else).** Every `SAVE` = 500,000 steps the home phase saves the brain and its notes
(steps, life counter, deaths, steps, overrides, entropy list, log, target, resumes) in two alternating slots
(`LIB-G_home_SEED_part0|1.zip/.json`), and prints a progress line (this also fixes the missing progress output). A job
started again goes on from the newest slot whose brain and notes match by step count (a run that dies between a
brain copy and its notes falls back to the slot before). After a resume the world starts a new life on the next land
and the library's rollout buffer and LSTM memory start fresh, so a resumed run is not step-for-step the same as an
unbroken one; every resume is recorded in `LIB-G_home_SEED.json` ("resumed") and will be reported.

**Why this does not change the study.** Learning in 500,000-step pieces gives exactly the same brain as one call
(`check_save.py`, on the Uzbekistan PC: largest weight difference 0.0 after 2,048 steps saved every 512). The only
difference is descriptive: the entropy list misses one reading per piece (the library's logger restarts with each
call), so the mean entropy printed beside the log can differ in the third decimal. The plan, the rival, the world,
the steps, the tests and the analysis are unchanged.

**Check.** `check_save.py`: (1) copies every 512 steps = one call (0.0 difference); (2) a simulated power cut
between the second brain copy and its notes resumes from the first copy (512 steps), finishes at 2,048 and records
the resume. All PASS on the Uzbekistan PC, 16 Dec 2026.

**Restart.** All 8 seeds started again from zero on the Uzbekistan PC at about 07:50 EST, 16 Dec 2026
(`v224b_uz_restart.cmd`: `run_pc.py 8 "1 2 3 4 5 6 7 8" 0.99`). Expected: the first home check (4M) about 38 hours
later (~22:00 EST 17 Dec); the whole job about 80 hours (~19-20 Dec) if home is reached at 4M, longer if it needs
up to 10M.

## A1b (16 Dec 2026, 15:15 EST): a safety copy every 100,000 steps
The Uzbekistan PC lost power again at 21:16 local (11:16 EST), about 3.5 hours after the restart, before the first
500,000-step copy (about 4.7 hours at 34 ms per step); Windows then restarted twice (00:07-00:09 local), and the jobs
were started again at 00:52 local by someone at the PC. Nothing had been saved; no result existed. `SAVE` goes from
500,000 to 100,000 steps (about one hour); `check_save.py` already showed that saving in pieces leaves the brain exactly
the same. The 18-minute-old jobs were stopped and all 8 seeds started again from zero at about 15:12 EST, 16 Dec.
Expected: the first home check (4M) about 38 hours later (~05:00 EST 18 Dec) if the power holds; each cut now costs at
most about an hour.

## A1c (16 Dec 2026, 17:50 EST): speed: fewer jobs per machine, seeds 5-8 to the clouds for their last day
A timing run on the Uzbekistan PC under load: 2,048 steps took 246 s with 8 jobs running (about 120 ms per step),
against 42 s alone earlier (about 20 ms per step). The 8 jobs choke each other on memory (each carries a 3.3-million-
number network and its optimiser; the PC has 6 cores and 16 GB); 8 at once gave little more total progress than 2-3.
The earlier "34 ms per step" was an estimate never checked against real progress (the first version printed nothing
before 4M). Changes (no result exists; the plan, the agent and the analysis are unchanged):
- The Uzbekistan PC runs seeds 1-4 only (4 jobs at once); its restart file now starts seeds 1-4.
- Seeds 5-8 were stopped there (about 2.5 hours in, before any copy) and start again from zero on the clouds when
  V2-29 has finished there (Oracle: 5-7; Google: 8), with more torch threads per job (`V224B_THREADS`; speed only:
  thread count changes floating-point order, as a machine change does). Their safety copies are fetched to the PC
  every hour; when the clouds stop (18 Dec), seeds 5-8 resume on the Uzbekistan PC from their last copies (recorded as
  resumes, as in A1).
- Every job's machine is recorded (as before).

## A1d (16 Dec 2026, 18:50 EST): seeds 3-4 to the creator's PC
The creator: "if you need it u can use this pc bro". Seeds 3 and 4 were stopped on the Uzbekistan PC (about an hour
after their first copy at 100,096 steps) and resumed from that copy on the creator's PC (Intel i3-1315U, 6 cores; 2 jobs,
1 thread each, below-normal priority so the creator's own work comes first; recorded as resumes). The Uzbekistan PC now
runs seeds 1-2 only (its restart file too). Placement: seeds 1-2 Uzbekistan PC, 3-4 the creator's PC, 5-7 Oracle,
8 Google; when the clouds stop, 5-8 resume from their fetched copies.

A-STOP (19 Dec 2026 16:35 EST). **Stopped early, at the creator's word, before any analysis.** The creator, 19 Dec
2026, after the meaning audit: Paper 1 will be written only from runs on the clean base, so this run (on the old base:
the 3 x 3 view, the kind memory, the walking reflexes, the same as the Bob it was compared with) cannot be used there,
and V2-24b is to be re-run on the clean base ("if yes we gotta stop it"). State at the stop (home phase, at the 1M
checks the home survival was 0.00-0.28 throughout, gate 0.9): seeds 1 7.7M, 2 4.1M, 5 4.2M, 6 6.5M, 7 7.0M, 8 9.2M (the
Uzbekistan PC), 3 3.1M, 4 4.2M (the creator's PC). Every file is kept: the Uzbekistan PC's output copied to
`output_uz/` (38 files, 575,377,969 bytes, equal on both sides), the PC's in `output/`. Not analysed; no findings.
