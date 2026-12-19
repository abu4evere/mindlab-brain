# V2-31 blind recompute: instructions for the checker

Recompute V2-31's key numbers yourself, from the frozen plan and the raw output files only, with your own code.

**Do not open:** `analyse_v231.py`, `analysis.json`, `findings_numbers.md`, any `findings*.md`, `roundtable*`,
`council*`, `checks*` files, other `recompute_*` files in any folder, WORKLOG files, git history. No network.

**You may open:** `questions.md` (the frozen plan), `amendment.md` (A1, A2), and the raw data:
- `output/test/{WATCH,SHAM,HARM}-{S,L}_{1..16}.json` (S = delay 14, L = 42);
- `output/retest/WARY-{S,L}_{1..16}.json` (= NOWATCH: V2-30d's WARY brains retested with the companion present);
- `output/adult/trainlog_*.json`, `output/repro/*.npz`, and `../V230d/output/adult/WARY-{S,L}_{1,2}.npz` (reuse check);
- `../V230d/output/adult/trainlog_WARY-*.json` (NOWATCH's pi).

Each test JSON has `lives` (50). Per-life fields include: `t` (living steps), `survived`, `bites_s`, `bites_p`, `meals`,
`poison_before_sick` (poison bites before Bob's own first sickness; all poison bites if never sick), `first_sick`,
`opp_s`/`took_s`, `opp_s0`/`took_s0`, `opp_sm`/`took_sm` (safe offered/taken when never eaten but seen eaten safely),
`opp_pw`/`took_pw`, `early_p`, `c_tastes`, `c_taste_p`, `c_cries`, `c_cries_before` (companion cries heard before Bob's
first sickness), `c_first_p`, `c_first_s`. Also `home_survival` per file.

Follow the plan's definitions: P1, P2 (per delay, WATCH - NOWATCH, paired by seed), exact one-sided sign-flip over all
2^16 patterns, Holm over the 4 tests at 0.05, the SHAM condition on P1, guards 1-3 with one-sided 95% bootstrap bounds
over seeds, the NOT TESTABLE gate, the verdict per delay for "avoid" and "trust"; the reuse check (repro brains equal
V2-30d's number for number). Also report per-arm means (P1, safe, survival, poison, meals per 1,000) and the gate share.

Data checks first: all files present; 50 lives each; same lands across arms; simple consistency (took <= opp; c_cries
<= c_taste_p; c_cries_before <= c_cries; tastes add up by kind).

Save your code as `recompute_v231_blind.py` and its printed output as `recompute_v231_blind_out.txt`; edit nothing else.
In your reply: what you opened and did not; the data checks; every number in a compact table; the verdicts; every
ambiguity in the plan and how you resolved it (both ways when you can).
