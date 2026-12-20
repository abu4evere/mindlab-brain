# The portable brain for Bob: design draft v1 (19 Dec 2026)

Synthesised by Claude from the design talk with the creator (19 Dec 2026) and four council rounds (death, purpose,
planner, learning; `roundtable_*_2026-12-19.md`). Not frozen; for the council's filter (round 2) and the creator.

## Why
Bob must be a base mind like the human brain: put into any body or world (Mind Lab, Crafter, ACL, even a bodiless data
agent), it figures things out and survives (the creator: "Bob should survive anywhere"). Every skill must survive in
other worlds and bodies, not be tied to one world. Today's Bob is not portable: his map is a fixed 15x15 grid in the
world's coordinates, his meaning table is keyed on colour codes, and his planner knows only 4 written grid moves;
Crafter needed a translator that wrote meanings, and learning in Crafter erased his Mind Lab skills.

## Principles
1. Program the body, not the decisions; no meanings written in; nothing in the brain belongs to one world.
2. The body-brain contract: a body gives the brain (a) unlabeled sense streams, (b) a few need signals that feel good or
   bad, (c) a list of anonymous actions. Sizes are runtime numbers. The brain never knows what any of them "are".
3. Built in: body feelings (each body brings its own; their badness is innate, like crying) and one brain drive,
   **learning progress** (getting better at predicting or controlling feels good). Everything else is learned.
4. Death belongs to the body, not the brain. While the base is built, Bob respawns; once it exists, one finite life in
   which recoverable failures (collapses) cost irreversible lifetime; no written fear of death.

## The parts
1. **Senses in:** the body's streams pass through a small learned encoder into a compact code (tens of numbers).
   Pain is any sense pushed past its limit (a body law, later).
2. **Action model (imagination's engine):** learns, after every action, to predict the next code and the body changes
   from the current code and the anonymous action (one step; later 2-4-step consistency); keeps its own uncertainty
   and a few outcome modes ("changed" vs "no effect"), so "blocked" is just a learned outcome.
3. **Situation memory (the self-built map, generalised):** a graph of situations met and the actions that linked them,
   with frequency, body effects and reliability; built from his own experience, growing as he explores; in Mind Lab it
   looks like a map, in Crafter it also holds crafting steps. Fast to write; a collapse wipes its local part.
4. **Meaning memory:** links anything sensed (any pattern, any sense) to what follows for the body, at short and long
   delays, updated on surprise; similar things get similar guesses; kept across lives.
5. **Planner, two ways:** imagining (short look-ahead, 3-6 steps, only over the most promising actions, scored by
   predicted body relief + learning progress; act the first step, then look again) and habits (fast learned action
   values for practised situations). Long reach by value sweeps over the situation graph (MoveVIN's value iteration
   generalised to learned edges) or a learned value.
6. **Arbitration:** each system tracks how reliable it has been against real outcomes; habits act when familiar and
   reliable; imagining takes over on surprise, novelty, high stakes or safe boredom; both unreliable -> cautious trying.
   Imagination never certifies its own accuracy.
7. **Learning:** two speeds: a fast episodic memory (a single strong event changes behaviour at once, recalled by
   similarity) and slow consolidated weights; replay of old and new experience, more in rest (dreaming), as the first
   defence against forgetting; habits trained on real experience first, imagined later and down-weighted; plasticity
   kept by renewing long-unused units, a learning-rate floor, bounded weights; the special rules of today's Bob (bump
   lessons, 15-step relief imitation) replaced by general prediction learning.
8. **Learning progress:** max(0, older error - current error) on comparable held-out experience, per kind of situation;
   requires sustained improvement; ignores mastered things and uncontrollable noise; no credit for forgetting and
   relearning.
9. **Social learning (later, ACL):** other Bobs only through his own senses; he learns by himself whether another's
   outcomes predict his own; no given cry meanings, trust numbers or success scores ("no arrow from Bob to Bob, only
   body to body", the creator's drawing).

## Tests
- **First experiment (ChatGPT):** five anonymous buttons whose effects change on every land; no movement knowledge.
  Can Bob discover what his body does, plan with it, and adapt when it changes?
- Gates: scrambled action IDs and sense channels give the same learning; physics changed mid-life is noticed and
  relearned; a tiny non-spatial lock-and-key puzzle; an unlearnable noise source is sampled then ignored.
- **Newborn test:** the same brain learns Mind Lab and Crafter from zero, clearly above random.
- **Grown-up test:** Mind Lab -> Crafter -> Mind Lab: retention >= 90% of prior above-random Mind Lab performance,
  Crafter learning >= 20% faster than a newborn, quick recovery on return.
- **Long life:** late-life learning speed >= 80% of early-life.
- **Own goals (later):** identical newborns in a rich comfortable world develop different lasting interests.

## Build order (proposed)
1. Anonymous action effects (the button world). 2. One-step imagination. 3. Short multi-step plans. 4. Habits and
arbitration. 5. Situation memory and long reach. 6. Learning progress. 7. Two-speed learning and replay. 8. Newborn
and grown-up tests across Mind Lab and Crafter. Each a frozen study with checks, as always. Paper 1 stays on the
current clean Bob in parallel.

## Constraints
Ordinary CPUs; small brains (a few thousand numbers, plus an encoder for Crafter's pixels); the C++ engine where speed
matters; every study frozen, blind-recomputed.
