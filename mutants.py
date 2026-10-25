#!/usr/bin/env python3
"""Disable one checker rule at a time in a temp copy and require evaluate.py to notice.

Each mutant inserts an early return at the top of one rule function in a copy of
the repository. The planted case for that rule must then wrongly pass, and the
copy's evaluate.py must exit 1 and name that case as a MISMATCH. An unmodified
control copy must exit 0 first. Copies are left in the directory given with --tmp
(default: the system temp directory); this script removes nothing.
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))

# rule function -> planted case that only that rule catches
MUTANTS = [
    ("rule_manifest", "bad_capability"),
    ("rule_tools", "missing_tool"),
    ("rule_min_threats", "too_few_threats"),
    ("rule_controls", "threat_no_control"),
    ("rule_basis", "unmarked_basis"),
    ("rule_rec_nist", "rec_no_nist"),
    ("rule_nist_ids", "malformed_id"),
    ("rule_urls", "uncited_url"),
    ("rule_scope", "verdict_no_scope"),
]


def make_copy(tmp):
    dest = os.path.join(tempfile.mkdtemp(prefix="mutant-", dir=tmp), "repo")
    shutil.copytree(HERE, dest, ignore=shutil.ignore_patterns(
        "__pycache__", ".git", "PROOF.json", ".pytest_cache"))
    return dest


def evaluate(repo):
    p = subprocess.run([sys.executable, "evaluate.py"], cwd=repo, capture_output=True,
                       text=True, timeout=60)
    return p.returncode, p.stdout


def main(argv):
    tmp = tempfile.gettempdir()
    if argv[:1] == ["--tmp"] and len(argv) == 2:
        tmp = argv[1]
    elif argv:
        print("usage: mutants.py [--tmp DIR]")
        return 2
    control = make_copy(tmp)
    code, out = evaluate(control)
    if code != 0:
        print("control copy fails evaluate, mutants not meaningful")
        print(out)
        return 1
    print("control: unmodified copy passes evaluate")
    caught = 0
    for func, case in MUTANTS:
        repo = make_copy(tmp)
        path = os.path.join(repo, "checker.py")
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        head = "def %s(files):\n" % func
        if text.count(head) != 1:
            print("SURVIVED %s: rule function not found exactly once" % func)
            continue
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text.replace(head, head + "    return []\n"))
        code, out = evaluate(repo)
        if code == 1 and ("MISMATCH %s " % case) in out:
            caught += 1
            print("KILLED   %s: case %s wrongly passed" % (func, case))
        else:
            print("SURVIVED %s: evaluate exit %d" % (func, code))
    print("mutants: caught %d/%d" % (caught, len(MUTANTS)))
    return 0 if caught == len(MUTANTS) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
