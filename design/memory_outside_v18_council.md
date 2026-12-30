# Council Round 1 for `v18` (30 Dec 2026)

**Each model's reply below is an opinion, not sign-off.**

## Question asked (30 Dec 2026; New Chat in each tab)
> We are working on catastrophic forgetting and recurring concept drift in small online neural networks (256-128-10 Adam, no LLMs, no task labels), tested on CIFAR-10 with sudden recurring label swaps (2 worlds "turned" and 4 worlds "many", with named/self/blind features) and INSECTS (80,000 real mosquito audio frames with smooth recurring temperature drift). Our v17 results just finished: (1) our replay-skipping recipe "long" (keeps all memories in 100-moment blocks, scans all blocks every 10 steps, takes 300 extra lessons on a switch) is 24x slower than a sliding window on INSECTS, loses ~5 points to a 20-moment window in brand-new worlds, ties/loses to a 1,000-moment window on INSECTS (80.4 vs 80.8), AND once we fixed a 0.7 threshold bug in a separate-nets rival ("swapfair", zero extra lessons, reloading old nets whenever they beat the current net on the last 40 moments), swapfair clearly beat long on self features (56.8 vs 55.1 whole, 51.8 vs 49.6 return) and blind features (48.3 vs 46.7 turned; 45.7 vs 43.5 many); (2) real reservoir sampling ("res1k") beat exponential-drop ("catch1k") by +3.3 to +5.4 on return, but still loses to full memory and fires false signs on poor features; (3) patching long's block-flip detector failed practice due to over-triggering. For v18 we want a real leap—ONE compact, fast online learner with NO giant replay scan that wins across ALL four regimes (returning worlds, brand-new worlds, poor self/blind features, and smooth INSECTS drift) AND uses only predictive log-likelihood so it later transfers to a label-free RL agent (Bob). We are considering a Bayesian Soft-Switching Context Bank: one shared trunk (W,b) plus a small bounded bank of K<=8 tiny context modules (each a head U_k,c_k plus optional FiLM gamma_k,beta_k or rank-8 LoRA adapter), weighted online by exponentially-decayed predictive log-likelihood pi_k (like a sticky HMM/COIN model), where each context updates proportional to pi_k so sleeping contexts never forget, PLUS one fast "scout" slot that tracks brand-new worlds and gets promoted into the bank when it beats all stored contexts over a window. Please answer concisely: (A) What is the single biggest hidden flaw or failure mode in this Shared Trunk + Bayesian Context Bank + Scout design (especially representation drift in the shared trunk W, premature spawning on noisy self/blind features, or smooth drift on INSECTS)? (B) Between (1) shared trunk + heads only, (2) shared trunk + FiLM + heads, (3) shared trunk + rank-8 LoRA + heads, and (4) a fair Bayesian bank of full small nets (our strongest rival), which architecture and trunk-stabilization rule gives the best shot at beating long, swapfair, AND recent across CIFAR and INSECTS without replay? (C) Give concrete failure-proof rules for scout creation/promotion and bank capacity cap (K<=8) that will NOT over-trigger on noisy blind features or INSECTS.

---

## Claude (`claude.ai`) — opinion, not sign-off
- **Status:** Login wall (`claude.ai/login`). No active session in Chrome, so no prompt was sent.

---

## DeepSeek (`chat.deepseek.com`) — opinion, not sign-off
**（A）最大隐藏缺陷：共享主干 W 的表示漂移会让“贝叶斯上下文库”的似然权重全部失效，且 scout 会加速这一崩溃。**
你的设计假设“每个上下文模块的预测似然”能可靠区分世界，但前提是 W 对所有世界都保持可用的特征。一旦 W 被新世界梯度拖走，旧上下文头的似然会集体下降，$\pi_k$ 退化成噪声，scout 反而会把“W 漂移造成的暂时混乱”误判为“新世界出现”，频繁生成新槽位。在 blind features 上这个问题最致命：特征本身信息量低，W 的微小漂移就能让似然差异淹没在噪声里，scout 会在 INSECTS 的平滑温度漂移中反复误触发。根源不在于头或 $\pi$ 的公式，而在于共享主干在无标签、无任务边界的条件下无法同时服务“保留旧表示”和“吸收新表示”，且你的似然加权更新只保护了头/适配器，没有保护 W 的旧世界子空间。

**（B）最佳架构：共享主干 + rank-8 LoRA + 头，配“旧世界梯度投影冻结”的主干稳定规则。**
理由：纯头方案在输入分布偏移（blind/self 特征、INSECTS 温度漂移）下，冻结主干会把新输入映射到嵌入空间的空区，头无法补偿；FiLM 只做特征缩放/平移，表达力不足以吸收 CIFAR 标签交换带来的机制变化；全小网贝叶斯库虽然公平，但 $K\le 8$ 的容量在 4 个 CIFAR 世界 + INSECTS 连续漂移下不够用，且每个全网的独立更新在 256-128-10 规模上仍比 LoRA 重。rank-8 LoRA 的关键优势是漂移只注入适配器，主干 W 的旧世界响应可以被显式保护：LoRA 的更新是低秩的，对旧任务输入的扰动在一阶上可控。主干稳定规则：用旧世界回放样本（哪怕极少，每上下文保留 20-50 个锚点）计算 W 的梯度，投影掉与旧世界锚点梯度主方向正相关的分量；无回放时退化为“W 只在 scout 确认新世界后以极小学习率（$\le$ 主干学习率的 1/10）更新，且更新前冻结 LoRA 适配器”。这条规则比“冻结 W”灵活，比“全量更新”安全。

