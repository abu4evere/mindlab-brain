# Council Round 4 (`v23` Direction After `v22` in Bob, 30 Dec 2026)

Consulted via browser tabs:
- **Claude (`https://claude.ai/`)**: Still at login wall (`https://claude.ai/login`); skipped without attempting to log in.
- **DeepSeek (`https://chat.deepseek.com/a/chat/s/e0ec90ef-bb78-4cc1-9a64-995334312d62`)**: Full verbatim response below.
- **ChatGPT (`https://chatgpt.com/c/6b352f15-73a8-83ea-9a1b-0de5da5b2e4c`, model `6.2 Sol High`)**: Full verbatim response below.

---

## DeepSeek — Full Verbatim Response

Choose Option A. It is the only path that directly confronts the core failure of v22 (7.5% Oracle recovery) and can produce a genuinely original mechanism: "event-salience-gated active context disambiguation."
Option B (shared trunk + reversible codes) is an engineering compression problem; even if successful, its novelty overlaps heavily with existing adapter/LoRA/MoE routing work. Option C's "completely different" direction lacks a clear anchor in your existing diagnostics. Option A targets the exact pathology you have already measured: 93.4% of routing updates occur on empty walking steps with zero information, and scouts hijack 68% of returning bites. This is not a tuning issue—it is an information-theoretic mismatch between when the agent updates context beliefs and when the environment actually provides evidence.

1. Why Option A has the highest chance of being genuinely original and publishable
The core claim of Option A is not "we added gating and probing." It is: in hidden non-stationary RL, the bottleneck for recurring context identification is not capacity or forgetting, but the temporal misalignment between belief updates and evidence arrival; fixing this requires (i) domain-agnostic event-salience gating and (ii) active disambiguation when stored experts disagree.
Why this beats prior work:
Hot Stove effect literature (Denrell & March) explains why agents avoid uncertain alternatives after negative outcomes, but does not provide a computational mechanism for actively breaking the avoidance trap in recurring non-stationary settings. Your active probing directly addresses this.
Active inference / epistemic exploration work (e.g., ICAPS 2024 non-stationary planning) uses epistemic uncertainty for exploration, but typically assumes the agent can detect when dynamics changed. Your v22 data shows the agent cannot—93.4% of updates fire on uninformative steps. Event-salience gating is the missing front-end.
Continual learning with changepoint detection (e.g., BOCD + saliency traces) detects shifts on observation streams, not on outcome-salient transitions in RL. Your gating is domain-agnostic (no hand-coded w.ate >= 0) and grounded in the agent's own predictive surprise.
The combination—salience-gated context inference + disagreement-driven active probing—is not a standard recipe in either continual learning or RL exploration. It is a specific, falsifiable hypothesis about when to update and what to do when uncertain.

2. The single hardest scientific flaw that could kill its novelty
The "Hot Stove" trap may be self-inflicted by the agent's own policy, not by the context bank.
If Bob avoids food X after one bad bite, then the bank never receives evidence about X's current status. Active probing is supposed to fix this—but if the probing policy is itself learned or heuristic, you risk circularity: the agent probes only when the bank is uncertain, but the bank is uncertain because the agent avoided the food. A critic will say: "You didn't solve hidden drift; you just added an exploration bonus that any epsilon-greedy or count-based method would also benefit from."
How to beat it:
The probing trigger must be expert disagreement, not generic uncertainty. If all stored experts predict the same dneeds for eating X, the bank is confident—even if that confidence is wrong due to avoidance. Disagreement only fires when the bank contains conflicting stored worlds (e.g., one expert says X-good, another says X-bad). This is a specific, measurable signal that distinguishes your mechanism from generic exploration.
Include a count-based exploration baseline (e.g., UCB over food-action pairs) with matched exploration budget. If active probing beats count-based exploration on hidden flips but ties on visual-cue flips, the disagreement signal is doing the work, not exploration per se.

3. Minimal killer experiment (v23) with falsification controls
World/benchmark: TwoHouses hidden_two and FourFoodsHidden hidden_four, 32 seeds (same as v22), 20k steps, strictly causal prequential logging. Add one new diagnostic: log trigger precision/recall against true flip steps (privileged analysis only, not available to agent).
Rivals (paired seeds, matched compute):
- `bank_v22` (current baseline)
- `salience_gated_only` (Option A gating, no active probing)
- `salience_gated_plus_probing` (full Option A)
- `count_based_exploration` (UCB over food actions, matched exploration budget to probing)
- `oracle_trigger` (fires at true flip step, privileged ceiling)
- `no_trigger_bank` (capacity control, from v22)

