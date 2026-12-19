# V2-34 blind recompute (19 Dec 2026)

By a fresh subagent with its own code, following `recompute_prompt.md` (the frozen plan, the amendments and the raw
files only); its report was returned as text and is saved here in substance. Code `recompute_v234_blind.py`, printed
output `recompute_v234_blind_out.txt` (from its second run: the first crashed in a diagnostic line, which it fixed).

## Opened / not opened
Opened: `recompute_prompt.md`, `questions.md`, `amendment.md`, the 304 test files. Not opened: `analyse_v234.py`,
`analysis.json`, `findings_numbers.md`, findings, roundtable, council, checks, `check_v234.py`, `v234.py`, the pilot,
other recomputes, the worklog, git. No network.

## Data checks: all pass
304/304 files, 50 fresh + 50 test lives each, the same lands in the same order everywhere, `survived` in {0, 1},
names and seeds match; `shuffle` true only in CLEAN_SHUF_CS; bodies as planned; machines 228 / 38 / 38.

## Numbers (fresh lands, kept copies; all match the frozen analysis)
| | mean | 95% interval |
|---|---|---|
| **CLEAN (primary)** | **0.768** | **[0.715, 0.821] -> WEAKER BUT USED** |
| CLEAN - RANDOM | 0.768 | [0.715, 0.821] |
| CLEAN - CLEAN_SHUF | 0.768 | [0.715, 0.821] |
| CLEAN - EYE | -0.073 | [-0.142, -0.008] |
| CLEAN - OLD | -0.210 | [-0.261, -0.158] |
| NOREFLEX - CLEAN | -0.225 | [-0.334, -0.119] |
| NOPARENT - CLEAN | 0.202 | [0.149, 0.256] |
| interaction | 0.059 | [-0.075, 0.188] |
| BOTH - EYE | -0.036 | [-0.104, 0.024] |
| BOTH-HARD - EYE | -0.040 | [-0.111, 0.020] |
| BOTH - BOTH-HARD | 0.004 | [-0.087, 0.086] |
| CLEAN - CLEAN-HARD | -0.051 | [-0.117, 0.023] |

Never reached the shelter / cells seen: CLEAN 0.214 / 200.689; EYE 0.009 / 210.494; BOTH 0.020 / 207.666; NOPARENT
0.013 / 211.178; NOREFLEX 0.306 / 190.429.

## The checker's notes
1. RANDOM and CLEAN_SHUF are 0 in every brain (so the checks' intervals equal the primary's): eating on contact plus
   wandering is far from enough.
2. The parent hurts (NOREFLEX - CLEAN -0.225), not only helps less than the reflexes.
3. The nursery shows no benefit.
4. "CLEAN-shuffled" in the plan = CLEAN_SHUF_CS in the files.

**Verdict: the recompute matches the frozen analysis on every number; V2-34's findings are final.**
