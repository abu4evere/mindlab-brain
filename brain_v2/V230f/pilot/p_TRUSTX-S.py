import sys
from pathlib import Path
sys.path.insert(0, r"D:/mindlab/brain_v2/V230f")
import v230f
v230f.v228.OUT = Path(r"C:/Users/User/AppData/Local/Temp/claude/D--aiiab/cd081e49-8f2c-4a18-ae50-9d73a7d1d91c/scratchpad/v230f_pilot/output")
_hb = v230f.v228.home_brain
v230f.v228.home_brain = lambda s: _hb(1)        # pilot: brain 1's home copy, lands of seed 17 (used by no study run)
v230f.adult_c("TRUSTX-S", 17)
