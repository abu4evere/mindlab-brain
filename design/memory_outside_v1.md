# Ask before reliving: does what we saw in Bob hold outside of him? (v1, 28 Dec 2026)

**Status: written before the first net. A look, no test. Nothing about Bob or the paper's plan is changed.**
The creator, 28 Dec, 15:44: "i want you to keep working on Catastrophic Forgetting & Memory Retention and memory stuff. We should find something useful in this specific field because it could even help big industries to use our way to improve their agents memory and catastrophic forgetting".

## What we have from Bob
1. Reliving old moments keeps old skills, and the same reliving holds him in an old rule when the world has turned (`wrong_rule_looks_v1.md`, look 1).
2. When he comes home, what decides is not how much he kept but **whether his memories of the time away say the opposite** (the forgetting paper, old Bobs). Passing those memories over was the best of all ways after both kinds of absence. But there we told him which ones.
3. Letting him choose by himself which old lessons rest chose right (73% of the wrong, 13% of the true) and did not make him live better (looks 15 to 19).

So the useful question for anybody with a learning machine: **can it find out by itself which memories hold now, pass over the others, and never throw one away, because the old world may come back?**

## What others have (search summaries, 28 Dec, unless said)
- **Old memories that contradict the present harm:** Korycki & Krawczyk 2021 (arXiv 2104.11861; they rename, split or forget old groups of moments). **Closest: Adaptive Memory Realignment, 2025** (arXiv 2507.02310; takes outdated moments of the changed classes out of the memory and fills in new ones). Rahimi-Kalahroudi et al. 2023 (2303.08690; throws out old moments that look like the new ones).
- **A memory for the present and one for the past that is kept in agreement with it:** Losing, Hammer & Wersing 2016, SAM-kNN (10.1109/ICDM.2016.0040 [DOI from memory, to check]). From memory: what contradicts the present is taken out there. To read.
- **For language agents the same trouble is a field of its own in 2026:** STALE (2605.06527), StaleBench (OpenReview 1zCrxCUNtW), When Should LLM Agents Forget? (2611.17338; keeping and deleting should be reversible).
- What I did not find: old memories passed over for now and asked again later, set against deleting them, when the old world returns. That is no proof that nobody did it.

## The look (`portable/studies/outside/ask.py`)
An ordinary net (64-128-10, Adam) sorts real pictures of digits (scikit-learn's 1,797), two new ones each step. After 1,000 steps the world changes, after 1,000 more it is back: home, away, home, away, home, away. It is never told.
- **turned:** away, five of the ten digits pass their names round. The same picture, another answer. The other five keep theirs.
- **looks:** away, every picture is a negative. All names stay. Here no old memory is wrong.

Six ways of reliving, 32 old moments a step: none, the last 200, all evenly, **delete** (what the last 200 contradict is thrown away for ever), **ask** (what they contradict is passed over this time, kept, and asked again), told (we say which hold: only a mark). "Contradict" = the most alike of the last 200 pictures is near enough and had another answer.
Read on 500 pictures never learned from, every 20 steps, by the names that hold then. 16 nets of each kind; 99 of 100 intervals over nets.

**First of all: "ask" against each of recent, all and delete, over the whole time after the first change, in both worlds.**
- **"It works outside of Bob"** only if ask is clearly better than *all* in "turned", and not more than 1 point worse than the best of the three in either world.
- **"Do not throw away"** only if ask is clearly better than *delete* in the first 100 steps home again.
- Else it is said as it is.

## Guesses (15:47)
Turned, whole time: ask better than all: 90%; better than recent: 55%; better than delete: 40%. First 100 steps home again, ask better than delete: 60%. Looks: ask not worse than all by more than 1 point: 80%; better than recent: 70%. "It works outside of Bob": 45%. "Do not throw away": 55%.

## What it cannot say
Small net, small pictures, right answers given at every step, half of the names turned. No agent, no language, no big machine. If it works here, the next step is a harder and more usual test, with the best known ways built by their authors beside it.

## Read more closely (added 15:49, while the nets still ran and before any result was seen)
- **SAM-kNN is closer than I had written** (Losing, Hammer & Wersing, the IJCAI 2017 short version, main text read): its long memory is cleaned against its short one by nearly our own rule, an old example goes when it lies near a new one and has another label. It is taken out for good, and it is no net but a nearest-neighbour sorter. So the rule "contradict" is theirs, not ours. What is left to look at here is only: a net that relives, and **passing over against throwing away**.
- **Adaptive Memory Realignment** (2507.02310, partly read for me): when a class has drifted, every stored moment of that class is replaced by new ones. As far as read, nothing is kept aside, and no old rule comes back with the same pictures and other names.
- **Continuous Evolution Pool** (2506.14790, search summary): for forecasts, one forecaster for each situation, taken back when the situation returns. That is the other road, the one of Bob's looks 22 to 28: a separate rule, not a sorted memory.

## What came out (16:01)
Output: `portable/studies/outside/show_out.txt`. The nets lived on Azure in the end (157 s); 182 of them had also lived on this PC, the same letter for letter. Main numbers counted a second time with separate code: the same. Right of 100 pictures never learned from:

| | recent | all | delete | ask | told |
|---|---|---|---|---|---|
| **turned**, whole time after the first change | 91.2 | 88.1 | 90.2 | **91.1** | 92.0 |
| turned, home again, first 100 steps | 66.6 | **82.8** | 64.5 | 74.7 | 75.8 |
| turned, away, last 100 steps | 96.1 | 92.5 | 96.1 | 95.7 | 96.4 |
| **looks**, whole time after the first change | **88.2** | 86.6 | 86.5 | 86.6 | 86.6 |
| looks, home again, at the door | 54.6 | 96.7 | 96.4 | 96.6 | 96.7 |

- **"It works outside of Bob": no, by the line written before.** In "turned" it does what was hoped (+2.9 [2.7, 3.1] over reliving everything, level with the last 200: -0.2 [-0.4, 0.0]). In "looks" it is 1.6 [1.2, 2.0] behind the last 200, and the line was 1. There no old memory is wrong, so choosing cannot help (told: 86.6 too); keeping home alive costs speed while away. What the last 200 pay for it: at the door of home they know 55, the others 97.
- **"Do not throw away": yes.** Home again, first 100 steps: ask minus delete +10.2 [9.2, 11.0]. Kept and passed over beats deleted.
- **Not expected:** who relives everything, the wrong ones too, is the quickest after every change (82.8 against 75.8 even for told), and the worst later. It holds both answers half ready. Sharp or ready: none of the six is both.
- **How much is there to win by choosing at all?** Told is the most that passing over can give here: 0.9 above ask, 3.9 above all. The big loss is somewhere else, for everybody: the first 100 steps after a change (64 to 83, against 92 to 97 later).
- **Guesses:** better than all (90%): right. Better than recent (55%): no. Better than delete over the whole time (40%): came, +0.9. Better than delete home again (60%): came. Looks, not worse than all (80%): right; better than recent (70%): **wrong**. "It works" (45%): no. "Do not throw away" (55%): yes.
