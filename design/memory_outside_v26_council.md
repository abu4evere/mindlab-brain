# Council Round 6: Shared Brain + Tiny Reversible Context Codes (`v26` & `v27`, 31 Dec 2026)

## Council Status
- **ChatGPT (`6.2 Sol High`, existing Mind Lab thread):** Replied in full.
- **DeepSeek:** Session expired (`https://chat.deepseek.com/sign_in`); skipped without attempting login.
- **Claude:** At login wall; skipped without attempting login.

## Exact Briefing Sent
- Updated Council on `v25` (Bob, 32 seeds `940–971`, `0.00` second-count match): `v25_gating_clean` closed `84.2%` of Oracle `b20` gap on `hidden_two` (`65.63 wh / +58.28 b20 / 61.0% sv`) and `58.57 / +46.17 / 50.7%` on `visual_two`; `v25_full` unlocked `K=3.2` on `hidden_four` (`35.16 wh / +25.36 b20 / 31.4% sv`, `+3.04 CLEAR` over `v25_gating_clean`), while Jensen handover (`J_W >= 0.35`) caused a `-11.80` `b20` regression on `hidden_two`.
- Updated Council on `v21` (full cloned MLPs, `34,186` params/ctx on CIFAR, `8.6x` faster than `long` on INSECTS) vs `v18` LoRA (`4,490` params/ctx = `13.1%`, matched `named` returning accuracy `76.66% / 75.87%` but lagged on `new` by `-7.0` pts and on `self`/`blind` due to frozen trunk + missing `v21` sparse fast scout).
- Asked Q1–Q3 for `v26` (parameterization `<15%`, frozen vs rehearsed slow trunk, coherent promotion ablation) and Q4–Q6 for `v27` (handover fix, frozen vs plastic shared Bob with `897` context params = `5.4%–6.3%`, capacity check on `hidden_four` and `visual_two`).

## ChatGPT (`6.2 Sol High`) — Complete Verbatim Response

```
Council verdict: Proceed with v26 and v27
But distinguish parameter compression from continual learning in a shared representation. A permanently frozen trunk demonstrates the former, not necessarily the latter.

Part 1 — v26: Supervised learning
Q1. Test both FiLM and LoRA.
Architecture | Parameters/context | CIFAR | INSECTS
FiLM + Head | 1,546 | 4.5% | 27.4%
LoRA-8 + FiLM + Head | Dataset-dependent | 13.5% | 50.2%
FiLM + Rank-4 Head Delta | 818 | 2.4% | 14.5%
Important correction: Your proposed architectures exceed the 15% budget on INSECTS. The third architecture, with a shared base output head, solves that problem.
For initialization:
FiLM: initialize gamma to 1 and beta to 0.
LoRA: random A, zero B. The zero gradient for A on the first step is harmless.
Your proposed adapter and head learning rates are reasonable starting values. Freeze them before the counted race.

Q2. Test rehearsed slow trunk. This is essential.
Compare three primary variants:
1. FiLM, frozen trunk.
2. LoRA, frozen trunk.
3. LoRA, slowly rehearsed trunk.
Freeze the first two when the first mature context is archived, not when K reaches two.
For the third, start with one trunk update every 256 steps, learning rate 1e-5, using 16 reservoir samples per stored context with equally weighted gradients.
Biggest trap: Averaged rehearsal gradients can still damage individual contexts. Measure each sleeping context's predictive performance on independent audit examples before and after trunk updates. Average retention alone can conceal catastrophic damage to one context.

Q3. Window-Coherent Promotion: Include it as a separate ablation. Do not simultaneously change promotion and parameterization in your primary comparison against v21.

Part 2 — v27: Living Bob
Q4. Keep coherent promotion. Remove Jensen handover from the primary variant.
However, v25_full == v25_coherent_only makes your causal attribution of the -11.80 regression uncertain. Verify whether the relevant handover branch actually executes, then isolate it in a single-factor comparison.

Q5. Freeze at the first mature context commitment.
For v27, compare:
- Frozen Bob: shared trunk freezes when the first mature expert is archived.
- Plastic Bob: shared trunk continues learning with balanced rehearsal across stored contexts.
For Plastic Bob, storing cached z is insufficient. Store raw sequential experiences and recompute latent states through the current encoder, using recurrent burn-in. Otherwise, sleeping heads learn from obsolete representations.
Use visual_two as the decisive test of whether freezing prevents adaptation to previously unseen sensory features.

Q6. Start with 897 parameters.
Do not add LoRA to ActionModel yet. First run a capacity test with oracle routing and frozen representations.
If NeedHead + Value succeeds with oracle routing, capacity is sufficient and any autonomous failure lies elsewhere.
If it fails even with oracle routing, test a small nonlinear NeedHead residual before modifying spatial dynamics.
The proposed 1,153-parameter variant also slightly exceeds 8% in TwoHouses (8.05%).

Exact pre-registered falsification checks:
- v26 retention: Within 1 percentage point of full-clone v21 on whole and returning accuracy
- v26 acquisition: Within 2 points on new-world accuracy
- v26 compression: Below 15% incremental parameters per context, reported separately for every benchmark
- v27 recovery: Within 5 points of the corrected full-clone baseline on b20
- v27 survival: Within 3 percentage points of the corrected full-clone baseline
- v27 compression: Below 8% incremental parameters per context
Require paired, one-sided 95% confidence bounds to establish noninferiority. Inconclusive intervals are not evidence of equivalence.
Report total parameters, optimizer states, scout parameters, replay memory and runtime. Otherwise, reviewers can reasonably argue that you merely moved the memory cost elsewhere.

The paper-worthy result:
"A single continually learning representation can recover previously acquired behavior under hidden recurring environmental changes through small, autonomously discovered context-specific parameter sets, without replicating the entire learner."
The critical word is continually. If only the frozen-trunk versions succeed, narrow that claim accordingly. If the rehearsed shared trunk succeeds on both supervised learning and autonomous Bob, you have a substantially stronger result worth pursuing for publication.
```

## Decisions Adopted from Round 6
1. **`v26` Parameterizations:** Include `shared_compact` (`FiLM + Rank-4 Head Delta` on shared `(W, b, U0, c0)` = `818` params/ctx = `2.39%` CIFAR, `14.50%` INSECTS, `<15%` on BOTH benchmarks), `shared_film` (`1,546` params/ctx = `4.52%` CIFAR, practice comparison), and `shared_lora` (`Rank-8 LoRA + FiLM + Head` = `4,618` params/ctx = `13.51%` CIFAR, `2,834` = `50.23%` INSECTS).
2. **Continual Plasticity vs Parameter Compression:** Test `shared_lora_r` (CIFAR) and `shared_compact_r` (INSECTS) with balanced multi-context reservoir trunk updates + strict disjoint per-context `audit_buf` NLL drift tracking (`worst_ctx_audit_dnll`).
3. **Single-Factor Ablations:** Keep `v21` promotion rule by default and test Window-Coherent Promotion (`max_k mean_t ll_k`) in practice first.
4. **Statistical Rigor:** Report both 99% two-sided bootstrap CIs vs rivals (`long`, `recent_best`, `together`) AND paired one-sided 95% lower noninferiority bounds vs `bank_v21`, plus full parameter/optimizer/scout/buffer/runtime accounting.
5. **`v27` Pre-flight Check:** Before pre-registering `v27`, run a local 2-seed Oracle Capacity Check (`897` params = `5.4%–6.3%`) for Frozen Bob vs Plastic Bob on `hidden_two`, `hidden_four`, and `visual_two`, plus confirm `v25` handover isolation.
