# Contributing

Thanks for helping make the workshop better. Issues for confusing steps are as welcome as code.

## The one rule: keep `workshop/` and `solution/` in sync

`solution/gym_agent/` is the source of truth. `workshop/gym_agent/` is the same code with the
unit-specific parts replaced by `TODO(unitN)` stubs that still let the app run.

When you change the agent:

1. Change `solution/` first, and add or adjust a test in `tests/test_unitNN_*.py`.
2. Mirror the change in `workshop/`: copy files that have no `TODO(unit` markers verbatim, and update the stubs and their hint comments in the files that do. Keep docstrings and section headings identical in both trees, so that `diff workshop/... solution/...`, which the units suggest when someone is stuck, shows only the exercise.
3. If you changed `agent.py`, make the same change in `scripts/checkpoints/agent_start_of_unitNN.py`.
   Those are `agent.py` as it stands at the start of Units 2 to 5, used by `scripts/catch_up.py`.
4. Update the unit page in `units/` if a step, a command or an expected output changed. If you
   added a test that passes on the untouched starter code (it checks code written for learners),
   mark it `@pytest.mark.provided`, so it doesn't count toward a learner's progress.
5. Refresh the unit pages: `uv run python scripts/sync_docs.py` redraws the architecture map in
   every unit and moves each code link (`agent.py#L180`) to the line where that function now starts.
6. Run the checks:

```bash
uv run ruff check .
WORKSHOP_MAINTAINER=1 uv run pytest --impl solution   # all units pass on the reference; workshop/ hasn't drifted;
                                                      # every catch-up checkpoint passes its earlier units;
                                                      # unit pages are in sync and every link resolves
grep -rn "TODO(unit" workshop/ | wc -l             # stubs are still there
```

## The unit pages and the dashboard

- `units/NN-name.md` is the whole course, one page per unit. Each has the same sections: learning
  objectives, checkpoint, concept overview, the architecture map, where to find the code, build
  steps, the test command, a real run, the debrief and reflection, ceiling tasks and a Stuck? section.
- The architecture map is generated: edit `NODES` and `EDGES` in `scripts/sync_docs.py`, not the
  Mermaid in the pages.
- `START_HERE.md` is the dashboard. The block between `<!-- progress:start -->` and
  `<!-- progress:end -->` is drawn by `scripts/progress.py`; commit it in its empty state
  (`git checkout START_HERE.md` after you've run your own tests in `workshop/`).
- Progress is recorded by the hook at the bottom of `conftest.py`, only for `--impl workshop` and
  never in CI, into `.runtime/progress.json`.

CI runs the same checks on every push. Tests are offline: they use the fake model in
`tests/fakes.py` and `memory.InMemoryStore`, so contributors never need API keys.

## The README figures

The figures at the top of `README.md` are drawn by `scripts/readme_figures.py`, in a light and a
dark version. If the scoreboard or the agenda changes, edit `SCORES`, `TIME` or `BLOCKS` in that
script and run it again. Don't edit the SVG files by hand.

## Style

- Python 3.11+, formatted for `ruff` (line length 100).
- Comments explain *why*: these files are read by learners.
- Keep the fictional gym fictional: no real businesses, people, or phone numbers outside `555-01xx`.
