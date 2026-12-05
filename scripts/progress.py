"""Your workshop progress, checked on your own computer.

    repo $ uv run python scripts/progress.py            # check every unit, refresh the dashboard
    repo $ uv run python scripts/progress.py done 3     # you finished Unit 3's debrief and reflection
    repo $ uv run python scripts/progress.py undo 3     # take that back
    repo $ uv run python scripts/progress.py --no-write # print the dashboard, change no files

How a unit counts as done:

- Unit 0 (setup): the doctor has passed its OpenAI check on this computer, and the starter code
  imports. `uv run python -m gym_agent.doctor` records its result in .runtime/doctor.json.
- Units 1 to 6: every offline test for the unit passes against YOUR code in workshop/ (never the
  reference solution). Plain `uv run pytest tests/test_unit03_evals.py` updates the dashboard too.
- The debrief and reflection can't be tested, so you mark them yourself with `done N`.
- Unit 7 has no tests: it is done when you mark it.

What it touches: .runtime/progress.json (git-ignored, the record) and the progress table between
the two markers in START_HERE.md. Nothing is sent anywhere, and no key or .env value is read
except to check that OPENAI_API_KEY is set. If `git pull` complains about START_HERE.md, run
`git checkout START_HERE.md`, pull, then run this script again: your record is in .runtime/.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
STATE = REPO / ".runtime" / "progress.json"
DOCTOR = REPO / ".runtime" / "doctor.json"
DASHBOARD = REPO / "START_HERE.md"
START, END = "<!-- progress:start -->", "<!-- progress:end -->"

# (number, title, unit page, the test file that verifies it or None)
UNITS = [
    (0, "Setup", "units/00-setup.md", None),
    (1, "Your first agent", "units/01-first-agent.md", "test_unit01_agent.py"),
    (2, "Traces", "units/02-traces.md", "test_unit02_traces.py"),
    (3, "Evals", "units/03-evals.md", "test_unit03_evals.py"),
    (4, "Memory", "units/04-memory.md", "test_unit04_memory.py"),
    (5, "Tools and the red-team round", "units/05-tools.md", "test_unit05_tools.py"),
    (6, "MCP", "units/06-mcp.md", "test_unit06_mcp.py"),
    (7, "Make it yours", "units/07-make-it-yours.md", None),
]
TEST_FILES = {test: n for n, _, _, test in UNITS if test}


# ------------------------------------------------------------------ the record (.runtime/progress.json)
def load() -> dict:
    try:
        return json.loads(STATE.read_text())
    except (OSError, ValueError):
        return {"tests": {}, "reflections": {}, "setup": {}}


def save(state: dict) -> None:
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, indent=2) + "\n")


def record_tests(results: dict[int, dict]) -> None:
    """Store one pytest run's results per unit. Called by conftest.py after `pytest` on workshop/.

    `results` maps a unit number to {"passed", "total", "yours_passed", "yours_total"}, where
    "yours" counts only the tests that check code you write (not the ones marked `provided`).
    """
    state = load()
    now = time.strftime("%Y-%m-%d %H:%M")
    for n, r in results.items():
        old = state["tests"].get(str(n), {})
        ok = r["total"] > 0 and r["passed"] == r["total"]
        state["tests"][str(n)] = {**r, "ok": ok, "checked": now,
                                  "ever_ok": bool(old.get("ever_ok")) or ok}
    save(state)


# ------------------------------------------------------------------ checks
def check_setup() -> dict:
    """Offline setup checks. Reads whether OPENAI_API_KEY is set, never its value."""
    env_file = REPO / ".env"
    has_key = False
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            name, _, value = line.partition("=")
            if name.strip() == "OPENAI_API_KEY" and value.split("#")[0].strip():
                has_key = True
    has_key = has_key or bool(os.getenv("OPENAI_API_KEY"))
    imports = subprocess.run([sys.executable, "-c", "import gym_agent.chat"], cwd=REPO / "workshop",
                             capture_output=True, env={**os.environ, "LANGFUSE_TRACING_ENABLED": "false"})
    try:
        doctor = json.loads(DOCTOR.read_text())
    except (OSError, ValueError):
        doctor = {}
    return {"env_file": env_file.exists(), "openai_key": has_key, "imports": imports.returncode == 0,
            "doctor_openai": doctor.get("OpenAI") == "PASS", "doctor_checked": doctor.get("checked")}


def run_tests() -> None:
    """Run every unit's offline tests on workshop/. conftest.py records the results."""
    files = [str(REPO / "tests" / t) for t in TEST_FILES]
    subprocess.run([sys.executable, "-m", "pytest", *files, "--impl", "workshop", "-q",
                    "-p", "no:cacheprovider", "--no-header", "--tb=no"],
                   cwd=REPO, capture_output=True, env={**os.environ, "WORKSHOP_PROGRESS": "on"})


