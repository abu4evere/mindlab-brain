"""How many winters does a first Bob see, and what does each cost? Only reads the whole lives of practice (output/own_eyes/whole_counted, five check lands, 8,000 steps; winter = steps 2,000 to 4,000 and 6,000 to 8,000).
  python winters.py"""
import json
from pathlib import Path
D = Path(__file__).resolve().parents[2] / "output" / "own_eyes" / "whole_counted"
for who in ("own", "plain"):
    f = sorted((D / f"{who}_among_alike").glob("*.json"))
    e = [(x["lived"], x["why"]) for p in f for x in json.loads(p.read_text())["lives"] if x["born"] == 0]
    at = lambda t: sum(l >= t for l, _ in e)
    starved = lambda a, b: sum(a <= l < b and w == "hunger" for l, w in e)
    print(f"{who:6s} {len(f)} lands, {len(e)} first ones: met winter 1 {at(2000)}, starved in it {starved(2000, 4000)}, met winter 2 {at(6000)}, starved in it {starved(6000, 8000)}; starved in summer 1 {starved(0, 2000)}, in summer 2 {starved(4000, 6000)}")
