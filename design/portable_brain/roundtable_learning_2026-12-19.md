# Round-table: learning (19 Dec 2026)

Question: `council_learning_q1.txt` (the same text to each). Every answer is that model's **opinion, not sign-off**.
Condensed by Claude from the replies as read in the browser; cited work not read by Claude (record only). Grok: out of
its free tier (not asked).

## ChatGPT
- **One brain that learns at two speeds:** remember an important experience at once, change deeper understanding
  slowly as evidence builds.
- Rules: action model = self-supervised prediction of next sense code and body changes after every action; habits =
  TD learning conditioned on current needs; values = multi-step TD with short and long horizons; meaning memory =
  link sense patterns, actions and contexts to later body changes at several delays; situation graph = record
  transitions, frequency, consequences, uncertainty. **Replace bump lessons and relief imitation with general
  prediction learning** (copying the last 15 actions risks reinforcing accidents). Keep A2C as a comparison.
- Old skills: **first choice fast episodic memory + slow consolidation**; replay half recent, half a bounded sample of
  the whole life; more replay in rest; store some raw senses (learned codes drift). Weight protection, modules or growth
  only if replay is not enough (CLEAR).
- Plasticity: watch dead units, weight growth, learning speed; small non-zero learning rate; conservative renewal of
  long-unused neurons (Dohare et al., Nature 2024); protect units that hold rare skills.
- One-shot: keep the sequence before a painful event and let similar situations recall it by similarity and confidence
  (Neural Episodic Control). Social: learn links between observed events and their observable consequences; discover
  by himself whether another's experience predicts his own; no cry meanings, fixed trust or access to others' feelings.
- Learning progress = max(0, error of the older model - error of the current model) on the same held-out comparable
  experiences, grouped by situation; require sustained improvement; track best competence so forgetting-and-relearning
  earns nothing (Kaplan & Oudeyer).
- Success: newborn beats RANDOM and no-learning controls in both worlds; **retention >= 90% of the previous above-random
  Mind Lab performance right after Crafter; transfer >= 20% faster than a newborn to a set Crafter level; late-life
  learning speed >= 80% of early-life; measurable change after one informative experience; prefers learnable challenges
  over uncontrollable noise.**

## Gemini
- Four rules: action model = pure self-supervised delta prediction (with uncertainty and outcome modes, making "blocked"
  an ordinary learned outcome and retiring bump lessons); habits = distilled from the planner + clipped-advantage
  updates + Dyna replay at rest, **dropping unconditional 15-step relief imitation**; values = off-policy TD(lambda) +
  prioritized sweeping on the graph, the learning-progress value on a separate head; meaning memory = associative
  outcome slots on learned prototypes with fast (1-5 steps) and slow (20-200+) traces, updated on surprise.
- Recalls Mind Lab evidence that one shared loop fails: in V2-10 replay fought old skills (**checked: V2-10 findings
  report an average gradient cosine of -0.22**).
- Old skills first: **fast-slow split + sparse, growing local units** (not EWC-style weight protection, which freezes a
  small brain); stratified interleaved replay of old and new at rest; grow a unit only when local error stays high,
  under a fixed budget.
- Plasticity: non-saturating sparse features; utility-based unit recycling (continual backprop); bounded weight norms;
  learning-rate floor and optimizer resets on sustained surprise.
- One-shot: write priority and step size scaled by felt size and surprise (clipped); the planner queries fast episodic
  memory at once. Watching others: through the same senses; direct imitation will not arise cleanly without a body
  likeness, so let learning progress draw Bob to informative peers.
- Learning progress per cluster: max(0, past error - recent error); subtract what is predictable without the action
  (controllability) and normalise by noise, so uncontrollable flicker earns nothing; guard against farming by forgetting.
- Metrics with proposed thresholds: retention within 2-5 points (fail > 5-10 points); transfer by curve area and steps to
  threshold vs a newborn; plasticity >= 75-85% of a fresh brain's adaptation; noise-tile and permutation gate tests.

## DeepSeek
- One predictive system with different targets: action model by one-step prediction error in the latent code (but
  judged by short-rollout planning quality, not one-step error alone); habits from real and imagined experience;
  values by TD through the learned model; meaning memory slow, sparse, associative, consolidated at rest.
- Old skills first: **prioritized replay of old transitions interleaved with new learning, plus a slow meaning memory
  consolidated in rest**; then a fixed reference pathway (InterpLayers) if needed.
- Plasticity: reduce representational churn; singular-value clipping; the slow memory as an anchor.
- One-shot from prediction-error-gated consolidation (a strong relief stored with priority and replayed in rest);
  social learning as observational prediction (the same model predicts what another does; his relief is a learning
  signal); learning progress as improvement in prediction error (dual-network monitoring), zero for unlearnable noise.
- Dashboard: retention, transfer speed (grown vs newborn), recovery speed after return.

## Claude's summary
- **Agreed by all three:** learn at two speeds (a fast memory of single events and a slow, consolidated understanding);
  **replay of old and new experience, especially in rest, is the first tool** against forgetting; replace the special
  rules (bump lessons, 15-step relief imitation) with general prediction learning; plasticity watched and kept by
  renewing dead units and keeping a learning-rate floor; learning progress = sustained improvement of prediction,
  which ignores both the mastered and the random; social learning only through Bob's own senses.
- **Different first picks** for keeping old skills: replay + fast/slow (ChatGPT, DeepSeek) vs fast/slow + sparse growing
  units (Gemini).
- **Proposed success numbers** for the two tests: retention >= 90% (ChatGPT) or within 2-5 points (Gemini); transfer
  >= 20% faster than a newborn (ChatGPT); plasticity >= 75-85% of a fresh brain.
