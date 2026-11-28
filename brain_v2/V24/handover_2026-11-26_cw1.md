# Hand-over, 26 Nov 2026 ~20:50 EST (side session that took over ACL / Mind Lab)

- Email watch: CronCreate job 2d2f5101 (minutes 7 and 37), session-only: it dies with this session.
- BV1 re-run: All: PASS, gate.json identical except run time. Mind Lab 7fb0d95 (tag BV1-rerun-ok). Findings final.
- CW1 round 2 done: Mind Lab 679125f. The proposed final plan is the last section of body/CW1/questions_draft.md.
  It was emailed to the creator for sign-off (thread 1a21a9940e638b63). NOT frozen, nothing built.
- After the creator's yes: copy the proposed section to questions.md, tag CW1-frozen, then build the zero, physics,
  delayed-credit, audit and determinism checks. Pilot on brains 1-2, lands 930001-5. Then 4 arms x 16 seeds x 50
  lives on lands 920001-50. Oracle has RM_CS 1-11, Google has 12-16.
- Chrome: someone opened Gmail in one of this session's tabs (left alone). The council chats are GPT's main chat,
  Gemini b9b49c708cd92207, DeepSeek 05f376c4-..., and Grok c/541c11d1-0ece-4884-b022-425dc06a3c21.

- 2026-11-26 21:40 EST: CW1 DONE (Mind Lab tag CW1-done, f42dd67). The creator said yes to drafting CW2 (station) by email; NOT started (usage limit). Next: draft body/CW2/questions_draft.md, round-table, email for sign-off.

## Update 27 Nov 2026 ~04:35 EST (sleep mode: the creator said "ask council then go ahead")
- CW2 DONE (tag CW2-done): carry reflex +0.627 chains/life [+0.430,+0.843]; map +0.108 (small). Findings body/CW2/findings.md.
- Brain v2 roadmap adopted after council (brain_v2_roadmap_draft.md, revised section). Walker = DriveVIN (correction appended).
- V2-1 Revise: frozen (V21-frozen), checks 14/14; VMs done (7,200 lives, fetched to brain_v2/V21/output); this PC resumed
  (seeds 13-16) after an app restart. NEXT: when 192 files x 50 lives exist -> python analyse_v21.py, blind recompute by a
  fresh subagent (raw files + questions.md only), findings.md, tag V21-done, brain_v1_plan line, WORKLOG, email.
- V2-2 Goals: frozen (V22-frozen). NOT BUILT. Build plan: copy DriveVIN (workbench/W3/brains3.py) to a 6-channel + Wg
  variant; zero-init new weights; fine-tune loop = W3k's A2C (w3k._src train loop; brains3 DriveVIN.update) in CW2's world
  (body/CW2/cw2.py CW2World + Model.target_look for the goal layer); checkpoints every 100k; pilot seeds 1-2 for length.
- Email thread with the creator: 1a21a9940e638b63. Email watch cron 2d2f5101 (session-only).

