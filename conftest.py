"""Offline tests: no API keys, no network, no cost.

By default the tests check YOUR code in workshop/. To check the reference solution instead:

    uv run pytest                       # your code (workshop/)
    uv run pytest tests/test_unit01_agent.py
    uv run pytest --impl solution       # the finished version
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent

# Never send traces or read real prompts from tests, even if your .env has Langfuse keys.
os.environ["LANGFUSE_TRACING_ENABLED"] = "false"
os.environ["PINECONE_API_KEY"] = ""


def pytest_addoption(parser):
    parser.addoption("--impl", default=os.getenv("WORKSHOP_IMPL", "workshop"),
                     help="which folder to test: workshop (your code, default) or solution")


def pytest_configure(config):
    impl = config.getoption("--impl")
    if not (REPO / impl / "gym_agent").is_dir():
        raise pytest.UsageError(f"--impl {impl}: no gym_agent package in {REPO / impl}")
    sys.path.insert(0, str(REPO / impl))
    sys.path.insert(0, str(REPO / "tests"))
    config._workshop_impl = impl


def pytest_report_header(config):
    return f"testing: {config._workshop_impl}/gym_agent"


@pytest.fixture
def llm():
    from fakes import FakeLLM

    return FakeLLM()


# ------------------------------------------------------------------ progress tracking
# When you run the unit tests on YOUR code (workshop/), the results go into your local progress
# record (.runtime/progress.json) and the dashboard in START_HERE.md. See scripts/progress.py.
# Nothing is sent anywhere. Set WORKSHOP_PROGRESS=off to turn it off.
_outcomes: dict[str, dict[str, tuple[bool, bool]]] = {}  # test file -> {test id: (passed, provided)}
_partial: set[str] = set()  # test files where some tests were left out (-k, -m, file::test)


def _tracking(config) -> bool:
    return (config._workshop_impl == "workshop" and os.getenv("WORKSHOP_PROGRESS", "on") != "off"
            and not os.getenv("CI"))


def pytest_collection_modifyitems(config, items):
    if not _tracking(config):
        return
    selected = [a for a in config.args if "::" in a]
    for a in selected:
        _partial.add(Path(a.split("::")[0]).name)


def pytest_deselected(items):
    for item in items:
        _partial.add(item.path.name)


def pytest_runtest_logreport(report):
    if report.when == "call" or (report.when == "setup" and not report.passed):
        file = Path(report.nodeid.split("::")[0]).name
        provided = "provided" in report.keywords
        _outcomes.setdefault(file, {})[report.nodeid] = (report.passed, provided)


def pytest_sessionfinish(session):
    if not _tracking(session.config):
        return
    import importlib.util

    spec = importlib.util.spec_from_file_location("workshop_progress", REPO / "scripts" / "progress.py")
    progress = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(progress)
    results = {}
    for file, tests in _outcomes.items():
        unit = progress.TEST_FILES.get(file)
        if unit is None or file in _partial:
            continue  # only a complete run of a unit's test file counts
        yours = [ok for ok, provided in tests.values() if not provided]
        results[unit] = {"passed": sum(ok for ok, _ in tests.values()), "total": len(tests),
                         "yours_passed": sum(yours), "yours_total": len(yours)}
    if results:
        progress.record_tests(results)
        progress.refresh()
