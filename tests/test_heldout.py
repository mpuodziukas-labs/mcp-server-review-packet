"""Structure checks for the held-out set. They do not run the checker on it and
do not assert the score: a weak held-out result is reported, never gated."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HELD = os.path.join(ROOT, "heldout")


def labels():
    with open(os.path.join(HELD, "labels.json"), encoding="utf-8") as fh:
        return json.load(fh)


def test_labels_exist_and_are_enough():
    assert len(labels()) >= 15


def test_labels_are_pass_or_fail_and_both_present():
    values = set(labels().values())
    assert values == {"PASS", "FAIL"}


def test_every_label_has_a_case_dir_with_a_file():
    for name in labels():
        d = os.path.join(HELD, name)
        assert os.path.isdir(d), name
        files = [f for _, _, fs in os.walk(d) for f in fs]
        assert files, name


def test_no_unlabelled_case_dirs():
    dirs = {n for n in os.listdir(HELD) if os.path.isdir(os.path.join(HELD, n))}
    assert dirs == set(labels())
