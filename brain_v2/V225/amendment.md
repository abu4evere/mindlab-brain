# V2-25 amendment (before any data)

A1 (14 December 2026, before the pilot). One fault in the frozen plan, found while building it, and the choices the
plan left open. Nothing in the questions, arms, gate, primary or secondaries changes.

**The fault: DARK's cost could never be paid.** Bob sees the 3 x 3 square around himself, and every cell he can step
into is inside that square, so it has always been seen already (`world3.write_view` marks the whole square at every
step, and the life starts with its first view). "Stepping into a never-seen cell costs energy" therefore never happens,
and DARK as written would be the home world. The plan's intent (the round-table: "the home lesson 'go to the unseen
and stale' becomes harmful") is kept by the nearest rule that can happen: **a step that brings never-seen ground into
view costs the energy** (walking into the dark). The curiosity reward comes from exactly those steps (it sums the
uncertainty of the square around the new place, where never-seen cells count 1), so the conflict with the home lesson
is the one the council asked for. The cost is still chosen from {4, 6, 10} by the frozen pilot rule. Check 5 shows the
cost is paid exactly on those steps and nowhere else.

**The cue, as frozen:** in DARK the perceived map's staleness channel reads 0 at never-seen cells (unseen channel still
1); the world's curiosity level, its reward, the reflexes and the true memory are unchanged (check 5).

**The codes (as frozen, with the details fixed now):**
- Inputs: the 45-number patch plus a constant 1 (46). DENSE reads the 46 directly; its start is BEST's own start in that
  form (W0 and Wp drawn exactly as MoveVIN draws them; the constant's weights are BEST's biases: 0 in W0, 2.0 in Wp; 0
  in Ws, Wf, Wc). Check 1: DENSE plans, learns and takes bump lessons exactly as BEST's MoveVIN (differences ≤ 1e-13).
- FLY: 1,800 units; each unit reads 6 distinct inputs drawn at random, with positive random weights normalised to sum
  to 1 (so every unit is a weighted mean of its inputs and no unit is large by construction, which would make hubs);
  the 45 largest units are active with **value 1** (binary, as the fly's tag; it also gives FLY and RANDOM-TOPK the same
  activation magnitudes, GPT's round-3 point), ties to the lower unit. The projection is drawn from
  `default_rng([20261225, seed, 3])`, the same for FLY, RANDOM-TOPK and FLY-FROZEN-SHARED of a seed.
- RANDOM-TOPK: 45 distinct units chosen by a 64-bit hash of the 46 inputs' exact bits and the seed's hash seed; value 1.
- Readouts: r(x) = sum_j lev_j W_j . code(x), p(x) = sigmoid(Wp . code(x)), no separate biases (all arms).
- Start of the sparse readouts: chosen so a fresh map (unseen and stale, 18 of 45 inputs at 1) gets the same spread of
  r and p as DENSE: W0 ~ N(0, 0.3 sqrt(18/45)), Wp ~ 2/45 + N(0, 0.1 sqrt(18/45)), Ws = Wf = Wc = 0.
- Bump lessons go through the code (DENSE: exactly the old rule, the constant taking bp's lesson).
- Plain SGD as Bob's (learning rate 0.01, gradient-norm clip 1.0, no momentum or weight decay): check 4 shows inactive
  units never move. In FLY-FROZEN-SHARED the frozen numbers (the planner's discount g, the hand's lb and bo, the
  critic's wv and bv) get zero gradient, so they neither move nor count in the clip's norm.

**The phases:**
- Home childhood: BEST's recipe exactly (V2-8: W3r's RM run, 4M steps, the parent until 2.4M, the replay, the snapshot
  tests, the kept copy CS), with the coded brain. The home brain is the kept copy (as BEST's). FLY-FROZEN-SHARED uses
  FLY's home brain.
- DARK: V2-15's adult loop (W3r's world with DARK on, the reflexes, bump lessons on, A2C on segments of 64, gamma 0.97,
  the drive reward D3), lands 83,000,000 + 1,000 seed + life (never used before), 1M steps, snapshots at 250k and 500k,
  the action generator `default_rng([20261225, seed, 7])`.
- Tests, learning off: W3r's own test lives (`w3i.test_all`: the test's generator, the reflexes on), home on Bob's fresh
  lands 910001-050, DARK on new fresh lands 930001-050 (never used before), 50 lives each; survival = alive at 3,000.
  Each arm's home brain is tested in both worlds (the "before"), and each DARK snapshot in both.
- Pilot: DENSE, pilot seeds 101-104 (never used again); the gate's numbers are the means over the 4 seeds.

**Compute:** the C++ planner (`fast/bobcore.cpp`: `bob_plan_feat`, `bob_backprop_feat`, `bob_code_maps`,
`bob_code_rows`; the value iteration and the shared backward pass moved into functions, Bob's own planner unchanged and
its check still passing). Every arm on the same engine; each run's machine recorded.

Checks before data: `checks_v225_<host>.log`, 6/6 on the PC.

A2 (15 December 2026, after the failed gate pilot, before any data at the new costs; the creator's decision: "yes ...
we can go ahead with your recommendation"). The pilot (`pilot_result.md`) found DARK nearly lethal at every frozen cost
(4, 6, 10): no behaviour survives, so nothing is learnable. **The cost set becomes {1, 2, 3}** (new pilot runs, the same
pilot seeds 101-104 and their home brains, already grown); **the rule is unchanged**: the largest cost at which DENSE
gains >= +0.30 DARK survival over its home brain, and the full study runs only if DENSE then also loses >= 0.25 home
survival. If no cost in {1, 2, 3} passes, the study returns to the creator again. Nothing else changes (the home
childhoods of every arm are reused as grown). `choose_cost.py` reads the costs from its argument (default the frozen
set); the decision uses {1, 2, 3}.