**（C）scout 创建/晋升与 $K\le 8$ 的防误触发规则：**
- **创建门槛：** 用“双窗口似然优势 + 绝对下限”：scout 仅在连续两个不重叠窗口（各 $\ge 40$ 时刻）上，其平均预测对数似然比 bank 中最佳上下文高出 $\ge 0.15$ nats/样本，且自身绝对似然高于“盲猜基线”（CIFAR $\ln 10 \approx 2.30$，INSECTS $\ln 2 \approx 0.69$ [note: INSECTS has 6 classes, $\ln 6 \approx 1.79$]) 至少 $0.20$ nats。单一窗口优势不创建。
- **晋升门槛：** scout 持续领先 $\ge 200$ 时刻后，用 bank 中所有旧上下文在最近 100 个 scout 主导样本上的似然做“反向检验”：若任一旧上下文在这 100 个样本上的似然下降不超过其历史均值 $-0.10$ nats，说明不是新世界而是旧世界重现或噪声，拒绝晋升。
- **INSECTS 平滑漂移抑制：** 对 scout 的似然优势序列做 EMA（$\alpha=0.05$）后再计数，要求优势方差低于阈值；平滑漂移由 LoRA 在线吸收而非频繁新建槽位。
- **$K\le 8$ 容量管理：** 满 8 后淘汰“最近 500 时刻内 $\pi_k$ 从未进入前三且其似然在最近 200 时刻持续低于 bank 中位数”的上下文；若全部活跃则禁止晋升，改为将 scout 的 LoRA 合并进当前最高 $\pi$ 上下文。
- **盲特征硬保护：** 当 bank 最佳上下文最大 $\pi < 0.45$ 时冻结 scout 创建和上下文更新（牺牲早期速度，不把噪声固化成永久上下文）。

---

## ChatGPT (`chatgpt.com`, model `6.2 Sol High`) — opinion, not sign-off
**A. Biggest hidden flaw: sleeping contexts are not truly sleeping**
If the shared trunk $W$ continues learning, the representation consumed by every context changes—even when its head or adapter is frozen. This creates a dangerous feedback loop:
- Old contexts become less accurate because of representation drift.
- Their predictive likelihood falls.
- The system mistakes forgotten knowledge for a new world.
- Unnecessary contexts are spawned.
You could reproduce catastrophic forgetting inside a system designed to prevent it.

**B. Architecture I would choose**
- Shared trunk + heads: Representation interference
- Shared trunk + FiLM: Limited protection against trunk drift
- Shared trunk + LoRA: Better isolation, but still dependent on the trunk
- **Independent Bayesian bank**: Higher memory cost, strongest isolation

**My choice for v18: independent small networks with Bayesian routing.**
Eight networks of your architecture contain approximately 274,000 parameters in total. That is still reasonably compact, although evaluating every network introduces a computational cost.
Use three rules:
- Score every network before training on the current observation.
- Update the confidently selected context and the scout.
- Completely freeze inactive networks, including their Adam optimizer states.
Establish whether Bayesian routing itself works before introducing parameter sharing as another experimental variable.

**C. Scout and bank management**
- **Permanent scout:** Keep one continuously adapting scout rather than repeatedly creating new ones.
- **Immediate adaptation:** Allow the scout to influence predictions without requiring promotion.
- **Promotion:** Require its prequential log-likelihood to beat the bank's predictive mixture by at least $0.10$ nats per observation across three consecutive, non-overlapping 100-observation windows.
- **Smooth drift protection:** Also require superiority over a rapidly adapting incumbent. Otherwise, treat the change as adaptation within an existing context.
- **Capacity:** Seven stored contexts plus one scout. When full, evict the context with the lowest historical posterior occupancy, weighted by recency.
- **Strongest warning:** Predictive log-likelihood alone cannot always distinguish a new world from noise or continuous drift. When the evidence is ambiguous, the learner should adapt without committing another permanent memory. That separation between adaptation and memory allocation is where I see the greatest opportunity for v18.

---

## Agreement & Disagreement Summary
1. **Strong agreement:** Both DeepSeek and ChatGPT independently identified **representation drift in a shared trunk $W$** as the single biggest hidden flaw—because shifting $W$ corrupts sleeping contexts' likelihoods and causes spurious context spawning. Both also warn against confusing smooth drift or noisy features with a brand-new world.
2. **Main disagreement:**
   - **ChatGPT** recommends **independent small nets + Bayesian routing + permanent fast scout** first (zero trunk drift, ~274K params for 8 nets, clean isolation to test whether Bayesian routing + scout actually works before adding parameter sharing).
   - **DeepSeek** recommends **shared trunk + rank-8 LoRA + heads** with trunk stabilization (small LR / gradient projection).
3. **Fact-check note:** DeepSeek wrote $\ln 2 \approx 0.69$ as INSECTS random baseline, whereas INSECTS has 6 mosquito classes ($\ln 6 \approx 1.79$).
