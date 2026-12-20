# Round-table: the planner (19 Dec 2026)

Question: `council_planner_q1.txt` (the same text to each). Every answer is that model's **opinion, not sign-off**.
Condensed by Claude from the replies as read in the browser; cited systems and studies not read by Claude (record
only). **Grok: out of its free tier, no answer.**

## ChatGPT
- Move "from planning over places to planning over possible experiences."
- Action model: a compact recurrent world model (16-32 learned sense numbers, 16-32 memory numbers, 4-8 learned numbers
  per action); predicts the next inner state, sense features and body changes; one-step first, then 2-4-step
  consistency. Every action starts as an anonymous ID. Predict senses as well as feelings, or Bob ignores changes that
  matter later. Target 2,000-10,000 numbers (plus a vision encoder for Crafter); an engineering guess.
- Imagining: try each action once, expand the best three (sometimes an uncertain one), 3-5 steps, a learned value
  beyond; act only the first step; about 50-100 model predictions per decision. Biggest danger: losing MoveVIN's long
  reach; later, imagine familiar sequences as single units.
- Arbitration: both systems learn how reliable they are, measured against real outcomes (familiar -> habit; new
  combination -> imagination; habit fails -> rethink; both unreliable -> cautious trying). Habits first trained on real
  experience, imagined experience added later, down-weighted. **Never let imagination certify its own accuracy.**
- Map: a separate memory the planner can use; later a learned graph of experiences (nodes = situations, edges = action
  outcomes with reliability, cost, body effects); space is one structure among others (crafting, social, abstract).
  Keep the old spatial map as a comparison.
- Portability: forbid direction tables, action meanings, recipes, object categories, simulator coordinates, hidden
  action-validity. Tests: scramble actions at birth; change movement physics in adulthood; newborns in each world; a
  grown Bob Mind Lab -> Crafter -> back (most important).
- Guides: MBPO, PlaNet, Dyna, CLEAR, successor representations, Lee et al. 2014 (reliability-based arbitration).
- Order: anonymous action effects -> one-step imagination -> short multi-step plans -> habits + arbitration ->
  long-distance memory and action sequences -> cross-world transfer and retention. **First decisive experiment: five
  anonymous buttons whose effects change between lands, no movement knowledge: can Bob discover what his body does,
  plan with it, and adapt when it changes?**

## Gemini
- A sparse, one-step **delta** model (predict only what changes: state change, need change, collapse probability,
  uncertainty) over a compact code; a few discrete outcome modes per (state, action) instead of averaging; sparse local
  weights (hundreds to thousands) so learning "make" does not overwrite moving.
- Imagining in two tiers: shallow beam search 3-6 steps over the top 3-5 actions (scored by need relief + learning
  progress, minus uncertainty when weak); and **MoveVIN generalised**: prioritized sweeping (15-40 sweeps) over a
  bounded learned graph of states (~200-2,000 nodes) with learned edges instead of north/south/east/west.
- Arbitration (Daw, Niv & Dayan): habits by default when familiar, low recent error and a clear winner; imagining on a
  surprise, a tie or rare state, high stakes, or safe boredom. Dyna-style imagined replay at rest turns plans into habits.
- Map: two linked layers, a slow type-level action model and a fast token-level graph of states visited (a 2D map in
  Mind Lab, places plus crafting states in Crafter, workflow states for a data agent); a collapse wipes the fast graph.
- Keep out: coordinate arithmetic, "bump = stay", action-name branches, semantic labels, fixed grid or action counts.
  Tests: shuffle action IDs and sense channels (curves must match); flip physics mid-life; a tiny non-spatial lock-and-key
  puzzle first; both worlds, then A -> B -> A.
- Risks: model exploitation (dreamed magic transitions); state-code granularity (split prototypes when error stays high);
  slow learning; forgetting; branching (17 Crafter actions -> top-k pruning).
- Guides: Dyna and prioritized sweeping; successor representations; Daw-Niv-Dayan; Schema Networks; the ideas of World
  Models, Dreamer, MuZero.

## DeepSeek
- One-step predictive model in a learned compact latent space (PlaNet/Dreamer idea), predicting the next latent and the
  need signals; 1-5-step rollouts.
- Short look-ahead (2-5 steps) scored by need relief + learning progress; no full value iteration at first; successor
  representation as a bridge; horizon grows only when the model's uncertainty is low.
- Habits act by default; the model's state-prediction error decides when imagining takes over (Daw et al.). Habits
  trained on real and imagined experience (Dyna). **The world model keeps old knowledge while the habits forget, so
  rehearsal from the model can restore lost skills.**
- Map: separate and optional (a spatial map means nothing to a bodiless agent).
- Portability: no transition function in code; freeze the brain and move it, changing only action list and sense size.
- Risks: compounding error, CPU cost, the actor forgetting while the model remembers. Guides: Dyna, PlaNet/Dreamer,
  continual RL.

## Claude's summary
- **Agreed by all three:** learn what each anonymous action does as a one-step prediction in a compact learned code
  (senses and feelings); imagine short (3-6 steps) with pruning; habits by default, imagining when prediction is
  unreliable or the situation new (reliability-based arbitration); habits trained on real experience first; the map a
  separate memory that becomes a learned graph of situations and actions; portability tested by scrambled actions,
  changed physics, newborns in both worlds, and a grown Bob moved and brought back.
- **Different emphases:** long reach by value sweeps over a learned graph (Gemini, generalising MoveVIN) or by a learned
  value plus action chunks (ChatGPT) or successor representations (DeepSeek); dense small recurrent model (ChatGPT) vs
  sparse delta rules (Gemini).
- **ChatGPT's first experiment** (five anonymous buttons) is the cheapest honest start.
