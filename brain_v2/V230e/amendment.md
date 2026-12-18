# V2-30e amendments (each written before the data it touches)

## A1: build notes (17 Dec 2026, before any brain data)
1. **The bad food in the engine** (`fast/adult.cpp`, `ad_set_bad`, called after each life's start): its 4 cells feed
   like any food (+30 at the bite) and each bite schedules a harm H one step later in its own list, so every sickness
   knows its cause (poison, bad food, or both in the same step). The bad food is a new food (`is_new`), has its own colour
   on the map, and counts as a food colour for WARY's caution and pi (4 food colours; pi's share over those with at least
   3 observed bites). HAZ and the blame are unchanged; without a bad food (`c_bad = -1`) the engine is bit-identical to
   V2-30d's (check 4).
2. **The bad food's place** (`v230e.py`, `mixify`): a 2 x 2 block drawn with its own stream (`default_rng([SEED0, land, 9])`)
   among the blocks free of walls, the shelter, the start, the ordinary, safe and poison food; its colour drawn from the
   two free colour codes not used by the safe food and the poison. Every other part of the land is V2-30d's (check 1).
   The home world (no new foods) has no bad food; the safe-copy test lives have it, harmless (sickness off), as before.
3. **Cause of death:** the latest harm in the 50 steps up to and including the death step decides (poison or bad food);
   no harm in that window: starvation.
4. **Cross-blame record:** at each blame step with the bad food present, every candidate bite with a final weight above
   0 adds its weight (and 1 to a count) to the cell (cause of the sickness, colour of the bitten food). Read from the
   trainlog's last curve point (the whole training).
5. **Time to trust:** for each colour kind, the step of its second bite minus its first in a life (lives with two bites).
6. **Arms:** HAZ = V2-29b's HAZ; MEAN = V2-30c's; WARY = V2-30d's (pi learned at each finished training life, frozen in
   tests); SURE = V2-30b's (blame on the bite move). All from the same home brains, trained in MIX.
7. **Machines:** WARY and MEAN on Azure (ARM; the primary pair on one machine type); HAZ and SURE on Google (x86).
8. **Checks before data:** `check_v230e.py`, 6 checks, run on each machine before its jobs (20,000 steps); 6/6 on the
   PC at 4,000 steps.
