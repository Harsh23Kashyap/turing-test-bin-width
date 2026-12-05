"""Check a bin-bench case card against the site's data.json and claims.json. Exit 0 when every field ties back.

Usage: python3 website/tools/check_export.py <case-card.json> [data.json]
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, "..", ".."))


def main():
    card = json.load(open(sys.argv[1]))
    data_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "dist", "data.json")
    data = json.load(open(data_path))
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    for key in ("schema", "package_version", "data_sha256", "claim_ids", "exported_at", "role", "bins", "compare_bins", "evidence"):
        if key not in card:
            problems.append(f"card lacks {key}")
    if problems:
        return finish(problems)
    if card["data_sha256"] != data["data_sha256"]:
        problems.append("card data_sha256 differs from data.json")
    if card["package_version"] != data["package_version"]:
        problems.append("package_version differs")
    if card.get("source_sha256") != data["source_sha256"]:
        problems.append("source_sha256 differs")
    role = data["roles"].get(card["role"])
    if role is None or card["bins"] not in data["bins"] or card["compare_bins"] not in data["bins"]:
        problems.append("role or bin count not in data.json")
        return finish(problems)
    if card["win_minus_loss"] != role["gpt4"]["wml"][card["bins"]]:
        problems.append("win_minus_loss differs from data.json")
    if card["compare_win_minus_loss"] != role["gpt4"]["wml"][card["compare_bins"]]:
        problems.append("compare_win_minus_loss differs from data.json")
    if card["human_control"] != role["human"]["wml"][card["bins"]]:
        problems.append("human_control differs from data.json")
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if not card["claim_ids"] or any(i not in claims for i in card["claim_ids"]):
        problems.append(f"unknown or missing claim ids {card['claim_ids']}")
    shown = {v.replace(",", "") for i in card["claim_ids"] if i in claims for v in claims[i]["display_values"]}
    for v in (card["win_minus_loss"], card["compare_win_minus_loss"], card["human_control"]):
        if f"{abs(v):.2f}" not in shown:
            problems.append(f"value {v} is not a display value of the cited claims")
    for ptr in card["evidence"]:
        rel, _, path = ptr.partition("#")
        node = json.load(open(os.path.join(PKG, rel)))
        for part in path.strip("/").split("/"):
            node = node[part]
        if node not in (card["win_minus_loss"], card["compare_win_minus_loss"]):
            problems.append(f"evidence {ptr} does not resolve to a card value")
    return finish(problems)


def finish(problems):
    for p in problems:
        print("FAIL", p)
    print("case card check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
