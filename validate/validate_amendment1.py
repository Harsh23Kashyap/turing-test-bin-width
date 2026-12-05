"""Validator for the AMENDMENT-1 run, results/extension/run-2/eval.json.

Reuses validate/validate_extension.py (the independent validator; no producer import) with the
bootstrap count raised to 20,000 on both sides, as AMENDMENT-1.md states. The seed (7) and the
0.5-point tolerance are unchanged. Adds one check: every point value and count in run-2 equals
run-1 exactly, since the amendment changes only the bootstrap count.
Usage: python validate_amendment1.py <run-2 eval.json> <run-1 eval.json> <out.json>
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate_extension as v  # noqa: E402

v.N_BOOT = 20000


def points(ev):
    out = {}
    for role, rr in ev["roles"].items():
        out[f"{role}/n_human"] = rr["n_human"]
        for name, m in rr["models"].items():
            out[f"{role}/{name}/n_candidate"] = m["n_candidate"]
            out[f"{role}/{name}/diff_100_minus_10"] = m.get("diff_100_minus_10")
            for nb, e in m["by_bins"].items():
                for k, x in e.items():
                    out[f"{role}/{name}/{nb}/{k}"] = x
    return out


def main(eval_path, run1_path, out_path):
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_path}")
    hashes = {k: v.sha256(os.path.join(v.REPO, k)) for k in v.EXPECTED_SHA}
    ev, ev1 = json.load(open(eval_path)), json.load(open(run1_path))
    ref, humans = v.reference()
    p2, p1 = points(ev), points(ev1)
    diff = sorted(k for k in set(p1) | set(p2) if p1.get(k) != p2.get(k))

    def all_checks(e):
        q = points(e)
        d = sorted(k for k in set(p1) | set(q) if p1.get(k) != q.get(k))
        return v.check(e, ref, humans) + [{"name": "point values and counts equal run-1 exactly", "ok": not d,
                                           "detail": f"{len(p1) - len(d)} of {len(p1)} equal; differing: {d[:5]}"}]

    checks = [{"name": f"sha256 {k}", "ok": hashes[k] == v.EXPECTED_SHA[k], "detail": hashes[k]} for k in v.EXPECTED_SHA]
    checks += all_checks(ev)
    ctests = []
    for name, bad in v.corruptions(ev):
        failed = [c["name"] for c in all_checks(bad) if not c["ok"]]
        ctests.append({"name": name, "rejected": bool(failed), "failed_checks": failed[:3]})
    rec = {
        "validator": "validate/validate_amendment1.py",
        "label": "separately implemented local validation",
        "amendment": "AMENDMENT-1.md",
        "inputs": {os.path.relpath(eval_path, v.PKG): v.sha256(eval_path),
                   os.path.relpath(run1_path, v.PKG): v.sha256(run1_path),
                   **{f"cache:ChatGPT-Behavioral/{k}": h for k, h in hashes.items()}},
        "n_boot": v.N_BOOT, "validator_seed": v.VALIDATOR_SEED, "boot_tolerance_pts": v.BOOT_TOL,
        "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in ctests),
        "n_checks": len(checks), "n_checks_ok": sum(c["ok"] for c in checks),
        "checks": checks,
        "corruption_tests": ctests,
        "recomputed": {
            "primary_endpoint": {r: {"D": round(ref[r]["models"]["gpt4"]["D"], 2),
                                     "boot_ci95_seed7": [round(x, 2) for x in ref[r]["models"]["gpt4"]["boot"]],
                                     "verdict": v.classify(*ref[r]["models"]["gpt4"]["boot"])} for r in v.ROLES},
            "secondary_chatgpt3": {r: {"D": round(ref[r]["models"]["turbo"]["D"], 2),
                                       "boot_ci95_seed7": [round(x, 2) for x in ref[r]["models"]["turbo"]["boot"]]} for r in v.ROLES},
            "n_human": {r: ref[r]["n_human"] for r in v.ROLES},
            "point_fields_equal_run1": f"{len(p1) - len(diff)} of {len(p1)}",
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
    main(sys.argv[1], sys.argv[2], sys.argv[3])
