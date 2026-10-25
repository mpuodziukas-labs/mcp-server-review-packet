#!/usr/bin/env python3
"""Consistency checker for the review packet. Standard library only, no network.

Usage: python3 checker.py [--overlay DIR]
Exit 0 all rules pass, 1 at least one rule fails, 2 a packet file is missing or unreadable.
An overlay directory replaces packet files of the same relative path.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCES = "SOURCES-CITED.md"
MANIFEST = "manifest/filesystem-server.json"
INVENTORY = "review/PERMISSIONS-INVENTORY.md"
THREATS = "review/THREAT-MODEL.md"
NIST = "review/NIST-800-171-MAP.md"
VERDICT = "review/VERDICT.md"
REQUIRED = [MANIFEST, INVENTORY, THREATS, NIST, VERDICT, SOURCES]

URL_RE = re.compile(r"https?://[^\s)>\]|,\"'`;]+")
NIST_RE = re.compile(r"^3\.[0-9]+\.[0-9]+( VERIFY)?$")
CAPS = {"read", "write", "list", "move", "search"}
CONF = {"HIGH", "MED", "LOW"}
MIN_THREATS = 10


class PacketError(Exception):
    pass


def load(root, overlay=None):
    files = {}
    for rel in REQUIRED:
        text = None
        for base in (overlay, root):
            if base and os.path.isfile(os.path.join(base, rel)):
                with open(os.path.join(base, rel), encoding="utf-8") as fh:
                    text = fh.read()
                break
        if text is None or not text.strip():
            raise PacketError("missing or empty packet file: " + rel)
        files[rel] = text
    return files


def rows(text, id_pattern):
    out = []
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if re.match(id_pattern, cells[0]):
            out.append(cells)
    return out


def urls(text):
    return {u.rstrip(".") for u in URL_RE.findall(text)}


def manifest_tools(files):
    return json.loads(files[MANIFEST])["tools"]


def section(text, heading):
    m = re.search(r"^## " + re.escape(heading) + r"\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1).strip() if m else ""


def rule_manifest(files):
    errs = []
    tools = manifest_tools(files)
    if not tools:
        errs.append("manifest has no tools")
    for t in tools:
        name = t.get("name", "?")
        if t.get("capability") not in CAPS:
            errs.append("tool %s: capability %r not in %s" % (name, t.get("capability"), sorted(CAPS)))
        if not isinstance(t.get("params"), list):
            errs.append("tool %s: params is not a list" % name)
        if not str(t.get("source_url", "")).startswith("http"):
            errs.append("tool %s: no source_url" % name)
        if t.get("confidence") not in CONF:
            errs.append("tool %s: confidence %r not in HIGH/MED/LOW" % (name, t.get("confidence")))
    return errs


def rule_tools(files):
    errs = []
    for t in manifest_tools(files):
        if not re.search(r"^## " + re.escape(t["name"]) + r"\s*$", files[INVENTORY], re.M):
            errs.append("tool %s is not in the permissions inventory" % t["name"])
    return errs


def rule_min_threats(files):
    n = len(rows(files[THREATS], r"^T[0-9]+$"))
    return [] if n >= MIN_THREATS else ["only %d threats, need %d" % (n, MIN_THREATS)]


def rule_controls(files):
    errs = []
    for c in rows(files[THREATS], r"^T[0-9]+$"):
        if len(c) < 9 or not c[6]:
            errs.append("%s: no existing control and no NONE" % c[0])
    return errs


def rule_basis(files):
    errs = []
    for c in rows(files[THREATS], r"^T[0-9]+$"):
        basis = c[3] if len(c) > 3 else ""
        if basis.startswith("READ-FROM-SOURCE"):
            if not URL_RE.search(basis):
                errs.append("%s: READ-FROM-SOURCE without a URL" % c[0])
        elif not basis.startswith("ASSUMED"):
            errs.append("%s: basis is neither READ-FROM-SOURCE nor ASSUMED" % c[0])
    return errs


def rule_rec_nist(files):
    errs = []
    nist_ids = {c[0] for c in rows(files[NIST], r"^R[0-9]+$")}
    recs = {c[0] for c in rows(files[THREATS], r"^R[0-9]+$")}
    for c in rows(files[THREATS], r"^T[0-9]+$"):
        refs = set(re.findall(r"R[0-9]+", c[8] if len(c) > 8 else ""))
        if not refs:
            errs.append("%s: no recommendation" % c[0])
        recs |= refs
    if not recs:
        errs.append("no recommendations found")
    for r in sorted(recs):
        if r not in nist_ids:
            errs.append("%s has no NIST row" % r)
    return errs


def rule_nist_ids(files):
    errs = []
    nrows = rows(files[NIST], r"^R[0-9]+$")
    if not nrows:
        errs.append("NIST map has no rows")
    for c in nrows:
        tokens = [t.strip() for t in (c[2] if len(c) > 2 else "").split(",") if t.strip()]
        if not tokens:
            errs.append("%s: no requirement ID" % c[0])
        for t in tokens:
            if not NIST_RE.match(t):
                errs.append("%s: malformed requirement ID %r" % (c[0], t))
    return errs


def rule_urls(files):
    known = urls(files[SOURCES])
    errs = []
    if not known:
        errs.append("sources file lists no URL")
    for rel in REQUIRED:
        if rel == SOURCES:
            continue
        for u in sorted(urls(files[rel])):
            if u not in known:
                errs.append("%s cites %s which is not in %s" % (rel, u, SOURCES))
    return errs


def rule_scope(files):
    errs = []
    verdict = section(files[VERDICT], "Verdict").lower()
    if "approve with conditions" not in verdict and "do not approve" not in verdict:
        errs.append("verdict section has no decision")
    scope = section(files[VERDICT], "Scope").lower()
    if not scope:
        errs.append("verdict has no Scope section")
    else:
        for need in ("static", "one version", "no runtime"):
            if need not in scope:
                errs.append("scope does not say %r" % need)
    return errs


RULES = [
    ("manifest", rule_manifest),
    ("tools", rule_tools),
    ("min_threats", rule_min_threats),
    ("controls", rule_controls),
    ("basis", rule_basis),
    ("rec_nist", rule_rec_nist),
    ("nist_ids", rule_nist_ids),
    ("urls", rule_urls),
    ("scope", rule_scope),
]


def check(root=HERE, overlay=None):
    """Return a list of (rule, message). Empty list means PASS. Loading errors raise PacketError."""
    files = load(root, overlay)
    out = []
    for name, fn in RULES:
        try:
            for msg in fn(files):
                out.append((name, msg))
        except Exception as exc:  # a rule that crashes is a failure, never a pass
            out.append((name, "rule error: %s: %s" % (type(exc).__name__, exc)))
    return out


def main(argv):
    overlay = None
    if argv[:1] == ["--overlay"] and len(argv) == 2:
        overlay = argv[1]
    elif argv:
        print("usage: checker.py [--overlay DIR]", file=sys.stderr)
        return 2
    try:
        problems = check(HERE, overlay)
    except (PacketError, OSError) as exc:
        print("ERROR " + str(exc))
        return 2
    for rule, msg in problems:
        print("FAIL %s: %s" % (rule, msg))
    print("FAIL %d" % len(problems) if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
