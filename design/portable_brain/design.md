# The portable brain for Bob: design (v2, 19 Dec 2026)

Agreed with the creator in the design talk of 19 Dec 2026; filtered by the council (four rounds plus a review round:
`roundtable_{death,purpose,planner,learning,filter}_2026-12-19.md`). Supersedes `design_draft_v1.md`. Every study
built from it still goes through Mind Lab's rules: a frozen plan, zero checks, a blind recompute.

## 1. Intent
Bob is to be a base mind like the human brain: put into any body or world (the Mind Lab grid, the Crafter game, the
many-agent world ACL, even a bodiless data agent), it figures things out and survives. The creator: "Bob should survive
anywhere"; "all skills ... should survive in different worlds and different bodies not only tied into one world"; "We
are building base of brain". Today's Bob is not portable: his map is a fixed 15 x 15 grid in the world's coordinates,
his meaning table is keyed on colour codes, his planner knows only four written grid moves; in Crafter he needed a
translator that wrote meanings, and learning there erased his Mind Lab skills.

## 2. Goals, non-goals, anti-goals
- **Goals:** one brain, unchanged in code and settings, that (a) discovers what an unknown body's actions do, (b)
  remembers what is no longer visible, (c) combines learned consequences into plans it never tried, (d) keeps an old
  understanding while learning a conflicting new one and recovers it faster than it first learned it, (e) learns a new
  world from zero (newborn) and (f) carries what it can into a new body (grown-up).
- **Non-goals for the first version:** Crafter's raw pixels; other Bobs and social learning; habits and arbitration;
  the long-reach situation graph; language; final death (Bob respawns while the base is built).
- **Anti-goals (failure even if it "works"):** any written meaning, world physics or category inside the brain; any
  signal telling Bob his world or body changed; a translator that labels things for him; a fear of death written in;
  transfer claims the test cannot support.

## 3. Principles (fixed)
1. Program the body, not the decisions. Nothing in the brain belongs to one world.
2. **The body-brain contract.** A body gives the brain, each step: a vector of unlabeled sense values (its length is a
   runtime number), a few need values (each felt as worse the further from its set point; the body owns the set
   points), and a set of anonymous actions (its size is a runtime number). Nothing else: no labels, no coordinates, no
   "you moved", no "the world changed".
3. **Built in:** the badness of body needs (innate, like crying) and one brain drive, **learning progress**. Everything
   else is learned: what senses mean, what actions do, where things are, what to want next, fear, caution, interests.
4. **Death belongs to the body, not the brain.** While the base is built, Bob respawns (a new land; the brain keeps its
   learning; nothing tells him he respawned beyond what his senses show). Final death and collapses that cost lifetime
   come later, set by each body, and only through body signals he can sense.
5. Bob is never told when his body, world or action mapping changes; he must discover that his understanding stopped
   working.

## 4. Approaches considered
- **A. A new portable core, built from the smallest tested piece up (chosen).** New code beside today's Bob, staged
  by experiments; reuse Mind Lab's proven tools (the eye, the C++ engine, the study machinery) but none of the brain's
  world-tied parts. Trade-off: slower to a first survival number, but every piece is portable by construction.
- **B. Evolve today's Bob part by part** (replace the planner, then the map, ...). Keeps a working baseline, but the
  grid assumptions run through every part (map, meaning table, planner, rewards), so each swap breaks the others;
  rejected.
- **C. Adopt a published world-model agent** (Dreamer-style). Too large for CPUs, not Bob's design, and its
  convolutional vision gifts 2D space; rejected (kept as a reference for ideas only).
