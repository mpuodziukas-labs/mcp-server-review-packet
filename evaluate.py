#!/usr/bin/env python3
"""Run the checker over the real packet and every planted case. Exit 1 on any mismatch."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import checker  # noqa: E402


def run_case(name):
    overlay = None if name == "real" else os.path.join(HERE, "cases", name)
    if overlay is not None and not os.path.isdir(overlay):
        return "ERROR", ["case directory missing"]
    try:
        problems = checker.check(HERE, overlay)
    except Exception as exc:  # unreadable packet is a failure, never a pass
        return "ERROR", [type(exc).__name__]
    rules = sorted({r for r, _ in problems})
    return ("FAIL" if problems else "PASS"), rules


def main():
    with open(os.path.join(HERE, "cases", "expected.json"), encoding="utf-8") as fh:
        expected = json.load(fh)
    if len(expected) < 10:
        print("expected.json lists %d cases, need at least 10" % len(expected))
        return 1
    results = []
    print("| case | expected | got | rules | match |")
    print("|---|---|---|---|---|")
    for name, exp in expected.items():
        got, rules = run_case(name)
        want_rules = [exp["rule"]] if exp["expect"] == "FAIL" else []
        ok = got == exp["expect"] and rules == want_rules
        results.append({"case": name, "expected": exp["expect"], "got": got,
                        "rules": rules, "match": ok})
        print("| %s | %s | %s | %s | %s |" % (name, exp["expect"], got, ",".join(rules) or "-",
                                              "yes" if ok else "NO"))
    bad = [r for r in results if not r["match"]]
    for r in bad:
        print("MISMATCH %s expected %s got %s rules %s" % (r["case"], r["expected"], r["got"],
                                                           ",".join(r["rules"]) or "-"))
    matched = len(results) - len(bad)
    print("cases: %d/%d match" % (matched, len(results)))
    with open(os.path.join(HERE, "PROOF.json"), "w", encoding="utf-8") as fh:
        json.dump({"matched": matched, "total": len(results), "cases": results}, fh, indent=2)
        fh.write("\n")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
