# The missing control for "the act" (added after the first results, 22 Dec 2026)

The blind check found a gap in `plan.md`: **the place had a control (the treadmill), the act did not.** "Turning looks
better than going straight" could be a general dislike of going straight, not something about the wall. In 4 Bobs the
checker trained (after life 5), part of the gap was there even with the wall far away. So the first reading of the act
("learned meaning") is not safe until this is run. Written and committed before these runs; the first results were known.

**What is run:** the same 32 exact reruns, the same looks. At the last step the act is asked twice: with the wall 1 cell
ahead (as before) and on the treadmill, where the same number of steps has passed, hunger is the same, but the wall is
still 7 cells ahead and going straight is safe. Also: would his planner go straight in each case.

**Reading (fixed now; same bootstrap):** *wall part* = act gap at the wall minus act gap with the wall far.
- **The wall itself makes the act look bad** if the wall part is above 0 at the last look and has grown since birth (both
  intervals above 0). Otherwise the act result is withdrawn.
- Described: the size of the far gap (a general dislike of going straight), and how often he goes straight when it is safe.
- Check: the act gap at the wall must equal the first run's numbers in all 32 files.

**Guess before data:** the wall part holds, eyes 85%, no eyes 75%; a far gap clearly above 0, eyes 60%, no eyes 75%.

**Limit:** without eyes the far case is not "no wall near": heat reports the nearest wall in any direction, 3-4 cells away.
