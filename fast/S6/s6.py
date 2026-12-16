"""Step 6 check (questions.md, CPP6-frozen): V2-28b's jobs on the C++ engine.
  python s6.py job ARM SEED   -> output/adult, output/test (V2-28b's settings; the pilot's choice copied in output/pilot)"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / "brain_v2" / "V228b"))
sys.path.insert(0, str(HERE))
import v228b  # noqa: E402,F401  (V2-28b's settings: adult lands 87,000,000)
import v228  # noqa: E402

v228.OUT = HERE / "output"
import c228  # noqa: E402

if __name__ == "__main__":
    a = sys.argv
    if a[1] == "job":
        c228.job_c(a[2], int(a[3]))
