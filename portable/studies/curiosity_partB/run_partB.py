"""Run Part B (REAL-ZEROED arm, 16 paired seeds 100..115, 5 lives each) and
merge with Part A's saved REAL arm.

Usage:
    python run_partB.py --seeds 100 101 102 103
    python run_partB.py --merge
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

from portable.checks import check_curiosity_zeroed  # noqa: E402

ALL_SEEDS = list(range(100, 116))
PART_A_ALL = ROOT / "portable" / "output" / "curiosity_v1_1_partA" / "partA_all.json"
DEFAULT_OUT_DIR = ROOT / "portable" / "output" / "curiosity_v1_1_partB"


def run_seeds(seeds: list[int], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for s in seeds:
        t0 = time.perf_counter()
        out_path = out_dir / f"zeroed_seed_{s}.json"
        res = check_curiosity_zeroed([s], lives=5, max_steps=None, out=out_path)
        elapsed = time.perf_counter() - t0
        z = res["real_zeroed"]["per_seed"][str(s)]
        cov5 = sum(1 for l in z["lives"] if l["buttons_tried"] == 5) / len(z["lives"])
        print(
            f"seed={s} elapsed={elapsed:.1f}s | "
            f"ZEROED steps={z['total_steps']} surv={z['survival_rate']:.2f} "
            f"meals={z['mean_meals']:.1f} felt={z['mean_felt']:.4f} cov5={cov5:.2f}",
            flush=True,
        )


def merge_seeds(seeds: list[int], out_dir: Path, part_a_path: Path) -> Path:
    if not part_a_path.exists():
        raise FileNotFoundError(f"Missing Part A merged file: {part_a_path}")
    part_a = json.loads(part_a_path.read_text(encoding="utf-8"))

    real_per_seed = {}
    zeroed_per_seed = {}
    for s in seeds:
        key = str(s)
        real_per_seed[key] = part_a["real"]["per_seed"][key]
        p = out_dir / f"zeroed_seed_{s}.json"
        if not p.exists():
            raise FileNotFoundError(f"Missing Part B zeroed seed output: {p}")
        zdata = json.loads(p.read_text(encoding="utf-8"))
        z_entry = zdata["real_zeroed"]["per_seed"][key]
        assert z_entry["lp_sum"] == 0.0, f"seed {s}: expected lp_sum == 0.0, got {z_entry['lp_sum']}"
        assert z_entry["decisions_changed"] == 0, (
            f"seed {s}: expected decisions_changed == 0, got {z_entry['decisions_changed']}"
        )
        zeroed_per_seed[key] = z_entry

    merged = {
        "seeds": list(seeds),
        "lives": 5,
        "max_steps": None,
        "real": {"per_seed": real_per_seed},
        "real_zeroed": {"per_seed": zeroed_per_seed},
    }
    merged_path = out_dir / "partB_all.json"
    merged_path.write_text(json.dumps(merged, indent=2), encoding="utf-8")
    print(f"Merged {len(seeds)} seeds -> {merged_path}", flush=True)
    return merged_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", type=int, nargs="*", default=[])
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--part-a", type=Path, default=PART_A_ALL)
    parser.add_argument("--merge", action="store_true")
    args = parser.parse_args()

    if args.seeds:
        run_seeds(args.seeds, args.out_dir)
    if args.merge:
        merge_seeds(ALL_SEEDS, args.out_dir, args.part_a)


if __name__ == "__main__":
    main()
