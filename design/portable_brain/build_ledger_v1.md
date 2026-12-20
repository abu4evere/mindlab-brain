# Build ledger, portable brain v1 (copied from the build workspace on 20 Dec 2026; every ruling the assistant made during the build, the review outcomes and the deferred minors)

# SDD ledger — plan: D:/mindlab-portable/design/portable_brain/plan_v1.md

Branch: portable-brain-v1 (worktree D:/mindlab-portable). Spec: design/portable_brain/design.md.

## Pre-flight scan
| pair / task | produces vs consumes | finding |
|---|---|---|
| T1 -> T2, T10, T11 | Obs, Body, check_obs, felt, Config | consistent |
| T3 -> T4, T5, T6, T10 | Linear, MLP, GRU (step/backward_through_time/clear_tape), Adam, n_params | consistent |
| T4 -> T5, T7, T10 | Adapter (inp, act_emb), Encoder.step, code_slow, update_slow, decoder | decoder target: see R2 |
| T5 -> T9, T10 | ActionModel.predict/learn/reliability | consistent |
| T6 -> T9, T10 | Value.v, td_update | consistent |
| T7 -> T9, T10 | LearningProgress.region/observe | T9 calls lp_bonus(region, a) but planner has no region: R1 |
| T8 -> T10 | Replay.add/sample | consistent |
| T9 -> T10 | plan(...) -> (action, calls) | R1 |
| T10 -> T11 | Agent, run_life | consistent |
| T1 self | tests vs code | consistent |
| T2 self | "done at step 210 from 0.3 at 1/300" | float accumulation: R3 |
| T3 self | gradchecks | consistent |
| T4 self | decoder output n_senses + n_needs | consistent with R2 |
| T5-T11 self | tests vs code | consistent |

## Rulings
- Ruling R1: `lp_bonus` passed to `plan` is `lp_bonus(a: int) -> float` for the current region (the agent closes over
  the region) — the planner never sees regions — cost if wrong: a signature change in T9/T10 only.
- Ruling R2: the decoder predicts the raw next senses and the need changes (output n_senses + n_needs, as the plan's
  MLP sizes say), not the adapted senses — a target that moves with the adapter could collapse; matches design §10's
  "no self-referential target" — cost if wrong: retarget one loss.
- Ruling R3: a life ends when hunger >= 1.0 - 1e-9 (float accumulation of 1/300); the test expects 210 steps — cost if
  wrong: one tolerance.

