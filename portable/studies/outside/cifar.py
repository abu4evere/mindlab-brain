"""The recipe on CIFAR-10, photos of ten kinds of things (design/memory_outside_v5.md). Two photos of a cat are not alike dot by dot, so nearness is taken in what a seeing part makes of them.
  python cifar.py school 900          a seeing part learns from 25,000 photos with their true names, then looks at the other 25,000 and what it sees is kept (256 numbers a photo). Needs torch and ~/pictures/cifar/cifar-10-binary.tar.gz from https://www.cs.toronto.edu/~kriz/
  python cifar.py try 900 | run 4 8 | show 8
A life is that of rivals.py on what the seeing part sees; the seeing part stays as it is, the net that learns the names (256 - 128 - 10) begins with nothing. The photos of a life were never seen in its school."""
import os
import sys

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import json  # noqa: E402
import tarfile  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402
from types import SimpleNamespace  # noqa: E402

import numpy as np  # noqa: E402
import rivals as R  # noqa: E402

FOLDER = Path.home() / "pictures" / "cifar"
R.OUT, R.OWN = R.OUT.parent / "outside_cifar", True
R.WAYS = ("recent+", "all+", "catch", "swap", "all1k", "catch1k", "swap1k", "allq", "quick")


def school(seed, epochs=8, size=128):
    import torch
    from torch import nn
    torch.set_num_threads(1)
    torch.manual_seed(seed)
    with tarfile.open(FOLDER / "cifar-10-binary.tar.gz") as f:
        raw = np.concatenate([np.frombuffer(f.extractfile(m).read(), np.uint8).reshape(-1, 3073) for m in sorted(f.getmembers(), key=lambda m: m.name) if "data_batch" in m.name])
    y, x = torch.tensor(raw[:, 0].astype(int)), torch.tensor(raw[:, 1:].reshape(-1, 3, 32, 32).copy())
    order = torch.randperm(len(y))
    A, B = order[:25_000], order[25_000:]
    pic = lambda i: (x[i].float() / 255 - .47) / .25
    c = lambda a, b: [nn.Conv2d(a, b, 3, padding=1, bias=False), nn.BatchNorm2d(b), nn.ReLU(), nn.MaxPool2d(2)]
    see = nn.Sequential(*c(3, 32), *c(32, 64), *c(64, 128), nn.Flatten(), nn.Linear(2048, 256), nn.ReLU())
    name = nn.Sequential(nn.Dropout(.3), nn.Linear(256, 10))
    steps = epochs * (len(A) // size)
    opt = torch.optim.Adam([*see.parameters(), *name.parameters()], 1e-3)
    plan, t = torch.optim.lr_scheduler.OneCycleLR(opt, 4e-3, total_steps=steps), time.time()
    for e in range(epochs):
        mix = A[torch.randperm(len(A))]
        for k in range(len(A) // size):
            i = mix[k * size:(k + 1) * size]
            p = pic(i)
            flip = torch.rand(size) < .5
            p[flip] = p[flip].flip(3)
            loss = nn.functional.cross_entropy(name(see(p)), y[i])
            opt.zero_grad()
            loss.backward()
            opt.step()
            plan.step()
            if e == 0 and k == 9:
                print(f"{time.time() - t:.1f} s for 10 of {steps} lessons", flush=True)
    see.eval(), name.eval()
    with torch.no_grad():
        F = torch.cat([see(pic(i)) for i in B.split(500)])
        good = float((name(F).argmax(1) == y[B]).float().mean())
    F = F.numpy()
    F *= np.sqrt(64 * .2) / np.sqrt((F ** 2).sum(1).mean())                 # about as long as the pictures of the first looks
    R.OUT.mkdir(parents=True, exist_ok=True)
    np.savez(R.OUT / f"seen_{seed}.npz", data=(F * 16).astype(np.float32), target=y[B].numpy())
    print(f"school {seed}: {100 * good:.1f} of 100 photos it never saw named right, {time.time() - t:.0f} s", flush=True)


def one(job):
    t = time.time()
    if not R.file(*job).exists():
        z = np.load(R.OUT / f"seen_{job[2]}.npz")
        R.load_digits = lambda: SimpleNamespace(data=z["data"], target=z["target"])
        R.life(*job)
    j = json.loads(R.file(*job).read_text())
    return job, round(time.time() - t), j["ends"], j["caught"], j["used"], np.round(R.parts(*job), 1).tolist()


if __name__ == "__main__":
    if sys.argv[1] == "school":
        school(int(sys.argv[2]))
    elif sys.argv[1] == "try":
        s = int(sys.argv[2])
        with ProcessPoolExecutor(4) as ex:
            for r in ex.map(one, [(k, w, s) for w in ("quick", "catch") for k in R.WORLDS]):
                print(*r, flush=True)
    elif sys.argv[1] == "run":
        t, workers, n = time.time(), int(sys.argv[2]), int(sys.argv[3])
        with ProcessPoolExecutor(workers) as ex:
            list(ex.map(school, [s for s in range(n) if not (R.OUT / f"seen_{s}.npz").exists()]))
            for some in ([w for w in R.WAYS if w[:3] not in ("all", "rec")], ["recent+", "all+", "all1k", "allq"]):
                for r in ex.map(one, [(w, y, s) for s in range(n) for w in R.WORLDS for y in some]):
                    print(f"{time.time() - t:.0f} s", *r[:2], flush=True)
        print("ALL DONE")
    else:
        R.show(int(sys.argv[2]))