# ------------------------------------------------------------------ the dashboard
def unit_status(n: int, test: str | None, state: dict) -> tuple[bool, str, str]:
    """(done, code column, reflection column) for one unit."""
    reflected = str(n) in state["reflections"]
    note = "✅ marked done" if reflected else f"☐ `progress.py done {n}`"
    if n == 0:
        s = state.get("setup", {})
        if not s:
            return False, "☐ not checked yet", "—"
        if s.get("doctor_openai") and s.get("imports"):
            return True, "✅ doctor passed, starter code imports", "—"
        missing = [label for key, label in [("env_file", "no `.env` yet"),
                                            ("openai_key", "`OPENAI_API_KEY` not set"),
                                            ("imports", "starter code doesn't import"),
                                            ("doctor_openai", "doctor not passed yet")] if not s.get(key)]
        return False, "☐ " + "; ".join(missing or ["not checked yet"]), "—"
    if test is None:
        return reflected, "— no code to test", note
    t = state["tests"].get(str(n))
    if t is None:
        return False, "☐ not run yet", note
    yours = f"{t['yours_passed']}/{t['yours_total']} of your tests"
    if t["ok"]:
        code = f"✅ {yours} pass"
    elif t.get("ever_ok"):
        code = f"⚠️ was passing, now {yours} pass"
    else:
        code = f"☐ {yours} pass"
    return t["ok"] and reflected, code, note


def render(state: dict) -> str:
    rows, done_count, next_unit = [], 0, None
    for n, title, page, test in UNITS:
        done, code, note = unit_status(n, test, state)
        done_count += done
        if not done and next_unit is None:
            next_unit = (n, title, page)
        rows.append(f"| {'✅' if done else '☐'} | **{n:02d}** | [{title}]({page}) | {code} | {note} |")
    filled = round(10 * done_count / len(UNITS))
    bar = "█" * filled + "░" * (10 - filled)
    resume = (f"**Resume here → [Unit {next_unit[0]:02d}: {next_unit[1]}]({next_unit[2]})**"
              if next_unit else "**All units done.** Revisit your workflow canvas in 30 days.")
    checked = state.get("checked", "never (run `uv run python scripts/progress.py`)")
    return "\n".join([
        START,
        f"`{bar}` **{done_count} of {len(UNITS)} units done** · last checked: {checked}",
        "",
        resume,
        "",
        "| Done | Unit | Page | Your code (checked by tests) | Debrief and reflection (you mark it) |",
        "|---|---|---|---|---|",
        *rows,
        END,
    ])


def write_dashboard(state: dict) -> bool:
    """Replace the block between the markers in START_HERE.md. True if the file changed."""
    text = DASHBOARD.read_text()
    if START not in text or END not in text:
        return False
    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    new = head + render(state) + tail
    if new != text:
        DASHBOARD.write_text(new)
    return new != text


def refresh(write: bool = True) -> None:
    """Called after tests run: stamp the time and redraw the dashboard."""
    state = load()
    state["checked"] = time.strftime("%Y-%m-%d %H:%M")
    save(state)
    if write:
        write_dashboard(state)


def main() -> None:
    p = argparse.ArgumentParser(description="Check your workshop progress and refresh START_HERE.md.")
    p.add_argument("action", nargs="?", choices=["check", "done", "undo"], default="check")
    p.add_argument("unit", nargs="?", type=int, choices=range(0, 8))
    p.add_argument("--no-write", action="store_true", help="print the dashboard, change no files")
    args = p.parse_args()

    state = load()
    if args.action in ("done", "undo"):
        if args.unit is None or args.unit == 0:
            p.error(f"{args.action} needs a unit from 1 to 7, e.g. `{args.action} 3`")
        if args.action == "done":
            state["reflections"][str(args.unit)] = time.strftime("%Y-%m-%d")
        else:
            state["reflections"].pop(str(args.unit), None)
        save(state)
    else:
        print("Checking setup and running every unit's offline tests on workshop/ (about 10 s)...")
        state["setup"] = check_setup()
        if not args.no_write:
            save(state)
            run_tests()  # conftest.py records the results
        state = load()
    state["checked"] = time.strftime("%Y-%m-%d %H:%M")
    if not args.no_write:
        save(state)
        write_dashboard(state)
    for line in render(state).splitlines()[1:-1]:
        print(line)
    if not args.no_write:
        print(f"\nUpdated {DASHBOARD.name} and {STATE.relative_to(REPO)}.")


if __name__ == "__main__":
    main()
