import json
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import checker  # noqa: E402

with open(os.path.join(ROOT, "cases", "expected.json"), encoding="utf-8") as fh:
    EXPECTED = json.load(fh)

PLANTED = [(n, e) for n, e in EXPECTED.items() if e["expect"] == "FAIL"]


def cli(*args):
    return subprocess.run([sys.executable, os.path.join(ROOT, "checker.py"), *args],
                          capture_output=True, text=True, timeout=60)


def test_real_packet_passes():
    assert checker.check(ROOT) == []


def test_planted_case_count():
    assert len(PLANTED) >= 6


@pytest.mark.parametrize("name,exp", PLANTED)
def test_planted_case_fails_on_its_rule(name, exp):
    problems = checker.check(ROOT, os.path.join(ROOT, "cases", name))
    assert sorted({r for r, _ in problems}) == [exp["rule"]]


def test_control_case_passes():
    assert checker.check(ROOT, os.path.join(ROOT, "cases", "control_none_ok")) == []


def test_every_rule_has_a_planted_case():
    rules = {name for name, _ in checker.RULES}
    assert rules == {e["rule"] for _, e in PLANTED}


@pytest.mark.parametrize("token,ok", [
    ("3.1.1", True), ("3.13.2 VERIFY", True), ("3.14.7", True),
    ("3.1", False), ("3.1.x", False), ("31.1.1", False), ("3.1.1.1", False),
    ("3.1.1 verify", False), ("", False),
])
def test_nist_pattern(token, ok):
    assert bool(checker.NIST_RE.match(token)) is ok


def test_cli_pass_exit_zero():
    p = cli()
    assert p.returncode == 0 and p.stdout.strip().endswith("PASS")


def test_cli_fail_exit_one():
    p = cli("--overlay", os.path.join(ROOT, "cases", "malformed_id"))
    assert p.returncode == 1 and "malformed requirement ID" in p.stdout


def test_cli_empty_overlay_file_exits_two(tmp_path):
    (tmp_path / "review").mkdir()
    (tmp_path / "review" / "VERDICT.md").write_text("   \n")
    p = cli("--overlay", str(tmp_path))
    assert p.returncode == 2


def test_cli_bad_usage_exits_two():
    assert cli("--nope").returncode == 2


def test_rule_crash_is_a_failure(monkeypatch):
    def boom(files):
        raise ValueError("x")
    monkeypatch.setattr(checker, "RULES", [("boom", boom)])
    assert checker.check(ROOT) == [("boom", "rule error: ValueError: x")]
