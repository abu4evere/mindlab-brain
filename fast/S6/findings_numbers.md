# Step 6 analysis (frozen script)

**SAME RESULTS: True** (primary: poison bites MEM-L and NOW-L, C++ - Python inside +-1.0)

V2-28b verdicts the same on both engines: True
- Python: {'yes': {'S': False, 'L': False}, 'guard': {'safe bites per 1,000, MEM - NOW, D_S': True, 'safe bites per 1,000, MEM - NOW, D_L': True}}
- C++: {'yes': {'S': False, 'L': False}, 'guard': {'safe bites per 1,000, MEM - NOW, D_S': True, 'safe bites per 1,000, MEM - NOW, D_L': True}}

| measure arm | C++ | Python | C++ - Python [95%] | margin | inside |
|---|---|---|---|---|---|
| poison_per_1000 NOW-S | 12.010 | 11.895 | +0.115 [-0.034, +0.333] | +-1.0 | True |
| safe_per_1000 NOW-S | 12.149 | 12.197 | -0.047 [-0.183, +0.084] | +-1.0 | True |
| survived NOW-S | 0.935 | 0.936 | -0.001 [-0.010, +0.009] | +-0.03 | True |
| poison_per_1000 MEM-S | 11.654 | 11.430 | +0.224 [-0.211, +0.730] | +-1.0 | True |
| safe_per_1000 MEM-S | 12.017 | 12.027 | -0.009 [-0.399, +0.367] | +-1.0 | True |
| survived MEM-S | 0.920 | 0.939 | -0.019 [-0.037, -0.000] | +-0.03 | False |
| poison_per_1000 SHUF-S | 11.336 | 11.460 | -0.124 [-0.414, +0.138] | +-1.0 | True |
| safe_per_1000 SHUF-S | 11.746 | 11.726 | +0.020 [-0.149, +0.234] | +-1.0 | True |
| survived SHUF-S | 0.942 | 0.939 | +0.004 [-0.005, +0.012] | +-0.03 | True |
| poison_per_1000 NOW-L | 12.148 | 12.314 | -0.166 [-0.599, +0.164] | +-1.0 | True |
| safe_per_1000 NOW-L | 12.101 | 12.170 | -0.069 [-0.284, +0.110] | +-1.0 | True |
| survived NOW-L | 0.899 | 0.905 | -0.006 [-0.028, +0.009] | +-0.03 | True |
| poison_per_1000 MEM-L | 12.484 | 12.507 | -0.023 [-0.102, +0.059] | +-1.0 | True |
| safe_per_1000 MEM-L | 12.070 | 12.007 | +0.063 [-0.044, +0.183] | +-1.0 | True |
| survived MEM-L | 0.896 | 0.897 | -0.001 [-0.009, +0.006] | +-0.03 | True |
| poison_per_1000 SHUF-L | 11.925 | 12.120 | -0.195 [-0.633, +0.126] | +-1.0 | True |
| safe_per_1000 SHUF-L | 11.940 | 12.042 | -0.102 [-0.285, +0.059] | +-1.0 | True |
| survived SHUF-L | 0.906 | 0.909 | -0.002 [-0.021, +0.015] | +-0.03 | True |
