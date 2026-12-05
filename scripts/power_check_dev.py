"""Discriminating-power check on the development slice (Dictator). Writes results/power/dictator.json once."""
import json
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")
import turing  # noqa: E402
from prt import integrity  # noqa: E402

human = turing.human_dictator()
rng = np.random.default_rng(1)
out = {"role": "dictator", "n_boot": 1000, "seed": 1, "models": {}}
for m in ("gpt4", "turbo"):
    cand = turing.MODEL_CHOICES["dictator"][m]
    point = {}
    for nb in (5, 10, 20, 50, 100):
        w, t, l = turing.exact_turing(human, cand, n_bin=nb)
        point[nb] = round(100 * (w - l), 2)
    d = turing.bootstrap_diff(human, cand, 10, 100, rng, n_boot=1000)
    out["models"][m] = {"win_minus_loss_by_bins": point,
                        "diff_100_minus_10": round(point[100] - point[10], 2),
                        "boot_ci95": [round(float(np.percentile(d, 2.5)), 2), round(float(np.percentile(d, 97.5)), 2)],
                        "boot_halfwidth": round(float(np.percentile(d, 97.5) - np.percentile(d, 2.5)) / 2, 2)}
with integrity.open_new(os.path.join(PKG, "results/power/dictator.json")) as f:
    json.dump(out, f, indent=1)
print(json.dumps(out, indent=1))
