"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed.

A validation record named as superseded in results/validation-disposition.json is skipped; its replacement must pass.
Inputs prefixed "cache:" live in the shared cache (cache/code/); they are hash-checked when the cache is present.
"""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
CACHE = os.path.abspath(os.path.join(PKG, "..", "..", "cache", "code"))
EVAL = "results/extension/run-2/eval.json"
BINS = ["5", "10", "20", "50", "100"]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    return json.load(open(os.path.join(PKG, rel)))


def check_validations():
    superseded = {}
    disp = os.path.join(PKG, "results", "validation-disposition.json")
    if os.path.exists(disp):
        superseded = {s["record"]: s["superseded_by"] for s in json.load(open(disp))["superseded"]}
    names = sorted(f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json"))
    assert names, "no validation results"
    checked, cache_absent = [], []
    for name in names:
        if name in superseded:
            assert superseded[name] in names, f"{name} is superseded by a missing record"
            continue
        rec = load(f"results/{name}")
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            if rel.startswith("cache:"):
                path = os.path.join(CACHE, rel[len("cache:"):])
                if not os.path.exists(path):
                    cache_absent.append(rel)
                    continue
            else:
                path = os.path.join(PKG, rel)
            assert sha256(path) == digest, f"{rel} changed after {name}"
        assert EVAL in rec["inputs"], f"{name} does not cover {EVAL}"
        checked.append(name)
    assert checked, "no passing validation covers the projected run"
    return checked, cache_absent


def fmt(v):
    return f"{abs(v):.2f}"


def project(ev):
    roles = {}
    for key, role in (("proposer", "ultimatum_proposer"), ("responder", "ultimatum_responder")):
        r = ev["roles"][role]
        g, t, h = r["models"]["gpt4"], r["models"]["turbo"], r["models"]["human"]
        entry = {
            "n_human": r["n_human"],
            "gpt4": {
                "n_candidate": g["n_candidate"],
                "wml": {b: g["by_bins"][b]["win_minus_loss"] for b in BINS},
                "d": g["diff_100_minus_10"],
                "ci": g["boot_ci95"],
                "verdict": g["verdict"],
            },
            "turbo": {"d": t["diff_100_minus_10"], "ci": t["boot_ci95"], "verdict": t["verdict"]},
            "human": {"wml": {b: abs(h["by_bins"][b]["win_minus_loss"]) for b in BINS}},
        }
        if key == "proposer":
            entry["turbo"]["wml"] = {b: t["by_bins"][b]["win_minus_loss"] for b in ("10", "100")}
        else:
            entry["gpt4"]["wtl10"] = {k: g["by_bins"]["10"][k] for k in ("win", "tie", "loss")}
            entry["turbo"]["wml10"] = t["by_bins"]["10"]["win_minus_loss"]
            entry["turbo"]["wml10_missing_excluded"] = t["by_bins"]["10"]["win_minus_loss_missing_excluded"]
        roles[key] = entry
    return roles


def numbers(obj):
    if isinstance(obj, bool):
        return
    if isinstance(obj, (int, float)):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from numbers(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from numbers(v)


def main():
    checked, cache_absent = check_validations()
    ev = load(EVAL)
    claims = load("claims.json")["claims"]
    shown = {v.replace(",", "") for c in claims for v in c["display_values"]}
    roles = project(ev)
    # Every number the page can show must already be a claim display value.
    for v in numbers(roles):
        assert fmt(v) in shown or str(v) in shown or f"{v:,}".replace(",", "") in shown, f"value {v} is not a claim display value"
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "source": EVAL,
        "source_sha256": sha256(os.path.join(PKG, EVAL)),
        "validations": checked,
        "cache_inputs_unchecked": cache_absent,
        "paper_bins": "10",
        "bins": BINS,
        "proposer_answer": 50,
        "roles": roles,
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), "from", EVAL, "validated by", ", ".join(checked))


if __name__ == "__main__":
    main()
