# V2-7 findings: the Levin test (2 December 2026)

**Plan:** `questions.md` (frozen 2 Dec 2026, tag V27-frozen, the creator's sign-off), round-table
`roundtable_v27_2026-12-01.md`, implementation notes `amendment.md` (A1, before data), checks `checks_v27_HRW.log` and
`checks_v27_RMW.log` (19/19 PASS), frozen analysis `analyse_v27.py` (committed before data).
- **Runs:** 122 jobs (RM, RMs, HR 16 seeds; MBb 8; controls RAND, SCRIPT 16, GREEDY 1, in both worlds): Oracle 82,
  Google 40, 0 failures. Data complete (`output/`).
- **Blind recompute** by a fresh subagent that never saw the analysis script or its outputs (`recompute_v27_blind.md`):
  every space verdict agrees.

## Answer: by Levin's perturbation test, the detour brain (MBb) reaches level 2 on the map and in needs; the current Bob reaches it only in needs (and, with the surprise rule, provisionally in beliefs). No brain survives turned keys.

| brain (planner alone, reflexes off) | map | body | needs | hands | beliefs (whole body) |
|---|---|---|---|---|---|
| **RM** (the current Bob) | no (0/5) | no | **level 2** (DEVAL, DEVAL-REV) | no | no |
| **RMs** (with V2-1's surprise rule) | no | no | **level 2** | no | **provisional** (swap 0.851 vs stable 0.848) |
| HR (older brain) | no | no | **level 2** | - | - |
| **MBb** (the detour planner) | **level 2** (R2, BLOCK, DENSE) | no | **level 2** (3/3) | - | - |

1. **The whole-body column cannot show the brain** (an honest limit the recompute confirmed): in every walk test the
   reflexes alone already reach the goal (reflexes-only control 0.88-1.00), so all brains equal the control there.
   Bob's body, not his brain, solves blocked ways and changed needs when the reflexes are on. The planner-alone column
   is where the brains differ.
2. **Map (planner alone):** MBb reaches food behind a wall every time (R2 1.000), around a wall that appears on the way
   (BLOCK 0.980) and on denser lands (0.948); long detours 0.875 (fails only on recovery, lower end 0.78). The current
   Bob: R2 0.278, long detours 0.133, BLOCK 0.656 (recovery and changed-means fail), denser lands 0.075.
3. **Needs (planner alone):** every brain turns to the other need when one is satisfied (devaluation, both directions):
   the planner itself follows current needs, a goal rather than a habit. MBb also picks the larger of two needs
   (conflict 0.982); the current Bob 0.530 (fails on recovery).
4. **Body:** no brain passes. Faster metabolism: survival drops a lot for the current Bob (planner 0.069, body 0.169);
   MBb keeps much more (0.718 / 0.690) but not enough for the rule. **Turned keys: survival 0 for every brain and seed**:
   no adult brain can relearn its own body (V2-6's finding again).
5. **Beliefs:** with the surprise rule, colour swaps cost nothing (0.851 vs 0.848, V2-1 replicated); without it 0.226.
   **Hands:** fails the floor (undisturbed chains after mid-life in only 41% of lives).
6. **Reach (the light cone, descriptive):** with the planner alone, success halves at **25 steps** for the current Bob
   and HR, **30** for MBb (close to the planner's 30 thinking rounds). Limit: on 15 x 15 lands only one case per seed
   exists at 30-35 steps and three at 25, so these distances are thin.

## Secondary: MBb against the current Bob (seeds 1-8, planner alone)
MBb is better on the map (R2 +0.740, long detours +0.719, BLOCK +0.324, denser lands +0.892), the body (faster
metabolism +0.672) and needs (conflict +0.464, devaluation +0.306 / +0.130), and **no worse anywhere** (memory erased
−0.010 [−0.068, +0.038]). The detour planner costs nothing in the other spaces tested.

**The priors** (frozen): RMS level 2 in beliefs, about 75%: provisional yes (with the surprise rule only). In hands,
about 55%: no. On the map, about 10%: no. MBb on the map, about 70%: yes. MBb costs nothing elsewhere, about 60%: yes.
Needs with reflexes off, about 50%: yes. Reach halves before 30, about 55%: yes (25) for the current Bob. Turned keys
fail for every brain, about 90%: yes.

## What it means (the assistant's reading)
1. **The next build is clear:** "Bob from his best parts" with MBb's planner. It is the only brain that finds new
   routes on the map, it follows needs best, and it costs nothing elsewhere. Keep the surprise rule (it is what makes
   beliefs survive a change).
2. **Bob's goals reach about 25-30 steps.** Anything further (the crafting chain at 117-203 steps) is outside what his
   brain can plan for; growing that light cone is a separate step.
3. **No adult brain adapts to a changed body** (turned keys: 0). Together with V2-6, this is the strongest evidence yet
   that the missing piece is learning during adult life.
4. **For the creator's question to Levin:** Bob pursues his built-in goals flexibly (level 2 in needs, and on the map
   with MBb) but only with goals his body gives him; goals of his own (levels 3-5) remain untested.

## Correction (3 Dec 2026, appended; nothing above rewritten)
Points 4 and the answer line read "turned keys: survival 0 ... no adult brain can relearn its own body (V2-6's finding
again)". The number stands; **the reading was wrong.** ROTATE, like every V2-7 test, runs with learning off, so no
brain had any chance to relearn. And the brains could not remap their moves even with learning on: in DriveVIN and
MoveVIN each action's logit is the planner's value for one fixed world direction (`brain_mv.MoveVIN.head`:
z = exp(lb) * q[a] + bo[a], with a bound to MOVES), so only a scale and five biases sit between the plan and the keys.
Turned keys measure within-life flexibility without any plasticity, and a wiring limit, not adult learning. The
evidence that adult learning fails is V2-2 to V2-6 (and V2-6's signal), not ROTATE. Found by the assistant while
drafting the adult-learning study.
