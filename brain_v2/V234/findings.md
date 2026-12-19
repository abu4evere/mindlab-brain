# V2-34 findings: a clean foundation

**Status: FINAL (19 Dec 2026): the blind recompute matches every number (`recompute_v234_blind.md`).** Numbers from the
frozen analysis (`analyse_v234.py`, `findings_numbers.md`). 144 jobs on 19 Dec 2026 on three machines (amendments A3, A4): seeds
1-8 and 13-16 on the Uzbekistan PC (DESKTOP-B9PA260, Windows), seeds 9-10 on the creator's PC (Isroil, Windows), seeds
11-12 on Azure (mindlab-azure, Linux, Arm64); 9/9 checks on each machine before its jobs. 16 brains per arm, 50 lives on
new fresh lands (920001-050) and 50 on W3's test lands, nothing learning at test.

## The answer
**Weaker but used.** A Bob grown with nothing we wrote for him (the 1D eye, a memory of only the colours he sensed, no
walls given away, no walking reflexes, no scripted parent, replay when his body rests, a nursery world) survives
**0.768** of his fresh-land lives (mean of 16 brains; 95% interval **[0.715, 0.821]**): above 0.50, short of the 0.80
lower bound for "viable". By the plan, the clean foundation replaces BEST for every later study, and the gap is reported.
**What he learned is what keeps him alive:** with his learned colour meanings shuffled between colours (sight, memory
and learning untouched) he survives **0.000**, as does the untrained brain (both learning checks: +0.768
[+0.715, +0.821]).

## What else the numbers say (fresh lands, kept copies, paired by seed; 95% intervals)
- **The price of removing what we wrote is small:** CLEAN - EYE (V2-33's Bob, with the parent, the reflexes and the
  kind memory, the eye held fixed) = **-0.073 [-0.142, -0.008]** (EYE 0.840); CLEAN - OLD (the 3 x 3 view too) = -0.210.
- **The scripted parent hurt:** the parent's part, NOREFLEX - CLEAN = **-0.225 [-0.334, -0.119]**. Without the parent and
  with the walking reflexes, NOPARENT survives **0.970**, more than EYE (0.840) and BOTH (0.804). With the parent and
  without the reflexes, NOREFLEX survives 0.542, the worst grown arm.
- **The walking reflexes help:** NOPARENT - CLEAN = **+0.202 [+0.149, +0.256]**; switched off at test, they cost every
  brain grown with them about 0.16-0.20 (EYE -0.191, BOTH -0.204, NOPARENT -0.161). Interaction of parent and reflexes:
  +0.059 [-0.075, +0.188].
- **The colour memory costs little:** BOTH-HARD - EYE (the colour memory alone, parent and reflexes kept) = -0.040
  [-0.111, +0.020].
- **The nursery did not help:** CLEAN - CLEAN-HARD = -0.051 [-0.117, +0.023] (CLEAN-HARD 0.819); BOTH - BOTH-HARD =
  +0.004.
- **What the clean Bob still lacks is the shelter:** in 21.4% of CLEAN's fresh lives he never reached the shelter (EYE
  0.9%, BOTH 2.0%); his first visit came at a median of 217 steps (EYE 83). He eats more often than any other arm (42.1
  meals per 1,000 steps; EYE 33.5) and every death is starvation. Cells seen per life: 200.7 (EYE 210.5).
- Test lands agree: CLEAN 0.751, EYE 0.840, NOPARENT 0.982, NOREFLEX 0.483. The final brain matches the kept copy
  (CLEAN kept - final = +0.007).

## Against the guesses before data
Claude at the freeze: viable 10% (it was not), mean >= 0.50 45% (it was, well above). Council: ChatGPT 25% / 65%, Gemini
~25% / ~60%, DeepSeek 10-15% / 30-40%. Nobody expected the parent to hurt.

## What it means
Most of Bob's skill was his own. Taking away everything we had written costs about 7 lives in 100 against the same
Bob with the parent, the walking reflexes and the kind memory. And the clean Bob truly uses what he learns: give him the
wrong meanings and he dies every time. The written parent was not a help but a hindrance: children copying it did worse
than children who grew up alone. The reflexes still matter (about 0.20) and are what CLEAN has to make up for by
himself; his weakness is finding the single shelter cell (a fifth of his lives never do), which costs him energy because
tired moves cost double. The nursery world neither helped nor hurt.

## For the next steps
The clean foundation (CLEAN's recipe) is the base from now on. Paper 1's winter studies are to be re-run on it. The
open question it leaves: can a general learning improvement (never a written rule) close the shelter gap?
