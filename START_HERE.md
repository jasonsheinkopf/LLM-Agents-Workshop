# Start here: your workshop dashboard

**This page is the one place to start, find your way, and see your progress.** It's the same path
whether you're learning on your own or in an instructor-led room. You'll build a phone agent for a
fictional climbing gym, Ridgeline, one unit at a time: it answers from the gym's handbook, books
classes only after the caller confirms, and is traced and tested at every step.

**Prerequisites:** you can read and edit basic Python (variables, functions, loops, simple classes),
use a terminal, and have git installed. This is not a no-code workshop. Everything else
(the OpenAI API, Langfuse, Pinecone, MCP) is taught as you go.
**Time:** about 6 to 8 hours of hands-on learning, plus setup. Optional ceiling tasks take longer.

## Your progress

<!-- progress:start -->
`░░░░░░░░░░` **0 of 8 units done** · last checked: never (run `uv run python scripts/progress.py`)

**Resume here → [Unit 00: Setup](units/00-setup.md)**

| Done | Unit | Page | Your code (checked by tests) | Debrief and reflection (you mark it) |
|---|---|---|---|---|
| ☐ | **00** | [Setup](units/00-setup.md) | ☐ not checked yet | — |
| ☐ | **01** | [Your first agent](units/01-first-agent.md) | ☐ not run yet | ☐ `progress.py done 1` |
| ☐ | **02** | [Traces](units/02-traces.md) | ☐ not run yet | ☐ `progress.py done 2` |
| ☐ | **03** | [Evals](units/03-evals.md) | ☐ not run yet | ☐ `progress.py done 3` |
| ☐ | **04** | [Memory](units/04-memory.md) | ☐ not run yet | ☐ `progress.py done 4` |
| ☐ | **05** | [Tools and the red-team round](units/05-tools.md) | ☐ not run yet | ☐ `progress.py done 5` |
| ☐ | **06** | [MCP](units/06-mcp.md) | ☐ not run yet | ☐ `progress.py done 6` |
| ☐ | **07** | [Make it yours](units/07-make-it-yours.md) | — no code to test | ☐ `progress.py done 7` |
<!-- progress:end -->

The table above updates itself on your computer. It's how you'll know where you are, and where to
pick up again.

### How progress is tracked

- **Your code** is checked by each unit's offline tests, run against **your** code in `workshop/`.
  Running them the way each unit tells you (`uv run pytest tests/test_unit01_agent.py`) updates the
  table. So does `uv run python scripts/progress.py`, which checks every unit at once. A few tests
  check code that's written for you and pass before you start; they don't count toward your
  progress. Neither does the reference solution (`--impl solution`).
- **Setup** (Unit 00) is ticked when the doctor has passed its OpenAI check and the starter code
  imports.
- **Debriefs and reflection** can't be tested, so you mark them yourself:
  `uv run python scripts/progress.py done 3`. Unit 07 has no tests: marking it is how you finish.
- **A unit is done** when its code passes and its debrief is marked. If code that passed starts
  failing (say, while you work on a later unit), the table shows ⚠️ *was passing, now failing*.
- **It stays on your computer.** The record is in `.runtime/progress.json`, which Git ignores, and
  this table is the only tracked file it changes. Nothing is uploaded, and no key is read.
  If `git pull` ever complains about this file, run `git checkout START_HERE.md`, pull, then run
  `uv run python scripts/progress.py` to redraw it.

## How every unit works

1. **Open the unit page** from the table. Each one has learning objectives (🎯), a time estimate,
   checkpoints, a concept overview, a map of the whole system showing where this unit fits, and
   links straight to the code you'll change.
2. **Build it** in your clone, in the files the page links to. Each task is marked `TODO(unitN)` in
   the code.
3. **Test it**: run the unit's offline tests. Green means your code works, and the table updates.
4. **Run it for real** against the live services, and look for the failure the unit is built around.
5. **Debrief**: answer the questions, add your row to the workflow canvas, then mark it done.
6. **Next**: every page ends with a link to the next unit and back here.

## Companion videos (optional)

Each unit page starts with a link to its episode. All six:

| Episode | Video | Length | Unit |
|---|---|---|---|
| 1 | [What Makes an AI Agent?](https://youtu.be/lHHGY8NDNT0) | 8:13 | [Unit 00](units/00-setup.md) and [Unit 01](units/01-first-agent.md) |
| 2 | [Traces: See What Your AI Agent Did](https://youtu.be/ZzDvR6MtiIE) | 6:22 | [Unit 02](units/02-traces.md) |
| 3 | [Evals: Prove Your AI Agent Works](https://youtu.be/M0FjDYg7oGk) | 8:57 | [Unit 03](units/03-evals.md) |
| 4 | [AI Agent Memory: RAG & Vector Stores](https://youtu.be/6lP_R2X245s) | 9:40 | [Unit 04](units/04-memory.md) |
| 5 | [AI Agent Tools: Taking Real Action](https://youtu.be/kely0G0jhEQ) | 6:15 | [Unit 05](units/05-tools.md) |
| 6 | [MCP: One Plug for Every AI Tool](https://youtu.be/EXZszWHVfP4) | 2:22 | [Unit 06](units/06-mcp.md) and [Unit 07](units/07-make-it-yours.md) |

Each episode is optional and short. Watch it, then do the unit it points to. The unit pages work on their own if you would rather read.

## Get the code

You change files as you learn, so **clone the project rather than reading it on GitHub**:

```bash
git clone https://github.com/jasonsheinkopf/LLM-Agents-Workshop.git
cd LLM-Agents-Workshop
```

Then follow [Unit 00: Setup](units/00-setup.md). It explains the two folders you'll run commands from
(the repository root and `workshop/`), and how to check that everything works.

| Folder | What's in it |
|---|---|
| `units/` | **The course**: one page per unit, in order |
| `workshop/gym_agent/` | **Your code**: the starter code you complete, unit by unit |
| `tests/` | Offline checks for each unit: no API keys, no cost |
| `solution/gym_agent/` | A finished reference implementation, for when you're stuck (not before trying) |
| `prompts/`, `data/` | The agent's instructions, and the fictional gym's handbook, schedule and test cases |
| `handouts/` | The [workflow canvas](handouts/workflow-canvas.md) you fill in as you go, and the exit ticket |

The gym and its callers are fictional. The "phone" is a chat in your terminal; bookings are saved
to a local file and text messages are simulated. The exercises use the real OpenAI, Langfuse and
Pinecone APIs once you've configured them.

## What if I get stuck?

Try the unit's **Stuck?** section, the [troubleshooting guide](docs/TROUBLESHOOTING.md), the
[FAQ](docs/FAQ.md) and the [glossary](docs/GLOSSARY.md). Compare your function with the same one in
`solution/`. If you're short on time, `uv run python scripts/catch_up.py N` puts working code for
every unit before N into `workshop/`, so you can start Unit N with the room. Your own files are
backed up first.

**Don't skip the debrief.** Passing tests shows that code works; explaining a failure and adapting
to a changed requirement shows that you understand it.

## Other routes

- **Teaching this workshop?** The [facilitator guide](docs/FACILITATOR.md) has the run of show for a
  room. Learners in the room follow the same units, from this page.
- **Curious about the design?** [Design rationale](docs/DESIGN.md) · [Architecture](docs/ARCHITECTURE.md)
