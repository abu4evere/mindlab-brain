# SHAPE-1 amendments (each recorded before the data it touches)

## A1 (16 Dec 2026, building the worlds; no brain or pilot data exists)
**1D has no walls.** In a line, any wall inside cuts the open places in two, so the frozen rule "about 10% of places are
walls, redrawn until the open places connect" can never be met (it would loop for ever). The 1D world is the plain line
of 200 places. Every other world keeps 10% walls. 1D is not in the primaries.

## Build notes
- `lands.py`: the six worlds as graphs and each land's layout from its seed (walls, shelter, three 4-place food
  patches from a breadth-first cluster around a centre, start, world3's relocation times, the relocation seed, all-pair
  link distances on the whole graph for the "at least 5 links away" rule). `lands_stats.json`: each world's statistics
  on the 50 pilot lands (measured before any brain exists, as the plan asks).
