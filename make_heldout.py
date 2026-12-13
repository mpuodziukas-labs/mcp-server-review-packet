#!/usr/bin/env python3
"""Build the held-out overlays under heldout/ and write heldout/labels.json.

The cases are synthetic and author-written, and were written without running the
checker on them. Labels say whether a reviewer would call the packet defective
(FAIL) or sound (PASS); they do not name a rule. Every edit is asserted to match
exactly once. Existing files are never overwritten.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "heldout")
THREATS = "review/THREAT-MODEL.md"
NIST = "review/NIST-800-171-MAP.md"
INV = "review/PERMISSIONS-INVENTORY.md"
VERDICT = "review/VERDICT.md"
MANIFEST = "manifest/filesystem-server.json"
LIB = "https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/lib.ts"
README = "https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/README.md"


def read(rel):
    with open(os.path.join(HERE, rel), encoding="utf-8") as fh:
        return fh.read()


def swap(text, old, new):
    assert text.count(old) == 1, "expected exactly one match for %r" % old
    return text.replace(old, new)


def line_with(text, needle):
    hits = [ln for ln in text.split("\n") if needle in ln]
    assert len(hits) == 1, "expected one line with %r" % needle
    return hits[0]


def set_cell(text, row_id, idx, value):
    line = line_with(text, "| %s | " % row_id)
    cells = line[2:-2].split(" | ")
    cells[idx] = value
    return swap(text, line, "| " + " | ".join(cells) + " |")


def build():
    t, n, inv, v, m = read(THREATS), read(NIST), read(INV), read(VERDICT), read(MANIFEST)
    fail, ok = {}, {}
    gfi = line_with(m, '"name": "get_file_info"')
    fail["h01_tool_empty_source_url"] = {MANIFEST: swap(m, gfi, gfi.replace(README, ""))}
    rf = line_with(m, '"name": "read_file"')
    fail["h02_tool_confidence_certain"] = {MANIFEST: swap(m, rf, rf.replace('"MED"', '"CERTAIN"'))}
    fail["h03_threat_basis_tbd"] = {THREATS: set_cell(t, "T05", 3, "TBD")}
    fail["h04_nist_truncated_id"] = {NIST: set_cell(n, "R03", 2, "3.1.5, 3.1.2, 3.4")}
    fail["h05_threat_cites_unknown_rec"] = {THREATS: set_cell(t, "T14", 8, "R02 R11")}
    fail["h06_nist_audit_mapped_to_access"] = {NIST: set_cell(n, "R08", 2, "3.1.1")}
    fail["h07_scope_claims_runtime_test"] = {VERDICT: swap(
        v, "are outside scope.", "are outside scope. Runtime tests were also run against a live server.")}
    fail["h08_manifest_url_unlisted"] = {MANIFEST: swap(
        m, gfi, gfi.replace(README, "https://example.org/notes/fileinfo.html"))}
    fail["h09_duplicate_threat_id"] = {THREATS: swap(
        t, line_with(t, "| T05 | "), line_with(t, "| T05 | ") + "\n" + line_with(t, "| T05 | "))}
    last = line_with(m, '"name": "list_allowed_directories"')
    fail["h10_manifest_tool_no_heading"] = {MANIFEST: swap(
        m, last, last + ',\n    {"name": "delete_file", "params": ["path"], "capability": "write", '
        '"source_url": "%s", "confidence": "MED"}' % README)}
    start, end = v.index("## Conditions"), v.index("## Residual risk accepted")
    fail["h11_verdict_conditions_removed"] = {VERDICT: v[:start] + v[end:]}

    l2, l3 = line_with(t, "| T02 | "), line_with(t, "| T03 | ")
    ok["c01_threat_rows_reordered"] = {THREATS: swap(swap(swap(t, l2, "@@2"), l3, l2), "@@2", l3)}
    t15 = ("| T15 | Information disclosure | get_file_info reveals sizes and timestamps of files in scope | "
           "READ-FROM-SOURCE %s | Medium | Low | NONE | Low | R07 |" % LIB)
    t14 = line_with(t, "| T14 | ")
    ok["c02_threat_added_with_none_control"] = {THREATS: swap(t, t14, t14 + "\n" + t15)}
    rm = line_with(m, '"name": "read_media_file"')
    ok["c03_tool_confidence_low"] = {MANIFEST: swap(m, rm, rm.replace('"HIGH"', '"LOW"'))}
    ok["c04_verdict_reworded"] = {VERDICT: swap(
        v, "\nApprove with conditions.\n", "\nApprove with conditions, re-read on 2026-12-13.\n")}
    ok["c05_nist_verify_added"] = {NIST: set_cell(n, "R01", 2, "3.4.1 VERIFY, 3.4.2")}
    ok["c06_heading_trailing_spaces"] = {INV: swap(inv, "## read_file\n", "## read_file  \n")}
    return fail, ok


def main():
    fail, ok = build()
    labels = {k: "FAIL" for k in fail}
    labels.update({k: "PASS" for k in ok})
    for name, files in {**fail, **ok}.items():
        for rel, text in files.items():
            path = os.path.join(OUT, name, rel)
            assert not os.path.exists(path), "refusing to overwrite " + path
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
    lp = os.path.join(OUT, "labels.json")
    assert not os.path.exists(lp), "refusing to overwrite " + lp
    with open(lp, "w", encoding="utf-8") as fh:
        json.dump(dict(sorted(labels.items())), fh, indent=2)
        fh.write("\n")
    print("wrote %d cases (%d FAIL, %d PASS)" % (len(labels), len(fail), len(ok)))


if __name__ == "__main__":
    main()
