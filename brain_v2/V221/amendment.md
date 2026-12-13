# V2-21 notes (A1), recorded 2026-12-12 23:12 EST, before any study data

1. **Code:** `v221.py` (the reader), `checks_v221.py` (6/6 PASS, `checks_v221.log`: the pieces sum to the planner's own
   wanting map to 3e-15; the variant code reproduces the brain's policy to 8e-15; a read life and an unread life take
   identical moves; V2-17's saved life for ANTIC2R seed 1 on land 996001 reproduced exactly (lifespan 697); HOME has no
   seasons), `analyse_v221.py` (frozen).
2. **Smoke test seen (named openly):** the analysis was run once on scratch lives from V2-15's **pilot lands**
   (999101-999104; 4 brains x seeds 1-2 x 2 lives per world), not the test lands, to check that it runs. Its numbers
   were seen and are not data; nothing in the plan or the code was changed after seeing them (scratch deleted).
3. **One secondary dropped before data:** the time-shuffled memory control of Q1b (questions.md lists it as a
   secondary) is not implemented; Q1b's primary control (the L2-matched spatially permuted change) and the
   ALL-FEELINGS-OFF secondary are.
4. **Where measured:** the **target-ward** and **food-ward** probabilities use the brain's own policy π before the
   reflexes (the reflexes still act in the world); "reachable" uses walking distance through non-wall cells of his
   remembered map, unseen cells passable.
5. Runs: the creator's PC at low priority (or the clouds once V2-20 is finished); every line records its machine.