## Update 27 Nov 2026 ~06:30 EST
- V2-1 DONE (tag V21-done): swap survival +0.625 [+0.580,+0.667], no loss; findings brain_v2/V21/findings.md; emailed.
- V2-2 Goals: built (v22.py), checks 22/22, length rule -> 1M (length_rule.md). Training 64 runs on Oracle (1-8 + pilots),
  Google (9-12), PC (13-16). Tests (v22_tests.py; 56 jobs per seed) auto-start on each machine after its training
  (VMs: run_tests_v22.sh; logs output/tests_<host>.log, "tests all finished"). PC: background loop.
  NEXT: fetch from VMs (output/test_*,unseen_*,ref_*,plain_*.jsonl + bp_output/*.json), python analyse_v22.py, blind
  recompute (fresh subagent), findings, tag V22-done, WORKLOG, email. Frozen analysis committed (9aded8a).

## Update 28 Nov 2026 (EST, early)
- V2-2 Goals DONE, NEGATIVE (tag V22-done; brain_v2/V22/findings.md): goal input unused; carry reflex stays; every
  adult fine-tune (with or without goal) lost a little on the Bob Profile (A5s ~-0.10, R2 ~-0.1). Emailed.
- NEXT (told the creator by email): draft V2-3 "keep learning for life WITH protection" (brain_v2/V23/questions_draft.md),
  council (GPT main chat, Gemini b9b49c708cd92207, DeepSeek 05f376c4...; Grok at its free limit), sign off under
  sleep-mode autonomy, build, run. Idea: same fine-tuning loop as V2-2 (v22.py, FT-NOGOAL style, goal layer empty),
  arms: FT-FREE (as V2-2's FT-NOGOAL), FT-PROTECT (EWC-style penalty toward RMS weights weighted by importance, or
  replay of parent/RMS states), FT-SLOW (lower lr), FROZEN; primary: Bob Profile no-loss + a new-world gain (CW2 chains).
- All machines idle. Email watch cron 2d2f5101 (session-only).

## Update 28 Nov 2026 (EST, ~02:30)
- V2-3 FROZEN (tag V23-frozen; brain_v2/V23/questions.md; council record roundtable_v23_2026-11-28.md). NOT BUILT.
  Build plan: copy V2-2's loop (brain_v2/V22/v22.py) into brain_v2/V23/v23.py WITHOUT hands/goal: plain W3r MeaningWorld
  (w3r.configure("RM", seed); W.World = w3r.MeaningWorld) with R3.regrowth()*2 for B (B2: + shelter moved to the farthest
  open cell); DriveVIN (w3k.load_npz RM_CS); arms FREE/SLOW (B.LR x0.1)/ANCHOR (EWC: Fisher = mean squared policy grads
  over 20 home lives; penalty lambda = 1/mean importance, added to the gradient in apply())/REHEARSE (one home life with
  learning after each B life; same B steps)/REPLAY (20k home transitions recorded before learning; mix 1 home segment
  per B segment). Pilot seeds 1-2 on lands 999001-020 decides B (FREE-FROZEN >= +0.08). Tests: B lands 997001-050,
  home W3r fresh 910001-050, Bob Profile via V22's v22_tests.py pattern (driveVIN from saved npz). Snapshots 250k/500k.

## V2-3 status, 27 Nov 2026 16:05 EST
- Built and checked (checks_v23 8/8); analyse_v23.py and pilot_decide.py committed before data.
- Amendment A1 (amendment.md, tag V23-amended, council 3/3): B = regrowth x1.25 (world "B250" in v23.py); B1 is a floor (scripted forager 0.0). pilot_decide.py is moot; the B1 pilot on Oracle (FREE seeds 1-2) is just reported.
- Main runs: run_arm.sh ARM SEED (train, B/H tests at final+snap250k+snap500k, 8 Bob Profile tests). Oracle jobs_oracle.txt (FROZEN B tests, REHEARSE 1-16, REPLAY 1-8, ANCHOR 9-16; -P 14; output/main_jobs.log), Google jobs_google.txt (REPLAY 9-16) plus jobs_frozen.txt (H FROZEN, BP RMS), PC jobs_pc.txt (FREE, SLOW, ANCHOR 1-8; -P 11, idle priority, MSYS_NO_PATHCONV=1 needed for cmd /c start /low).
- After all: gather outputs + bp_output + trainlogs to the PC, run analyse_v23.py, blind recompute, findings, tag V23-done, email.
- 27 Nov 18:15 EST: ANCHOR 7-8 moved from the PC to Oracle (jobs_oracle2.txt, main_jobs2.log); the PC skips them via output/skip_ANCHOR_{7,8} (run_arm.sh skip check). Gather ANCHOR 7-8 outputs from Oracle.
- 27 Nov 19:45 EST: BUG: run_arm.sh was overwritten at 18:15 while jobs ran; bash read garbage after training ("000: command not found"), so FREE 1-11 (PC) skipped tests and train_FREE_{1..11}.out were truncated (trainlogs + nets fine, 1M steps). Fix: jobs_pc_fix.txt (PC, -P 4) and Oracle wait_rehearse.sh for REHEARSE 1-14 (waits for trainlog, reruns run_arm.sh). Never overwrite a running bash script in place.
- 27 Nov 22:45 EST: SLOW 9-16 and ANCHOR 5-6 moved from the PC to Google (queue2.sh waits for the first Google queue, run_arm2.sh = the new runner under a new name, main_jobs2.log); PC skip markers set.

## 2026-11-28 09:20 EST: V2-3 DONE (NEGATIVE), tag V23-done, Mind Lab c2bcaa8 (+ recompute time fix), ACL WORKLOG line pushed
- No arm gained clearly in B250 by 1M (FREE +0.039 [-0.030, +0.113]); Bob Profile gate failed for every arm incl. SLOW (R2, A5s most); no protection beats SLOW; REPLAY collapsed 16/16 (naive replay of stale returns with on-policy A2C). At 500k FREE and SLOW were above 0 in B (secondary).
- Blind recompute (recompute_v23_blind.md, recompute/blind_v23.py) matches to 3 decimals.
- All three machines idle now; no background jobs left. Email to the creator is outbound only (no inbox watch); requests come by chat.
- Next study not chosen; options in findings.md (early stopping, corrected replay, larger walker, what R2/A5s measure). Needs the creator or a council.
