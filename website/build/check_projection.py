"""Compare every field in dist/data.json back to claims.json and the validated eval.json. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from project_data import PKG, project, sha256  # noqa: E402

DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    problems = []
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs from claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    src_path = os.path.join(PKG, data["source"])
    if sha256(src_path) != data["source_sha256"]:
        problems.append(f"{data['source']} hash differs")
    expected = project(json.load(open(src_path)))
    for role, entry in expected.items():
        for model, fields in entry.items() if isinstance(entry, dict) else []:
            if data["roles"][role].get(model) != fields:
                problems.append(f"roles.{role}.{model} differs from {data['source']}")
    if data["roles"].keys() != expected.keys():
        problems.append("role set differs")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the file body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
