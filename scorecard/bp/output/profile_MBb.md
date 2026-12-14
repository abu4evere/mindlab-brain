# Bob Profile, levels 2 and 5: MBbS, seeds [1, 2, 3, 4, 5, 6, 7, 8]

- **Learning 2: PASS.** normalised lifespan mean 1.01, lower bound 1.01 (random 174, Script 2963 steps; pass >= 0.50)
- **Reasoning 2: PASS.** success mean 1.00, lower bound 1.00 over 36 cases (Script 1.00, greedy 0.00, random 0.00; pass >= 0.80)
- **Reasoning 5 (detour half): fail.** success mean 0.88, lower bound 0.80 over 8 cases (Script 1.00, greedy 0.00, random 0.00; pass >= 0.80)
- **Memory 2: PASS.** success mean 1.00 (lower bound 1.00); memory erased 0.44, drop lower bound 0.54 (Script 1.00, random 0.04; pass >= 0.80 and drop >= 0.20). Source: the designer's map memory (allowed at level 2)
- Memory 5: — (test not built)
- **Generalization 2: PASS.** ratio mean 1.00, lower bound 1.00 (Script 0.97; pass >= 0.50)
- **Autonomy 2: PASS.** tracks mean 1.00, lower bound 1.00 over 7 lands (Script 1.00, random -0.07; pass >= 0.30). Source: the drives and their mix are the designer's; the weights are learned
- **Autonomy 5: — (survival half passes; the information half is not built).** bare fresh-land survival mean 0.99, lower bound 0.98 (Script 0.94; pass >= 0.50)
- Learning 5, Generalization 5, Reasoning 5 (value half): — (tests not built yet)

| Learning | Reasoning | Memory | Generalization | Autonomy | measured total |
|---|---|---|---|---|---|
| 2 | 2 | 2 | 2 | 2 | 10 |

Levels above 2 are not awarded until their tests are built and frozen; the goal is at least 10 in each.