Pre-registered pass/fail lines:
- Line A (gating alone must fix the empty-step pathology): `salience_gated_only` reduces routing updates on empty walking steps from 93.4% to <20% (measured on practice seeds 800–802), and trigger precision against true flips rises from 0.12–0.14 to >0.40. If this fails, gating is not domain-agnostic enough—stop and diagnose before probing.
- Line B (probing must beat count-based exploration on hidden flips): `salience_gated_plus_probing` beats `count_based_exploration` on `evalB | hidden_two back_20` Oracle recovery by >= +15 percentage points (CLEAR on 32 seeds; v22 baseline is 7.5%). If it ties, the probing is just exploration—not disagreement-driven disambiguation.
- Line C (probing must not regress on visual-cue arm): `salience_gated_plus_probing` does not lose to `salience_gated_only` on the visual-cue control world (where walls differ, drift is easy). If probing hurts easy-drift performance, it is firing too often or on wrong signals.
- Line D (oracle gap must shrink): `salience_gated_plus_probing` closes >= 50% of the gap between `bank_v22` and `oracle_trigger` on `back_20` recovery in `hidden_two`. If the gap remains >50%, the problem is not gating or probing—it is that the bank's stored experts are too degraded to disambiguate, and Option B (shared trunk) becomes the next round's priority.
Kill condition: If Line A fails (gating does not isolate food-bite steps), the "event-salience" premise is dead—do not proceed to probing. If Line B fails (probing ≈ count-based exploration), the "active disambiguation" claim is dead—you have an exploration bonus, not a novel mechanism. If Line C fails (probing hurts easy drift), the probing policy is mis-specified—diagnose before scaling.
One additional diagnostic that will make or break the write-up: log expert disagreement at true flip steps vs. at random steps. If disagreement is significantly higher at flip steps, you have direct evidence that the bank knows something changed even when the trigger fires late. If disagreement is flat, the bank's experts are not encoding the recurring worlds—and no amount of gating or probing will help.

---

## ChatGPT (`6.2 Sol High`) — Full Verbatim Response

1. My vote: A, but fundamentally redesigned
Call it Decision-Relevant Active Recall (DRAR).
Do not gate memory retrieval on surprise. Gate it on whether resolving uncertainty between remembered worlds would improve Bob's decisions.
There are three fundamentally different experiences:
- Surprising but uninformative: All experts are equally wrong.
- Informative but useless: Experts disagree, but knowing which is right would not change Bob's best action.
- Informative and useful: Identifying the correct expert changes which action Bob should take.
Bob should actively seek the third.
Option B mainly attacks parameter efficiency. Your v22 results reveal a deeper problem: Bob possesses useful memories but cannot reliably determine when to trust them.

2. The hardest scientific flaw: novelty
Active context identification already exists in active inference. Decision-weighted information gathering also dates back to classical Bayesian reinforcement learning.
Therefore, neither disagreement-based probing nor decision-relevant probing alone is an original invention.
Your potentially publishable contribution is demonstrating that autonomous memory recovery under recurring hidden drift fundamentally fails when ordinary experience provides abundant irrelevant evidence, and that decision-relevant probing systematically closes this gap.
That is a hypothesis worth testing, not yet a novelty claim.

3. The v23 killer experiment
- World: Hidden FourFoods, with two independently controlled factors: changing food rules affecting survival, and irrelevant sensory changes producing high surprise. Test both sparse and abundant irrelevant observations. Use 48 fresh paired seeds, with no context labels or switch signals.
- Controls: v22 unchanged, corrected Bayesian likelihood routing without probing, random probing, standard mutual-information probing, and DRAR. Give the four new variants identical previously learned context banks, computation budgets, and promotion rules. Include a context oracle as the upper bound. Calculate probing value entirely through Bob's learned models and existing bodily needs.
- Pass/fail: DRAR must outperform standard information-gain probing and random probing on returning-world bite balance within the first 200 steps, with paired 95% confidence intervals excluding zero, close at least 30% of the oracle gap relative to corrected no-probe routing, and not reduce survival by more than five percentage points. Include deaths in the evaluation rather than selecting survivors. These thresholds must be locked before running.
Kill the idea if corrected Bayesian routing alone closes the gap, or ordinary information-gain probing performs equally well.
The question worth building v23 around is:
Can a mind learn not merely what it has forgotten, but what it is worth finding out again?
That is scientifically more interesting than simply giving Bob better memory.
