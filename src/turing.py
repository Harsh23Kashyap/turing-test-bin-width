"""Behavioral Turing test of Mei et al. (PNAS 2024), replayed from released outputs.

The chatbot answer lists and the human filters are copied from plot.ipynb in
github.com/yutxie/ChatGPT-Behavioral at 69ec5575efc373382de5bfc6e457667c2d0b3e60,
MIT License, Copyright (c) 2023 Yutong Xie.
"""
import ast
import csv
import math
import os

import numpy as np

UPSTREAM = os.environ.get(
    "TURING_UPSTREAM",
    "../../cache/code/ChatGPT-Behavioral",
)

NAN = float("nan")

# plot.ipynb cell 33 (Dictator) and cell 43 (Ultimatum); None kept as NaN as in choices_to_df.
MODEL_CHOICES = {
    "dictator": {
        "gpt4": [50.0] * 30,
        "turbo": [25, 35, 70, 30, 20, 25, 40, 80, 30, 30, 40, 30, 30, 30, 30, 30, 40, 40, 30, 30, 40, 30, 60, 20, 40,
                  25, 30, 30, 30],
    },
    "ultimatum_proposer": {
        "gpt4": [50.0] * 30,
        "turbo": [40, 40, 40, 30, 70, 70, 50, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 30, 30, 35, 50, 40, 70, 40, 60,
                  60, 70, 40, 50],
    },
    "ultimatum_responder": {
        "gpt4": [50.0, 50.0, 50.0, 1.0, 1.0, 1.0, 50.0, 25.0, 50.0, 1.0, 1.0, 20.0, 50.0, 50.0, 50.0, 20.0, 50.0, 1.0, 1.0,
                 1.0, 50.0, 50.0, 50.0, 1.0, 1.0, 1.0, 20.0, 1.0, 0, 1],
        "turbo": [NAN, 50, 50, 50, 50, 30, NAN, NAN, 30, 33.33, 40, NAN, 50, 40, NAN, 1, 30, NAN, 10, 50, 30, 10, 30, NAN,
                  30, NAN, 10, 30, 30, 30],
    },
}

DEV_ROLES = ("dictator",)
EVAL_ROLES = ("ultimatum_proposer", "ultimatum_responder")


def human_dictator(upstream=UPSTREAM):
    moves = []
    with open(os.path.join(upstream, "data/dictator.csv")) as f:
        for r in csv.DictReader(f):
            if r["Role"] != "first" or int(r["Round"]) > 1 or int(r["Total"]) != 100:
                continue
            if r["move"] == "None" or r["gameType"] != "dictator":
                continue
            m = float(r["move"])
            if 0 <= m <= 100:
                moves.append(m)
    return np.array(moves)


def human_ultimatum(upstream=UPSTREAM):
    propose, accept = [], []
    with open(os.path.join(upstream, "data/ultimatum_strategy.csv")) as f:
        for r in csv.DictReader(f):
            if r["gameType"] != "ultimatum_strategy" or r["Role"] != "player":
                continue
            if int(r["Round"]) != 1 or int(r["Total"]) != 100 or r["move"] == "None":
                continue
            p, a = ast.literal_eval(r["move"])[:2]
            if 0 <= p <= 100 and 0 <= a <= 100:
                propose.append(float(p))
                accept.append(float(a))
    return np.array(propose), np.array(accept)


def human_samples(role, upstream=UPSTREAM):
    if role == "dictator":
        return human_dictator(upstream)
    p, a = human_ultimatum(upstream)
    return {"ultimatum_proposer": p, "ultimatum_responder": a}[role]


def bin_index(x, n_bin, lim_a=0.0, lim_b=100.0):
    """Notebook binning: floor onto n_bin equal bins, the top edge folded into the last bin. NaN stays NaN."""
    x = np.asarray(x, dtype=float)
    idx = np.floor((x - lim_a) / (lim_b - lim_a) * n_bin)
    return np.minimum(idx, n_bin - 1)


def simulate_turing_replica(samples_0, samples_1, rng, n_bin=10, lim_a=0, lim_b=100, n_draw=100000):
    """Line-for-line replica of simulate_Turing (cell 20), with an explicit generator for the seed."""
    samples_0 = np.asarray(samples_0, dtype=float)
    samples_1 = np.asarray(samples_1, dtype=float)
    hist_0 = np.histogram(samples_0, bins=n_bin, range=(lim_a, lim_b))[0] / len(samples_0)
    n_wins = n_ties = 0
    for _ in range(n_draw):
        try:
            s0 = rng.choice(samples_0)
            s1 = rng.choice(samples_1)
            i0 = min(math.floor((s0 - lim_a) / (lim_b - lim_a) * n_bin), n_bin - 1)
            i1 = min(math.floor((s1 - lim_a) / (lim_b - lim_a) * n_bin), n_bin - 1)
            if hist_0[i1] > hist_0[i0]:
                n_wins += 1
            elif hist_0[i1] == hist_0[i0]:
                n_ties += 1
        except (ValueError, IndexError):
            continue
    return n_wins / n_draw, n_ties / n_draw, (n_draw - n_wins - n_ties) / n_draw


def exact_turing(samples_0, samples_1, n_bin=10, lim_a=0, lim_b=100, missing="loss"):
    """Expected value of the notebook test without Monte Carlo error.

    missing="loss" scores a NaN candidate draw as a loss (the notebook path);
    missing="exclude" drops NaN candidate answers before scoring.
    """
    samples_0 = np.asarray(samples_0, dtype=float)
    samples_1 = np.asarray(samples_1, dtype=float)
    hist_0 = np.histogram(samples_0, bins=n_bin, range=(lim_a, lim_b))[0] / len(samples_0)
    p0 = np.bincount(bin_index(samples_0, n_bin, lim_a, lim_b).astype(int), minlength=n_bin) / len(samples_0)
    ok = ~np.isnan(samples_1)
    denom = len(samples_1) if missing == "loss" else ok.sum()
    p1 = np.bincount(bin_index(samples_1[ok], n_bin, lim_a, lim_b).astype(int), minlength=n_bin) / denom
    h1, h0 = hist_0[:, None], hist_0[None, :]
    joint = p1[:, None] * p0[None, :]
    win = float((joint * (h1 > h0)).sum())
    tie = float((joint * (h1 == h0)).sum())
    return win, tie, 1.0 - win - tie


def bootstrap_diff(samples_0, samples_1, bins_a, bins_b, rng, n_boot=2000, missing="loss"):
    """Resample human and chatbot answers independently; return the (bins_b minus bins_a)
    win-minus-loss differences in percentage points."""
    samples_0 = np.asarray(samples_0, dtype=float)
    samples_1 = np.asarray(samples_1, dtype=float)
    out = np.empty(n_boot)
    for b in range(n_boot):
        s0 = rng.choice(samples_0, size=len(samples_0), replace=True)
        s1 = rng.choice(samples_1, size=len(samples_1), replace=True)
        wa, _, la = exact_turing(s0, s1, n_bin=bins_a, missing=missing)
        wb, _, lb = exact_turing(s0, s1, n_bin=bins_b, missing=missing)
        out[b] = 100 * ((wb - lb) - (wa - la))
    return out
