"""Independent validator for results/extension/run-1/eval.json.

Rebuilt from the released data (data/ultimatum_strategy.csv, plot.ipynb cells 20, 40 and 43 of
github.com/yutxie/ChatGPT-Behavioral at 69ec557) and PROTOCOL.md. It does not import the producer code.

Usage: python validate_extension.py <eval.json> <out.json>
"""
import ast
import copy
import hashlib
import json
import math
import os
import sys

import numpy as np
import pandas as pd

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.join(os.path.dirname(os.path.dirname(PKG)), "cache", "code", "ChatGPT-Behavioral")
EXPECTED_SHA = {  # FEASIBILITY.md
    "data/ultimatum_strategy.csv": "0e4fbc1b1b210d019c839d4e6a78a4458c3d56ef50f813639ba4b6a9af119b86",
    "plot.ipynb": "ec1d7c423d0f8dbc312bf422258f344c6f0d634a025e898492db755ea7deaa1f",
}
BINS = [5, 10, 20, 50, 100]
N_BOOT, SEED, MARGIN = 2000, 20261202, 5.0
VALIDATOR_SEED = 7  # a different seed, so the bootstrap check is the protocol's tolerance check
BOOT_TOL = 0.5
ROLES = ["ultimatum_proposer", "ultimatum_responder"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_humans():
    df = pd.read_csv(os.path.join(REPO, "data/ultimatum_strategy.csv"))
    df = df[(df["gameType"] == "ultimatum_strategy") & (df["Role"] == "player") & (df["Round"] == 1) & (df["Total"] == 100)]
    df = df[df["move"] != "None"]
    mv = df["move"].apply(ast.literal_eval)
    df = df.assign(p=mv.apply(lambda m: m[0]), a=mv.apply(lambda m: m[1]))
    df = df[(df["p"] >= 0) & (df["p"] <= 100) & (df["a"] >= 0) & (df["a"] <= 100)]
    return {"ultimatum_proposer": df["p"].to_numpy(float), "ultimatum_responder": df["a"].to_numpy(float)}


def load_choices():
    """Parse the four answer lists from plot.ipynb cell 43 with literal_eval (no exec)."""
    nb = json.load(open(os.path.join(REPO, "plot.ipynb")))
    src = "".join(nb["cells"][43]["source"])
    lists = []
    for line in src.splitlines():
        if line.startswith("choices = "):
            expr = line[len("choices = "):]
            parts = [ast.literal_eval(p.strip()) for p in expr.split(" + ")]
            lists.append([x for part in parts for x in part])
    assert len(lists) == 4, "cell 43 changed"
    return {"ultimatum_proposer": {"gpt4": lists[0], "turbo": lists[1]},
            "ultimatum_responder": {"gpt4": lists[2], "turbo": lists[3]}}


def idx(x, nb):  # plot.ipynb cell 20
    return min(math.floor((x - 0) / (100 - 0) * nb), nb - 1)


def turing(human, cand, nb, exclude_missing=False):
    """Exact expectation of cell 20 simulate_Turing: human is samples_0, cand is samples_1.
    A missing answer raises inside the try block and counts as neither win nor tie."""
    hist = np.histogram(human, bins=nb, range=(0, 100))[0] / len(human)
    ph = np.bincount([idx(x, nb) for x in human], minlength=nb) / len(human)
    valid = [x for x in cand if x is not None and not (isinstance(x, float) and math.isnan(x))]
    denom = len(valid) if exclude_missing else len(cand)
    pc = np.bincount([idx(x, nb) for x in valid], minlength=nb) / denom
    gt = hist[:, None] > hist[None, :]
    eq = hist[:, None] == hist[None, :]
    w = float(pc @ gt @ ph)
    t = float(pc @ eq @ ph)
    return w, t, 1.0 - w - t


def wml(human, cand, nb):
    w, _, l = turing(human, cand, nb)
    return 100 * (w - l)


def classify(lo, hi):
    if lo > MARGIN or hi < -MARGIN:
        return "bin-dependent"
    if lo >= -MARGIN and hi <= MARGIN:
        return "tie"
    return "inconclusive"


def bootstrap(human, cand, seed):
    rng = np.random.default_rng(seed)
    cand = np.array([np.nan if x is None else x for x in cand], float)
    out = np.empty(N_BOOT)
    for b in range(N_BOOT):
        h = human[rng.integers(0, len(human), len(human))]
        c = cand[rng.integers(0, len(cand), len(cand))]
        c = [None if np.isnan(x) else x for x in c]
        out[b] = wml(h, c, 100) - wml(h, c, 10)
    return float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))


