# Much bigger networks (2 January 2027)
Written 02:42, before the first practice life and before the first counted one.

**Why.** Everything in the memory work was seen in small networks, about 10,000 to 27,000 weights. The first question of a reader: does it hold for bigger ones, or does one network that is big enough no longer need separate ones? The creator, 2 January: "is it possible to try in big networks?", and then: "yes run the bigger networks, ask council first".

**The learner and the rooms** are those of `plain_learner_v1.md`, unchanged: a plain Q-network (double, two hidden layers, store of 5,000 moments, one batch of 32 after every step, .95, one move in twenty by dice), paid only by the fall of its own hunger; eight foods, four good, two rules in turn, five levels (none, a quarter, half, three quarters, all). Two things change: the width of both hidden layers, and how fast the networks learn. `portable/studies/fair_memory/big.py`; at 64 units and the old rate it is the old learner bite for bite (`big.py check`).

**Sizes of one network:** 64 units (9,286 weights, the old one), 256 (86,278, 9 times), 1,024 (1,131,526, 122 times).

**The arms.**
- **one** (64, 256, 1,024): one network.
- **bank** (64, 256, 1,024): up to six; one at a time lives and learns; it notices by itself from its wrong guesses about meals, as before.
- **told** (64, 1,024): one network for each rule, and it is told which rule holds.
- **onetold** (64, 1,024), new: ONE network that is told the same, through two more inputs, with a store of 10,000, as much as the two networks of told have together.

**How fast they learn.** A big network may need a slower rate. So one and bank of every size choose their own, in the same way: .001, .0003 or .0001 (at 64 units .003, .001 or .0003), on six practice lives (71,900,050 to 055, never counted) at none, half and all; the rate with the best mean of survive is taken. If it is the first or last of those tried, one step further is tried, once. told and onetold take the rate that one of their size chose. Nothing else is chosen.

**The lives.** 24 new ones, 71,000,288 to 311, on every level in every arm: 1,200 lives.

**Lines** (survive, 99 in 100, the same bootstrap; `count_big.py`).
- **B1, the main one:** the slope over the five levels of bank minus one, both of 1,024, is above 0.
- **B2:** at all, the bank of 64 above one network of 1,024.
- **B3:** at a quarter, one of 1,024 above the bank of 1,024.
- **B4:** at all, one of 1,024 above one of 64.
- **B5:** the slope of the bank of 256 minus one of 1,024 is above 0. This bank can never hold more than 517,668 weights, less than half of its rival.
- **B6:** at all, told of 1,024 above onetold of 1,024.

B1 and B5 yes: in this learner the trend holds at 100 times the size, and it is not a matter of more weights. B1 no: the paper says that it was seen in small networks only. B2 no: then one big network does here what separation did, and the paper's main sentence must change. **B6 no:** then the gain may come from knowing which rule holds and not from weights of one's own, and the paper must say so; B6 yes: a network and a store of its own for each rule are worth something beyond knowing it (the two cannot be told apart here). With 24 lives a no never means "the same".

Beside, without a line: 256 units, coming back, told of 64 against onetold of 1,024 (the few weights against the many), false switches, how many networks, weights and learning steps.

**What it does not say.** A million weights is small beside what others use. Store, batch and learning steps stay the same, so a big network may be learning less than it could. One kind of learner, the same small rooms. Never: "no single network, however big, can replace separate ones".

**The council before the run** (about 02:39, two rounds, opinions, not sign-off). ChatGPT: separation mixes knowing the rule with weights of its own (so onetold and B6 are here); its second round: and with a store of its own (so onetold has the double store). DeepSeek: a bank of six may hold six times the weights (so B5; it does not learn more: one network learns one batch after each step); every arm must choose its rate in the same way, as Grok said too (done). Gemini: six practice lives are few and noisy (true, said here); report the false switches (done). Grok answered the first round only (free limit).

**Guesses** (B1 to B6, of 100): mine 85, 90, 50, 25, 85, 50; ChatGPT 85, 90, 55, 30, 85, 60; Gemini 75, 85, 65, 25, 80, 50; DeepSeek 85, 88, 60, 25, 80, 35; Grok 70, 55, 65, 80, and no answer for the last two.

Signed off by the assistant on the creator's word of 2 January ("yes run the bigger networks, ask council first"): chance that it is valid and answers its question, 80 in 100.

**Speed, 04:20, before any counted life.** The lives of 1,024 units did not end within 27 minutes. The reason: the memories of silent units shrink below 1.2e-38, and a processor is many times slower with such numbers. Now they become zero (`quick()` in `big.py`). Six stored practice lives (one and bank of 64, bank of 256) were lived once more and are the same, every number in their files except the seconds; a life of 256 takes 14 seconds and not 74 to 88. Nothing else is changed.

**Memory, 04:59, before any counted life.** At four at a time the PC ran out of memory and most practice lives of 1,024 units broke off (04:27 to 04:52); nothing of a broken life is stored. Now a life waits while less than .7 GB is left, and a life that breaks off is lived again from its start, which is the same life (checked on a stored one).
