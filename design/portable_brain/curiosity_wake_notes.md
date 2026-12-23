# Curiosity that wakes up: notes for the draft (22 Dec 2026; not a plan yet)

**Order agreed by the creator** (22 Dec 2026): this first, then a bad memory in the brain (no pain sense), then eyes + smell.

**The question:** when what Bob knows stops being true, does a curiosity that pays for relearning make him test his beliefs
and survive, without anyone acting for him?

**Why** (`portable/studies/button_random/findings.md`): random presses beat Bob in Button World only when the buttons get
new jobs every life. One random press in ten closes the gap; that shows what is missing, but it acts for him.

**In the code today** (`portable/core/progress.py`, `observe`): progress in a situation and action counts only above the
**best** block ever reached there, for life and across lives. After the world changes, relearning up to the old best pays
nothing. That was chosen on purpose (no pay for forgetting and relearning).

**Ways to change it, to argue in the draft**
1. **Wake on surprise:** if the action head's error over the last 20 visits rises above the best block by more than 2
   standard errors, drop the old best: progress counts from the new level. Uses only his own errors and the rule already
   used for progress. Risk: his own forgetting looks the same as a changed world, so he could be paid in circles.
2. **Absolute progress:** getting worse is as interesting as getting better (used by others; below). Simpler; larger risk
   of being drawn to noise and to his own decline.
3. **The untried pull comes back** where surprise was high: old "tried" marks fade. Closest to "test it again".
Guard for all: the shuffled world must still pay almost nothing (SHAM at most 0.15 of REAL, as v1.1).

**Prior work to read before the draft** (found by search on 22 Dec, not read yet)
- Colas et al. 2019, *CURIOUS* (arXiv 1810.06284): goals chosen by absolute learning progress, partly to catch forgetting
  and changed bodies or worlds. Forestier & Oudeyer 2016, the same idea.
- *Reactive Exploration to Cope with Non-Stationarity in Lifelong RL* (arXiv 2207.05742).
- Comment on Poli et al. 2024, *Why learning progress needs absolute values* (PMC11664492).
- Animals: how surprise about a changed world raises learning and exploring (Yu & Dayan 2005; Behrens et al. 2007), to find.

**Test worlds:** Button World with new jobs every life AND with the same jobs, Snake with eyes (must not get worse); arms:
today's Bob, the new one, a sham, random moves.
