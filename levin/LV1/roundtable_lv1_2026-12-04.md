# LV1 round-table (4 Dec 2026). Opinions, not sign-off.
Same text to all four (`council_question_r1.txt`, `council_question_r2.txt`). GPT: a NEW chat (the creator's main ChatGPT
chat has reached its maximum length). Gemini, DeepSeek, Grok (Fast): new chats. Summaries in Claude's words, read from each page.

## Round 1
- **GPT:** run it, strengthen controls. BROKEN-MOVE a fair analogue; keep only cases where food stays reachable; match
  disturbed and sham; log repeated attempts, recovery time; keep an undisturbed baseline. NAIVE meaningful but structured:
  add NAIVE-NOPLAN (planning loop off) and NAIVE-SHUFFLED. Report even if SCRIPT beats BEST. Separate accidental success,
  inherited competence and active compensation. BEST > RAND on BROKEN-MOVE 80%; NAIVE > RAND somewhere 55%.
- **Gemini:** not quite an analogue (global actuator failure in a planner vs a local cell). Add a visible-wall control.
  NAIVE: any gain is inductive bias of the planner; use an equal-size MLP control. "Fatal flaw": a deterministic argmax
  policy would repeat the broken move forever (BEST > RAND < 5%). NAIVE > RAND 65% on simple tasks, < 10% on detours.
- **DeepSeek** (searched the web; cites critiques e.g. "Constraint, Not Ingression"): fair analogue; a stronger sham
  would be a relevant-but-not-current direction. NAIVE a weak probe; needs a no-structure control. Most worth reporting:
  the qualitative signature (tries the broken move, then temporarily moves away from food, then reaches it), absent in
  RAND. Risk: BEST's success may generalise childhood error-correction. BEST > RAND 65-75%; NAIVE > RAND 55-65%.
- **Grok:** decent analogue; sham right; NAIVE only weakly "before training": ablate the planning loop. Word results as
  consistency with predictions. BEST > RAND 85-90%; NAIVE > RAND 40-55%.

## Claude's checks (in the code) and round 2
(a) Test walks SAMPLE actions (v27.walk -> net.act(..., rng), greedy=False): Gemini's deterministic-loop flaw does not
apply; but the frozen planner keeps valuing the invisible broken direction, so BROKEN-MOVE tests whether the policy keeps
probability on alternatives (plus the staleness channel), not detection. (b) BLOCK already is the visible-wall control.
(c) The planner's rounds K = 30 is a module constant (brain_mv.K): K = 1 keeps weights and inputs (NOPLAN).
(d) No online model update at test.
- **GPT:** accept all; K = 1 preferred over an MLP ("single-step propagation", not "no planning"); BEST-NOPLAN is out of
  its training regime, NAIVE vs NAIVE-NOPLAN is cleaner; distance for the signature in the undamaged map; report over all
  eligible trials, not only successes; call it "temporary goal-distance increase followed by success". 85% / 65% /
  NAIVE > NAIVE-NOPLAN 70%. APPROVE.
- **Gemini:** accepts (a) and (b); K = 1 "cleaner than my MLP"; note BEST-NOPLAN's logit-scale shift; log the policy's
  probability on the broken direction at step 3 (sharp training vs robustness). 35% / 70% simple, 15% detours / 55%.
- **DeepSeek:** accepts (a) with exact wording; K = 1 fair for "planning loop", not "no planner architecture"; MLP
  optional secondary; K = 30 might even hurt on BROKEN-MOVE (pre-register that BEST-NOPLAN could beat BEST); report per
  seed whether the broken move was ever sampled, the signature among those, and the probability/entropy trace.
  60-70% / 55-70% / 50-55%.
- **Grok:** accepts all; K = 1 fair, MLP a later follow-up; 85-90% / 35-50% / 60-75%. Run it.

## What survived checking
Consensus to run with: NAIVE-NOPLAN and BEST-NOPLAN (K = 1); the signature measure over all eligible trials (distance
in the undamaged map); reachability filter, matched sham, undisturbed baseline; per-step log of the broken direction's
probability, attempts and recovery time; wording "behavioural recovery under a silent local failure", "competence from
structure we built / from training", never about the Platonic space. Gemini's fatal flaw withdrawn after the code fact.
