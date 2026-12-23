# Has somebody already done this? The literature check for Bob (23 Dec 2026)

**Why:** the advice from the Zoom on 23 Dec was: check whether somebody has done it already.
**What was checked:** the portable brain ("Bob"), not Paper 1.

## The answer
1. **Every single piece of Bob is known.** Hunger as the only reward, curiosity from one's own progress, one brain for many bodies, senses and buttons without names, forgetting after a new game, and even most of our cure for forgetting: others did each of them before us.
2. **The whole mix: not found.** No paper found has one agent that lives on body needs *and* its own learning progress, moves from one body to another with other senses and other buttons, and is then tested for what it forgot.
3. **"Not found" is not "nobody did it".** This was a bit more than 30 searches on one day. A person who works in this field may know a paper that I missed.

**So the honest sentence is:** "we put known pieces together in one very small brain, and we measured carefully what happens". Not: "we invented a new kind of brain".

## What is new, in two sentences (draft, for the paper and for emails)
> Bob is a very small brain (about 6,800 shared numbers) that is moved only by the needs of its body and by its own learning progress, and that learns step by step while it lives in bodies with different senses and buttons.
> As far as we found, no earlier study puts these together and then measures, with copies of the same brain, what it forgets of its old world after living in a new body.

## The closest ones
How much I read: **[whole]** = the main text, or most of it. **[parts]** = the start, the end, and the places that matter for Bob. **[abstract]** = only the abstract or a search summary; not enough to cite in a paper.

### A. The six closest