Choice: A (the assistant's call; the creator handed the how).

## 5. The first version (v1): parts
1. **Per-body adapter (in and out).** A small learned map from the body's sense vector to a fixed-size input of the
   core, and from the core's action scores to the body's anonymous actions. Each new body gets its own adapter; the
   core stays the same. Adapters carry no labels.
2. **Core encoder with working memory.** A small recurrent network: from the adapted senses, the previous action and
   the need changes it keeps a compact code (tens of numbers) of "the situation now", including what is no longer
   visible. A **slow reference copy** of the encoder (updated as a slow average) gives the stable code that memories
   and learning progress are measured in, so they do not drift under fast learning.
3. **Action model.** Predicts, from the code and an action, the next code and the need changes; learns after every
   real step from its own error; keeps a running error per prediction (its reliability). Learning what each action does
   and what things mean to the body both live here (no separate meaning memory in v1).
4. **Value.** A small learned estimate of how good a situation is for the body's needs, learned by temporal-difference
   from real steps (and, later, imagined ones, down-weighted).
5. **Imagination.** From the code, try each action one step in the model, expand the best few to 2-3 steps, score by
   predicted need relief plus learning progress plus the value at the end; act the first step; look again. A fixed
   compute budget per step.
6. **Episodic memory and replay.** A bounded store of raw past steps (senses, action, needs), filled with priority by
   surprise and size of the felt change, so a single strong event is kept; replayed as a mix of recent and older steps
   for the model and the value. Replay happens while Bob lives (and rests) and costs real steps in his world, never
   paused time.
7. **Learning progress.** Per action and per region of the stable code, a slow and a recent average of the model's
   error measured before each update; progress = max(0, slow - recent), minus the same quantity for a predictor that
   ignores the action (so uncontrollable change earns nothing), counted only when sustained; no credit for forgetting
   and relearning (track the best error reached).

Later versions add, each by its own study: habits with reliability-based arbitration; the situation graph and long
reach; temporal abstraction (reusable multi-step skills); attention under a compute budget; context inference (knowing
when an old understanding applies again); the separate meaning memory; neuron renewal for long lives; Crafter's
pixels; collapses, final death and lifetime set by the body; social learning through Bob's own senses only.

## 6. Tests (each its own frozen study)
1. **Button world.** A body with N anonymous buttons whose effects on the senses and needs are dealt anew on every land;
   no movement knowledge. Can Bob discover what each button does and use it, above a random and a no-learning control?
2. **Hidden state.** A signal appears and disappears; the right button depends on it; later the rule changes with no
   warning. Tests working memory and adaptation.
3. **New combination.** A two-step problem solvable only by a sequence never executed before. Tests imagination.
4. **Gates (run with every study):** scrambled action identities and sense channels give the same learning curves; an
   unlearnable noise source is sampled then ignored (learning progress resists the noisy TV); physics changed mid-life
   is noticed and relearned.
5. **The decisive test, A -> B -> A.** Two worlds that look identical but whose actions have different consequences,
   switched with no announcement. Success: he learns B, then relearns A substantially faster than he first learned it,
   while keeping B.
6. **Newborn in two worlds.** The same core learns Mind Lab (with the eye, as a flat sense vector) and a second world
   from zero, each above random.
7. **Grown-up transfer (ambition, not the bar).** Moved to a new body with a fresh adapter: retention of old skills is
   the requirement; faster learning than a newborn is reported as positive transfer.

## 7. Constraints
Ordinary CPUs (no GPU); a core of a few thousand numbers; Python and NumPy for the first experiments, moved into the
C++ engine where speed demands; every number from a script, every study frozen and blind-recomputed; nothing published
without the creator.

## 8. Decided by the creator (19 Dec 2026)
Portability of every skill; both the newborn and the grown-up tests; respawn while the base is built, real death later
(ChatGPT's way: "Death belongs to the body, not the brain"); learning progress as the one new built-in drive; purpose
not built in; social comparison and imitation learned, never given; the planner decides two ways (imagining first,
habits later); the council's filtered changes ("Yea go ahead").

## 9. Left to the builder
Network sizes and learning rates (by a pilot on separate seeds with a rule fixed in advance); the button world's exact
physics; the number of imagined branches within the compute budget; replay mix and buffer size; how sustained progress
is tested (a window and a threshold fixed before data).

## 10. Settled after the builder check (the assistant's calls, marked; the creator may change any)
- **Button world lives:** the effects are dealt anew on every land, so what Bob keeps across lives is how to learn fast
  (learning to learn), not the buttons' meanings; a life ends when a need reaches its body's limit or at a fixed length
  (3,000 steps, as Mind Lab).
- **Settings:** one global set for every world and body, chosen by a pilot on the button world only (separate seeds, a
  rule fixed in advance); Mind Lab, the second world and any new body are never seen by the pilot.
- **Needs:** the body sends each need as a badness in [0, 1] (the body owns its scale and set point); the brain's
  felt badness is the sum of squares, as today's drive (s^2 + f^2), with no brain-side weighting.
- **The eye:** Mind Lab's 1D ring eye is body: it reaches the brain as a flat vector of its receptors' outputs; the
  brain has no convolution and no 2D layout.
- **Second world for v1:** a world with the same interface as the first (a button-world variant and a Mind Lab variant
  with scrambled channels); Crafter comes after v1.
- **Replay cost:** a fixed number of replay updates per real step; the world never pauses; no special rest action.
- **Tools:** Python and NumPy only, hand-written gradients (including through time for the recurrent encoder), simple
  operations so the hot loops can move to the C++ engine.
- **Encoder training:** by predicting the next adapted senses and need changes (no self-referential target, so no
  collapse); learning-progress regions: a small set of prototypes of the stable code learned online; actions enter the
  core through a per-body learned embedding of the anonymous action index.

## 11. The creator's answers to the builder's two open questions (19 Dec 2026: "I like your recommendations")
- **A -> B -> A in v1:** run as a starting measurement (expected to fail); the next version adds context inference
  (telling which understanding applies from small clues) and must pass it.
- **A new body:** the core keeps learning through the new body's adapter; old skills are protected by replaying stored
  raw experience from the old body through its old adapter while living in the new one; retention is measured by
  putting Bob back in the old body with its old adapter.

## 12. Test worlds and the plug-in (the creator, 19 Dec 2026)
"once we build that i will put into different worlds to test it". So the body-brain contract must be a simple plug-in
any world can implement (a small Python class: `reset()` -> senses, needs; `step(action)` -> senses, needs, done; plus
the numbers of senses, needs and actions), documented so the creator can connect new worlds himself. First extra test
world: **Snake** (rays that report what they hit and how far, hunger eased by apples, turn left / right / straight; no
direction-to-apple gift), after the button world.

## 13. Build findings (appended during the build; the design above is unchanged except where stated)
- **20 Dec 2026, Task 4: the encoder.** A gradient check on the shipped training pass found that the window's
  gradient was not divided by the number of steps it averages over (updates ~15x too large); fixed before any use.
- **20 Dec 2026, Task 5: the action model must multiply, not add.** The plan's form (situation code and action
  embedding concatenated into a small tanh network) ignored the action entirely on the test toy: its error equalled an
  identical model that could not see the action (ratio 1.00, even after 100,000 updates). With inputs simply joined,
  the network has no "situation times action" term, so it cannot learn an effect that depends on both (a button that
  helps only when you are next to it). The action model is now multiplicative (action-conditional factors, as in
  Oh et al. 2015): f = (W_z z + b_z) * (W_a a + b_a), out = W_o f + W_s [z; a] + b; 2,624 numbers at the defaults;
  on the same toy its error is 0.067 of the action-blind control's. §2.3 fixes what the model predicts, not its form,
  so this is a build choice, recorded here (ledger ruling R11).
- **20 Dec 2026, Task 7: learning progress must not start from the first error it sees.** Seeding each new
  situation's averages with its first error let pure noise earn sustained curiosity for hundreds of steps (a third of
  test runs over the bar). Now the averages start at zero with the standard correction (as in Adam), and only
  improvement larger than two standard errors of the noise counts (a fixed rule). Noise earns exactly 0 in every test
  run; real learning still earns a clear signal (ledger ruling R14).
