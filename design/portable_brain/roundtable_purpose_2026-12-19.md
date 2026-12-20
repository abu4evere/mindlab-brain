# Round-table: where should Bob's purpose come from? (19 Dec 2026)

Question: `council_purpose_q1.txt` (the same text to each; it includes the creator's tentative idea, labelled as his).
Every answer is that model's **opinion, not sign-off**. Condensed by Claude from the replies as read in the browser;
cited studies were not read by Claude (record only). **Grok: "Free tier limit reached", no answer.**

## ChatGPT
- Bob should be born with the **capacity to develop interests**; their content comes from experience.
- Doing nothing is acceptable as a choice; worrying only if he stays idle after meeting unfamiliar, controllable things,
  chances to improve, or another Bob doing something interesting. The question is whether he lacks wants or lacks the
  machinery to develop them.
- Build in **one more general mechanism: learning progress** (sensitivity to improving understanding); curiosity kept
  but generalised beyond places; competence (satisfaction from more control over outcomes); empowerment tested later;
  boredom, play, social comparison and imitation left to emerge / be learned.
- A fully predictable thing becomes boring; a fully random thing too (no improvement); difficult but increasingly
  understandable things sustain interest.
- The creator's example: interesting if Bob discovers by himself that another achieves an outcome he cannot, that it is
  desirable to him, and that his own actions could produce it; could grow into ambition, admiration or competition.
  **Never give Bob another's success score or improvement label** (that would repeat the cry-meaning violation of V2-31).
- Own goals = generation, selection, persistence after interruption, flexibility (a new method when one fails),
  revision. Test: identical newborns, different early experiences with several optional learnable activities, then the
  same comfortable conditions: do they develop different, lasting interests, pursue them without the curiosity reward,
  give up short-term novelty to finish what they started?
- Cited: Poli et al. 2020 (infant attention tracks learning); Baranes & Oudeyer 2013 (robots choosing goals by competence
  progress); **Leonard et al. 2017 (15-month-olds who watched adults work hard to succeed persisted longer themselves:
  supports part of the creator's example)**; Reinhold et al. 2019 (rats learn hide-and-seek in play); Péré et al. 2018.

## Gemini
- The creator is mostly right that purpose needs a rich world and others, but sitting still in a rich world means an
  inner engine for self-improvement is missing. Idle is fine in an empty world or while consolidating (like sleep).
- **Replace the "unseen place" curiosity with learning progress** (the rate at which prediction or control error falls)
  plus mild boredom (learning progress decaying in stale loops); empowerment only lightly; competence, play, social
  comparison and imitation left to emerge (no envy, status or "copy the winner" rewards). An observer driven by learning
  progress will attend to a Bob whose actions produce rich, predictable outcomes, and learn from him.
- The creator's example: sound as an emergent dynamic, risky as a rule. Risks: cargo-cult copying; monoculture; status
  traps and sabotage; a newborn watching a master sees unlearnable noise and tunes out.
- Own goals = his own model writes a target state into his planner and holds it across steps. Tests: persistence under
  distraction; ignoring an unlearnable flicker ("noisy TV"); identical newborns diverging into different "hobbies";
  protecting the conditions of a skill he chose to master, against a yoked control.
- Cited: Vygotsky's zone of proximal development; Gopnik (child as scientist); contrafreeloading; Tolman's latent learning;
  Kidd, Piantadosi & Aslin (the Goldilocks effect); the default mode network.

## DeepSeek
- Doing nothing when comfortable is **a sign the motives are incomplete**: a purely deficit-driven mind waits for the
  next discomfort; humans and animals are also growth-oriented (Self-Determination Theory).
- Build in a small set of world-agnostic signals, not a purpose: curiosity / learning progress; competence / mastery;
  empowerment; **boredom / satiety** (switching away from over-practised things; prevents the noisy-TV trap). Leave
  social comparison, imitation and the content of goals to emerge.
- The creator's example is sound in principle (upward comparison with a similar, attainable other motivates); risks:
  an unattainable other demotivates; goals becoming only externally referenced; status competition.
- Own goals: generates, selects, revises and abandons goals by his own valuation (autotelic agents). Tests: goals never
  encoded in the rewards; dropping goals without a signal; different goals in Mind Lab, Crafter and ACL; when the drive
  is satisfied, does he still pursue the goal?

## Claude's summary
- **All three agree: add learning progress** (reward for getting better at predicting or controlling) as the one new
  built-in drive, replacing or generalising today's place-curiosity; keep social comparison and imitation learned, never
  given; empowerment later and small.
- **Split:** is idling when comfortable fine (ChatGPT: yes, as a choice; Gemini: yes in an empty world; DeepSeek: no)?
  Boredom built in (DeepSeek) or emerging from learning progress (ChatGPT, Gemini)?
- **The creator's example has support** (Leonard et al. 2017, cited by ChatGPT, not read) if it emerges from Bob's own
  perception, never from a given success label.
- **Checked in the code:** today's curiosity is exactly "places not seen for a while" (the staleness average,
  `fast/life.cpp` `curiosity_level`), so it is tied to a map of places; learning progress would be portable (any
  prediction he makes).

## The creator's decision (19 Dec 2026)
"yes add learning progress". Learning progress becomes the one new built-in drive of the portable brain (generalising
today's place-curiosity); purpose itself is not built in; social comparison and imitation are learned, never given.
