"""Run Part A of the frozen Curiosity v1.1 check (16 paired REAL vs SHAM
seeds, 5 lives each, read-only probes enabled).

Usage:
    python run_partA.py --seeds 100 101 102 103
    python run_partA.py --merge
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from portable.checks import check_curiosity  # noqa: E402

ALL_SEEDS = list(range(100, 116))
DEFAULT_OUT_DIR = ROOT / "portable" / "output" / "curiosity_v1_1_partA"


def run_seeds(seeds: list[int], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for s in seeds:
        t0 = time.perf_counter()
        out_path = out_dir / f"seed_{s}.json"
        res = check_curiosity([s], lives=5, max_steps=None, out=out_path, record_probes=True)
        elapsed = time.perf_counter() - t0
        r = res["real"]["per_seed"][str(s)]
        sh = res["sham"]["per_seed"][str(s)]
        print(
            f"seed={s} elapsed={elapsed:.1f}s | "
            f"REAL steps={r['total_steps']} lp_sum={r['lp_sum']:.3f} flips={r['decisions_changed']} | "
            f"SHAM steps={sh['total_steps']} lp_sum={sh['lp_sum']:.3f} flips={sh['decisions_changed']}",
            flush=True,
        )


def merge_seeds(seeds: list[int], out_dir: Path) -> Path:
    real_per_seed = {}
    sham_per_seed = {}
    for s in seeds:
        p = out_dir / f"seed_{s}.json"
        if not p.exists():
            raise FileNotFoundError(f"Missing seed output: {p}")
        data = json.loads(p.read_text(encoding="utf-8"))
        real_per_seed[str(s)] = data["real"]["per_seed"][str(s)]
        sham_per_seed[str(s)] = data["sham"]["per_seed"][str(s)]

    merged = {
        "seeds": list(seeds),
        "lives": 5,
        "max_steps": None,
        "real": {"per_seed": real_per_seed},
        "sham": {"per_seed": sham_per_seed},
    }
    merged_path = out_dir / "partA_all.json"
    merged_path.write_text(json.dumps(merged, indent=2), encoding="utf-8")
    print(f"Merged {len(seeds)} seeds -> {merged_path}", flush=True)
    return merged_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", type=int, nargs="*", default=[])
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--merge", action="store_true")
    args = parser.parse_args()

    if args.seeds:
        run_seeds(args.seeds, args.out_dir)
    if args.merge:
        merge_seeds(ALL_SEEDS, args.out_dir)


if __name__ == "__main__":
    main()
