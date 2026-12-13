#!/usr/bin/env python3
"""Run the checker once over each held-out case and print k/N against heldout/labels.json.

Exit 0 after reporting, whatever the score: a weak held-out result is reported as it
came. Exit 2 only if the case set is malformed (missing label file or case directory).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import checker  # noqa: E402


def main():
    held = os.path.join(HERE, "heldout")
    try:
        with open(os.path.join(held, "labels.json"), encoding="utf-8") as fh:
            labels = json.load(fh)
    except OSError as exc:
        print("ERROR " + str(exc))
        return 2
    if not labels:
        print("ERROR no held-out labels")
        return 2
    print("| case | label | got | rules | match |")
    print("|---|---|---|---|---|")
    hits = {"PASS": 0, "FAIL": 0}
    totals = {"PASS": 0, "FAIL": 0}
    for name, label in labels.items():
        overlay = os.path.join(held, name)
        if not os.path.isdir(overlay):
            print("ERROR case directory missing: " + name)
            return 2
        try:
            problems = checker.check(HERE, overlay)
            got, rules = ("FAIL" if problems else "PASS"), sorted({r for r, _ in problems})
        except Exception as exc:  # an unreadable packet is a FAIL, never a pass
            got, rules = "FAIL", [type(exc).__name__]
        totals[label] += 1
        hits[label] += got == label
        print("| %s | %s | %s | %s | %s |" % (name, label, got, ",".join(rules) or "-",
                                              "yes" if got == label else "NO"))
    k, total = sum(hits.values()), len(labels)
    print("defective caught %d/%d, sound passed %d/%d" % (hits["FAIL"], totals["FAIL"],
                                                          hits["PASS"], totals["PASS"]))
    print("held-out: %d/%d match" % (k, total))
    return 0


if __name__ == "__main__":
    sys.exit(main())
