# Council Round 5 (`v24` Direction After `v23` in Bob, 31 Dec 2026)

Consulted via browser tabs:
- **Claude (`https://claude.ai/`)**: Still at login wall (`https://claude.ai/login`); skipped without attempting to log in.
- **DeepSeek (`https://chat.deepseek.com/a/chat/s/e0ec90ef-bb78-4cc1-9a64-995334312d62`)**: Full verbatim response below.
- **ChatGPT (`https://chatgpt.com/c/6b352f15-73a8-83ea-9a1b-0de5da5b2e4c`, model `6.2 Sol High`)**: Full verbatim response below.

---

## DeepSeek — Full Verbatim Response

1. Attack the 4-world survival collapse first — but do it inside a unified v24 mechanism, not as a separate diagnostic round. Do NOT pivot to Option B.
Why not Option B: you have a live, unexplained, large effect (survival collapse in 4-food worlds while back_20 skyrockets) sitting directly on top of your biggest win (79% chasm closure). Pivoting to shared-trunk compression now would abandon the one genuinely novel signal you have and spend a round on an engineering refactor whose novelty is weak. The survival collapse is not a footnote — it is the scientific content. back_20 measures returning-world recovery; survival measures new-world adaptation. Your v23 mechanism is now excellent at the former and worse than baseline at the latter. That asymmetry is the paper.

2. The paper-worthy claim emerging right now (brutally honest):
The honest claim is not "DRAR probing works." Lines 2 and 3 failed, DRAR ties count_explore/gated_no_probe within CI, and it burns 100–800 probes. The claim is:
In hidden non-stationary RL, the dominant failure mode of context-bank continual learning is temporal misalignment between belief updates and evidence arrival (93% of updates on zero-information steps). Domain-agnostic outcome-salience gating alone — no probing, no task labels — closes ~79% of the returning-world recovery gap and +19 to +72 back_20 points across all worlds. But the same gating that protects returning worlds starves new-world learning: zero-contamination freezing + bank-priority thresholds prevent brand-new contexts from ever being learned, collapsing survival in 4-world games.
That is a real, falsifiable, broadly useful finding — it is a trade-off law between returning-world protection and new-world plasticity, mediated by gating. It is more publishable than "we added active probing," because it explains why continual-RL agents fail under hidden drift in a way that generalizes beyond Bob. DRAR becomes a supporting result ("probing helps modestly and cheaply, 2.8× fewer probes than info-gain, but is not the main lever") — which is honest and still useful.
If you want a mechanism claim on top, it is: salience gating is a plasticity–stability dial, and the correct v24 move is to make it asymmetric — gate off during evidence-poor steps (protects old worlds) but gate on aggressively when a brand-new context is detected (restores new-world survival). That is genuinely novel: existing gating/changepoint methods use one threshold; you are proposing a state-dependent gate keyed on whether the bank has a matching expert at all.

