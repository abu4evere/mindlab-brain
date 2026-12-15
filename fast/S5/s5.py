"""Step 5 jobs: python s5.py SEED   -> grows BEST seed SEED in C++ (S5/output/C/), then tests its kept copy and V2-8's
Python kept copy with the same code (S5/output/test_{fresh_}{C,PY}_{SEED}.json). Resumable per part."""
from __future__ import annotations

import json
import socket
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
import cchild  # noqa: E402
from cchild import v28, w3k, W, B, np  # noqa: E402
import bobcore  # noqa: E402
import brain_mv  # noqa: E402

O = HERE / "output"
V28 = HERE.parents[1] / "brain_v2" / "V28" / "output"


def test(path, eng, seed):
    if (O / f"test_fresh_{eng}_{seed}.json").exists() and (O / f"test_{eng}_{seed}.json").exists():
        return
    v28.set_out(O)
    v28.configure("BEST", seed)
    w3k.w3i.OUT = O
    bobcore.install(brain_mv.MoveVIN)
    net = B.DriveVIN(seed, fixed_map=False)
    with np.load(path) as z:
        for k in net.p:
            net.p[k] = z[k].copy()
    w3k.w3i.test_all(net, f"{eng}_{seed}", W.TEST_SEEDS)
    w3k.w3i.test_all(net, f"fresh_{eng}_{seed}", w3k.w3i.FRESH_SEEDS)


def job(seed):
    O.mkdir(parents=True, exist_ok=True)
    cs = O / "C" / f"C_CS_{seed}.npz"
    if not cs.exists():
        cchild.train(seed, O / "C", name="C", test_snaps=False)
        (O / "C" / f"C_{seed}_machine.json").write_text(json.dumps({"host": socket.gethostname()}))
    test(cs, "C", seed)
    test(V28 / f"BEST_CS_{seed}.npz", "PY", seed)
    print("s5 done", seed, flush=True)


if __name__ == "__main__":
    job(int(sys.argv[1]))
