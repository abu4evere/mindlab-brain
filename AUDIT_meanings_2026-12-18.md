# Audit: where did we write a meaning instead of letting Bob learn it? (18 Dec 2026)

**Why:** the creator caught that V2-31 and V2-32 wrote the meaning of the pain cry straight into Bob's memory ("we do not
write the meaning of things directly"). The creator asked to recheck the whole environment, filter it through the
council, and double-check with Antigravity. **No study runs until this is settled.**

**The rule being checked** (CLAUDE.md, the creator): nature is programmed, culture and meaning are written by nobody;
program the body (feelings, senses, physics), not the decisions; no named inventions, recipe chains or rewards.
Allowed: physics of the world, the body's senses and feelings (energy, tiredness, pain), general learning machinery.
Not allowed: telling Bob what a thing means, what to do about it, or giving him knowledge he did not gain.

Scope: the Bob in use (Mind Lab `fast/` engine: `life.cpp` childhood, `adult.cpp` adult phase and tests, the
`brain_v2/V22x-V232` study drivers). ACL's own world (v17) has its separate invention-name test and is frozen.

## A. Clear violations (meaning or decisions written by us)

**A1. The pain cry's meaning (V2-31, V2-32).** `fast/adult.cpp:351` (companion) and `:401` (pair): every heard cry is
added to the watched sickness table, i.e. "a cry = the other is sick" is written in. Bob never had to learn what the
sound means. Fix: a cry is a sound event with no built-in meaning; Bob hears his own cry when he is sick and his memory
learns what the sound goes with (the same general what-and-when rule as for foods); how far he trusts others' cries is
learned from his own experience.

**A2. The scripted parent in childhood (every Bob since W3d/BEST).** `fast/life.cpp:614` (`script()`, a copy of
`workbench/W3/world3.py:278` `Script`) and `:697-703` (while the parent is present, the child takes a supervised copy
step toward the parent's move every 4th step, weight 0.5 fading to 0 at 2.4M of 4M steps). The parent is a hand-written
policy: eat when energy < 120 (walking to cells marked food), rest at the shelter when tiredness > 80, otherwise explore
unseen then stale cells. So the child's first behaviour is a copy of decisions we wrote. It fades, and the adult learns
by reinforcement afterwards, but the start is written.

## B. Likely violations (knowledge Bob did not gain)

**B1. The reflexes know which cells are food and which is the shelter.** `fast/adult.cpp:759-795` and
`fast/life.cpp:307-343`: the hunger reflex walks to the nearest cell the world flags as food (`m_food`), the sleep reflex
to the cell flagged as shelter (`m_shelter`). Bob's own meaning table learns what each colour does (fed, rested, blocked,
hurt), but the reflexes bypass it and use the world's true labels. (In V2-32 this is also why hungry Bobs walked into
poison: the reflex treats any food cell as food.) Fix options: reflexes act on Bob's learned meanings (go to what his
table says feeds him), or the reflexes become feelings only (hunger as a drive, no walking rule).

**B2. "The other's experience counts like mine" (V2-31, V2-32 watched memory).** `fast/adult.cpp:270`: the other's seen
bites feed a copy of HAZ's tables, harm counted in full and a seen safe taste counted as half an own bite (a fixed 0.5).
That others are like me, and by how much, is written. Fix: one memory for all events (own bites, seen bites, sounds), with
how much each kind of evidence predicts harm learned from experience.

**B3. Imitation of an informed Bob (V2-26 COPY, not in the current Bob).** `brain_v2/V226/v226.py:285-288`: a supervised
copy step toward the demonstrator's move when it is in view. Imitation as a learning bias may count as body (infants
imitate), but the arm also chose who to copy. Not used after V2-26; noted.

## C. Probably acceptable (body, physics or general learning machinery) - for the council to judge

- **C1. The caution with new food (WARY, V2-30d):** an innate wariness of the never-eaten, its size pi learned from
  experience. A temperament (body), with the amount learned. Note: it is applied to "food colours", a category the world
  provides.
- **C2. The what-and-when memory (HAZ) and the blame rule (MEAN):** general machinery that links any eaten colour to the
  body's own sickness by statistics, and moves the planner's weights at a sickness. The content is learned.
- **C3. The map's channels:** wall, unseen, food, shelter, staleness, hurt. The values are the meaning table's learned
  predictions per colour (blocked, fed, rested, hurt), so the channel set is the body's four consequences (bump,
  energy, tiredness, pain); colours are new on every land. But `code_at` sorts cells into food / shelter / wall codes
  from the world's truth before learning (see B1).
- **C4. Rewards:** drive reduction (energy and tiredness) and a small curiosity term (reduced uncertainty); death at least
  as bad as the felt state before it. Feelings.
- **C5. Bump lessons, Y (imitate own recent window after strong relief), FR (replay own windows):** learning from own
  experience.
- **C6. The scripted companion (V2-31):** part of the environment, not of Bob.

## What happens next
1. The council (ChatGPT, Gemini, DeepSeek, Grok) checks this list and looks for anything missed.
2. Antigravity checks the code independently (request: `AUDIT_REQUEST_antigravity.md`).
3. The creator decides what to fix and in what order; V2-32 stays paused (its fix of A1 is already agreed in principle).

## D. Found after the council (the creator, 18 Dec 2026: "Bob's eye should see in 1D dimension since he is living in 2D")
**D1. Bob's eyes are a god's-eye view.** `fast/adult.cpp` and `fast/life.cpp` `write_view`: Bob sees the 3 x 3 square
around him from above, written straight into a perfect map memory, and he always knows his exact cell. A creature inside
a flat world would see a 1D strip (walls hiding what is behind them, far things fainter) and would have to build any
map himself from what he sees and how he moves. The map and his position are handed to him.

## The order of the fixes (the creator, 18 Dec 2026: "we will go back and fix all these mistakes one by one in order")
Each step is a frozen study with the creator's yes, the council, checks and a blind recompute, as always.
1. **Childhood without a teacher, reflexes only on the spot (A2, B1).** Remove the scripted parent and the walking
   reflexes (eating on contact stays: it is physics); a nursery world instead (plenty of safe food, slow hunger, the
   shelter near), made harder step by step. A 2 x 2 test: the old Bob, no parent, no walking reflexes, neither.
2. **Caution for anything never met (C1).** The wariness applies to every colour Bob has not yet met, not only to the
   colours the world knows are food.
3. **Sounds with no built-in meaning; trust in others learned (A1, B2).** Bob hears his own cry when he is sick and
   learns what the sound goes with; how much the other's experience predicts his own starts at 0 and is learned.
4. **1D eyes (D1).** Bob sees a strip; a built-in map-builder (geometry only) turns strips and his own movement into his
   map. Later, perhaps, a learned map-builder.
5. **Then V2-32 (two learning Bobs) again**, with the fixed Bob.
Open for the creator: C3 (Bob sees per-land colours, i.e. appearances; the council judged it from unclear wording).
Antigravity's independent audit (`agents/tasks/T004.md`) is still to come and may add items.
