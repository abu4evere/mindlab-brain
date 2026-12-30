# Council Round 2 for `v19` (30 Dec 2026)

**Each model's reply below is an opinion, not sign-off.**

## Question asked (30 Dec 2026; New Chat in each tab)
> We are running v18 -> v19 of our continual learning / recurring concept drift research on small online neural nets (256-128-10 Adam, no task labels, strictly causal prequential predictive log-likelihood).
>
> v18 RESULTS (double-counted, 8 nets each):
> Our Sticky-HMM Bayesian Context Bank ("bank": K<=7 independent small nets, sleeping nets+Adam 100% frozen, CTX_BUF=200 FIFO per context, plus 1 permanent fast scout with scout_win=20 on CIFAR / 400 on INSECTS) broke open the returning-world problem:
> - CIFAR returning worlds (10-100 steps back / 10-30 steps back):
>   * named turned: bank 76.70 / 76.62 vs long 70.26 / 55.83 (+6.44 / +20.8!) vs swapfair 70.18
>   * named many: bank 75.28 / 74.13 vs long 64.69 / 42.85 (+10.59 / +31.3!) vs swapfair 62.90
>   * self many: bank 56.40 / 55.85 vs long 42.88 / 33.54 (+13.52 / +22.3!) vs swapfair 43.33
>   * blind many: bank 48.25 / 48.19 vs long 36.18 / 29.81 (+12.07 / +18.4!) vs swapfair 36.95
> - Whole run: bank CLEARLY beat long in ALL 6 CIFAR cells (+0.49 to +3.64) and beat swapfair on many (+0.71 to +1.79), ~2x faster than long on CIFAR and 9.8x faster on INSECTS (95.6s vs 933.6s).
> - Frozen-trunk rank-8 LoRA matched bank on named (-0.35/-0.61) but lost -1.1 to -2.2 on self/blind (frozen trunk hurt poor features); heads-only failed practice.
>
> EXACT TWO REMAINING FAILURE MODES (why v18 missed our strict all-metrics lines):
> 1. BRAND-NEW WORLDS ON CIFAR ("new" 10-100 steps):
>    - bank (56.15 turned / 53.93 many on named) matched recent_plain (57.02 / 53.19) which takes 1 Adam step/tick, BUT trailed recent_best (64.15 / 60.64) by -8.0 / -6.7 on named.
>    - Diagnostic logs showed WHY: recent_best takes 300 extra gradient steps on its 20-moment window at a detected change (jumping named from 44.4% -> 64.8% in one tick!), while crashing on blind (31.6% -> 17.4% from overfitting 10 noisy moments). Meanwhile our scout only took 1 Adam step/tick at lr=1e-3 on a window still half-polluted by the old world for the first 10 steps, AND fresh_adam re-anchoring caused a small dip on blind turned (27.04 vs recent_plain 28.61).
> 2. SMOOTH REAL DRIFT ON INSECTS (80,000 moments, 6 mosquito classes, recurring temperature cycles):
>    - bank scored 80.67 whole (78.36 new, 81.73 known) vs long 80.37 (77.15 new, 81.85 known), plain 78.19, and recent(1,000) 80.82 (78.33 new, 81.96 known). Note: in v16, a 2-net pair of long+recent scored 81.39 whole / 82.77 known (and recent_twice scored 80.98).
>    - Diagnostic logs showed WHY bank only got 80.67 and didn't beat recent(1,000): (a) each stored bank context only had CTX_BUF=200 FIFO (5x smaller than recent's 1,000 and half of scout_win=400!), starving stored contexts; (b) FIFO let stored contexts slowly drift and starve, triggering 32.9 promotions into K_MAX=7 slots (~26 evictions of old seasons!) and duplicate promotions of the same world on CIFAR self/blind (e.g. steps 1240 and 1590 in one stay).
>
> Please answer concisely and concretely for v19:
> (A) NEW WORLDS WITHOUT CRASHING BLIND (zero borrowed signs): How should the scout match/beat recent_best (+6 to +8 on named new) without EVER overfitting/crashing on blind or self? Specifically compare:
>   (1) Dual-speed scouts inside the same Sticky-HMM Bayesian mixture (a fast-plastic scout with higher head/full LR or bounded multi-step updates + L2 decay on a clean post-surprise window, alongside a steady lr=1e-3 scout) so prequential log-likelihood automatically trusts the fast scout on named and ignores it if it overfits on blind;
>   (2) Single scout with surprise-triggered clean buffer reset + higher head LR (U,c) vs trunk LR (W,b) or bounded extra steps with weight decay;
>   What hidden flaw could break either one?
> (B) FIXING INSECTS SMOOTH DRIFT & DUPLICATE PROMOTIONS (goal: clearly beat long 80.37 AND recent 80.82 on INSECTS while staying >=5x faster than long and keeping CIFAR's +20..+31 instant return):
>   If we upgrade each stored context's buffer from 200 FIFO to a uniform reservoir of size 1,000 (matching recent, O(1) cost, proven +3.4..+5.4 in v17), add a post-promotion maturity/non-duplication guard (stopping back-to-back promotions), AND tune how the Sticky-HMM combines bank + scout during steady/smooth drift (vs sharp winner-take-all), what exact clean mechanism will stop the 32.9 eviction churn AND beat recent(1,000) (and ideally recent_twice 80.98) on INSECTS?
> (C) FAIRNESS & SCOPE: What is the strongest fair baseline we must include in v19 (e.g., v15's long+recent_best "together" pair on CIFAR, and "recent_twice" on INSECTS) so that if v19 passes, there is zero doubt it's not just an ensemble effect? And should v19 focus 100% on perfecting the independent "bank" architecture (dropping frozen-trunk LoRA for now)?

---

## Claude (`claude.ai`) — skipped
- **Status:** Skipped (login wall from Round 1).

---

## DeepSeek (`chat.deepseek.com`) — opinion, not sign-off
**（A）New worlds without crashing blind**

Recommendation: (1) Dual-speed scouts inside the same Sticky-HMM mixture — but with a crucial correction to how the fast scout is fed.

The key insight from your diagnostics: recent_best jumped named 44.4→64.8% in one tick by taking 300 steps on a 20-moment window, but crashed blind 31.6→17.4% from overfitting 10 noisy moments. The fast scout's prequential LL would catch the blind overfit only if it is evaluated on the same streaming tick it must predict — which it is, under strictly causal prequential scoring. So the mixture should automatically downweight the fast scout on blind. The hidden flaw that breaks this: the Sticky-HMM transition prior and the scout's own posterior responsibility are updated after the prediction, so a fast scout that overfits one tick still gets to make that tick's prediction. On blind, one overfit tick costs you ~10-15% accuracy immediately before the mixture can react. You need the fast scout to be bounded so its worst single-tick damage is small.

Concrete v19 design:
- Steady scout: current lr=1e-3, 1 Adam step/tick, scout_win=20 (CIFAR) / 400 (INSECTS). Unchanged.
- Fast scout: same net, but triggered only on surprise (predictive LL drop > threshold on the steady scout). On trigger:
  - Reset a clean post-surprise buffer (discard the pre-surprise half of the window — this is the fix for "half-polluted by old world for first 10 steps").
  - Take bounded multi-step updates: e.g. 20-30 steps, not 300, with head LR ×5 and trunk LR ×2 (not uniform ×10), plus L2 decay 1e-2 on the head. This gets most of recent_best's jump on named without the 300-step overfit on 10 blind moments.
  - Cap total gradient steps per surprise event (e.g. 30) and require ≥5 post-surprise moments before the fast scout is allowed to influence the mixture (a "warmup gate" — the fast scout predicts but its responsibility is clamped to ≤0.3 until it has seen 5 clean moments).
- Mixture: Sticky-HMM over {steady scout, fast scout, K bank contexts}. The fast scout's responsibility is learned from prequential LL exactly like a bank context. On blind, its overfit LL collapses within 1-2 ticks and the sticky prior keeps it from grabbing mass; the warmup gate bounds single-tick damage.

Why (2) single scout with surprise-triggered reset + split LR is worse: it forces one net to be both steady and fast, so the surprise trigger also fires on blind (noisy LL drops look like surprise), and you get the recent_best crash directly. The dual-scout version lets the mixture arbitrate per tick using prequential evidence — which is exactly what your framework is for. The split-LR (U,c) vs (W,b) idea is good and should be inside the fast scout (head LR > trunk LR), not as a replacement for dual scouts.

Hidden flaw to guard against in (1): the fast scout and steady scout share the same underlying net if you're not careful — they must be independent parameter copies, or the fast scout's 30 steps contaminate the steady scout's trunk and you lose the steady baseline on blind. Also: the surprise detector itself must be computed on the steady scout's LL, not the mixture's, or a fast-scout overfit can mask the surprise signal.

Second hidden flaw: on self (returning same world), the fast scout may fire spuriously at re-entry and overfit the re-entry transient. The warmup gate + L2 decay on head handles this; verify on self specifically.

**(B) Insects smooth drift + duplicate promotions**

The 32.9 promotions / ~26 evictions is the core bug. On smooth drift, the Sticky-HMM is treating gradual change as a sequence of "new worlds," promoting fresh contexts and evicting old seasons — exactly the opposite of what you want on a slowly drifting stream where all 6 mosquito classes recur.

Concrete mechanism, in order of impact:
- Reservoir buffer 200→1000 per stored context. Non-negotiable; v17 proved +3.4–5.4. This alone fixes "starving stored contexts" and lets a stored context's LL stay competitive through a full temperature cycle.
- Post-promotion maturity guard. After a promotion into slot k, freeze that slot's promotion eligibility for a cooldown window (e.g. 2× scout_win = 800 on INSECTS, 40 on CIFAR). More importantly: require the candidate to beat the incumbent by a margin (e.g. +0.5 nats/tick over a 100-tick window) before promoting, not just a single-tick LL dip. This kills back-to-back promotions of the same world (your steps 1240/1590 duplicate) and the 26 evictions.
- Non-duplication guard at promotion time: before promoting a new context, compute its prequential LL against all existing bank contexts over the last 100 moments; if it is within ε (e.g. 0.2 nats) of an existing context, merge into that context (update its reservoir + take a few Adam steps) instead of promoting. This is the direct fix for duplicate promotions on self/blind.
- Steady-drift combination mode (the key tuning): during smooth drift, the Sticky-HMM's transition matrix should not be winner-take-all. Use a temperature on the mixture responsibilities that is adaptive to detected drift rate: when the stream is smooth (low surprise variance over a 200-tick window), raise the mixture temperature (flatter posterior over bank contexts + scout) so you get an ensemble of the top-2–3 contexts, not a hard switch. When surprise is sharp (CIFAR world switch), drop temperature to near-zero (winner-take-all) to preserve your +20..+31 instant-return behavior. Concretely: τ = τ_min + (τ_max − τ_min)·σ(−surprise_z), with τ_min≈0.1, τ_max≈1.0.
- Why this beats recent_twice (80.98): recent_twice is a 2-net ensemble of recent(1000) at different ages. Your bank with 1000-reservoir contexts + adaptive-temperature mixture is effectively an N-net ensemble of recent(1000) at different ages, selected by prequential LL — strictly more expressive. The adaptive temperature is what lets it match recent_twice's ensemble averaging on smooth drift while keeping sharp switching on CIFAR. Expect ~81.0–81.3 whole / ~82.0+ known if the maturity guard stops the churn.

Order of implementation: (1) reservoir first (biggest single win), then (4) adaptive temperature (beats recent_twice), then (2)+(3) guards (stop churn, protect CIFAR). Verify CIFAR +20..+31 is preserved after each step — the temperature schedule is the only change that touches CIFAR behavior, and τ_min≈0.1 keeps winner-take-all there.

**(C) Fairness & scope**

Strongest fair baselines to include in v19:
- CIFAR: v15's long+recent_best "together" pair (2-net ensemble, same Adam budget, same prequential scoring). This is the critical one — if bank beats that on new-world cells, the gain is architectural (context memory + mixture), not ensemble size. Also include recent_best alone (your current -6 to -8 gap target) and long alone.
- INSECTS: recent_twice (80.98) and long+recent(1000) pair (v16's 81.39 whole / 82.77 known). The pair is the strongest fair baseline; if bank beats it, you've shown the bank's context memory + adaptive mixture beats a hand-built ensemble of the two best single mechanisms.
- Speed: report wall-clock vs long on both datasets; the ≥5× claim must be measured on the same hardware with the reservoir + guards enabled (reservoir is O(1), guards are O(K·100) — negligible, but verify).

Scope: Yes, focus 100% on the independent bank architecture in v19; drop frozen-trunk LoRA. Rationale: LoRA matched bank only on named (-0.35/-0.61) and lost -1.1 to -2.2 on self/blind — it's strictly dominated on your hardest cells, and it adds a second architectural axis that muddies the fairness story. The dual-scout fast path (A) is the right place to spend the plasticity budget; frozen-trunk LoRA is a distraction until bank is clean on all six CIFAR cells + INSECTS. Revisit LoRA only if bank stalls on named new after the fast-scout fix.

One meta-point: your v18 "double-counted, 8 nets each" reporting needs a single canonical aggregation in v19 (mean ± std over seeds, with the exact seed list) so the "strict all-metrics lines" are unambiguous.

---

## ChatGPT (`chatgpt.com`, model `6.2 Sol High`) — opinion, not sign-off
**A. New worlds: choose dual-speed scouts**

I prefer (1), but with bounded plasticity. A single adaptive scout risks destroying its only useful hypothesis on noisy features.

- Steady scout: Keep the existing learning rule.
- Fast scout: On sustained predictive surprise, reset its training buffer, inherit the steady scout's weights, and use a fresh Adam optimizer.
- Start with 5–10 updates per tick, head LR of 3e-3, trunk LR of 1e-3, and L2 regularization toward the inherited weights.
- Let strictly prequential likelihood determine their mixture weights.

Hidden flaw: The Bayesian mixture cannot detect overfitting until after a bad prediction. A fast scout can also become overconfident and recover too slowly from low posterior probability. Maintain a small predictive weight floor and use calibrated probabilities.

No mechanism guarantees zero crashes. Measure downside explicitly on blind and self configurations.

**B. INSECTS: separate adaptation from context creation**

A larger reservoir alone will not solve eviction churn. I recommend three changes:

| Component | Proposed rule |
|---|---|
| Context memory | Uniform reservoir of 1,000 confidently assigned moments |
| Promotion | Require sustained scout superiority over every stored context across 200 consecutive observations |
| Duplicate prevention | After promotion, impose a 200-observation cooldown and require fresh evidence before another promotion |
| Eviction | Evict the least-used context, accounting for historical recurrence |
| Prediction | Use posterior-weighted probability mixing rather than hard context selection |

Critical warning: Uniform reservoirs may preserve obsolete knowledge during smooth drift. Compare them against a hybrid buffer: 500 recent moments + 500 uniformly retained historical moments.

Also distinguish between a scout being temporarily better and evidence that a genuinely new context exists. The former should change predictive weights, not necessarily create a context.

These changes are plausible improvements, not evidence that 80.98 will be exceeded.

**C. Fairness and scope**

Include these baselines:
- CIFAR: long + recent_best.
- INSECTS: recent(1000), recent_twice, and long + recent.
- Most important: A bank with identical capacity, memory and compute budgets but without context-sensitive Bayesian routing.
- Dual scouts alone, without persistent contexts.

Report parameter count, memory consumption, gradient updates, wall-clock time, prequential log-loss and accuracy.

Yes, suspend LoRA. The independent bank has demonstrated a meaningful advantage on returning worlds. Parameter efficiency is a separate research question.

My strongest advice: make v19 an ablation experiment, not a collection of simultaneous repairs. Otherwise, even if it succeeds, you will not know which mechanism deserves the credit.

---

## Agreement & Synthesis for `v19`
1. **Unanimous on scope:** Drop frozen-trunk LoRA for `v19` and focus 100% on perfecting the independent `bank` architecture.
2. **Unanimous on New Worlds (`new`):** Use **Dual-Speed Scouts** (`steady_scout` + surprise-triggered `fast_scout` with clean post-surprise buffer, split head/trunk LR, trunk anchor L2 + head L2 decay, and a 5-step warmup gate) rather than over-plasticizing the single steady scout.
3. **Unanimous on Smooth Drift & Ablation:** Upgrade stored contexts from `200` FIFO to `1,000` (testing uniform reservoir vs `500` FIFO + `500` reservoir hybrid), add maturity cooldown + beat-every-context promotion guard, use discounted prequential mixing for prediction (`H_pred`), test everything as a stepwise ablation in Practice, and include `together` (`long+recent`), `recent_twice`, and `scouts_only` in the Counted Race.
