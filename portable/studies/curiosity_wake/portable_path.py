import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from portable.checks import _life_seed as life_seed  # noqa: E402,F401
from portable.worlds.buttons import ButtonWorld  # noqa: E402,F401
