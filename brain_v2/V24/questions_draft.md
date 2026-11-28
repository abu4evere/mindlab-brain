# V2-4 Forget the right things: sleep replay with importance tags (Brain v2, step 4): DRAFT for the council

Drafted 28 Nov 2026 (EST) at the creator's request, after V2-3. The creator, in chat: "how bob's brain decide what to
forget? ... humans forget things happened long time ago but still there are some things we still remember such as some
events fears ... how bob's brain forget things that are unnecessary and keep the ones necessary" and then "yes turn it
into a plan and ask council".

## Why this study
- V2-2 and V2-3 hit one wall: when the adult walker (RMS, W3n's DriveVIN, about 380 weights) keeps learning, some old
  abilities wear away. In V2-3 (1M steps in B250 = food regrowth x1.25) no arm gained clearly in B, and the Bob Profile
  gate failed for every arm, even learning 10x slower (SLOW). The EWC anchor kept more than plain learning but no more
  than SLOW; rehearsal did not help; naive replay (the frozen walker's old segments with their old returns, fed into the
  actor-critic) collapsed all 16 walkers.
- Nothing in the walker's weights decides what to keep: every update moves every weight. (Its fact tables do decide
  since V2-1: a confident belief that is contradicted is reset.) Brains keep what matters by (1) a fast store (the
  hippocampus) beside a slow learner (the cortex); (2) replay of the store during sleep, mixed with old memories;
  (3) emotional tags (surprise, danger, reward) that make some memories replayed and kept far more; (4) use: what is
  recalled again stays.
- New clue from V2-3: the two probes lost by every arm, R2 (a detour to food, hungry, **no reflex**) and A5s (whole
  lives **with no reflexes**), are exactly the probes where the written reflexes are off. During learning the reflexes
  act, so the brain's own share of those skills is never practised and can wear away unseen (GPT's V2-3 limit: written
  reflexes may mask brain decline). A memory store with the old walker's own choices could protect exactly that share.

## Question
Can a sleep-time replay of the old walker's memories, weighted by how much each moment mattered, let the walker keep
learning in a new world without losing its old abilities, and do the importance tags matter?

