# V2-15 findings: the tomorrow test (11 Dec 2026)

**Plan:** `questions.md` (frozen 10 Dec 2026, tag V215-frozen, the creator's "ok go ahead"), round-table
`roundtable_v215_2026-12-10.md`, checks `checks_v215.log` (8/8 on the laptop; 6/6 quick on Oracle and Google, identical),
frozen analysis `analyse_v215.py` (committed before data). Feasibility pilot (`output/pilot/pilot.md`): the frozen rule
chose a winter of **L = 165** steps (O-FILL past both winters 0.92, O-FED 0.10, FROZEN 0.04). Runs: Oracle 72 jobs,
Google 24, 0 failures. Numbers: `output/analysis.md`; **blind recompute identical** (`recompute_v215_blind.md`).

## Answer: no. Bob did not learn to fill up before a warned winter.

| arm (world W; 16 seeds x 50 lives) | energy at winter onset | alive past the last winter |
|---|---|---|
| FROZEN (BEST, no learning) | 154.1 | 0.049 |
| RULE (FROZEN + a written "walk to food while warned") | 180.0 | 0.474 |
| FREE (adult learning, discount 0.97) | 165.1 | 0.092 |
| LONG (adult learning, discount 0.995) | 148.1 | 0.010 |

1. **LONG, the study's primary, fails all three primaries, each the wrong way:** fill-up -5.7 [-9.0, -2.3];
   season signature vs LONG-U -0.056 [-0.075, -0.038]; alive past the last winter -0.039 [-0.061, -0.018]. Its fill-up
   fell early (-12.4 at 250k) and was still climbing back at 1M (1M - 750k +2.8 [+1.1, +4.4]), so by the frozen rule
   LONG's NO reads **inconclusive**, not "cannot". A longer discount first unsettled the adult brain.
2. **FREE eats more, but not because of the warning.** Fill-up +11.2 [+8.2, +14.3] (16 of 16 seeds; the lower end misses
   the frozen +10) and a small survival gain (+0.044 [+0.017, +0.068]). But the season signature is no different from
   the world where the warning means nothing (-0.005 [-0.022, +0.013]), and the probes match: after a warning with no
   winter +11.5, before a winter with no warning +11.4 (difference +0.1). **A general habit of eating more, not
   anticipation** (E13R's lesson in ACL: what spread was "forage while stocked", not winter preparation).
3. **The body can do it.** RULE fills up +26.1 [+23.2, +29.0] and survives the winters ten times as often (+0.425
   [+0.379, +0.474]). The limit is the brain, not the body or the world. The season weights stayed small (|Wa| about 0.08 to
   0.11 in every arm, U arms included): the sense was barely used.
4. **Old skills were lost (the no-loss gate fails for both):** FREE home -0.055 [-0.077, -0.032], reflexes-off survival
   (A5s) -0.139 [-0.174, -0.105]; LONG home -0.017, A5s -0.070. Detours (R2) unchanged (1.0 everywhere). Unlike V2-9
   (hungry world, no loss), learning in a world with lean seasons cost home skills.
5. Predictions: FREE fills up 25% (no by the threshold, though it ate more); LONG fills up 40% (no); LONG's full YES 20% (no);
   RULE 85% (yes); no home loss FREE 75% (no), LONG 55% (no).

## What it means
- Bob's learning finds what pays now or soon. A cue whose payoff comes 165-365 steps later does not get through, and a
  longer discount alone made things worse, not better (V2-7's 25-step reach, V2-5's goals beyond the horizon, again).
- The pattern matches ACL's people: they too learned "eat/forage more while it is good" and never prepared for winter.
  The wall is in how the mind assigns credit over time, not in the world's laws.
- Candidates for the creator and the council (nothing chosen): a memory that links a bad winter back to what came
  before it (episodic credit, "last winter's hunger teaches this autumn"); learning the warning's meaning by prediction
  (what the season sense foretells about food), separately from reward; or a longer horizon introduced gently (a
  schedule, not a jump), given LONG's early collapse and late recovery.

## Limits
One body, one world family, 1M steps; LONG may improve with more steps (inconclusive by the curve rule); the oracles
see the true food, so their bar is generous; FROZEN and RULE share BEST's seeds.
