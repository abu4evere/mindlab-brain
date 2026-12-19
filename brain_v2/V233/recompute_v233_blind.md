# V2-33 blind recompute (19 Dec 2026)

By a fresh subagent with its own code, following `recompute_prompt.md` (the frozen plan, the amendments and the raw
files only); its report was returned as text and is saved here in substance. Code `recompute_v233_blind.py`, printed
output `recompute_v233_blind_out.txt` (unchanged).

## Opened / not opened
Opened: `recompute_prompt.md`, `questions.md`, `amendment.md`, the 144 test files. Not opened: `analyse_v233.py`,
`analysis.json`, `findings_numbers.md`, findings, roundtable, council, checks, `check_v233.py`, `eye_ref.py`,
`v233.py`, the pilot, other recomputes, the worklog, git. No network.

## Data checks: all pass
144/144 files, 50 fresh + 50 test lives each, the same lands in the same order in every file, `survived` in {0, 1},
names and seeds match the file names; the `eye` field right in every arm.

## Numbers (fresh lands, kept copies; all match the frozen analysis)
| | mean | 95% interval |
|---|---|---|
| **EYE (primary)** | **0.855** | **[0.814, 0.895] -> ADOPTED** |
| EYE - OLD | -0.125 | [-0.165, -0.086] |
| EYE - EYENEAR | -0.032 | [-0.085, 0.019] |
| EYECLEAR - EYE | 0.094 | [0.057, 0.134] |
| EYE - EYE_BLIND | 0.855 | [0.814, 0.895] |
| OLD - OLD_BLIND | 0.980 | [0.969, 0.990] |

Map checks (cells seen / right / ghost food): EYE 211.587 / 210.110 / 0.109; EYENEAR 210.864 / 208.788 / 0.123;
EYECLEAR 215.442 / 214.334 / 0.074; OLD 220.916 / 219.530 / 0.118; EYE_BLIND 18.469 / 18.449 / 0.000.

## The checker's notes
1. The adoption is close to the line (lower bound 0.014 above 0.80); generators 1-50 gave lower bounds 0.811-0.814, so
   the verdict holds under any generator tried, and also under the earlier 5th-percentile bound. The index matrix
   matches only with brains ordered by seed (the plan does not say the order; both analyses used seed order).
2. A4 (not named in the prompt) agrees with the machines recorded in the files.
3. EYENEAR's map knowledge is almost the same as EYE's; "what seeing farther adds" is not shown.
4. EYECLEAR beats EYE (+0.094): the fog costs survival.
5. Both blind arms 0.000: sight is essential; the parent and reflexes alone do not carry Bob.

**Verdict: the recompute matches the frozen analysis on every number; V2-33's findings are final.**