## World, walker, learning (as V2-3, so V2-3's arms are reused)
B = B250 (W3r's lands, food regrowth x1.25, nothing else changed; amendment A1 of V2-3), 16 seeds = RMS 1-16, 1M steps
of adult learning in B, W3's actor-critic and the drive reward unchanged, the reflexes acting, the same test lands
(B 997001-050, home 910001-050) and the same Bob Profile (8 tests). **FROZEN, FREE and SLOW are V2-3's runs, reused**
(same code, same seeds, same streams); a check reproduces FREE seed 1 to its 100k log row exactly before reuse.

## The memory store (the "notebook"), recorded before any learning
20,000 home states from the frozen walker's own home lives (lands 84,000,000 + 1000 x seed + i, not any test land),
the reflexes acting as in its life. For each state: the map, levels and cell; **the old walker's own action
probabilities pi_old (its choice, even where a reflex overrode the move) and its value v_old**; and an importance tag.

## Consolidation ("sleep"), the fix for V2-3's replay
No stored returns, no policy-gradient on old actions. A consolidation update takes 64 states from the store and pulls
the current walker's choices toward the old walker's on those states: logit gradient (pi_now − pi_old) (cross-entropy
to pi_old, i.e. distillation of the old policy) plus the critic toward v_old (weight 0.5), through W3's own clip and
step. **Dose, fixed now:** one consolidation update for every B update (V2-3's REPLAY dose). The owed updates build up
while awake and are paid when the walker next sleeps (the sleep reflex holds it at the shelter; measured on 10 pilot
lives: 1-6% of a life) or at the life's end if it never slept. (The timing is the story; it is not itself tested.)

## Arms (16 seeds each; 3 new x 16 = 48 runs)
- FROZEN, FREE, SLOW: V2-3's, reused.
- **SLEEP:** consolidation on states drawn uniformly from the store.
- **SLEEP-TAG:** drawn with probability proportional to (tag + 0.01)^0.6 (prioritised replay's usual form). Tag, set
  now: the old walker's surprise at that moment, |TD error| = |r + 0.97 v_old(next) − v_old(now)| (good or bad: what
  hurt, what helped, what was unexpected). A danger tag (energy below the hunger line, or the last 100 steps before a
  death) is the named alternative; the council picks one, not both.
- **SHAM-TAG:** the same skew, with the tags shuffled among the stored states (tests that it is the tag's meaning, not
  the uneven sampling, that helps).
- **NOISE (no training; a check on the probes):** RMS with Gaussian noise on every weight, scaled so the distance from
  RMS equals SLOW's mean drift at 1M (0.20) and FREE's (0.76); Bob Profile and home survival only. If random weight
  changes of SLOW's size already cost R2 and A5s as much as SLOW lost, those probes measure fragility to any change, and
  that is reported beside the primary (the gate itself is not changed).

## Measures (to be fixed after the council)
- **Primary, per new arm, both parts needed:** (1) no home loss: the Bob Profile vs RMS with no test's 95% lower end
  below −0.05 (V2-2's rule), AND home survival arm − FROZEN lower end above −0.03; (2) learning not blocked: B survival
  arm − FREE lower end above −0.03. The question is answered YES if SLEEP or SLEEP-TAG passes both.
  (Why not "gain over FROZEN" as in V2-3: FREE itself did not gain clearly in B at 1M, so the useful question now is
  "keep everything while learning as much as plain learning does".)
- **Do the tags matter (key secondary):** SLEEP-TAG − SLEEP and SLEEP-TAG − SHAM-TAG on the Bob Profile mean and on home
  survival; YES if both lower ends above 0.
- Against SLOW (V2-3's dominance rule, unchanged); B survival arm − FROZEN; the 250k and 500k snapshots; weight drift;
  the probes R2 and A5s alone; NOISE beside SLOW and FREE.
- Per seed the mean over 50 lives; paired by seed; 95% bootstrap over 16 seeds, 10,000 resamples, generator seeded
  V24_SEED = 20261202. Frozen analysis script committed before any test life; blind recompute.

## Checks before data
Consolidation with dose 0 = FREE bit for bit; with the store recorded from the current weights and no B learning, the
consolidation gradient is 0 at RMS (pi_now = pi_old); tags and sampling as stated (SHAM's tag set is a permutation of
TAG's); the store contains no test land; determinism; resume; FREE seed 1 reproduced to its 100k row.

## Limits (written now)
B looks exactly like home (only regrowth differs), so keeping the old choices and learning new ones pull on the same
situations; a B with a visible context cue would be fairer to any protection but would break comparability with V2-3.
One tag at a time; "use" (memories that are recalled stay) is not built; the walker is tiny (about 380 weights), so a
capacity limit may cap any protection; 1M steps is not a lifetime.

## Expected (before data)
SLEEP passes both parts: about 30%. SLEEP-TAG passes both parts: about 35%. The tags matter (SLEEP-TAG beats both
SLEEP and SHAM-TAG): about 25%. NOISE at SLOW's drift costs R2 or A5s beyond −0.05: about 40%.

## Cost
48 runs of 1M steps (about 4.5 h each plus the sleep updates, about +50%) and their tests, plus NOISE's 2 x 16 x 8 Bob
Profile tests: about 12-16 h on the three machines; well before the cloud credits end (19-20 Dec).

## Questions for the council
1. Is distillation toward the old walker's own choices (pi_old, v_old) on stored home states the right fix for V2-3's
   replay failure, or should it be CLEAR-style (V-trace + behavioural cloning) or critic-only?
2. Which importance tag: surprise (|TD error|) or danger (low energy / before death)? Is SHAM-TAG the right control?
3. Is the primary right (no home loss AND B survival not worse than FREE), given that FREE did not gain clearly in B?
4. Keep B250 for comparability with V2-3, or add a visible context cue to B?
5. Is the NOISE check worth it, and should anything change if it shows R2 and A5s are fragile to any change?
6. Dose: one consolidation update per B update, paid in sleep — too much, too little, or should it be a second level?
7. Anything missing or to cut?
