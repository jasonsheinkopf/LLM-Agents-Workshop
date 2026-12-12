# Unit 02 — Traces: see what happened

[Dashboard](../START_HERE.md) · Previous: [Unit 01: Your first agent](01-first-agent.md) · Next: [Unit 03: Evals →](03-evals.md)

> ⏱ **About 45 minutes on your own:** 8 min concepts, 30 min build and explore, 5 min debrief · 💲 cents · 🔑 Needs: `OPENAI_API_KEY`, `LANGFUSE_*` (see [Setup, step 3](00-setup.md#step-3-langfuse-needed-from-unit-2))
> **In a room (Block 2):** 10 min explain and demo, 25 min build, 10 min debrief.

> 🎬 **Watch first (optional):** [Episode 2: Traces: See What Your AI Agent Did](https://youtu.be/ZzDvR6MtiIE) (6:22).

## 🎯 Learning objectives

By the end of this unit you can:

- 🎯 **Explain** traces, observations, sessions and scores, and why you trace *before* you tune.
- 🎯 **Instrument** an LLM app with a drop-in client wrapper and one decorator.
- 🎯 **Diagnose** a bad answer from its trace: which step went wrong?
- 🎯 **Attach** scores (user feedback) to traces, and find the bad ones again.

## ✅ Checkpoint

| | You're there when |
|---|---|
| **Floor** (every pair, before the debrief) | The Unit 2 tests are green, and one of your own traces is open in Langfuse. You can point at what is missing from its system message |
| **Target** (most pairs) | You have scored a turn with `/bad`, found it again with a filter, and replayed the whole call as a session |
| **Ceiling** (if you finish early) | The tasks under [Ceiling](#ceiling-if-you-finish-early), below |

## Concept overview

### "The agent is wrong" doesn't identify the defect

Suppose the agent tells a parent that eight-year-olds can attend the belay class. You know that's
false. But did the model ignore the correct handbook? Was the wrong passage retrieved? Did a tool
provide stale data? Or was the policy **never supplied**?

The chat transcript shows only the answer. A **trace** lets you inspect the evidence behind it.

### Read a trace like a debugging record

For this workshop, one trace represents **one turn of the call**, and its observations show the
operations inside that turn.

```mermaid
flowchart TD
  Call["Session: whole call"] --> Turn["Trace: one turn"]
  Turn --> Prompt["Model call: exact messages and reply"]
  Turn --> Retrieval["Retrieval: query and returned passages"]
  Turn --> Tool["Tool: input arguments and result"]
  Turn --> Info["Duration, tokens, costs and errors"]
  Note["Feedback score or human note"] -.-> Turn
```

- **Trace:** a unit of work with a time span and result. Here, one turn of a phone call.
- **Observation:** a model call, retriever call, tool call, or other nested operation inside a trace. They form a tree.
- **Session:** related traces, here the turns of one call, so you can replay a whole call turn by turn. A **user** id groups sessions by caller.
- **Score:** a judgment attached to a trace, such as a thumbs-down, a human note or an evaluator's verdict.

```
phone-turn  (agent)                          1.9 s   $0.0004
├── OpenAI-generation  (generation)          1.7 s   model, prompt, reply, tokens, cost
├── search_handbook    (retriever)  ← Unit 4  what was searched, what came back
└── book_class         (tool)       ← Unit 5  arguments, result, errors
```

Langfuse records the actual messages sent to the model. If the system message has no class policy
in it, that's a **missing-knowledge problem**: you can stop trying random prompt changes and plan
to retrieve the handbook. Later, if you see the wrong passage in the retrieval observation, fix
**retrieval**. If the correct policy arrived but the model contradicted it, inspect
**instructions and response generation**.

### Turn a failure into a regression test

A useful improvement loop is:

1. Capture the failed caller request and inspect its trace.
2. Describe what a **correct response must and must not do**.
3. Add it to an evaluation dataset.
4. Fix the component the evidence points to.
5. Re-run the same case to see whether the failure persists.

Tests that come from real failures make future prompt and tool changes less risky. Real-world
traces can contain sensitive personal data, so don't log or share them carelessly. This course
uses fictional callers.

## Where this unit fits

<!-- architecture:start unit=2 -->
```mermaid
flowchart LR
  caller["<b>✓ built</b><br/>You, the caller<br/>(terminal chat)"]:::built
  chat["<b>✓ built</b><br/>chat.py<br/>reads what you type,<br/>prints the reply"]:::built
  agent["<b>✓ built</b><br/>agent.py<br/>GymAgent + Call:<br/>one turn of the call"]:::built
  prompt["<b>✓ built</b><br/>prompts.py<br/>+ prompts/system_v3.md<br/>the instructions"]:::built
  gym["<b>✓ built</b><br/>gym.py<br/>who is calling"]:::built
  llm["<b>✓ built</b><br/>llm.py → OpenAI model<br/>messages in,<br/>one message out"]:::built
  traces["<b>▶ THIS UNIT</b><br/>Langfuse traces<br/>every turn recorded"]:::now
  evals["<b>later: Unit 3</b><br/>Langfuse prompts + evals<br/>versions, test set,<br/>experiments"]:::later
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

Tracing **watches** the agent: it records each turn without changing what the agent says. That's
why its arrow is dotted.

## Find your way in the code

| What | Where | Why it matters |
|---|---|---|
| The OpenAI client | [`get_client`](../workshop/gym_agent/llm.py#L12) in `llm.py` | Swap in Langfuse's drop-in wrapper, and every model call is recorded |
| One turn | [`Call.send`](../workshop/gym_agent/agent.py#L176) in `agent.py` | Make the whole turn one trace, so its model call, retrievals and tool calls nest inside |
| `/good`, `/bad`, `/trace` | [`main`](../workshop/gym_agent/chat.py#L34) in `chat.py` (written for you) | They use the `trace_id` your `send` returns |

## 🛠 Build it

### Step 1: wrap the OpenAI client — [`get_client`](../workshop/gym_agent/llm.py#L12) in `llm.py`

Langfuse ships a drop-in replacement for the OpenAI client. Same class, same methods, but every
call becomes a `generation` observation, with prompt, completion, model, token counts, cost and
latency. Replace the single `from openai import OpenAI` line with an `if`/`else` that picks one of
the two:

```python
def get_client():
    require("OPENAI_API_KEY")
    if langfuse_enabled():
        from langfuse.openai import OpenAI   # same interface, plus tracing
    else:
        from openai import OpenAI
    return OpenAI()
```

That one import change traces every model call in the app.

### Step 2: make each turn a trace — [`Call.send`](../workshop/gym_agent/agent.py#L176) in `agent.py`

Without this step, each model call would be its own separate trace. To group a whole turn (and,
later, its retrievals and tool calls) under one parent:

1. Decorate `send` with `@observe(name="phone-turn", as_type="agent")`. A decorator wraps a function: `observe` starts a trace when `send` starts and ends it when `send` returns.
2. Put the body inside `with propagate_attributes(...)`. That sets the session, user, tags and metadata on this trace and everything inside it:

```python
@observe(name="phone-turn", as_type="agent")
def send(self, user_text: str) -> TurnResult:
    with propagate_attributes(
        session_id=self.call_id,          # one phone call = one session
        user_id=self.caller_id,           # who is calling
        tags=["ridgeline-agent"],
        metadata={"prompt_version": self.agent.prompt.version},
    ):
        ...  # your Unit 1 code, indented one level
        return TurnResult(reply=msg.content, prompt_version=self.agent.prompt.version,
                          trace_id=get_client().get_current_trace_id())
```

`trace_id` lets the chat attach your `/good` and `/bad` scores to the right trace. In `agent.py`,
`get_client` is Langfuse's client (imported from `langfuse` at the top of the file), not the OpenAI
client from `llm.py`.

Everything inside `send` moves one level in, including `self.ctx.turn += 1`. Nothing else in the
method changes.

## 🧪 Test it

```bash
repo $ uv run pytest tests/test_unit01_agent.py tests/test_unit02_traces.py
```

**Success:** every test passes. One Unit 2 test already passes before you start: it checks code
written for you, so your dashboard counts only the three that check yours.

## Run it for real

Make sure the three `LANGFUSE_*` values are in `.env`, and the doctor passes. Then:

```bash
workshop $ uv run python -m gym_agent.chat
```

The banner now says `tracing: on`. Have a short call, and use the commands:

```
caller> Can my 8-year-old take the belay class on Saturday?
caller> /trace
caller> /bad made up the class time
caller> What time do you close on Sunday?
caller> /good
caller> /end
```

`/trace` prints a link to the last turn's trace. `/bad <why>` and `/good` score it.

> Traces are sent in the background in small batches. `/end` flushes them. If you Ctrl-C out of
> the chat, the last turn may not arrive.

### Look around Langfuse

<img src="../docs/img/langfuse-trace-tree.png" alt="A phone-turn trace in Langfuse: the tree, the generation, and the exact system message" width="760">

*A real trace. Notice the `user_feedback: False` score and the `user: dana` / session links at the
top. The system message has instructions and the caller's name, but **nothing about classes**, and
the model still couldn't help the caller. (Captured from a self-hosted Langfuse with `gpt-5-mini`;
Langfuse Cloud looks the same.)*

| Where | What to look at |
|---|---|
| **Tracing → Traces** | Your `phone-turn` traces. Open one: the tree, the exact system message (prompt + context), tokens, latency and cost. |
| **Tracing → Sessions** | Your whole call, turn by turn, as a conversation. |
| **Scores** (on the trace, or the Scores page) | `user_feedback` = 0 or 1, with your comment. |
| **Users** | Dana's calls, grouped. |
| **Filters** | Filter traces by `user_feedback = 0`: there's your list of things to fix. |

Now open the trace where it made up the class time, and look at the system message. There's
nothing in it about classes. **The trace just diagnosed the knowledge gap.** No prompt wording can
fix that. Unit 4 will.

<img src="../docs/img/langfuse-sessions.png" alt="Langfuse session view: the call shown as a conversation" width="760">

### Turn a bad trace into a test case (preview of Unit 3)

<img src="../docs/img/langfuse-add-to-dataset.png" alt="The Add to menu on a trace, with Dataset and Annotation queue" width="760">

On a trace you scored `/bad`, use **Add to dataset** (top right of the trace view). Create a
dataset called `from-production`, and add the input and what the answer *should* have been. This
is how real teams grow test sets: from real failures, not imagination.

## What you should notice

- A model call is cheap to trace and expensive to debug without one.
- Latency and cost are visible per turn, which matters when you add retrieval and tool loops.
- "The agent is wrong" becomes a precise question: *which step* was wrong?

## 💬 Debrief and reflection

Answer these with your pair before you move on. In a room, the instructor asks pairs for their
answers. On your own, write yours down.

1. What did the trace of your worst answer show you that the chat window did not?
2. Was that answer wrong because of the prompt, the knowledge, a tool, or the model? How do you know?
3. If the model never received the age policy, is the primary fix a stronger model or supplying the policy?
4. In a system you work on today, what would you want traced that isn't?

**Make it yours:** on your [workflow canvas](../handouts/workflow-canvas.md), fill in **a good
outcome**. How would you know an answer was good? How would a user tell you it was bad?

```bash
repo $ uv run python scripts/progress.py done 2
```

## Ceiling: if you finish early

- Do [turn a bad trace into a test case](#turn-a-bad-trace-into-a-test-case-preview-of-unit-3), above, if you skipped it.
- Add `metadata={"channel": "phone"}` to `propagate_attributes`, and filter by it in Langfuse.
- Call with `--caller priya` and `--caller marcus`, then look at the **Users** view.
- Read `run_tool` in `tools.py`. It uses `start_as_current_observation(as_type="tool")` to trace a block of code that isn't a function. You'll see those spans in Unit 5.

## Stuck?

**Common failures in this unit:**

- `test_model_client_is_langfuse_wrapped` fails: the import must be `from langfuse.openai import OpenAI` *inside* the `if langfuse_enabled():` branch.
- `test_turn_sets_session_and_user` fails: `propagate_attributes(...)` must wrap the body of `send`, with `session_id=self.call_id` and `user_id=self.caller_id`.
- Traces appear but not grouped: the `@observe` decorator is missing, or it decorates a different function.

`repo $ diff workshop/gym_agent/llm.py solution/gym_agent/llm.py` · [TROUBLESHOOTING.md](../docs/TROUBLESHOOTING.md#langfuse)

**Out of time?** `repo $ uv run python scripts/catch_up.py 3` gives you working Unit 2 code, so you
start the next block with the room. Your own files are backed up first.

---

[Dashboard](../START_HERE.md) · **Next:** [Unit 03: Evals →](03-evals.md)