| paper | what they did | same as Bob | different from Bob |
|---|---|---|---|
| **ShiftBench**, Shi, Xiao & Pan, Dec 2026 ([2612.33029](https://arxiv.org/abs/2612.33029)) [whole] | One memory network plays four small arcade games one after another, and some of them again. They measure what is lost. Also in Craftax. | Different games one after another, a small game world, forgetting measured, also without telling the network that the game changed. | Points from outside, no hunger, no curiosity of its own. All games are squeezed into the same screen size and the same five buttons. 256 cells, 15 million frames per visit. |
| **AACL**, Pan et al. 2025 ([2506.05702](https://arxiv.org/abs/2506.05702)) [whole] | The number of buttons grows or shrinks; what is forgotten is measured. | A body whose actions change, and forgetting. | The senses stay the same, the old buttons keep their meaning, points from outside, no needs. 3 to 15 million steps per task. |
| **CURIOUS**, Colas et al. 2019 ([1810.06284](https://arxiv.org/abs/1810.06284)) [whole] | A robot arm (in a computer) picks what to practise by its own progress. | Learning progress as curiosity, forgetting, a sense that goes wrong. | One body all the time, goals written by people, no needs. Forgetting is shown in one single run; ours in 96 pairs. |
| **Many needs, many selves**, Dulberg, Dubey, Berwian & Cohen 2023, PNAS ([10.1073/pnas.2221180120](https://doi.org/10.1073/pnas.2221180120)) [more than half] | An agent with 4 to 8 needs lives one long life in a grid world where the food moves. One scorer per need beats one scorer for all. | Only body needs, a grid world, one life, learning all the time, a world that changes. | One body, no curiosity drive, no model of the world, forgetting not tested. |
| **The world model remembers, the actor forgets**, Nijjer, July 2026 ([2607.19749](https://arxiv.org/abs/2607.19749)) [most] | An agent keeps *every* memory and still forgets. They look inside for the part that forgets: the predictor and scorer still know, the part that acts does not. | The same surprise as ours: the memories are there, and the skill is gone. Also a look inside, also plans written down before the runs. | Points from outside, one body, 17 million numbers, 3 runs per result. Bob has no separate acting part: he tries moves in his predictor and picks. |
| **Creatures**, Grand, Cliff & Malhotra 1996 ([report](https://www.sussex.ac.uk/informatics/cogslib/reports/csrp/csrp434.pdf)) [parts] | A computer game with little animals. Each has a brain of about 1,000 cells and 5,000 links, needs like hunger and pain, and learns while it lives, on a home PC. | A tiny brain, reward = a need gets smaller, learning during life, no big computer. **Thirty years before us.** | One kind of body, no curiosity found in the text, no test of forgetting found, a description of a game and not a measured study. |

### B. Body needs as the reward

| paper | what they did | what it means for us |
|---|---|---|
| Keramati & Gutkin 2014, eLife ([10.7554/eLife.04811](https://doi.org/10.7554/eLife.04811)) [parts] | The theory: reward = the body gets closer to what it needs. | Bob's hunger reward comes from here. Always cite. |
| Yoshida et al. 2024, PNAS Nexus ([10.1093/pnasnexus/pgae540](https://doi.org/10.1093/pnasnexus/pgae540)) [whole] | A simulated four-legged animal learns to eat two foods in balance. | Very long training on many copies, then the brain is frozen. They name learning on the spot as future work: Bob does that, in a much simpler world. |
| Yoshida et al. 2024, Neural Networks 177:106379 [abstract] | Only body needs, deep learning, two simulated worlds, with sight. | **Must be read before the paper.** The page asked for a robot check, so I stopped. |
| Yoshida, Kanazawa & Kuniyoshi 2024 ([10.1101/2024.06.03.597087](https://doi.org/10.1101/2024.06.03.597087)) [abstract] | The same idea, trained in a computer and then tested in a **real robot**: it walks, goes to food, rests to cool its motors and shivers to warm them. | Read before we buy a robot. |
| Yoshida 2017, *Homeostatic Agent for General Environment* ([10.1515/jagi-2017-0001](https://doi.org/10.1515/jagi-2017-0001)) [abstract] | One inner reward; the agent learns to eat food and avoid poison. | The name is almost our aim ("any world"). Must be cited. |
| Grimbly et al. 2026, AffectWorld ([2608.04232](https://arxiv.org/abs/2608.04232)) [abstract] | An agent in a small grid world must keep four body needs alive; it survives more when it listens most to the need that hurts most. | A small survival world with needs, like ours. One body. |
| Yoshida, Sprekeler & Gutkin 2025, review ([2507.04998](https://arxiv.org/abs/2507.04998)) [parts] | All work on body needs as reward. | It says needs and curiosity do not exclude each other, and that curiosity can help exploring. I found no example there of somebody who joined them, and the words forget, lifelong and transfer are not in it. **The best support for our mix.** |

### C. Needs and play together

| paper | what they did | what it means for us |
|---|---|---|
| Singh, Lewis, Barto & Sorg 2010 ([paper](https://web.eecs.umich.edu/~baveja/Papers/IMRLIEEETAMDFinal.pdf)) [parts] | A hungry agent in a small grid world with boxes. Out of 54,000 reward rules, the best one also cares about opening boxes, not only about food. | Hunger plus play in one agent is known since 2010, with a small table instead of a brain. |
| Magrans & Kanai 2018 ([1801.07440](https://arxiv.org/abs/1801.07440)) [parts] | "Curiosity with homeostasis". | Sounds like Bob, but it is not about a body: it means staying near what is familiar. |
| Tiwari 2025, EILS ([2512.22200](https://arxiv.org/abs/2512.22200)) [parts] | Curiosity, stress and confidence as inner signals that tune the learning. | No body needs. |
| Jin 2026, *Homeostatic Continual Learning* ([2609.13771](https://arxiv.org/abs/2609.13771)) [parts] | An idea: needs help to notice that the world changed. | An idea paper; the author says a neural network version is still to be made. |

### D. Curiosity from one's own progress

| paper | what they did | what it means for us |
|---|---|---|
| Kim et al. 2020, γ-Progress ([2007.07853](https://arxiv.org/abs/2007.07853)) [parts] | Curiosity = how much better the predictor is than a slow, older version of itself. Made so that noise does not pull. | The closest to Bob's kind of curiosity. Always cite. |
| Keller et al. 2025, 3M-Progress ([2506.00138](https://arxiv.org/abs/2506.00138)) [parts] | A model of a fish that compares the world now with the world it knows. | Close to our "curiosity that wakes up". |
| Steinparz et al. 2022, Reactive Exploration ([2207.05742](https://arxiv.org/abs/2207.05742)) [parts] | Surprise wakes exploring up again after the world changed. | The same job as our wake-up curiosity. |
| Keller et al. 2026, 24 inner drives ([2611.13113](https://arxiv.org/abs/2611.13113)) [parts] | 24 kinds of curiosity in one big agent. | No needs, no change of body. |
| Hafez & Erekmen 2024, TAPD ([2411.16532](https://arxiv.org/abs/2411.16532)) [parts] | Curious phases, then protected weights, five Atari games. | Same buttons, points from outside. |

### E. One brain, many bodies; a brain that does not know its body

| paper | what they did | what it means for us |
|---|---|---|
| Pierce & Kuipers 1997 ([paper](https://web.eecs.umich.edu/~kuipers/papers/Pierce+Kuipers-aij-97.pdf)) [parts] | A learner gets senses and motors without names and finds out what they are, for several simulated robots. | "He does not know his body" is almost 30 years old. No needs, no reward, no test of forgetting. |
| Bohlinger et al. 2024, URMA ([2409.06366](https://arxiv.org/abs/2409.06366)) [parts] | One brain walks with 16 different robots. | All bodies trained at the same time, not one after another. Joints are described to it. |
| Doshi et al. 2024, CrossFormer ([2408.11812](https://arxiv.org/abs/2408.11812)) [abstract] | One big brain, 20 kinds of robots with different senses. | Learned from 900,000 recordings, not by living. |
| Kushawaha et al. 2026 ([2607.06740](https://arxiv.org/abs/2607.06740)) [parts] | A soft robot arm gets longer or shorter; a new small part for each shape, so the old shapes are kept. | Close to our "own know-how per body", for control only. |
| Clark et al. 2026, MuSe ([2606.30988](https://arxiv.org/abs/2606.30988)) [parts] | A trained robot gets a new sense and must not forget. | Reliving old recordings helps. |
| Tang & Ha 2021 ([2109.02869](https://arxiv.org/abs/2109.02869)) [abstract]; Kirsch et al. 2022, SymLA ([2109.10781](https://arxiv.org/abs/2109.10781)) [parts] | Brains that do not care in which order their senses come (and, in SymLA, their buttons). | A way to need **no own part per body**. Interesting for "any body, any world". |

### F. Forgetting, and our cure

| paper | what they did | what it means for us |
|---|---|---|
| Isele & Cosgun 2018 ([1802.10269](https://arxiv.org/abs/1802.10269)) [parts] | Keeping mostly surprising or rewarding memories fails; an even sample works. | Our EVEN. Today's Bob ranks his memories by importance, which is close to the kind that failed there. |
| Alyahya et al. 2026, ARROW ([2603.11395](https://arxiv.org/abs/2603.11395)) [parts] | Half new memories, half an even sample of all old ones. | Our "half and half". |
| Kessler et al. 2022, OWL ([2106.02940](https://arxiv.org/abs/2106.02940)) [parts] | Shared senses, an own part per task. | Our OWN. |
| Wołczyk et al. 2021, Continual World ([2105.10919](https://arxiv.org/abs/2105.10919)) [parts] | Ten robot tasks in a row, several ways to forget less. | An own part per task was the best there. |
| Hafner et al. 2023, DreamerV3 ([2301.04104](https://arxiv.org/abs/2301.04104)) [the replay part]; Kapturowski et al. 2019, R2D2 [abstract] | Stored inner states grow old; refresh them, or warm up first. | Our FRESH. |
| Meinert et al. 2026 ([2610.41809](https://arxiv.org/abs/2610.41809)) [parts] | Ten things a lifelong learner must do. They know of no published agent that is shown to do all ten. | A good exam list for Bob. |
| Sutton, Bowling & Pilarski 2022, Alberta Plan ([2208.11173](https://arxiv.org/abs/2208.11173)) [parts] | A plan for agents that learn at every step, with no special training time. | The same spirit as Bob. Hunger and curiosity are not in it. |

## What we may say, and what we may not

| may not say | may say |
|---|---|
| "The first brain driven by hunger." | "Hunger as reward, after Keramati & Gutkin." |
| "The first brain for any body." | "The same small core in bodies with different senses and buttons, one after another." |
| "We discovered that AI forgets." | "He forgets even though his crashes are still in his memory; here is how much, with 96 paired copies." |
| "We invented a cure." | "Known ways to forget less, put together in a very small brain; here is what each of them adds." |
| "He does not know that his body changed." | "Nobody tells his brain with a word or a number. **But he gets a separate in-and-out part for each body, so his wiring knows.**" |

**The last line matters.** In the words of this field Bob is closer to "told which task it is" than to "not told". Our design says "no signal that the world or the body changed". That is true for changes inside one world (the buttons that change their jobs). It is not fully true when he moves to another body. Reviewers will ask, so the paper has to say it first.

## Where we are weak
- Toy worlds: Snake and Button World.
- Forgetting was tested with one trip only: Snake, then Button World, then back.
- Random button presses survive better than Bob in Button World (100% against 79.9%).
- Bob gets a new life after he dies. Real lifelong learning has no second life.
- "Small" alone is not new (Creatures, 1996).

## Where we are strong
- 96 pairs of copies with the same start. Four of the six closest use 3, 5 or 10 runs, or show one.
- Plans locked before the runs, a blind second count, failures reported.
- It runs on one home PC, so others can repeat it.

## What to borrow
1. **Ask each part alone** (Nijjer): play recorded Snake days to the predictor before and after the trip. The council asked for the same check. This makes it more worth doing before draft 4.
2. **A scorer for each need** (Dulberg et al.): one for hunger, one for each other need. An idea for a body with two or more needs.
3. **Go and come back more than once** (ShiftBench: games 1-2-1-2-3-1-2-3-4). Does he forget less the second time?
4. **The ten demands** (Meinert et al.) as Bob's exam list.
5. **An in-and-out part that fits every body** (Tang & Ha; Kirsch et al.), much later.

## Read before anything is sent to a journal or to arXiv
- Yoshida et al. 2024, *Neural Networks*, whole. **The creator can probably open it through the college library.**
- Yoshida et al. 2024 (the real robot) and Yoshida 2017, whole.
- R2D2 (Kapturowski et al. 2019); the site stopped me with a robot check.
- Konidaris & Barto 2006, *An Adaptive Robot Motivational System* ([10.1007/11840541_29](https://doi.org/10.1007/11840541_29)): a robot with several drives. Only the title and first line seen.
- The rest of everything marked [parts] that the paper will cite.
- And one question to a person in the field: "Do you know a paper that already does this?"

## How it was done
A bit more than 30 searches (web search, Consensus, PubMed): needs as reward with deep networks; one brain for many bodies; learning progress with forgetting; changing buttons; hunger with curiosity; curiosity after a change; unknown bodies; artificial life; tiny brains; memories that grow old; agents that die; different games one after another.
Papers from arXiv are often not yet checked by other scientists. The table was written by Claude from the texts; nobody has checked it a second time.