- **20 Dec 2026, Task 10a: everything sized by a body moves to that body's side.** As first built, the decoder (it
  predicts raw senses), the encoder's input of need changes, the action model's need predictions, the slow copy of
  the input map and the learning-progress table were sized or keyed by one body, so one core could not serve two
  bodies. Now each body has its own bundle (input map with its slow copy, action embeddings, decoder, need heads,
  learning progress) and the shared core (recurrent encoder, action model for the code, value, replay) holds no body
  state: about 5,900 shared numbers, about 1,250 per button-world body (ledger rulings R17, R19, R20).
- **20 Dec 2026, final review of the whole build (correction to the learning-progress line above).** In the
  isolated tests learning progress earns a clear signal, but **in the assembled agent it is exactly 0** (0 of ~19,500
  learning steps over three seeds; curiosity had no effect on behaviour). Likely causes, not yet proven: the
  "action-blind" control is not blind, because the code already carries the previous action and Bob's choices are
  persistent; most learning happens in the first ~100 steps, before a situation has enough history to be credited;
  and even at its isolated size the signal would be ~1,000 times smaller than the planner's other terms, with no
  setting to weigh it. **Exploration:** with curiosity silent, the planner is greedy, and in two lives Bob never tried
  one of his five buttons; the design has no rule for trying something new. **Other open points:** the shuffle check
  says little in the button world (its layout is re-dealt every land anyway); keeping old skills in a new body
  protects the heads and value but not the encoder's link to the old adapter; the encoder sees need changes, not need
  levels. These are design questions for the creator before the button-world study is drafted. The core's count at
  the end of the build is 9,337 numbers (the action-blind control doubles the action model), plus ~1,300 per
  button-world body. A world fault was also fixed: the button world let hunger go below zero, banking food without
  limit, so random and expert both survived every life.

