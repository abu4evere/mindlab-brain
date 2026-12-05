# LV1 amendment A1, recorded 2026-12-04 19:32 EST, before any study data

1. **The break is local (forced by the checks).** As frozen, BROKEN-MOVE broke a move direction for the rest of the walk
   and kept only cases where the food stays reachable without that direction. On a grid that set is empty: food on a
   shortest path that starts with, say, "south" lies south, and no route reaches it without ever moving south (checks,
   first run: 0 eligible cases). So the direction now fails **only from the cell where it broke** (Bob stays there when
   he tries it); from anywhere else it works. This is closer to Levin's broken cell (one element that will not move) and
   leaves the food reachable by stepping around; the reachability rule is applied to the local break. Disturbed = the
   first direction on a shortest path at step 3, broken at Bob's cell; sham = a direction on no shortest path, broken at
   the same cell; undisturbed = the same start and generator. Checks after the change: All PASS (9/9), 50 eligible cases
   on the 50 test lands for BEST seed 1 (`checks_lv1.log`).
2. **Implementation notes.** The policy's probability on the broken direction is read at step 3 with greedy=True (no
   random draw, so the walk's own random stream is unchanged). The signature uses the undamaged map's distances from the
   first failed attempt on. RAND and SCRIPT run seeds 1-16 (their random streams and V2-7's case generators). The
   analysis `analyse_lv1.py` was written and smoke-tested on synthetic files before any data. Runs on the second PC
   (Ryzen 5 5600, Windows; tests only, work we can redo), at low priority beside Celtale.

3. **Where it ran (recorded 2026-12-04 22:15 EST):** the second PC came back online; LV1 runs there (6 at once, below-normal priority; Windows, Ryzen 5 5600; checks 9/9 PASS there). The queued cloud runs were cancelled before they started, so every LV1 result comes from the PC. If a power cut stops it, the unfinished jobs resume (each test is saved as it finishes).
