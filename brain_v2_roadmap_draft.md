# Brain v2 roadmap: adding Bob's missing parts (DRAFT for the council and the creator; nothing started)

Drafted 27 Nov 2026 (EST, early hours) on the second computer at the creator's request: "draft the brain v2 roadmap
while it runs", after the creator said: "I would love to add all missing parts for Bob, as you say, preferential
cortex and other things also." Not frozen, not signed off. Each step below is its own study: plan -> round-table ->
the creator's sign-off -> frozen -> checks -> runs -> blind recompute, as always.

## Where Bob is today (Brain v1 plus Body v1)
| real brain part (analogy only) | what it does in people | Bob today | status |
|---|---|---|---|
| brainstem | keeps the body alive; fast reflexes | sleep and hunger reflexes (written; W3m, W3n); carry reflex (CW2, written) | has a version |
| hypothalamus | body needs -> feelings | hunger, tiredness (and pain where the world has harm, W3h) | has a version |
| parietal + motor cortex | a map of space; planning and making moves | the walker: MoveVIN on a remembered map (a learned network, trained in a long childhood, then frozen) | has a version |
| hippocampus | fast memory of events and places; replay in sleep | a fixed map writer; W3r's meaning table; CW2's place memory (counts, never forget) | rough |
| basal ganglia | choosing actions; habits; learning what actions are worth | CW1's consequence model (counts, value through hand states) | rough |
| dopamine (midbrain) | "better or worse than expected": the learning signal, all life long | the walker's actor-critic error, during training only; nothing during a life | rough |
| visual cortex | learns to see from raw light | colour codes per cell (no learned seeing) | rough |
| prefrontal cortex | holds a goal; plans steps toward it; self-control | **missing**: the walker is pulled only by food, shelter and staleness (CW2's round-table check) | missing |
| amygdala | fear; one-shot learning of danger | **missing** (pain proven as a teacher in W3h, but no fear memory) | missing |
| cerebellum | a model of one's own body; timing; smooth movement | **missing** (a grid body needs little) | missing |
| social brain | predicting others; whom to trust | copying a parent (W3d-W3f, WS); no model of other minds | rough |
The analogy is a design guide, not biology: real areas overlap and work together.

## Rules for every step (from CLAUDE.md and the approved neural-brain direction, 8 Nov 2026)
1. **Program the body, not the decisions.** A new part may be built in; what it should do must be learned.
2. **One new part per study**, against a control without it and a sham (the same machinery, wrong signal).
3. **Nothing old may be lost:** every new brain takes the Bob Profile (no regression beyond a margin set before data).
4. **Prefer learned over written.** Written parts (reflexes, the carry reflex, CW's counting models) are scaffolds; a
   later step should replace each with a learned part that does at least as well.
5. **No hand-made fitness, no named rewards** (energy, pain, rest and the brain's own learning progress only).
6. Mind Lab first, then Crafter (the outside exam), then ACL (the final exam; ACL's world stays frozen until 7 Dec).

## The steps, in a proposed order (each needs what came before)
### V2-1 Revise: a memory that can change its mind (hippocampus + a surprise signal) — small
- **Why first:** W3r's open failure: after a mid-life swap of meanings, survival fell by 0.61 and never recovered,
  because count tables never forget. Every later part needs a brain that can update.
- **Idea:** surprise-gated revision: when what happened differs strongly from what the table predicted, old evidence
  for that look counts less (a learned or fixed recency, opened only by surprise). Builds on WF (fast memory + rest
  replay relearned after a change: 0.45-0.51 vs 0.06-0.12, box task).
- **Test:** W3r's mid-life swap and CW1 with a mid-life change of the joining operation; arms: plain counts, a fixed
  recency window (DeepSeek's CW1 idea), surprise-gated. Pass: recovers after the swap without losing stable meanings.
- **Cost:** test lives only, about an hour on the VMs.

### V2-2 Keep learning for life: a lifelong learning signal (dopamine) with protection — medium
- **Why:** today the walker is frozen after childhood; people never stop learning their body and world.
- **Idea:** let the walker keep learning during adult life from its actor-critic error (our dopamine-like signal),
  protected against forgetting (G1's "grow and protect": slow down the weights that mattered; add capacity when its own
  surprise stays high). This is G0 -> G1 from the v1 plan, now with Body v1 underneath.
- **Test:** train in world A, move to world B, come back; arms: frozen, learn freely, learn with protection, grow and
  protect. Pass: learns B AND keeps A (Bob Profile) AND can still revise (V2-1's test).
- **Cost:** training runs (hours per brain) on the VMs.

### V2-3 Goals: a prefrontal part that can want any place, not only food — large
- **Why:** CW2 had to steer the walker by marking the station as food, or by a written carry reflex. A real goal system
  lets the value system say "go there" for any reason.
- **Idea:** retrain the walker with one more map layer, a **goal layer**, whose pull is set by the value system (the
  consequence model's best reachable energy), not by hunger. In childhood the goals come from the brain's own
  experience (places where good things happened), never from a designer's list.
- **Test:** CW2's world again; arms: goal layer, CW2's carry reflex, CW2's map mark, none. Pass: the goal layer at
  least matches the written carry reflex, so the reflex can be retired (rule 4).
- **Cost:** a new childhood for 16 walkers (about 18 h each on the VMs): the biggest step; best started before the
  cloud credits end (~19-20 Dec).

### V2-4 A body model and play (cerebellum + learning-progress reward) — medium
- **Why:** children spend years learning their body by play. Bob's body will grow richer (Body v2: more verbs, more
  senses), and the "Play" idea is already approved for after Body v1.
- **Idea:** a small network that predicts what each action will do to the senses (a forward model); its improving
  predictions give a reward for learning progress (not for surprise: the "noisy TV" guard), only when fed and rested;
  the body's needs always stronger.
- **Test:** free time with vs without the play reward; pass: later faster learning in a new body or world, no loss of
  survival.

### V2-5 Fear (amygdala + pain) — medium
- **Why:** the creator's rule (16 Nov): pain during development, so harm can be learned and fear may follow.
- **Idea:** a fast, one-shot "this hurt" memory tied to looks and places, that shapes the goal layer (avoid), and fades
  only with safe experience. Builds on W3h (pain teaches avoidance, no over-avoidance of food near thorns).
- **Test:** a Mind Lab world with hazards; arms: pain only, pain + fear memory, sham (fear tied to random looks). Pass:
  fewer harms after one experience, no extra hunger deaths from over-avoidance.

### V2-6 Seeing (visual cortex) — large, later
- From colour codes to learned seeing (small images of the nearby land, a convolutional eye; W1c showed convolution can
  learn to find food). Needed before the brain meets richer worlds (Craftax, then ACL's own senses).

### V2-7 Other minds (social brain) — later
- Copying already works (W3d-W3f, WS). Next: trust learned from how others' advice turned out (W3q's idea), then
  predicting what another person will do.

### Then: one brain with all its parts
Integrate, take the Bob Profile, then Crafter (CX-series), then ACL after the world review.

## What I'd do first (the assistant's recommendation)
1. **V2-1 Revise** right after CW2 (small, fixes a known failure, needed by everything else).
2. **V2-3 Goals** next, started early because its retraining is long and the cloud credits end around 19-20 Dec.
3. V2-2 alongside V2-3 on the other VM if capacity allows; V2-4, V2-5 after.

## Open questions for the council and the creator
1. Is this order right, or should goals (V2-3) come before revision (V2-1)?
2. Should the goal layer replace the hunger pull entirely (one general "want" map) or sit beside it?
3. How much of Bob's written scaffolding (reflexes, counting models) must be replaced by learned parts before the brain
   goes to ACL?
4. Fear and pain: Mind Lab only for now (ACL's world is frozen until 7 Dec)?
5. Is a growing brain (V2-2's "grow") worth its complexity now, or later?

---------------------------------------------------------------------------------------------------------------------
# REVISED ROADMAP after the round-table (27 Nov 2026 ~01:10 EST; `roadmap_v2_roundtable_2026-11-27.md`)
Adopted as the working order under the creator's sleep-mode autonomy ("ask council then go ahead"; see
`D:cl\docsutonomous_decisions.md`). This fixes the ORDER and the rules only: each step is still its own study with
its own plan, council and (autonomous) sign-off, frozen before data, recomputed blind.

## Order
1. **V2-1 Revise** — surprise-gated revision of the count tables (W3r's meaning table AND CW1's consequence model);
   tests: W3r's mid-life swap, CW1 with the joining operation changed mid-life. Test-time only (no retraining).
2. **V2-2 Goals, with arbitration** — retrain the walker with a goal layer BESIDE the hunger and shelter pulls, its pull
   set by the consequence model's value; inside it, a named sub-test of learned arbitration: drop a failing goal, and
   retire the written survival floor if the learned arbitration does at least as well. Start the retraining early
   (cloud credits ~19-20 Dec); fallback: checkpoint and postpone rather than weaken validation (GPT).
3. **V2-3 Keep learning for life** — on the goal-capable walker (architecture frozen first); fixed capacity with
   protection, against a larger fixed brain; growth deferred to Brain v3.
4. **V2-4 Fear** (Mind Lab only) — a one-shot learned anticipation of danger, separate from pain; must be revisable
   (outdated fears overcome: GPT).
5. **V2-5 Forward model** and **V2-6 Play** — separate studies (GPT, DeepSeek); play's learning-progress reward is an
   engineered intrinsic objective and is labelled so (GPT).
6. **V2-7 Learned seeing** — at the end of Mind Lab or the start of Crafter (Gemini).
7. **V2-8 Other minds** — last, only if the earlier steps pass (GPT, Gemini; DeepSeek would cut it).
Later (Brain v3): a growing brain; temporal abstraction (reusable action sequences).

## Cross-cutting rules (all three)
- **A no-loss gate after every step:** the Bob Profile with tolerances fixed before data.
- **Unseen evaluation worlds** beside the Bob Profile, so no step optimises the battery itself (GPT).
- **Uncertainty:** each learning part reports how sure it is (what it knows vs merely predicts) (GPT, DeepSeek).
- **Written laws vs written decisions (GPT):** bodily needs, physics and learning rules (count tables included) may stay
  written; written DECISIONS are retired one by one: first the carry reflex and the survival floor (V2-2), later the
  hunger and sleep route-following.
- **The retirement rule (DeepSeek):** a written decision is retired only when a learned part does at least as well on
  held-out lands AND passes the no-loss gate.
- **Credit fallback:** VM work checkpointed so nothing is lost if credits end (download results before ~15 Dec).

## Correction (27 Nov 2026, appended; nothing above rewritten)
The walker in BV1, CW1 and CW2 (RMS) is W3n's **DriveVIN**, not MoveVIN as written above (MoveVIN is W3p's MBb). V2-2's plan uses DriveVIN's reward map (r = W0 x + s Ws x + f Wf x + c Wc x + b).

## Review with the creator (28 Nov 2026, 13:35 EST)
Status: V2-1 win; V2-2 and V2-3 negative; V2-4 "forget the right things" (sleep consolidation, the creator's question) running instead of Fear. The assistant's reading: both negatives share one shape (a new part or new learning bolted onto a frozen adult brain), and proposed (B) a new childhood with the new parts built in, versus (A) keep adding parts to the adult brain. **The creator's decision:** "I think yes we gotta wait till v2-4 to finish then based on its result we will decide". So: no new Brain v2 study until V2-4's findings are final; then A or B is chosen with the creator.

## V2-4 result (29 Nov 2026, 04:35 EST)
**NEGATIVE** (tag V24-done; blind recompute agrees). Sleep consolidation from a notebook of the old walker's choices kept the old abilities almost perfectly (home-choice change KL 0.008 against 0.56 for free learning; R2 and A5s restored; SLEEP-TAG passes the no-loss gate, the first adult-learning arm in Brain v2 to do so) but gained nothing in the new world (SLEEP-TAG B − FROZEN −0.004 [−0.046, +0.030]); the tags did not matter. Third Brain v2 negative (V2-2, V2-3, V2-4): unprotected adult learning loses old abilities, protected adult learning learns nothing new. The A-or-B choice now goes to the creator.

## The creator's decision (29 Nov 2026, 09:52 EST)
"ok lets go with B": a new childhood with the new parts built in from the start, instead of adding parts to the adult brain. Next: a draft plan, the round-table council, the creator's sign-off, then the runs (before the credits end, about 19-20 Dec).

## V2-5 result (1 Dec 2026, tag V25-done): NEGATIVE

A new childhood with V2-2's goal layer grown in from birth (option B): primary chains CHILD-GOAL − CHILD-NOGOAL +0.012 [−0.154, +0.172]; switching the goal input off slightly raised chains (−0.050 [−0.095, −0.005]); goal steps move toward the goal no more than toward a sham place; every arm (control included) lost a little on the Bob Profile (0.53-0.55 vs RMS 0.56), so the new childhood world, not the goal part, costs old abilities; the carry reflex stays (−1.04 chains). Blind recompute agrees exactly. Reading: timing was not the problem; the walker's reward gives the goal no reason to matter. Four negatives (V2-2..V2-5) share this shape. Next step to choose with the creator: make goals matter to the reward, a varied childhood (V2-6), or the smaller signal-learning step first.

## The creator's order after V2-5, the Levin meeting and LevinBot (1 Dec 2026, evening)
The creator met Dr. Michael Levin (office hours, 1 Dec) and asked how to tell an agent's own goals from goals given
indirectly. His answer (from the creator's memory; his public writing agrees): no sure test is known yet; test flexible
goal pursuit by perturbation (obstacles, novel conditions, altered components) and in other spaces and worlds, not only
ordinary movement. A check of our own data found that the chain's payoff lies outside Bob's time horizon (carry to join:
median 117 steps with the carry reflex, 203 without; the reward halves about every 23 steps at gamma 0.97), which fits
the four goal-layer negatives. **The creator: "we will go with this order":**
1. **V2-6** (running): can the walker learn a new input when it pays, inside its time horizon?
2. **A, the Levin test** (tests only): perturb each brain in Bob's four spaces (map, body, hands, beliefs), plus
   conflicting needs, a devaluation test and long detours; place each brain on the goals ladder (levels 1-2).
3. **B, Bob from his best parts** (W3p's detour planner, W3r's meaning table, V2-1's surprise rule, the reflexes),
   one childhood, before the cloud credits end (download by about 15 Dec).
4. **Then, by V2-6's answer:** grow Bob's light cone (care further ahead) and grown goals (levels 3-5), or first fix
   adult learning (candidate: stress-gated plasticity, from Levin's stress sharing).
Each study keeps the usual rules: a draft, the council, the creator's sign-off, frozen checks before data.

## V2-6 result (2 Dec 2026, tag V26-done): NOT LEARNED; the test worked
The goal channel marked flash food 8-14 steps away (inside the time horizon); FOODMARK (the same information on the food
map) helped (+0.237 flash meals / 1,000 [+0.119, +0.363]); the signal did not: SIGNAL − SIGNAL-OFF +0.002, SIGNAL −
SHAM −0.004 (the primary's narrow +0.085 is not from the signal). Blind recompute agrees. Reading: the adult learner,
not the reward or the horizon alone, is the bottleneck (limit: the payoff was small, about 4.5% of meals). In the
creator's order: V2-7 (the Levin test), Bob from his best parts, then fix adult learning before any goal study.

## V2-7 result (2 Dec 2026, tag V27-done): the Levin test
Planner alone (reflexes off; with reflexes on, the reflexes solve every walk and hide the brain): MBb (W3p's detour
planner) reaches level 2 on the map (detours 1.000, a wall on the way 0.980, denser lands 0.948) and in needs (3/3);
the current Bob (RMS) only in needs (devaluation both ways), plus beliefs provisionally with V2-1's surprise rule.
Turned keys: survival 0 for every brain. Reach halves at 25 steps (RMS, HR) and 30 (MBb). MBb is better or equal
everywhere tested (seeds 1-8). Next in the creator's order: Bob from his best parts, with MBb's planner and the
surprise rule; then adult learning (turned keys and V2-6 both show no adult adaptation).

## V2-8 result (3 Dec 2026, tag V28-done)
Bob from his best parts: **both kept.** BEST (W3r's RM recipe with W3p's MBb brain, bump lessons while training)
finds detours 1.000 vs the current Bob's 0.278 and survives fresh lands 0.986 vs 0.859, both on 16 of 16 seeds; the
bump lessons carry the detours (no-bump 0.441); with reflexes off BEST survives fresh lands 0.824 vs 0.274; level 2 on
the map and in needs (planner alone); colour swap 0.901 even without the surprise rule. Not changed: turned keys 0 (no
adult learning), reach about 25 steps. **BEST is the main Bob from here.** Next in the creator's order: the
adult-learning fix (candidate: stress-gated plasticity), then the light cone / grown goals; the creator's new
"tomorrow test" idea to be placed by the creator.

## Correction (3 Dec 2026, appended; nothing above rewritten)
"Turned keys: survival 0 for every brain" was read above (V2-7, V2-8 entries) as no adult adaptation. ROTATE runs with
learning off, and DriveVIN/MoveVIN bind each action to a fixed world direction (only a scale and five biases are
learnable at the output), so it cannot show adult learning; it shows no within-life flexibility and a wiring limit.
The adult-learning wall rests on V2-2 to V2-6. A learnable body map (which key moves where), learned from consequences
like the bump filter, would be needed before turned keys can test relearning.

## V2-9 result (5 Dec 2026)
**Done (tag V29-done; blind recompute agrees).** In the hungry world (1.5x energy cost) steady adult learning (FREE) nearly tripled survival (0.25 -> 0.70) and lost nothing at home: the wall did not appear. Learning gated by stress gained less (STRESS-S 0.52, STRESS-D 0.50) and the drive gate damaged home skills; both were beaten by yoked shams with the same amounts at unrelated moments. STRESS-S formally passes the primary, but no protection claim (no wall) and no timing benefit. Keep FREE as the adult learning rule; next, a world where learning is needed AND some home habits become wrong.

## V2-10 result (6 Dec 2026, tag V210-done; appended 8 Dec from findings.md)
Learning Crafter while replaying BEST's own home memories (V-trace corrected): **no keep** of home skills (home survival
REPLAY-IS 0.11 vs FREE 0.005 vs BEST 0.99), though the home memories mattered (+0.10 vs replaying Crafter memories).
Surprise: home replay **stopped the Crafter sleep collapse** (reachable 9.07% vs FREE 5.31%, BEST 9.02%; sleep share
0.26 vs 0.75). Reading: memories protect value, not skills; 236 shared weights cannot hold both worlds.

## V2-11 result (7 Dec 2026, tag V211-done; findings final, blind recompute matches; appended 8 Dec)
"Room": MoveVIN's 228-parameter planner frozen, a Crafter-only linear actor and critic added (SEP-HEAD). **Home kept
exactly** (0.990 vs BEST 0.990; A5s 0.818, R2 1.000, Bob Profile 0.865) and **the Crafter collapse prevented** (8.93%,
sleep 0.091 vs FREE 4.80%, 0.789), but **no new Crafter skill** (8.93% vs BEST 0k 8.97%). The same extra weights with
the planner unfrozen (CAPACITY-CTRL) still collapsed and lost home (0.013). Reading: freezing the shared planner is
the protection; Bob in Crafter sits at the interface's ceiling (5 moves, 5-channel eyes, drive-only reward), so a new
head cannot add skills the hand and eyes don't allow.

## V2-12 result (9 Dec 2026, tag V212-done)
Learning-progress curiosity (Oudeyer), with the creator's mix (staleness + LP), in the hungry home with puzzle and noise
tiles. Learned the world's colours faster (LP/BOTH ~85 steps vs STALE 148; but ERROR too), **survived far worse** (LP
0.214, BOTH 0.245 vs STALE 0.586, at FROZEN's level), poked puzzle tiles 4x more, and failed the noisy-TV check (touched
noise more than ERROR). No home loss. Likely cause: the LP signal (lagging averages) paid for repeating known events.
A random-reward sham destroyed home skills. Blind recompute identical. Next (for the creator): a corrected LP that pays
only for new progress, or back to the creator's other options.

## V2-13 result (9 Dec 2026, tag V213-done)
V2-12 with the record learning-progress signal (pays only for a new best). Poking halved and survival rose (LP-R 0.336,
BOTH-R 0.405, from 0.214 / 0.245), but both still below staleness (0.586); LP-R learned colours slower (rare reward,
less exploring) and lost some home skills; the curious arms decline with more training. All primaries fail; blind
recompute identical. Staleness stays Bob's curiosity; LP may need a world where learning pays.

## V2-14 result (10 Dec 2026, tag V214-done)
V2-9's FREE nets learned 2M more steps in the hungry world: survival 0.698 (1M), 0.635 (2M), 0.675 (3M); 3M − 1M
−0.022 [−0.070, +0.023]: plateau at about two-thirds of the oracle (CC2). A5s slipped slightly past the margin.
Blind recompute identical. More of the same learning won't close the gap; next: the tomorrow test (planning ahead).

## V2-15 result (11 Dec 2026, tag V215-done)
The tomorrow test: winters (165 steps, set by the oracle pilot) with a season sense as warning. **No.** LONG (discount
0.995) got worse (fill-up -5.7, survival -0.039; still recovering at 1M: inconclusive by the curve rule); FREE ate more
(+11.2) and survived winters slightly better, but the same without a meaningful warning (signature -0.005; probes AO +11.5
= WO +11.4): a general eat-more habit, not anticipation. RULE (told when) +26.1, survival +0.425: the body can do it.
Both learners lost home skills (A5s -0.14 / -0.07). Blind recompute identical. Reading: credit over time is the wall.

## V2-16 result (12 Dec 2026, tag V216-done)
Hunger that remembers: a 6-weight slow predictor of the hunger deficit, felt as hunger above its baseline. **No.**
ANTIC = FREE (fill-up +11.2 vs FROZEN, P4 vs FREE -0.0, probes AO = WO); the predictor learned a *negative* weight on the
season sense in every seed (W -6.25, U -5.24), so it stayed silent. Likely build faults (after the data): death counted
as no further hunger; felt hunger too weak to exceed real hunger; a one-moment linear readout cannot tell time to winter.
Blind recompute matches. The idea is not yet fairly tested.

## V2-17 result (12 Dec 2026, tag V217-done)
Hunger that remembers, fixed (death = the worst hunger; felt hunger on a natural scale; slow traces of every sense; a
gate first, passed). **Yes, for the first time:** ANTIC2R (felt and hurts) passes all four primaries: fill-up +28.6 vs
FROZEN, season signature vs U +0.094, past the last winter +0.387, fill-up vs FREE +17.4 (16/16 seeds each); it reaches
the written rule's level (180 energy, 0.47 survival) by learning. ANTIC2 (felt only) passes P1, P3, P4 but misses P2
(+0.012 [-0.009, +0.033]). Probes show anticipation in both (warning without winter +27 vs winter without warning +11).
Memory weight on the slow season trace +93 in W, -23 in U. Cost: A5s -0.10 vs FROZEN (home and detours kept). Blind
recompute matches. The wall of V2-15/V2-16 moved: a slow, felt memory of one's own hunger carries the lesson across the
gap.

## V2-20 result (13 Dec 2026, tag V220-done)
Does preparing for tomorrow hold up, untrained? **Yes** in longer winters (onset +26.6 vs FROZEN, past the last winter
+0.159), three winters (+27.9, +0.233; he prepares for every winter) and scarcer food (+12.6, +0.030): HOLDS true. **No**
with a warning half as long (P2 +0.0; no anticipation in the probes): the slow memory needs time to build. In longer and
repeated winters ANTIC2R matches or beats the written rule. Blind recompute matches every primary number.

## V2-21 result (13 Dec 2026, tag V221-done)
The mind reader: Bob's wanting map split exactly into a feeling-free base pull (W0, split into attraction W0+ and
constraint W0-) and one piece per feeling; variants re-planned on 1.5 million readings. The reader works (positive
control 4/4). **V2-17 confirmed from inside:** the hunger share of the pull at food rises in late autumn (+0.357) and
unplugging the memory lowers food-ward moves beyond matched noise (+0.092). **No own-goal candidate:** the feeling-free
pull is a gentle frontier-chasing attraction (ring weights) that outlives every need in FROZEN and FREE and is not the
curiosity feeling, but moves him less than matched noise (C1 fails everywhere); learning to prepare for winter made it
weaker and curiosity-like. Blind recompute matches.

## V2-22 (running from 13 Dec 2026, tag V222-frozen)
Can that pull grow into a goal? EDGE (food appears where nobody has looked for long) vs RANDOM-FOOD (same food, random
places) vs HOME, then 250k steps of extinction at home; primary: the sated frontier pull at B250, EDGE - RANDOM-FOOD.

## V2-22 result (13 Dec 2026, tag V222-done)
Can the edge pull grow into a goal? **No, it never grew.** After 500k steps where food appeared where nobody had looked,
EDGE Bob leaned to the edge no more than RANDOM-FOOD Bob (A500 −0.036 [−0.074, +0.005]); nothing to retain at B250
(+0.017 [−0.021, +0.052]); no difference in cost, flexibility or the reader. Learning changed the brain the same way in
every arm. Reading: reward credits "go to seen food", not "go where nobody looked"; growing an own pull may need
exploration credit or a habit-like system. Blind recompute matches.

## V2-23 result (14 Dec 2026, tag V223-done; blind recompute matches)
A faster sense of tomorrow: NO. Traces at 25/100/400 (MULTI) against 100/400/1600 (SLOW) and V2-17's single trace (ONE), SHORT onset energy MULTI - SLOW -2.41 [-5.51, +0.57], MULTI - ONE -2.28 [-4.65, -0.08]. Every speed is used (clamps: no25 +4.9, no100 +8.0), but the felt hunger in late warning halves (SHORT 0.05 vs 0.10), so Bob feels winter coming less, not sooner (W survival -0.12). ONE reproduces V2-17. Next for the short warning: several discounts, not input speeds.
