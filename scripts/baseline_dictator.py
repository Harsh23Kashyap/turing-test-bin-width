"""Baseline replay on the development slice (Dictator only). Writes results/baseline/dictator.json once."""
import json
import os
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")
import turing  # noqa: E402
from prt import integrity  # noqa: E402

out_path = os.path.join(PKG, "results/baseline/dictator.json")
human = turing.human_dictator()
rows = {}
rng = np.random.default_rng(0)
for name, cand in (("human", human), ("gpt4", turing.MODEL_CHOICES["dictator"]["gpt4"]),
                   ("turbo", turing.MODEL_CHOICES["dictator"]["turbo"])):
    t0 = time.time()
    mc = turing.simulate_turing_replica(human, cand, rng)
    ex = turing.exact_turing(human, cand)
    rows[name] = {"replica_mc": [round(100 * v, 2) for v in mc], "exact": [round(100 * v, 2) for v in ex],
                  "n_candidate": int(len(cand)), "seconds": round(time.time() - t0, 2)}
record = {"role": "dictator", "n_human": int(len(human)), "seed": 0, "n_draw": 100000, "n_bin": 10, "rows": rows}
with integrity.open_new(out_path) as f:
    json.dump(record, f, indent=1)
print(json.dumps(record, indent=1))
