#!/usr/bin/env python3
"""Build the planted case overlays under cases/ from the real packet.

Each case holds only the files it changes. Every edit is asserted to change the
text exactly once, so a drifted packet makes this script fail instead of writing
a case that no longer plants its defect. Existing files are never overwritten.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
THREATS = "review/THREAT-MODEL.md"
NIST = "review/NIST-800-171-MAP.md"
INV = "review/PERMISSIONS-INVENTORY.md"
VERDICT = "review/VERDICT.md"
MANIFEST = "manifest/filesystem-server.json"


def read(rel):
    with open(os.path.join(HERE, rel), encoding="utf-8") as fh:
        return fh.read()


def swap(text, old, new):
    assert text.count(old) == 1, "expected exactly one match for %r" % old
    return text.replace(old, new)


def drop_lines(text, prefixes):
    lines = text.split("\n")
    kept = [ln for ln in lines if not any(ln.startswith(p) for p in prefixes)]
    assert len(lines) - len(kept) == len(prefixes), "wrong number of lines dropped"
    return "\n".join(kept)


def build():
    cases = {}
    cases["missing_tool"] = {INV: swap(read(INV), "## move_file\n", "## move_files\n")}
    cases["threat_no_control"] = {THREATS: swap(
        read(THREATS),
        "edit_file dryRun option, chosen by the caller; no control on write_file", "")}
    cases["rec_no_nist"] = {NIST: drop_lines(read(NIST), ["| R03 |"])}
    cases["malformed_id"] = {NIST: swap(read(NIST), "3.1.1, 3.1.2 |", "3.1.1, 3.1.x |")}
    cases["uncited_url"] = {INV: read(INV) + "\n- Extra reading: https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/uncited.ts\n"}
    text = read(VERDICT)
    assert text.count("\n## Scope") == 1
    cases["verdict_no_scope"] = {VERDICT: text.split("\n## Scope")[0] + "\n"}
    cases["unmarked_basis"] = {THREATS: swap(
        read(THREATS),
        "| READ-FROM-SOURCE https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/lib.ts | Medium | Medium |",
        "| READ-FROM-SOURCE | Medium | Medium |")}
    cases["too_few_threats"] = {THREATS: drop_lines(
        read(THREATS), ["| T10 |", "| T11 |", "| T12 |", "| T13 |", "| T14 |"])}
    cases["bad_capability"] = {MANIFEST: swap(read(MANIFEST), '"capability": "move"', '"capability": "execute"')}
    cases["control_none_ok"] = {THREATS: swap(
        read(THREATS),
        "edit_file dryRun option, chosen by the caller; no control on write_file", "NONE")}
    return cases


def main():
    cases = build()
    for name, files in cases.items():
        for rel, text in files.items():
            path = os.path.join(HERE, "cases", name, rel)
            if os.path.exists(path):
                print("exists, left alone: " + path)
                continue
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
    print("cases built: %d" % len(cases))
    return 0


if __name__ == "__main__":
    sys.exit(main())
