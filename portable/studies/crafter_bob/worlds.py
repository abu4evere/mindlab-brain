"""Makes the worlds, once, with the game's own code.   python worlds.py 1 400 [low]     workers, how many"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[3])]
import crafter_body as B  # noqa: E402


def make(n):
    p = B.WORLDS / f"{n}.npz"
    if not p.exists():
        e = B.Blind(seed=7_000 + n)
        e.reset()
        w = e._world
        living = [(B.KEPT.index(type(o)), int(o.pos[0]), int(o.pos[1])) for o in w.objects if o is not e._player]
        np.savez_compressed(p.with_suffix(".part.npz"), ground=w._mat_map, living=np.array(living))
        p.with_suffix(".part.npz").replace(p)
    return n


if __name__ == "__main__":
    if "low" in sys.argv and sys.platform == "win32":
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x40)
    B.WORLDS.mkdir(parents=True, exist_ok=True)
    n = range(int(sys.argv[2]))
    if sys.argv[1] == "1":
        [make(i) for i in n]
    else:
        with ProcessPoolExecutor(int(sys.argv[1])) as ex:
            list(ex.map(make, n))
    print("ALL DONE", len(list(B.WORLDS.glob("*.npz"))), "worlds")
