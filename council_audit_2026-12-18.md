# Council on the meaning audit (18 Dec 2026)

The advisers' opinions, **not sign-off**; the creator decides. Question: `council_audit_q1.txt` (the same text to all
four, each in a new chat: ChatGPT, Gemini, DeepSeek, Grok Fast). Audit: `AUDIT_meanings_2026-12-18.md`.

## Verdicts

| item | ChatGPT | Gemini | DeepSeek | Grok | Claude's code check |
|---|---|---|---|---|---|
| A1 cry meaning written | violation | hard violation | violation | violation | confirmed (`adult.cpp` comp_step, pair_tick) |
| A2 scripted parent, supervised copying | violation | violation | violation | violation | confirmed (`life.cpp` script(), imitate) |
| B1 reflexes walk to world-flagged food / shelter | violation | hard violation ("the largest break") | violation | violation | confirmed (`adult.cpp`, `life.cpp` Reflex) |
| B2 "others count like me", fixed 0.5 | violation | moderate violation | violation | borderline | confirmed |
| B3 V2-26 copying an informed Bob | violation | historical violation | dormant; remove | violation | not in the current Bob |
| C1 innate caution, pi learned | conditional | acceptable, with a catch | violation as stated | acceptable | **the catch is real:** the caution applies only to colours the world knows are food (`adult.cpp:423` food_code) |
| C2 harm memory + blame | acceptable | acceptable (blame borderline) | acceptable | acceptable | own bites and own sickness only |
| C3 map channels after sorting cells by kind | partial violation ("may contaminate almost every experiment") | violation | violation | partial violation | **disputed, see below** |
| C4 drive reduction + curiosity | acceptable | acceptable | curiosity borderline | acceptable | feelings |
| C5 own bump lessons, own replay | acceptable | acceptable | acceptable | acceptable | own experience |
| C6 scripted companion as environment | conditional | acceptable | acceptable | acceptable | environment only (but its cries fed A1) |

**On C3 (checked in the code):** `adult.cpp:476` gives each kind of thing (wall, food, shelter, the new foods) its own
colour code, drawn at random on every land; Bob's meaning table learns what each colour does (blocks, feeds, rests,
hurts) from experience, and the map shows those learned predictions. So Bob sees *appearances*, not labels: things of
different kinds look different, as in nature. The councillors judged my wording ("sorted into food / shelter / wall
codes from the world's truth"), which made it sound like labels. What is genuinely leaked is narrower: other parts of
the code (the reflexes B1, the parent A2, the caution C1) use the world's knowledge of which appearance is food or
shelter. This is for the creator to rule on.

## Leaks the council named that we had not listed (to check)
- **The caution's category** (Gemini, ChatGPT): see C1, confirmed.
- **Perception handed over as clean events** (Gemini): the other's bite arrives as a ready "(colour, bite)" record, not
  as something Bob must notice. Part of A1 / B2.
- **Cross-life knowledge** (ChatGPT): pi carries across lives of one Bob's training; fine if it is one Bob learning
  across episodes, but it should be named as such.
- **World regularities that give away meaning** (Gemini, ChatGPT): the poison always harms at exactly D steps, nothing
  else ever causes sickness, the companion only ever cries from poison. These are physics we chose; they make learning
  easy but write no meaning. Noted.
- **A test for the future** (ChatGPT): swap the simulator's hidden labels while keeping every sensation and consequence
  the same; with the same randomness, Bob's actions and learning must not change. Any difference is a leak.

## Fixes the advisers propose
- **A2 (the parent):** remove the teacher; "give childhood protection, not instructions" (ChatGPT): a nursery world
  with plenty of safe food, slow hunger and a near shelter, made harder step by step (all four). Later, a real
  experienced Bob as a parent that the child may watch and follow if it pays.
- **B1 (the reflexes):** keep only body reflexes that act on the spot (eat what is touched, rest where exhausted,
  recoil from pain); all walking belongs to the brain (all four). Gemini: if guidance is needed, put it in physics (a
  faint smell from food, warmth from the shelter), never in labels.
- **A1 / B2:** the cry as a sound with no meaning; Bob hears his own cry when he is sick; how much the other's
  experience predicts his own is learned (initial weight 0), not fixed.
- ChatGPT's proposal: pause the social line and run "childhood without a teacher" (original Bob, no parent, no
  navigating reflexes, neither), accepting that survival may collapse at first: "the first Bob who discovers how to
  survive entirely through his own experience may be more important to ACL than the most capable Bob you have built
  so far."
