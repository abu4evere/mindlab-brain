"""Does he dig when he smells buried food under him? (28 Dec 2026, a check, no study.) Bobs of today in a check land; at every step: is there a fruit in the ground where he stands, whose, which kind, is his pouch empty, how hungry is he, does he use the pouch move."""
import json, sys
import reach
from reach import growing, long, slope

seed, steps, who = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
L, old = [], long.QuickGround.step


def step(self, moves):
    for b, a in zip(self.bodies, moves):
        x = self.buried.get(b.at)
        # age, pouch empty, hunger, uses the pouch move, what lies here (-1 nothing, 0 bad, 1 good), his own, buried how long ago; a ripe fruit right ahead would be taken into the pouch by the same move
        L.append((b.t, int(b.pouch < 0), round(b.hunger, 3), int(a == 3), -1 if x is None else int(x[0] == self.good), int(x is not None and x[2] == b.k), -1 if x is None else self.t - (x[1] - self.laws.keep)))
    return old(self, moves)


long.QuickGround.step = step
r = reach.live(who, seed, steps, read=False)
json.dump(L, open(reach.Path(__file__).resolve().parents[2] / "output" / "reach" / f"nose_{who}_{seed}.json", "w"))
for late in (0, 1000):
    print(f"land {seed}, {who}, bodies older than {late} steps, pouch empty:")
    for name, f in (("nothing in the ground here", lambda x: x[4] < 0), ("good fruit in the ground here", lambda x: x[4] == 1), ("  the same, hungry (over half)", lambda x: x[4] == 1 and x[2] > .5), ("bad fruit in the ground here", lambda x: x[4] == 0)):
        M = [x[3] for x in L if x[0] >= late and x[1] and f(x)]
        print(f"  {name:34s} {len(M):6d} moments, uses the pouch move in {100 * sum(M) / max(1, len(M)):.0f} of 100")
    here = [x[1] for x in L if x[0] >= late and x[4] >= 0]
    print(f"  pouch empty when he stands on buried fruit: {100 * sum(here) / max(1, len(here)):.0f} of 100; at any moment: {100 * sum(x[1] for x in L if x[0] >= late) / max(1, sum(x[0] >= late for x in L)):.0f}")