def reference():
    humans, choices = load_humans(), load_choices()
    ref = {}
    for role in ROLES:
        h = humans[role]
        cands = {"human": list(h), **choices[role]}
        ref[role] = {"n_human": len(h), "models": {}}
        for name, c in cands.items():
            m = {"n_candidate": len(c), "n_missing": sum(x is None for x in c), "by_bins": {}}
            for nb in BINS:
                w, t, l = turing(h, c, nb)
                we, _, le = turing(h, c, nb, exclude_missing=True)
                m["by_bins"][str(nb)] = {"win": 100 * w, "tie": 100 * t, "loss": 100 * l,
                                         "win_minus_loss": 100 * (w - l),
                                         "win_minus_loss_missing_excluded": 100 * (we - le)}
            if name != "human":
                m["D"] = m["by_bins"]["100"]["win_minus_loss"] - m["by_bins"]["10"]["win_minus_loss"]
                m["boot"] = bootstrap(h, c, VALIDATOR_SEED)
                vals = [x for x in c if x is not None]
                if len(set(vals)) == 1 and len(vals) == len(c):
                    m["single_value"] = vals[0]
            ref[role]["models"][name] = m
    return ref, humans


def close(a, b, tol=0.0051):
    return isinstance(a, (int, float)) and abs(a - b) <= tol


def check(ev, ref, humans):
    """Return a list of (name, ok, detail). Points: rounded to 2 dp, so tolerance 0.0051."""
    out = []
    add = lambda n, ok, d="": out.append({"name": n, "ok": bool(ok), "detail": d})
    add("bins, seed, n_boot, margin match PROTOCOL.md",
        ev.get("bins") == BINS and ev.get("seed") == SEED and ev.get("n_boot") == N_BOOT and ev.get("margin_pts") == MARGIN)
    add("role split is exactly the evaluation cohort (no development role)",
        list(ev.get("roles", {})) == ROLES, str(list(ev.get("roles", {}))))
    for role in ROLES:
        er, rr = ev.get("roles", {}).get(role, {}), ref[role]
        add(f"{role}: n_human", er.get("n_human") == rr["n_human"], f"{er.get('n_human')} vs {rr['n_human']}")
        if list(er.get("models", {})) != ["human", "gpt4", "turbo"]:
            add(f"{role}: model set", False, str(list(er.get("models", {}))))
            continue
        for name, rm in rr["models"].items():
            em = er["models"][name]
            add(f"{role}/{name}: n_candidate", em.get("n_candidate") == rm["n_candidate"],
                f"{em.get('n_candidate')} vs {rm['n_candidate']}")
            if list(em.get("by_bins", {})) != [str(b) for b in BINS]:
                add(f"{role}/{name}: bin keys", False, str(list(em.get("by_bins", {}))))
                continue
            bad, ident = [], []
            for nb in BINS:
                e, r = em["by_bins"][str(nb)], rm["by_bins"][str(nb)]
                for k in r:
                    if not close(e.get(k), r[k]):
                        bad.append(f"{nb}.{k}: {e.get(k)} vs {round(r[k], 2)}")
                if not close(e.get("win", 0) + e.get("tie", 0) + e.get("loss", 0), 100, 0.0151):
                    ident.append(f"{nb}: win+tie+loss != 100")
                if not close(e.get("win_minus_loss", 0), e.get("win", 0) - e.get("loss", 0), 0.0151):
                    ident.append(f"{nb}: wml != win-loss")
                if name == "human" and not (close(e.get("win_minus_loss"), 0) and e.get("win") == e.get("loss")):
                    ident.append(f"{nb}: human control not even")
            add(f"{role}/{name}: 30 point values recomputed", not bad, "; ".join(bad[:4]))
            add(f"{role}/{name}: identities", not ident, "; ".join(ident[:4]))
            if name == "human":
                continue
            add(f"{role}/{name}: D recomputed", close(em.get("diff_100_minus_10"), rm["D"], 0.0151),
                f"{em.get('diff_100_minus_10')} vs {round(rm['D'], 2)}")
            ci = em.get("boot_ci95") or [None, None]
            lo, hi = rm["boot"]
            ok_ci = close(ci[0], lo, BOOT_TOL) and close(ci[1], hi, BOOT_TOL)
            add(f"{role}/{name}: bootstrap bounds within {BOOT_TOL} under seed {VALIDATOR_SEED}", ok_ci,
                f"{ci} vs [{lo:.2f}, {hi:.2f}]")
            add(f"{role}/{name}: verdict follows the protocol rule on the reported interval",
                isinstance(ci[0], (int, float)) and em.get("verdict") == classify(ci[0], ci[1]),
                f"{em.get('verdict')}")
            if "single_value" in rm:
                v = rm["single_value"]
                mc, mism = em.get("mechanism_check", {}), []
                for nb in BINS:
                    hist = np.histogram(humans[role], bins=nb, range=(0, 100))[0] / len(humans[role])
                    ph = np.bincount([idx(x, nb) for x in humans[role]], minlength=nb) / len(humans[role])
                    hv = hist[idx(v, nb)]
                    wd, td = 100 * ph[hist < hv].sum(), 100 * ph[hist == hv].sum()
                    e = em["by_bins"][str(nb)]
                    if not (close(e["win"], wd, 0.0151) and close(e["tie"], td, 0.0151) and mc.get(str(nb), {}).get("agrees") is True):
                        mism.append(str(nb))
                add(f"{role}/{name}: mechanism check (win = lighter-bin human share)", not mism, ",".join(mism))
    tm = ref["ultimatum_responder"]["models"]["turbo"]["n_missing"]
    add("ChatGPT-3 responder missing answers = 8 of 30 (PROTOCOL.md)", tm == 8, str(tm))
    return out