## 14. Curiosity v1.1 (decided by the assistant at the creator's word, 20 Dec 2026: "i do not know really so you decide")
Inputs: the silent-curiosity diagnosis (§13), the council round table (`roundtable_curiosity_2026-12-20.md`) and the
research note (`D:/acl/docs/research/curiosity_researchers_2026-12-20.md`). The creator's two answers: curiosity is
about anything Bob can learn, not only what touches his needs; and curiosity is its own drive, "just curiosity", not
a payment traded against food.
1. **What is measured.** Two small heads on the shared core predict the next raw senses and need changes (a stationary
   target, not the drifting code): one knows the action, one does not. Both are scored on the same transition before
   either learns from it; the per-step gap g = (blind error − action error) / blind error is the share of the
   surprise that Bob's own action explains (0 to 1, no units).
2. **Progress, Oudeyer-style.** Per situation and action, progress = how much the mean gap over the last 20 visits
   exceeds the best mean gap of any earlier 20-visit block (so relearning earns nothing), counted only when the action
   head's own error also fell and the rise is more than 2 standard errors of the paired differences. No 500-step
   average and no 60% gate (they starved the signal).
3. **Size: no exchange rate chosen by us.** The gap is already a share between 0 and 1; curiosity = 10 x progress,
   the same factor the body already uses for felt relief (understanding all of a surprise counts like easing one
   need fully). No running statistic of Bob's own rewards, and no extra rule tying curiosity to hunger: the planner
   adds the two drives, and how they trade off is left to be observed (the animal evidence is mixed: hunger raises
   exploration but sidelines other drives).
4. **Trying new things.** ~~In each situation, an action never tried there is tried once (chosen at random among the
   untried), with no reward attached; then ordinary planning.~~ **Replaced the same day after the creator's check
   ("make sure its not scripted somehow ... we aint giving it like a gift"):** a forced try acts *for* Bob, the same
   kind of thing as the walking reflexes removed in the meaning audit. Instead the pull toward the unknown lives
   inside curiosity, as a feeling Bob may ignore: an action he has never tried in a situation feels as interesting as
   the strongest progress he has felt in this body so far (nothing before he has felt any). Hunger can still win;
   nothing chooses for him.
5. **First check (frozen before any data):** REAL vs SHAM button worlds (in SHAM the consequences are shuffled so
   nothing is controllable), paired seeds, the assembled agent: curiosity clearly above zero in REAL and near zero in
   SHAM, falling after mastery; every button tried; decisions that curiosity changes counted; time to first progress
   per situation logged.
6. **Gift audit (the creator's rule).** Built in, and allowed: the body's feelings and learning progress (the two
   drives the creator approved), the two predictors that measure progress, and settings that are the same in every
   world (20 visits, 2 standard errors, the factor 10 reused from the body). Not built in: what any button, lamp or
   sense means; which actions to try; when to explore; any trade-off between curiosity and hunger. The check's
   shuffled world is never marked as fake to Bob; it is just another world.
7. **Two amendments during the build (20 Dec 2026, ledger rulings R3-R4 of plan v1.1).** The builder found two
   leaks that honest test streams exposed: (a) the share (blind − action) / blind blows up when the blind error is
   near zero, so noise could still earn curiosity; it is now (blind − action) / (blind + action), in [−1, 1], with the
   same meaning; (b) "the action head's error also fell" was a coin flip under noise, so the blind head getting
   worse could earn curiosity; now the fall must exceed 2 standard errors. Both make curiosity stricter, never easier.
8. **Third amendment (ledger R5-R6 of plan v1.1, after a careful review).** Even with item 7, the blind head
   getting worse (which happens whenever Bob's habits in a situation change) still paid curiosity in most
   situations, about as much as slow real learning. Now curiosity pays only the part of the rise in the share that
   the action head's own improvement explains, with the blind error held at its earlier level. Noise and the blind
   head's decline keep small, documented residual leaks (in tests at life length: noise under 5% and blind decline
   under 25% of a slow real learner's pay). Wording fix to item 2: the noise floor is 2 standard errors of the
   difference between the recent block and the reference block (two independent block means), not of paired
   differences.
