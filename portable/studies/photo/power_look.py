"""For photo_draft_v5.md: how often would a study show that the photo beats all four rivals, if its lead over each of them were the same? Paper only.
Each Bob gives four differences (photo minus rival) that share the photo's own luck (correlation 0.5). python power_look.py"""
import numpy as np

g = np.random.default_rng(0)
print("Bobs  spread  lead   one rival beaten   all four beaten")
for n in (48, 96):
    for sd in (20, 30):
        for lead in (5, 10, 15):
            x = lead + sd * np.sqrt(.5) * (g.normal(size=(4000, n, 1)) + g.normal(size=(4000, n, 4)))
            low = x.mean(1) - 1.98 * x.std(1, ddof=1) / np.sqrt(n)
            print(f"{n:4d} {sd:6d} {lead:6d} {(low[:, 0] > 0).mean():14.2f} {(low > 0).all(1).mean():17.2f}")
