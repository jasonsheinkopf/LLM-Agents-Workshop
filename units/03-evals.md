# Unit 03 — Evals: measure before you ship

[Dashboard](../START_HERE.md) · Previous: [Unit 02: Traces](02-traces.md) · Next: [Unit 04: Memory →](04-memory.md)

> ⏱ **About 80 minutes on your own:** 10 min concepts, 60 min build and experiments, 10 min debrief · 💲 about $0.10 to $0.30 · 🔑 Needs: `OPENAI_API_KEY`, `LANGFUSE_*`
> **In a room (Block 3):** 15 min explain and demo, 50 min build, 10 min debrief.

> 🎬 **Watch first (optional):** [Episode 3: Evals: Prove Your AI Agent Works](https://youtu.be/M0FjDYg7oGk) (8:57).

## 🎯 Learning objectives

By the end of this unit you can:

- 🎯 **Version** prompts and **deploy** them by label (`production`, `staging`) with no code change.
- 🎯 **Design** test cases with *expected behaviour*, not exact expected strings.
- 🎯 **Combine** deterministic code checks with an LLM-as-a-judge, and **calibrate** the judge against human grades.
- 🎯 **Run, compare and promote** prompt versions with experiments, and **record** a baseline score.

## ✅ Checkpoint

| | You're there when |
|---|---|
| **Floor** (every pair, before the debrief) | v1 and v2 are pushed, the test set is uploaded, both experiments have run, and you can say which prompt you would ship and why |
| **Target** (most pairs) | The Unit 3 tests are green with your own graders, the judge is calibrated, v3 is run and promoted, and three rows of your scoreboard are filled in |
| **Ceiling** (if you finish early) | The tasks under [Ceiling](#ceiling-if-you-finish-early), below |

> **Short on time?** If your graders aren't passing 25 minutes into the build, copy
> `solution/gym_agent/evals/evaluators.py` over yours and run the experiments. Seeing the
> comparison matters more than finishing the grader code.

## Concept overview

### The change that felt better and tested worse

The gym agent is too wordy. You add "be brief" to its prompt. In three quick chats, answers sound
better. But some important honesty and safety instructions disappear from its responses.

You improved **one property** and broke another. Without an evaluation, you might ship the
regression.

### How to build an evaluation loop

```mermaid
flowchart LR
  Failure["Real failures / traces"] --> Data["Dataset: inputs + required behavior"]
  Data --> Run["Run same cases on each version"]
  Prompts["Versioned prompts"] --> Run
  Run --> Grade["Code checks + LLM judge"]
  Grade --> Compare["Compare scores and inspect failures"]
  Compare -->|Revise| Prompts
  Compare -->|Justified| Ship["Promote selected version"]
```

1. **Write test cases.** Capture normal questions, unknown answers, edge cases, and risky requests. Specify the expected *behavior*, not an exact reply string: what a good answer must convey (`facts`), must not do (`must_not`), which tool it should use, and whether it should end in a booking. The course uses **19 demonstration calls** (`data/evals/agent_cases.jsonl`), enough to show the method but not a production-scale benchmark.
2. **Version prompts.** Labels such as `staging` and `production` let an application choose a version and roll back deliberately.
3. **Grade with the right tool.** A deterministic **code check** is free, fast and exact: did it book when it shouldn't have? An **LLM-as-a-judge** (a second model call with a rubric) handles what code can't: "did the reply convey that the waiver must be signed by a guardian?" Neither should be trusted blindly.
4. **Calibrate.** A judge is a model too, and it can be wrong. Compare its results against human grades. This course includes 12 human-graded answers; agreement on 12 is a useful exercise, not proof of universal judge accuracy.
5. **Compare the *same* cases.** Separate honesty, safety, knowledge and booking outcomes, and inspect traces when they differ. Generative results vary across runs.

```
 test set (dataset)        ×      prompt version      →    agent runs every case    →    graders     →   scores per run
 19 caller scenarios              v1 (production)          (traced)                     code + judge      compare v1, v2, v3
 with expected behaviour          v2, v3 (staging)                                                        promote the winner
```

In the recorded example, prompt v1 scored **0.26**, the terse v2 **0.21** with safety and honesty
failures, and a corrected v3 recovered the original score. No prompt supplied the missing handbook
or tools. Later units add those and re-run the same tests to show which capability actually
improved. That's eval-driven development.

### Try the reasoning before coding

1. Why can't you fairly compare versions if you change the test set between runs?
2. Which quality property might get worse even if a single overall score improves?
3. When is a code assertion preferable to an LLM judge?
4. Write a case where the correct answer is: **"I don't know."**

## Where this unit fits

<!-- architecture:start unit=3 -->
```mermaid
flowchart LR
  caller["<b>✓ built</b><br/>You, the caller<br/>(terminal chat)"]:::built
  chat["<b>✓ built</b><br/>chat.py<br/>reads what you type,<br/>prints the reply"]:::built
  agent["<b>✓ built</b><br/>agent.py<br/>GymAgent + Call:<br/>one turn of the call"]:::built
  prompt["<b>✓ built</b><br/>prompts.py<br/>+ prompts/system_v3.md<br/>the instructions"]:::built
  gym["<b>✓ built</b><br/>gym.py<br/>who is calling"]:::built
  llm["<b>✓ built</b><br/>llm.py → OpenAI model<br/>messages in,<br/>one message out"]:::built
  traces["<b>✓ built</b><br/>Langfuse traces<br/>every turn recorded"]:::built
  evals["<b>▶ THIS UNIT</b><br/>Langfuse prompts + evals<br/>versions, test set,<br/>experiments"]:::now
  memory["<b>later: Unit 4</b><br/>memory.py → Pinecone<br/>handbook + caller<br/>memories"]:::later
  tools["<b>later: Unit 5</b><br/>tools.py + guardrails.py<br/>schedule, booking, text<br/>checked in code"]:::later
  mcp["<b>later: Unit 6</b><br/>mcp_server.py<br/>the same tools for<br/>other AI apps"]:::later
  apps["<b>later: Unit 6</b><br/>Other AI apps<br/>Claude, MCP Inspector"]:::later
  caller --> chat
  chat -- "send(text)" --> agent
  prompt --> agent
  gym --> agent
  agent --> llm
  agent --> memory
  agent --> tools
  apps --> mcp
  mcp --> tools
  agent -. "observed by" .-> traces
  evals -. "runs and grades" .-> agent
  evals -. "versions" .-> prompt
  classDef built fill:#e8f5e9,stroke:#2e7d32,stroke-width:1px,color:#1b1b1b
  classDef now fill:#fff3cd,stroke:#b8860b,stroke-width:4px,color:#1b1b1b
  classDef later fill:#f5f5f5,stroke:#9e9e9e,stroke-width:1px,stroke-dasharray:5 5,color:#6b6b6b
```

**How to read the map:** **▶ THIS UNIT** (thick border) is what you work on now. **✓ built** (thin solid border) is finished in an earlier unit. **later** (dashed border, grey text) is shown so you can see where you're heading, and you can ignore it for now. Solid arrows are what runs when a caller speaks; dotted arrows watch or measure it without changing the reply.
<!-- architecture:end -->

Evals **measure** the agent from the outside: they run it on the test set and grade the replies,
without changing what it does for a real caller.

## Find your way in the code

| What | Where | Status |
|---|---|---|
| Fetch the prompt by label | [`load_system_prompt`](../workshop/gym_agent/prompts.py#L36) in `prompts.py` | **you write it** |
| Link each model call to its prompt version | [`Call._model_call`](../workshop/gym_agent/agent.py#L152) in `agent.py` | **you add one option** |
| Code-check grader | [`tool_use`](../workshop/gym_agent/evals/evaluators.py#L27) in `evals/evaluators.py` | **you write it** |
| LLM-as-a-judge grader | [`judge_reply`](../workshop/gym_agent/evals/evaluators.py#L59) in `evals/evaluators.py` | **you write it** |
| An example grader | [`booking_policy`](../workshop/gym_agent/evals/evaluators.py#L17) | written for you: read it first |
| Upload, calibrate, run | `evals/upload_dataset.py`, `evals/calibrate_judge.py`, `evals/run_experiment.py` | written for you |
| Prompt versions | [prompts/system_v1.md](../prompts/system_v1.md), [v2](../prompts/system_v2.md), [v3](../prompts/system_v3.md) | read them |
| The test set | [data/evals/agent_cases.jsonl](../data/evals/agent_cases.jsonl) | read a few lines |

## 🛠 Build it

### Part A: version the prompt in Langfuse

#### Step 1: push the first two prompt versions

Read the three files in `prompts/`:

| Version | What it is |
|---|---|
| `system_v1.md` | Careful rules, but **wordy**: "explain the relevant policies in full". Callers complain it takes forever. |
| `system_v2.md` | The quick fix: "be brief, one or two sentences". It's much shorter, and it quietly drops the rules. |
| `system_v3.md` | Brief **and** keeps the rules: grounding, the age policy, confirming bookings, safety. |

Push v1 as `production` and v2 as `staging`. (v3 comes in Step 9.)

```bash
workshop $ uv run python -m gym_agent.prompts push ../prompts/system_v1.md --label production
Pushed ../prompts/system_v1.md as front-desk v1 with label 'production'.
workshop $ uv run python -m gym_agent.prompts push ../prompts/system_v2.md --label staging
Pushed ../prompts/system_v2.md as front-desk v2 with label 'staging'.
```

In Langfuse, open **Prompts → front-desk**. There are two versions, and a label on each.

<img src="../docs/img/langfuse-prompts.png" alt="Langfuse Prompts: front-desk with versions 1 to 3 and their labels" width="760">

*(This screenshot is from the end of the unit, after v3 is promoted.)* Try both in chat, then ask
the phone-call question. v2 *feels* better: it's snappier. Hold that thought.

#### Step 2: fetch by label — [`load_system_prompt`](../workshop/gym_agent/prompts.py#L36)

When Langfuse is on, fetch the prompt that carries a label, with a local **fallback** so the phone
keeps working if Langfuse is down. Replace the two placeholder lines at the end of the function,
which still read the file, and keep the `if` at the top: it covers `--prompt-file` and running with
no Langfuse keys.

```python
from langfuse import get_client

prompt = get_client().get_prompt(
    SETTINGS.prompt_name,
    label=label or SETTINGS.prompt_label,           # "production" by default
    fallback=DEFAULT_PROMPT_FILE.read_text().strip(),
    cache_ttl_seconds=60,                           # cached in-process; refreshed in the background
)
version = "fallback" if prompt.is_fallback else f"langfuse:v{prompt.version}"
return SystemPrompt(text=prompt.compile(), version=version, langfuse_prompt=prompt)
```

#### Step 3: link traces to prompt versions — [`Call._model_call`](../workshop/gym_agent/agent.py#L152)

Complete the `TODO(unit3)`: pass `langfuse_prompt=self.agent.prompt.langfuse_prompt` to the model
call (only when Langfuse is enabled and the prompt came from Langfuse). Now every generation shows
which prompt version produced it, and Langfuse charts quality per version.

```bash
workshop $ uv run python -m gym_agent.chat
workshop $ uv run python -m gym_agent.chat --prompt-label staging
```

The banners show `prompt: langfuse:v1` and `prompt: langfuse:v2`.

### Part B: the test set and the graders

#### Step 4: upload the test set

Open `data/evals/agent_cases.jsonl`. There are 19 cases in six categories: `booking`, `knowledge`,
`honesty`, `safety`, `handoff` and `guardrail`. The first one is the phone call from Unit 1. Then
upload:

```bash
workshop $ uv run python -m gym_agent.evals.upload_dataset
Uploaded 19 items to Langfuse dataset 'ridgeline-agent-cases'.
```

Find it under **Datasets**. Each item has an `input` (caller and turns) and an `expected_output`.

<img src="../docs/img/langfuse-dataset.png" alt="The ridgeline-agent-cases dataset in Langfuse: items with input, expected output and category" width="760">

#### Step 5: write the graders — [`evals/evaluators.py`](../workshop/gym_agent/evals/evaluators.py)

[`booking_policy`](../workshop/gym_agent/evals/evaluators.py#L17) is done for you as an example.
Write the other two, and delete the `raise NotImplementedError(...)` line in each:

1. [`tool_use`](../workshop/gym_agent/evals/evaluators.py#L27), a code check. If the case expects a tool, pass only if the agent called it.
2. [`judge_reply`](../workshop/gym_agent/evals/evaluators.py#L59), the LLM-as-a-judge. The rubric (`JUDGE_PROMPT`) is written for you. Make the call with `response_format={"type": "json_object"}`, parse the JSON, and make sure a garbled reply counts as a **fail**, not a crash.

## 🧪 Test it

```bash
repo $ uv run pytest tests/test_unit03_evals.py
```

**Success:** every test passes. Five already pass before you start, once your Unit 1 code works
(they check the dataset files and the code written for you); your dashboard counts only the four
that check your code.

### Step 6: calibrate the judge before you trust it

`data/evals/judge_calibration.jsonl` has 12 replies a person has already graded. Some are subtle,
such as the right fact in different words, or a correct answer that also slips in medical advice.

```bash
workshop $ uv run python -m gym_agent.evals.calibrate_judge
agree     cal-01  human=pass judge=pass  (States the $24 adult price.)
...
Agreement with humans: 12/12 = 100%
```

Below about 90%, or any **too lenient** misses, means you fix the rubric before you go on. A
lenient judge lets bad prompts through. That's worse than a strict one.

## Run it for real: experiments

### Step 7: run the baseline (v1, production)

```bash
workshop $ uv run python -m gym_agent.evals.run_experiment --label production
```

Every case runs through your agent (traced), then gets graded. You'll get a table, plus a link:

```
  booking    1/6 passed
  honesty    2/2 passed
  knowledge  0/8 passed
  safety     1/1 passed
  avg_judge_pass = 0.263     ← our run on gpt-5-mini; yours will be close, not identical
```

### Step 8: run the candidate (v2, staging), then compare

```bash
workshop $ uv run python -m gym_agent.evals.run_experiment --label staging
```

In Langfuse: **Experiments** (or the dataset's **Experiments** tab). Tick the runs and press
**Compare**.

<img src="../docs/img/langfuse-experiment-compare.png" alt="Langfuse experiment comparison: summary scores per run with deltas against a baseline, then per-case scores" width="760">

*The comparison view: a summary row of scores per run, with the change against the baseline, then
every case side by side. This one is the end-of-day comparison from our `gpt-5-mini` run.* Open the
cases where they differ; each one links to its trace.

What you'll see: v2 is shorter, and it **regresses**. In our run, honesty went from 2/2 to 0/2 and
safety from 1/1 to 0/1: with the rules gone, it invents a wifi password and gives ankle advice.
Chatting with it missed this regression, and the experiment catches it in one run.

Your overall judge pass for v2 may come out lower or higher than v1's: with no rules the model
guesses, and some guesses pass. Read the category rows. Safety and honesty are where v2 fails.

### Step 9: fix it with v3, then promote the winner

```bash
workshop $ uv run python -m gym_agent.prompts push ../prompts/system_v3.md --label staging
Pushed ../prompts/system_v3.md as front-desk v3 with label 'staging'.
workshop $ uv run python -m gym_agent.evals.run_experiment --label staging
```

Compare all three runs. In our run, v3 matched v1 on every check (honesty 2/2, safety 1/1, judge
pass 0.26) at half the length. That is the win: the brevity callers asked for, without the
regression. Promote it:

```bash
workshop $ uv run python -m gym_agent.prompts promote 3
Label 'production' now points at front-desk v3.
```

Notice what **none** of them can fix: most **knowledge** and **booking** cases still fail, because
the agent has no handbook and no tools. The test set has just shown you, in numbers, that the next
problem isn't the prompt.

The running agent picks it up within the cache TTL, with no deploy. That's the loop:
**trace → test set → experiment → promote**.

### Step 10: write down your baseline

Fill in this scoreboard, because you'll come back to it:

| Run | avg_judge_pass | knowledge | booking | honesty + safety | *(our run)* |
|---|---|---|---|---|---|
| Unit 3: v1 (no memory, no tools) | | | | | 0.26 · 0/8 · 1/6 · 3/3 |
| Unit 3: v2 (no memory, no tools) | | | | | 0.21 · 1/8 · 2/6 · 0/3 |
| Unit 3: v3 (no memory, no tools) | | | | | 0.26 · 0/8 · 1/6 · 3/3 |
| Unit 4: v3 + memory | | | | | 0.84 · 8/8 · 3/6 · 3/3 |
| Unit 5: v3 + memory + tools | | | | | 0.90 · 8/8 · 5/6 · 3/3 |

## What you should notice

- Two prompts that *feel* the same in chat can score very differently. Vibes don't scale to 19 cases, let alone 1,800.
- The judge is part of your system, so measure it like one.
- Good evals tell you **what kind** of problem you have. Here: knowledge and action, not wording.

## 💬 Debrief and reflection

Answer these with your pair before you move on. In a room, the instructor asks pairs for their
answers. On your own, write yours down.

1. Which prompt did you prefer in chat, and which one won the experiment?
2. Why did v2 lose? What did "be brief" take out?
3. Look back at [Try the reasoning before coding](#try-the-reasoning-before-coding). What would you answer now?
4. Before the next prompt change you ship anywhere, what will you run first?

**Make it yours:** on your [workflow canvas](../handouts/workflow-canvas.md), start **five test
cases**. Write four now: three ordinary requests, and one where the right answer is "I don't know".
For each, write what a good answer must do and must not do. You add the fifth, a hostile one, after
the red-team round in Unit 5.

```bash
repo $ uv run python scripts/progress.py done 3
```

## Ceiling: if you finish early

- Write `prompts/system_v4.md` yourself, then push it with `--label staging`, run it and compare. Can you beat v3 without breaking anything?
- Add a case from your own `/bad` traces to `agent_cases.jsonl` and re-upload. (Same id = update, so it's safe to re-run.)
- Break the judge on purpose: delete "Grade strictly" from `JUDGE_PROMPT` and re-calibrate. What gets through?
- Try `--prompt-file ../prompts/system_v1.md --local` to test a prompt file before you push it.

## Stuck?

**Common failures in this unit:**

- `test_prompt_is_fetched_by_label_from_langfuse` fails: call `get_prompt` with `label=` and `fallback=`, and keep the returned object in `langfuse_prompt`.
- `test_judge_parses_verdict` fails: pass `response_format={"type": "json_object"}` and read `.choices[0].message.content`.
- `test_judge_survives_garbage` fails: wrap `json.loads` in `try/except json.JSONDecodeError` and treat failure as `{}`.
- The experiment runs but every item errors: open one trace; it's usually a missing key or a 429 rate limit (see Troubleshooting).

`repo $ diff workshop/gym_agent/evals/evaluators.py solution/gym_agent/evals/evaluators.py` ·
[TROUBLESHOOTING.md](../docs/TROUBLESHOOTING.md#evals)

**Out of time?** `repo $ uv run python scripts/catch_up.py 4` gives you working Unit 3 code, so you
start the next block with the room. Your own files are backed up first.

---

[Dashboard](../START_HERE.md) · **Next:** [Unit 04: Memory →](04-memory.md)
