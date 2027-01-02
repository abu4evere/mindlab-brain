# Another kind of learner (1 January 2027)
**Why.** Everything we say about one wide network and separate networks was seen in one kind of agent: it learns a model of its world, imagines some steps ahead and is curious. A reader will ask whether the crossing belongs to that agent or to the question. So the same rooms are given to a learner that shares nothing with it but hunger.

**The learner** (`portable/studies/fair_memory/plain.py`). A plain Q-network (Mnih et al. 2015; double, van Hasselt et al. 2016): two hidden layers, no model, no imagination, no curiosity, no memory of the last steps. It sees what the other agent sees, and its hunger. What it is paid is the fall of its own hunger, nothing else. Store of 5,000 moments, one batch of 32 after every step, .95 for the next step, one move in twenty by dice. These numbers are common ones and were written down before the first life; none was changed. Where nothing changes the single network lives 100 and 95 in a hundred (trial Bobs 71,900,040 and 041, never counted).

**The arms.**
- **single**: one network, 64 and 64 units (9,286 weights).
- **wide**: one network, 128 and 128 units (26,758 weights, more than two of the small ones together).
- **wide_store**: wide, with a store of 10,000 moments, as much as two networks have together.
- **bank**: one network at a time lives and learns, each with a store of its own. It notices by itself. At every meal that is clearly felt (hunger moves by .08 or more) it is noted whether each network expected good or bad. If the one that lives was right at 9 of 10 and is then wrong at 3 of 4, the network that was right at 3 of these 4 takes over; if there is none, a new one is born (at most 6).
- **told**: one network for each rule, and it is told which rule holds.

The bank was mended once on trial Bobs: at first every meal counted, and with a nearly full stomach good and bad can hardly be told apart, so it raised false alarms where nothing changed. Seen of the trial Bobs: single where nothing changes, bank at none, half and all. **Wide and told have not been looked at anywhere.**

**The world.** The rooms of `steps_between_v1.md`, unchanged: eight foods, four good, two rules in turn, five levels (none, a quarter, half, three quarters, all). Its lives are not counted yet while this is written.

**How good or bad is expected.** Every network in every arm has beside the worth of each move a second output, the change of hunger it expects at once from that move; both are learned from the same batch. Only the bank uses it. In every arm one network learns one batch after each step, so the wide ones do about three times the arithmetic of the bank.

**The lives.** 48 new ones, 71,000,240 to 287, on every level in every arm: 1,200 lives. Checked with 71,900,045 (`plain.py check`): single, bank and told are one life until the first change; the sizes are as written; the gradient agrees with small steps.

**Lines** (survive, 99 in 100, the same bootstrap; `count_plain.py`). The gap is bank minus wide.
- **P1, the main one:** the slope of the gap over the five levels is above 0.
- **P2:** at all, bank above wide.
- **P3:** at a quarter, wide above bank.
- **P4:** the slope of told minus wide is above 0. Told needs no noticing, so this asks about separation alone.

P1 yes: the trend is not a thing of the one agent. P1 no: the paper speaks of one agent only, and says so. P1 yes and P4 no: then it may only be that a big change is easier to notice. Beside, without a line: told against wide and bank against wide_store at every level; false switches (every switch where nothing changes, and those later than 300 steps after a change); coming back; the bites of each kind; how often the bank kept a second network; where the gap crosses zero.

**What it does not say.** Two kinds of learner are not all kinds. Both live in the same small rooms, and both are small. The bank's rule here is a simpler one than in the other agent, so the sizes of the gaps are not to be compared between the two, only their direction.

**Guesses** (P1, P2, P3, P4): mine 80, 85, 60, 80; ChatGPT 75, 65, 70; Gemini 85, 80, 70; DeepSeek 55, 70, 50 (the council was asked before P4 existed).

**The council before the run (20:02, opinions, not sign-off; Grok did not answer, its free limit).** ChatGPT: a full turn is easier to notice than a part of one, so the slope may come from the noticing; test the same slope for told (done, P4); say how good and bad are predicted (done). Gemini: more networks have more store (done, wide_store); count the false switches (done). DeepSeek: more weights and more work in the bank (wide has more weights than two of the networks and does more arithmetic; with three or more networks the bank has more, so the number is shown); a bank that never keeps (not done: it was tested in the other agent); a straight slope can miss a bend (every level is shown, and where the gap crosses zero).

Signed off by the assistant under the creator's word on the paper (1 January 2027: "we should continue like that"; "keep working yourself"): chance that it is valid and answers its question, 80 in 100.
