"""The same program and the same numbers as in rivals.py, on MNIST: 28 x 28 pictures of written digits, 60,000 of them, so that (unlike before) hardly any picture is ever seen twice. design/memory_outside_v4.md
  python mnist.py try | run 4 8 | show 8          the folder ~/pictures/mnist holds the four files from https://ossci-datasets.s3.amazonaws.com/mnist/"""
import gzip
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import rivals as R  # first, because it tells numpy to use one core
import numpy as np

FOLDER, R.OUT = Path.home() / "pictures" / "mnist", R.OUT.parent / "outside_mnist"


def pictures():
    """All 60,000 pictures to learn from. rivals.py mixes them, keeps 500 for the exam and never learns from those; it divides by 16, so 0 to 255 becomes 0 to 16 here."""
    x = np.frombuffer(gzip.open(FOLDER / "train-images-idx3-ubyte.gz").read(), np.uint8, offset=16).reshape(-1, 784)
    y = np.frombuffer(gzip.open(FOLDER / "train-labels-idx1-ubyte.gz").read(), np.uint8, offset=8)
    return SimpleNamespace(data=x.astype(np.float32) * np.float32(16 / 255), target=y.astype(int))


R.load_digits = pictures


def one(job):
    t = time.time()
    if not R.file(*job).exists():
        R.life(*job)
    j = json.loads(R.file(*job).read_text())
    return job, round(time.time() - t), j["ends"], j["caught"], j["used"], np.round(R.parts(*job), 1).tolist()


if __name__ == "__main__":
    if sys.argv[1] == "try":
        R.OUT = R.OUT.parent / "outside_mnist_try"
        with ProcessPoolExecutor(3) as ex:
            for r in ex.map(one, [("turned", w, 900) for w in ("catch", "swap", "catch1k")]):
                print(*r, flush=True)
    elif sys.argv[1] == "run":
        t, n = time.time(), int(sys.argv[3])
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            for some in ([w for w in R.WAYS if w[:3] != "all"], ["all+", "all1k"]):
                for r in ex.map(one, [(w, y, s) for s in range(n) for w in R.WORLDS for y in some]):
                    print(f"{time.time() - t:.0f} s", *r[:2], flush=True)
        print("ALL DONE")
    else:
        R.show(int(sys.argv[2]))