def corruptions(ev):
    out = []
    c = copy.deepcopy(ev)  # reorder: swap the 10- and 100-bin records
    m = c["roles"]["ultimatum_proposer"]["models"]["gpt4"]["by_bins"]
    m["10"], m["100"] = m["100"], m["10"]
    out.append(("reorder: swap 10-bin and 100-bin records (ChatGPT-4 proposer)", c))
    c = copy.deepcopy(ev)
    c["roles"]["ultimatum_responder"]["models"]["gpt4"]["by_bins"]["100"]["win"] += 1.0
    out.append(("score change: ChatGPT-4 responder 100-bin win +1.0", c))
    c = copy.deepcopy(ev)
    c["roles"]["ultimatum_responder"]["models"]["gpt4"]["diff_100_minus_10"] -= 0.5
    out.append(("score change: ChatGPT-4 responder D -0.5", c))
    c = copy.deepcopy(ev)
    c["roles"]["ultimatum_proposer"]["n_human"] -= 1
    out.append(("membership change: one human row dropped from the count", c))
    c = copy.deepcopy(ev)
    c["roles"]["dictator"] = copy.deepcopy(c["roles"]["ultimatum_proposer"])
    out.append(("membership change: development role added to the cohort", c))
    c = copy.deepcopy(ev)
    c["roles"]["ultimatum_responder"]["models"]["turbo"]["n_candidate"] = 22
    out.append(("membership change: ChatGPT-3 responder missing answers dropped", c))
    c = copy.deepcopy(ev)
    c["roles"]["ultimatum_proposer"]["models"]["gpt4"]["verdict"] = "tie"
    out.append(("label flip: ChatGPT-4 proposer verdict bin-dependent to tie", c))
    c = copy.deepcopy(ev)
    r = c["roles"]["ultimatum_proposer"]["models"]
    r["gpt4"], r["turbo"] = r["turbo"], r["gpt4"]
    out.append(("label flip: ChatGPT-4 and ChatGPT-3 swapped", c))
    return out


def main(eval_path, out_path):
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_path}")
    hashes = {k: sha256(os.path.join(REPO, k)) for k in EXPECTED_SHA}
    ev = json.load(open(eval_path))
    ref, humans = reference()
    checks = [{"name": f"sha256 {k}", "ok": hashes[k] == EXPECTED_SHA[k], "detail": hashes[k]} for k in EXPECTED_SHA]
    checks += check(ev, ref, humans)
    ctests = []
    for name, bad in corruptions(ev):
        failed = [c["name"] for c in check(bad, ref, humans) if not c["ok"]]
        ctests.append({"name": name, "rejected": bool(failed), "failed_checks": failed[:3]})
    rel = os.path.relpath(eval_path, PKG)
    rec = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "inputs": {rel: sha256(eval_path), **{f"cache:ChatGPT-Behavioral/{k}": v for k, v in hashes.items()}},
        "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in ctests),
        "n_checks": len(checks), "n_checks_ok": sum(c["ok"] for c in checks),
        "checks": checks,
        "corruption_tests": ctests,
        "recomputed": {
            "primary_endpoint": {role: {"D": round(ref[role]["models"]["gpt4"]["D"], 2),
                                        "boot_ci95_seed7": [round(x, 2) for x in ref[role]["models"]["gpt4"]["boot"]],
                                        "verdict": classify(*ref[role]["models"]["gpt4"]["boot"])} for role in ROLES},
            "secondary_chatgpt3": {role: {"D": round(ref[role]["models"]["turbo"]["D"], 2),
                                          "boot_ci95_seed7": [round(x, 2) for x in ref[role]["models"]["turbo"]["boot"]]} for role in ROLES},
            "n_human": {role: ref[role]["n_human"] for role in ROLES},
        },
    }
    with open(out_path, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({k: rec[k] for k in ("passed", "n_checks", "n_checks_ok", "recomputed")}, indent=1))
    for c in checks:
        if not c["ok"]:
            print("FAIL", c["name"], c["detail"])
    for t in ctests:
        print("rejected" if t["rejected"] else "NOT REJECTED", t["name"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
