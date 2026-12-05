"""Maintainer check: the unit pages match the code, and every link in every Markdown file works.

Runs with `--impl solution` only: the code links point at the untouched starter code in workshop/,
which a learner's own edits are meant to change.
"""

import importlib.util
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, REPO / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_unit_pages_are_in_sync_and_links_resolve(request):
    if request.config._workshop_impl != "solution":
        pytest.skip("maintainer check: run with --impl solution")
    problems = _load("sync_docs").run(check=True)
    assert not problems, "\n".join(problems)


def test_dashboard_is_committed_empty(request):
    if request.config._workshop_impl != "solution":
        pytest.skip("maintainer check: run with --impl solution")
    progress = _load("progress")
    text = (REPO / "START_HERE.md").read_text()
    block = text[text.index(progress.START):text.index(progress.END) + len(progress.END)]
    assert block == progress.render({"tests": {}, "reflections": {}, "setup": {}}), \
        "START_HERE.md has someone's progress in it: run `git checkout START_HERE.md`"