3. The single cleanest v24 experiment + falsification controls:
Mechanism (v24 candidate): "Asymmetric Salience Gate" (ASG). Keep v23's outcome-salience gating for updating existing experts. Add one domain-agnostic signal: bank-coverage — the max predictive likelihood of any stored expert on the current salient event. When coverage is low (no expert predicts the outcome well), open the gate fully (allow new-expert promotion, disable zero-contamination freeze, lower pi_bank_total priority) for a bounded window; when coverage is high, keep v23's strict gate. No hand-coded food/ate logic — coverage is computed from the same prequential LL you already log. This directly tests the hypothesis in Finding 2: the collapse is caused by the freeze + pi_bank_total >= 0.40 starving new contexts, not by salience gating discarding spatial steps.
Worlds/benchmark: hidden_two, hidden_four, distractor_four, visual_two (visual-cue control), 32 fresh seeds, 20k steps, same strictly causal prequential logging. Add one diagnostic: per-phase expert-promotion count and coverage at promotion time — this is the direct readout of whether ASG opens the gate when it should.
Rivals (paired seeds, matched compute):
- `bank_v22` (old baseline)
- `gated_no_probe` (v23 winner — the thing to beat)
- `asg_no_probe` (ASG, no probing)
- `asg_plus_drar` (ASG + v23's DRAR probe)
- `oracle` (privileged ceiling)
- `count_explore` (exploration control, from v23)
Pre-registered pass/fail lines (CLEAR = 32 seeds, both nets, 2,000-step stretch consistency, same standard as Lines 1/4):
- Line A (cure the collapse): `asg_no_probe` restores survival in `hidden_four` and `distractor_four` to >= `bank_v22` levels (>= 25.8% and >= 20.8%) while not losing the v23 `back_20` gains (>= +15 over `bank_v22` in both 4-world games). If survival does not recover, the freeze/threshold hypothesis is wrong — diagnose before adding anything.
- Line B (coverage signal is doing the work): `asg_no_probe` opens the gate (promotes new experts) significantly more often in the first 500 steps of a brand-new phase than in returning phases (pre-register a ratio, e.g. >= 3×). If promotions are flat across phases, the coverage signal is not detecting novelty and ASG is just v23 with extra steps.
- Line C (no regression on 2-world / visual): `asg_no_probe` does not lose to `gated_no_probe` on `hidden_two` or `visual_two` `back_20` (within CI). This protects the v23 win.
- Line D (probing still marginal — honest check): `asg_plus_drar` beats `asg_no_probe` on `hidden_four` `back_20` by >= +5 CLEAR (or explicitly fails and you report DRAR as marginal). Do not let DRAR ride on ASG's coattails — if D fails, DRAR is a footnote.
Kill conditions: If Line A fails (survival doesn't recover), the "plasticity starvation" hypothesis is dead — the collapse is elsewhere (likely `salient_event` discarding food-approach steps), and v25 goes to diagnosing the gate's feature content, not its threshold. If Line B fails (flat promotions), the coverage signal is not a novelty detector — do not ship ASG; revert to v23 and publish the trade-off law alone. If Line C fails (ASG hurts 2-world), the asymmetric gate is too aggressive — the paper becomes the trade-off law + v23 gating, and Option B becomes v25.
One diagnostic that will decide the write-up: log survival vs. phase index and `n20` (new-world first-20-step score) per phase for `bank_v22`, `gated_no_probe`, and `asg_no_probe`. Your own v23 data already shows `distractor_four n20 -6.80 vs bank_v22 -2.08` — if ASG fixes `n20` specifically (the early new-world window) while leaving `b20/b200` intact, you have a clean, mechanistic, paper-ready story: salience gating protects returning worlds at the cost of new-world warm-start, and coverage-keyed asymmetric gating recovers the warm-start without giving back the protection. That is the claim. Everything else in v24 is supporting evidence.

---

## ChatGPT (`6.2 Sol High`) — Full Verbatim Response

1. My vote: Cure the survival collapse first
Do not pivot to parameter sharing. Pause DRAR.
Your strongest hypothesis for v24 should be Decoupled Inference and Plasticity: the experiences useful for identifying a remembered world are not necessarily the experiences useful for learning how to live in it.
Separate two processes:
- Context inference: Update beliefs using informative experiences.
- Learning: Allow a permanently plastic scout to learn from every experience, regardless of confidence in remembered contexts.
Keep stored experts protected from contamination. Never let confidence in old knowledge prevent acquisition of new knowledge.

2. What is actually publishable right now?
Your strongest supported finding is:
Under recurring hidden environmental changes, context inference driven by ordinary, non-diagnostic experience can obstruct the retrieval of preserved knowledge. Selective routing substantially improves autonomous recovery, but may introduce a stability–plasticity trade-off.
What you have not established:
- That DRAR outperforms conventional exploration.
- That salience gating alone caused the improvement, independently of contamination prevention.
- That your method improves general survival.
- That the mechanism itself is novel.
The survival collapse is not an embarrassing side result. It could become the most scientifically interesting finding.

3. The v24 killer experiment
Run a 2×2 factorial experiment, with identical corrected context routing and no active probing:
| Variant | Scout learning | Training experiences |
|---|---|---|
| A | Confidence-gated | Salient only |
| B | Always enabled | Salient only |
| C | Confidence-gated | All transitions |
| D (v24) | Always enabled | All transitions |

Testing: HiddenTwo, HiddenFour and DistractorFour, 48 fresh paired seeds. Include v22, v23 gated-no-probe and the oracle. Match parameters, optimizer-update budgets and planning computation. Verify independently which learning restriction actually exists in v23 before implementing the factorial controls.
Pre-registered pass: D must clearly improve survival over v23 in both four-world environments at 99% confidence, recover survival to within two percentage points of v22, improve new-world performance, and preserve returning-world b20 within a five-point noninferiority margin. Include deaths rather than conditioning performance on survivors.
Falsification: If unrestricted scout learning fails to recover survival, reject the plasticity-starvation hypothesis. If B or C matches D, reject the claim that both changes are necessary.
The deeper question for v24:
Can an autonomous mind protect what it knows without sacrificing its ability to learn what it does not?
Solve that before making its brain smaller.
