"""Sealed extension run on the held-out evaluation roles. Refuses to start if the seal is broken
or if the output already exists."""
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

BINS = (5, 10, 20, 50, 100)
N_BOOT = 2000
SEED = 20261202
MARGIN = 5.0


def classify(lo, hi, margin=MARGIN):
    if lo > margin or hi < -margin:
        return "bin-dependent"
    if lo >= -margin and hi <= margin:
        return "tie"
    return "inconclusive"


def mechanism_check(human, value, nb):
    """Single-value candidate: win is the human share in bins lighter than the candidate's bin."""
    h = np.histogram(human, bins=nb, range=(0, 100))[0] / len(human)
    p0 = np.bincount(turing.bin_index(human, nb).astype(int), minlength=nb) / len(human)
    v = int(turing.bin_index([value], nb)[0])
    return round(100 * float(p0[h < h[v]].sum()), 2), round(100 * float(p0[h == h[v]].sum()), 2)


def main(out_dir):
    problems = integrity.check_seal(PKG)
    if problems:
        sys.exit("seal check failed: " + "; ".join(problems))
    out_path = os.path.join(out_dir, "eval.json")
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_path}")
    progress = os.path.join(out_dir, "progress.jsonl")
    rng = np.random.default_rng(SEED)
    result = {"bins": list(BINS), "n_boot": N_BOOT, "seed": SEED, "margin_pts": MARGIN, "roles": {}}
    for role in turing.EVAL_ROLES:
        human = turing.human_samples(role)
        rr = {"n_human": int(len(human)), "models": {}}
        cands = {"human": human, **turing.MODEL_CHOICES[role]}
        for name, cand in cands.items():
            t0 = time.time()
            m = {"n_candidate": int(len(cand)), "by_bins": {}}
            for nb in BINS:
                w, t, l = turing.exact_turing(human, cand, n_bin=nb)
                we, te, le = turing.exact_turing(human, cand, n_bin=nb, missing="exclude")
                m["by_bins"][str(nb)] = {"win": round(100 * w, 2), "tie": round(100 * t, 2), "loss": round(100 * l, 2),
                                         "win_minus_loss": round(100 * (w - l), 2),
                                         "win_minus_loss_missing_excluded": round(100 * (we - le), 2)}
            vals = np.asarray(cand, dtype=float)
            if name != "human" and np.all(vals == vals[0]):
                m["mechanism_check"] = {}
                for nb in BINS:
                    w_d, t_d = mechanism_check(human, vals[0], nb)
                    ok = abs(w_d - m["by_bins"][str(nb)]["win"]) <= 0.01 and abs(t_d - m["by_bins"][str(nb)]["tie"]) <= 0.01
                    m["mechanism_check"][str(nb)] = {"win_direct": w_d, "tie_direct": t_d, "agrees": bool(ok)}
            if name != "human":
                d = turing.bootstrap_diff(human, cand, 10, 100, rng, n_boot=N_BOOT)
                lo, hi = float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))
                m["diff_100_minus_10"] = round(m["by_bins"]["100"]["win_minus_loss"] - m["by_bins"]["10"]["win_minus_loss"], 2)
                m["boot_ci95"] = [round(lo, 2), round(hi, 2)]
                m["verdict"] = classify(lo, hi)
            rr["models"][name] = m
            integrity.append_progress(progress, {"role": role, "model": name, "seconds": round(time.time() - t0, 2)})
        result["roles"][role] = rr
    with integrity.open_new(out_path) as f:
        json.dump(result, f, indent=1)
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results/extension/run-1"))