## Progress
Task 1: complete (commits 38e26d1..451af68, review clean; 2 cannot-verify notes are trivial: frozen dataclass and 1-size bodies, the latter pinned in Task 10)
Task 2: dispatched (base 451af68), implementer running in background
Task 2: review found 1 Important (n_buttons<2 crash in _role_counts); Ruling: ValueError for n_buttons < 2 + assert len(roles)==n_buttons — the mechanism needs a feeder and its switch — cost if wrong: none (default 5). Fix round 1 dispatched (FIX_BASE c28718f).
Task 2: fix round 1/5 (1 addressed, 0 open; commits c28718f..2d8f302)
Task 2: complete (commits 451af68..2d8f302, review clean after 1 fix round)
Task 2: minor (deferred): n_buttons >= 9 untested
Task 3: dispatched (base 2d8f302)
Task 3: implementer finished (commit 66ab55f; ran out at usage limit after committing and writing the report); review dispatched
Task 3: complete (commits 2d8f302..66ab55f, review clean)
Task 3: minor (deferred): add test_grads_accumulate_across_calls (Linear, GRU) — reviewer verified ad hoc
Task 4: dispatched (base 66ab55f)
Ruling R4: Encoder(n_senses, n_needs, cfg, rng) accepted — the decoder needs n_senses (R2) — cost if wrong: one signature
Task 4: implementer finished (commit ea03418; 22 tests); review dispatched (sonnet)
Task 4: notes for Task 10 — Encoder owns lazily built Adam optimizers (gru+decoder, one per adapter id); act_emb has no slow copy (code_slow uses the fast act_emb); adapter+encoder ~5,224 params at n_senses=16
Task 4: review — spec ❌ (gradcheck tolerance 1e-3 vs global < 1e-5), 2 Important, 3 Minor
Ruling R5: gradchecks use rel_err < 1e-5 as the plan says, with an absolute floor only for entries whose analytic and numeric gradients are both below 1e-8 (where central differences are pure noise) — the spec's < 1e-5 binds; a blanket 1e-3 would hide a 0.1% routing error — cost if wrong: a looser floor later
Ruling R6: split _learn_window into a pure gradient pass (fills grads, returns loss, no optimizer step) plus the Adam step, so the gradcheck runs on the shipped code — cost if wrong: one refactor
Ruling R7: the "few thousand learned numbers" test belongs to Task 10 (the whole agent's count); not required in Task 4 — cost if wrong: one test later
Task 4: minor (deferred): _sigmoid/_gru_cell duplicate nn.py's GRU equations (slow path can desync)
Task 4: minor (deferred): _adapter_opts keyed by id(adapter) never pruned (Task 10 body swaps)
Task 4: minor (deferred): no named assertion on decoder width n_senses + n_needs
Task 4: fix round 1 dispatched (FIX_BASE ea03418)
Task 4: fix round 1 implementer done (commit 30c0717; found+fixed a real bug: window gradient not divided by n_valid, ~15x oversized updates; EPS 1e-4; _auto_train test hook); scoped re-review dispatched (FIX_BASE ea03418)
Task 4: fix round 1/5 (3 addressed, 0 open — gradcheck 1e-5 on the shipped _window_grads; noise test; commits ea03418..30c0717)
Task 4: complete (commits 66ab55f..30c0717, review clean after 1 fix round)
Task 4: minor (deferred): EPS=1e-4 tuned to this window; retune if bptt/d_z/hidden change
Task 4: minor (deferred): _auto_train test hook on Encoder.step(); with False beyond bptt the window never clears (Agent must never pass it)
Task 4: minor (deferred): test_encoder.py docstring says "three extra", there are two
Task 5: dispatched (base 30c0717)
Ruling R8: ActionModel.learn takes the action index too — learn(z, a_emb, z_next_true, dneeds_true, a: int) -> float — the plan's learn has no index yet reliability(a) is per action; the index is only a table key — cost if wrong: one signature in T9/T10
Ruling R9: "squared error" = mean over the d_z + n_needs outputs of (pred - true)^2, before the update; reliability[a] starts at the first error seen for a, then r = 0.98 r + 0.02 err; an untried action returns the largest running error among tried actions (0.0 if none) — meaning-free and no more trusted than the worst tried — cost if wrong: one default
Task 5: implementer DONE (commit 73babe7; 28 tests); toy z scaled to U(-0.1,0.1); review dispatched
Task 5: review — 1 Important: test_learns_deterministic_map's 0.01 gate is met by an all-zero predictor (0.0033) at z~U(-0.1,0.1); trained 0.0023 is only 1.4x better; 2 Minor
Ruling R10: the plan's absolute 0.01 was written for unit-scale codes and is a plan defect once the toy's scale is free; the spec's intent is "learns what each action does". The test now uses scale-free contrasts on the same toy and 5,000 updates: trained error < 0.5 x an identical model trained with a_emb zeroed (action-blind control), and < 0.2 x the all-zero predictor. If the plan's full roll cannot meet that at hidden=32, report the measured numbers (a real capacity finding for the settings pilot), not a softer toy chosen to pass — cost if wrong: one test
Task 5: minor (deferred): reliability dict bounded only by n_actions (comment)
Task 5: minor (deferred): report verified threshold, not its meaning (process note)
Task 5: fix round 1 dispatched (FIX_BASE 73babe7)
Task 5: fix round 1/5 (finding confirmed, not met — test now honest but xfail: plain MLP ignores the action, trained/blind = 1.00 at both scales, 0.966 even at 100k updates; commits 73babe7..bc6b567)
Task 5: controller exploration (torch, scratchpad am_explore.py, not shipped; 5,000 Adam updates, held-out 500): MLP tr/blind 1.00 (scale 1) / 1.00 (0.1); multiplicative F=32 0.03 / 0.18, tr/zero 0.02 / 0.13; F=72 0.02 / 0.00. Cause: concatenated input + tanh has no z-times-action term, so it cannot learn effects that depend on both the situation and the action
Ruling R11 (load-bearing; the planner builds on it): the action model is multiplicative — out = W_o[(W_z z + b_z) * (W_a a_emb + b_a)] + W_s[z; a_emb] + b_o, F = cfg.hidden factors (~2,624 numbers) — the design (§2.3) fixes what it predicts, not its form; the plan's MLP cannot do the job the design gives it — cost if wrong: the model's form, one file
Task 5: fix round 2 dispatched (FIX_BASE bc6b567)
Task 5: fix round 2 implementer done (commit acd85f8; 29 tests; trained/blind 0.067, trained/zero 0.046; 2,624 numbers); scoped re-review dispatched over 73babe7..acd85f8 (both fix rounds)
Task 5: fix round 2/5 (2 addressed, 0 open — R10 contrasts pass at z~U(-1,1): trained/blind 0.067, trained/zero 0.046; R11 multiplicative model; commits bc6b567..acd85f8)
Task 5: complete (commits 30c0717..acd85f8, review clean after 2 fix rounds)
Task 5: minor (deferred): test_param_count pins 2624 at defaults; revisit if the settings pilot changes hidden/d_z/d_a
Task 6: dispatched (base acd85f8)
Ruling R12: Value.td_update returns the TD error delta = r + gamma*v(z_next) - v(z) computed before the update; loss 0.5*delta^2 with the target held fixed (semi-gradient); one Adam(cfg.lr) step per call; no terminal flag ever — cost if wrong: return value semantics in T10
Task 6: implementer DONE (commit 2dde5ae; 34 tests; reports v(A),v(B) within 3.6e-14 of targets); review dispatched
Task 6: complete (commits acd85f8..2dde5ae, review clean; exact convergence reproduced by the reviewer: deterministic 2-state loop, delta underflows to 0)
Task 6: minor (deferred): z_next shape-checked twice; z elements not finiteness-checked (encoder's job); one redundant loss_now() in gradcheck
Task 7: dispatched (base 2dde5ae)
Ruling R13 (Task 7 details): per (region, action), separately for model and baseline errors: fast and slow EMAs (rates cfg.lp_fast, cfg.lp_slow), both seeded with the first error seen (no fake progress at start); best_slow = lowest slow EMA seen; term = max(0, min(slow, best_slow) - fast) (no-relearning: falling back to an old level earns nothing once the slow EMA has settled there); raw = term_model - term_baseline; returned signal = max(0, raw) only if raw > 0 in >= 60% of the last cfg.lp_window observations of that (region, action), else 0. Prototypes: the first cfg.lp_protos codes seen fill the slots, then the nearest (Euclidean) moves 1% toward each code; region() is pure lookup + that online move — cost if wrong: the curiosity signal's exact form, one file
Task 7: implementer DONE (commits 8d4fe45, 3abf446; 42 tests); concerns: noise test measured after burn-in; uncontrollable test uses identical streams; review dispatched
Task 7: review — 3 Important: (1) noise earns sustained spurious credit in each new key's warm-up (33% of seeds > 1e-3 in the first 2,000 steps; the test hid it behind a burn-in); (2) uncontrollable test uses identical streams (passes by construction; realistic shared-trend + independent-noise case leaks up to 3.3e-3); (3) region() accepts NaN codes and corrupts prototypes; Minor: best_slow ordering unobservable (min identity) and the report overclaims its verification; no two-key independence test; lp_protos=0 unhelpful error
Task 7: controller exploration (scratchpad lp_explore2.py, 20 seeds, 20,000 steps): seeding with the first draw is the cause (a high first draw holds the slow EMA up for ~500 steps). Bias-corrected EMAs + a 2-standard-error floor on the controllable difference: noise (0.15) mean 0 and first-2000 0 on every seed; uncontrollable 0.03 max mean 2.3e-4; learnable peak median 0.053 (lower than 0.35, but noise is exactly 0); relearning second peak 0
Ruling R14 (replaces R13's seeding; R13's term/window/region otherwise stand): EMAs start at 0 and are bias-corrected (divide by 1-(1-rate)^n); per stream a local variance = bias-corrected slow-rate EMA of (err - fast_corrected)^2; credit uses raw - 2*se, se = sqrt((var_model + var_baseline) * lp_fast / (2 - lp_fast)) (the standard error of the difference of the two fast EMAs); the sustained window records (raw - 2*se > 0) and the signal is max(0, raw - 2*se) — a fixed 2-standard-error rule, not tuned to an outcome — cost if wrong: smaller curiosity peaks
Task 7: fix round 1 dispatched (FIX_BASE 3abf446)
Task 7: fix round 1 implementer done (commit 7fd3daa; 46 tests; noise 0, uncontrollable 2e-5, learnable peak 0.054, relearn ratio 0.039); scoped re-review dispatched
Task 7: fix round 1/5 (3 addressed + minors, 0 open — R14 bias-corrected EMAs + 2-se floor; noise exactly 0 on 40 seed-variants; commits 3abf446..7fd3daa)
Task 7: complete (commits 2dde5ae..7fd3daa, review clean after 1 fix round)
Task 7: minor (deferred): LearningProgress stores rng unused
Task 8: dispatched (base 7fd3daa)
Ruling R15 (Task 8): 'recent' = the last 500 adds (a deque); when full, evict the lowest-priority entry among the older ones, ties by the oldest (min-heap on (priority, insertion count)); sample(n): each draw independently picks 'old' with probability replay_old_share (from the agent's rng) — old = from the whole store, probability proportional to priority — else uniform from the recent 500; with replacement; [] when empty; priority must be finite and > 0 — cost if wrong: sampling detail
Task 8: implementer DONE after a usage-limit interruption (commit bb8dcef; 57 tests); review dispatched
Task 8: complete (commits 7fd3daa..bb8dcef, review clean)
Task 8: minor (deferred): sample rebuilds the priority array each call (O(replay_size)); return hints bare list; step-dict key "body" must match Task 10; untested defensive fallbacks (dead under this plan's Config)
Task 9: dispatched (base bb8dcef)
Ruling R16 (Task 9): per R1, lp_bonus(a) takes the action only and is added for the first action of a path only (imagined later regions are unknown); predicted needs n' = clip(n + dneeds, 0, 1); a path's score = sum_d gamma^d * reward_scale * (felt(n_d) - felt(n_{d+1})) + lp_bonus(a0) + gamma^D * v(z_D) (relief discounted like the value's TD return, a small reading of "sum of predicted relief"); beam search: depth 1 tries every action (if n_actions >= budget, an rng-chosen subset of size budget), keeps the best top_k nodes; each deeper level expands frontier nodes in descending score, one call per child, stopping at the budget; a first action's score = the best path score found from it; exact ties broken uniformly by rng — cost if wrong: planner scoring detail
Task 9: implementer DONE (commit 4ac7dfa; 65 tests); review dispatched
Ruling R17 (load-bearing, plan defect): the core cannot be shared across bodies as built (the decoder's width is n_senses+n_needs by R2, the GRU input takes n_needs raw need changes, the action model outputs n_needs). Controller-added Task 10a moves every body-sized piece to the per-body side: Adapter(n_senses, n_needs, n_actions) holds inp (n_senses+n_needs -> d_in, need changes enter like senses), act_emb and the decoder dec; Encoder(cfg, rng) holds only the GRU (d_in+d_a -> d_z) + slow copy, plus a pure peek(); ActionModel(cfg, rng) holds the shared z-prediction parts; a per-body NeedHead holds the need-prediction parts and that body's reliability table. Brief: task-10a-brief.md — cost if wrong: one refactor of Tasks 4-5's files
Ruling R18: Task 10's agent/loop semantics in task-10b-rulings.md (act encodes and plans; learn = peek z_after, model + baseline learn, LP, value with body reward + LP, replay add with h_prev for re-encoding, replay_batch updates through each step's own body bundle with body-only reward, update_slow; attach never resets h; learn=False learns nothing) — cost if wrong: integration details
Task 9: complete (commits bb8dcef..4ac7dfa, review clean)
Task 9: minor (deferred): redundant frontier re-sort; no clear error if budget or top_k < 1; no test at n_actions == budget
Task 10a: dispatched (base 4ac7dfa)
Task 10a: implementer DONE (commit 5512575; 69 tests; core 5,944 + per-body 1,253 at button sizes; contrast trained 0.0215 vs 0.0146 before); review dispatched
Task 10a: review — 1 Important: Encoder.slow["inp"] is one unkeyed slot, so a second adapter blends into (same width) or reseeds (different width) the first body's slow reference copy; untested; 2 Minor (_adapter_opts never pruned; three copies of the inp forward)
Ruling R19: the slow copy of inp is per-body state, so it lives on the Adapter (adapter.slow_inp, seeded as a copy of the fast inp at construction); Encoder.update_slow(adapter, rate) blends that adapter's slow_inp and the GRU's slow copy; code_slow reads adapter.slow_inp; the Encoder keeps no per-body slow state — cost if wrong: where one dict lives
Task 10a: minor (deferred): Encoder._adapter_opts keyed by id(adapter) never pruned (bounded by bodies attached; Agent keeps references); three near-duplicate inp forwards (Adapter.adapted, peek, code_slow)
Task 10a: fix round 1 dispatched (FIX_BASE 5512575)
Task 10a: fix round 1 implementer done (commit 5c23cfd; 72 tests); scoped re-review dispatched
Task 10a: fix round 1/5 (1 addressed, 0 open — slow_inp on the Adapter; commits 5512575..5c23cfd)
Task 10a: complete (commits 4ac7dfa..5c23cfd, review clean after 1 fix round)
Task 10: dispatched (base 5c23cfd), with task-10b-rulings.md (R18, updated for R19)
Ruling R20: one LearningProgress per body bundle (its constructor validates actions against that body's n_actions); Replay, Value, Encoder, both ActionModels shared — cost if wrong: curiosity state location
Task 10: implementer DONE (commit 7d41ed6; 80 tests; 9 ms/step learning, 1 ms not; core 9,337 + body 1,317); review dispatched
Task 10: review (opus) — 1 Important: a body with a different n_needs crashes or silently corrupts the first dneeds (prev_needs from the old body); the plan's test_second_body_keeps_core never acts on the new body; 8 Minor
Ruling R21: dneeds uses zeros when prev_needs is None or its shape differs (a size check only, like the first step of a life; tells nothing). Fix round also takes the cheap minors: learn() raises RuntimeError when learning is False; prev_needs stored as a copy; test_learn_false covers slow copies, LP prototypes, reliability tables and a non-learning life after a learning one; the import check also catches `from portable import worlds` and relative imports; a test pins the core's count (9,337 at defaults); a clear error when act() is called before attach()
Task 10: minor (deferred): public Encoder.flush_window() to replace private-field writes (and optionally train the partial window before a switch); per-body tables keep body objects alive (callers must reuse one body object per body — note for Task 11); the final obs of a life never enters h (docstring line); unreachable bundle-None branch should raise
Task 10: fix round 1 dispatched (FIX_BASE 7d41ed6)
Task 10: fix round 1 implementer done (commit 077a2f8; 84 tests); scoped re-review dispatched
Ruling R22: Task 11 details in task-11-rulings.md (harness only, no pilot data before the freeze; wrappers redraw permutations each reset; LP 'on the noise sense' measured as excess lp_mean vs plain since LP is per (region, action); pilot seeds 901-904, last-20% meals; life seed s*100003+k; one body object per arm; portable/output/ gitignored) — cost if wrong: harness details
Task 10: fix round 1/5 (1 Important + 6 minors addressed, 0 open — R21; commits 7d41ed6..077a2f8)
Task 10: complete (commits 5c23cfd..077a2f8, review clean after 1 fix round)
Task 10: minor (deferred): the switching test could assert replay changed body 1's head after the third leg
Task 11: dispatched (base 077a2f8), with task-11-rulings.md (R22)
Task 11: implementer DONE (commit 3b18768; 91 tests; one 3,000-step learning life 27.7 s); review dispatched
Task 11: complete (commits 077a2f8..3b18768, review clean)
Task 11: minor (deferred): pilot's lives=200 default should be a required argument; _mean_across_seeds silently truncates unequal block counts (add an assert); a missing type hint
All tasks complete; final whole-branch review next
Final review (opus): With fixes. C1 ButtonWorld hunger has no floor (internal hunger goes to -440; random and oracle both survive every life; meals not monotone in skill); C2 learning progress is exactly 0 in the assembled agent (0 of ~19,500 steps; baseline not truly action-blind via a_{t-1} in z; most learning before keys reach 20 entries; LP ~1000x smaller than planner score terms, no weight in Config); I1 noise gate vacuous when plain LP = 0; I2 scramble gate near-vacuous in ButtonWorld (layout re-dealt each land); I3 retention protects heads/value only, not encoder-adapter interface; I4 body identity trap undocumented; I5 untested study-critical behaviour; M1-M8; exploration: greedy planner never tried button 4 in two lives
Ruling R23 (final fix wave, one dispatch): fix C1 (floor + test), I1 (absolute LP both arms + plain_lp_positive flag), I4 (docstrings in Body and run_life), M5 (raise), the before-freeze deferred minors (pilot lives required; assert equal block counts; clear error for budget/top_k < 1), I5 tests (agent-level determinism incl. a body switch; z_after == next act's h; hunger floor; meals rise with skill in the fixed world: oracle > random) — code faults, no design change
Ruling R24: C2 (dead curiosity), the exploration gap, I2, I3, M1, M2 are design questions — recorded as design §13 build findings and put to the creator with options before the button-world study is drafted; they do not block merging the build — cost if wrong: the study waits on the creator's choice
Final fix wave done (commit b8f0699; 103 tests; oracle felt 3.6e-5 vs random 3.1e-3, both survive); scoped re-review dispatched
Final fix wave: re-review clean (all R23 findings addressed; commits 3b18768..b8f0699). Branch ready; merge needs the creator
