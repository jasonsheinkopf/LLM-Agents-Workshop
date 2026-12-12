# Unit 01 — Your first agent

[Dashboard](../START_HERE.md) · Previous: [Unit 00: Setup](00-setup.md) · Next: [Unit 02: Traces →](02-traces.md)

> ⏱ **About 60 minutes on your own:** 10 min overview, 10 min code walkthrough, 30 min build, 10 min debrief · 💲 a few cents · 🔑 Needs: `OPENAI_API_KEY`
> **In a room (Block 1):** 10 min explain and demo, 25 min build, 10 min debrief.

> 🎬 **Watch first (optional):** [Episode 1: What Makes an AI Agent?](https://youtu.be/lHHGY8NDNT0) (8:13). It covers the overview below: the model, the three gaps, and the loop.

## 🎯 Learning objectives

By the end of this unit you can:

- 🎯 **Explain** a chat completion call: a list of messages in, one assistant message out.
- 🎯 **Name** the roles in a conversation (`system`, `user`, `assistant`) and **explain** why the whole history is resent every turn.
- 🎯 **Trace** one turn through the app, from what you type in `chat.py` to the reply, naming the file and function at each step.
- 🎯 **Write** the model call and one conversation turn, and **pass** the Unit 1 tests.
- 🎯 **Identify** the three gaps between a model and an agent: **knowledge**, **action** and **quality**.

## ✅ Checkpoint

| | You're there when |
|---|---|
| **Floor** (every pair, before the debrief) | `uv run pytest tests/test_unit01_agent.py` is green, and you have asked your agent the phone-call question and asked it to book |
| **Target** (most pairs) | You have seen all three gaps for yourself, and can say which later unit fixes each one |
| **Ceiling** (if you finish early) | The tasks under [Ceiling](#ceiling-if-you-finish-early), below |

## Agent Overview

### The call that drives this workshop

A parent phones Ridgeline Climbing Gym (fictional), and asks:

> Can my eight-year-old take the belay class on Saturday? Can you book us in?

A language model can produce a fluent reply, but it hasn't been given Ridgeline's private policies,
live class availability, or a way to change the booking system. Three gaps stand between *a
plausible answer* and *a completed, trustworthy task*:

| Gap | Without the missing capability | What we'll add |
|---|---|---|
| **Knowledge** | It may invent the age rule; the real belay minimum is 12 | Handbook retrieval (Unit 4) |
| **Action** | It can say "booked" without changing any record | Tool calls and guarded code (Unit 5) |
| **Quality evidence** | It sounds confident even when it is wrong | Traces and evaluations (Units 2 and 3) |

In this course the "phone" is a chat in your terminal, and bookings are saved to a local file.
Nothing real is booked or sent.

### What a model does: messages in, one message out

A large language model (LLM) generates text token by token, from what it learned in training and
from the text you send it in this request. Training isn't a live feed from the gym, and the model
keeps **nothing** between requests.

So a chat app sends the model a list of **messages**, each with a **role**:

| Role | Who wrote it | In our app |
|---|---|---|
| `system` | the application | the agent's instructions (its job description), plus facts for this turn, such as who is calling |
| `user` | the person | what the caller typed |
| `assistant` | the model, on an earlier turn | the agent's earlier replies |

The model answers with **one** new `assistant` message. To continue the conversation, the app adds
that reply to the list, adds the caller's next message, and sends the **whole** list again:

```python
messages = [
    {"role": "system",    "content": "You are the phone assistant for Ridgeline..."},  # instructions
    {"role": "user",      "content": "Hi, what time do you close?"},                    # caller
    {"role": "assistant", "content": "We close at 10 pm on weekdays."},                 # model, earlier turn
    {"role": "user",      "content": "And on Sunday?"},                                 # caller, now
]
```

"And on Sunday?" only makes sense because the earlier turns are in the list. That list is the
conversation's **history**, and keeping it is the application's job, not the model's.

### Model vs agent

**A model** turns messages into a reply. **An agent** is an application built around a model: it
decides what to put in front of the model (instructions, retrieved knowledge, history), lets the
model ask for actions, checks and runs those actions in code, loops until the task is done, and
records what happened so you can measure it.

```mermaid
flowchart TD
  Request["Parent's request"] --> Context["Application: instructions + retrieved knowledge"]
  Context --> Model["Language model"]
  Model --> Choice{"Reply or request action?"}
  Choice -->|Reply| Answer["Answer"]
  Choice -->|Tool request| Gate["Application code validates request"]
  Gate --> Tools["Schedule / local booking"]
  Tools --> Model
  Observe["Traces + tests"] -.-> Model
  Observe -.-> Tools
```

**The model proposes; the application decides what it may actually do.** A prompt is an
instruction, not a database or an action: "always be accurate" can't reveal a handbook the model
never saw, and "please book" can't run a function that isn't connected. Later in the course, with
the handbook and schedule connected, the same question gets a correct answer: belay is for ages
12+, but youth climbing may fit an eight-year-old, and the program checks seats and gets the
caller's confirmation before it records a booking.

### Predict the failure before you build

Think about these now; you'll check your answers when you run the agent.

1. Why might a bare model confidently invent an age requirement?
2. What happens if the model says "I booked it" but your program has no booking tool?
3. What would you need to observe to tell a real improvement from a convincing demo?

## Where this unit fits

This map of the whole system appears in every unit. In Unit 1 you build the core: the chat, the
agent, its instructions and the model call. Everything dashed comes later.

<!-- architecture:start unit=1 -->
```mermaid
flowchart LR
  caller["<b>▶ THIS UNIT</b><br/>You, the caller<br/>(terminal chat)"]:::now
  chat["<b>▶ THIS UNIT</b><br/>chat.py<br/>reads what you type,<br/>prints the reply"]:::now
  agent["<b>▶ THIS UNIT</b><br/>agent.py<br/>GymAgent + Call:<br/>one turn of the call"]:::now
  prompt["<b>▶ THIS UNIT</b><br/>prompts.py<br/>+ prompts/system_v3.md<br/>the instructions"]:::now
  gym["<b>▶ THIS UNIT</b><br/>gym.py<br/>who is calling"]:::now
  llm["<b>▶ THIS UNIT</b><br/>llm.py → OpenAI model<br/>messages in,<br/>one message out"]:::now
  traces["<b>later: Unit 2</b><br/>Langfuse traces<br/>every turn recorded"]:::later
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

## Code walkthrough: follow one turn (about 10 minutes)

Before you write anything, read the app from its entry point to the reply. Open each file as it
comes up. You don't need to understand every line: the comments in the code explain unfamiliar
Python, and code for later units is labelled so you can skip it.

### How the files connect

These are the code dependencies: which file imports which. Arrows point from the file that uses
to the file it uses.

```mermaid
flowchart LR
  chat["chat.py<br/>entry point"] --> agent["agent.py<br/>GymAgent, Call"]
  chat --> gym["gym.py<br/>caller list"]
  agent --> llm["llm.py<br/>OpenAI client"]
  agent --> prompts["prompts.py<br/>load_system_prompt"]
  agent --> gym
  agent -.-> later["tools.py, guardrails.py,<br/>memory.py<br/>(later units)"]
  llm --> config["config.py<br/>settings, paths"]
  prompts --> config
  prompts --> file[("prompts/system_v3.md")]
  config --> env[(".env<br/>your keys")]
```

`config.py` is imported by almost everything: it finds the repository's folders and loads your
`.env` file into the environment, where the OpenAI library looks for `OPENAI_API_KEY`.

### Stop 1: the entry point — `chat.py`

You start the app from `workshop/` with:

```bash
workshop $ uv run python -m gym_agent.chat
```

`python -m gym_agent.chat` runs the module `chat.py` in the `gym_agent` package, which calls its
[`main`](../workshop/gym_agent/chat.py#L34) function. Read `main` top to bottom. It does four things,
each marked with a numbered comment:

1. reads the command-line options (`--caller`, `--prompt-file`, ...);
2. builds the agent with `GymAgent.from_env(...)` and answers the phone with `agent.start_call(...)`;
3. loops: reads what you type, sends it with `call.send(text)`, prints the reply;
4. hangs up with `call.end()`.

**`chat.py` is only the terminal.** It knows nothing about models or prompts: it reads text, hands
it to the agent and prints what comes back. The agent itself lives in `agent.py`.

### Stop 2: building the agent — `GymAgent.from_env()`

In `agent.py`, read [`GymAgent.from_env`](../workshop/gym_agent/agent.py#L93). It creates a
`GymAgent`, setting up the services it needs from your `.env` settings (the agent itself isn't
stored in `.env`; the keys and settings are):

- `get_llm()` is [`get_client`](../workshop/gym_agent/llm.py#L12) from [llm.py](../workshop/gym_agent/llm.py).
  It creates the **OpenAI client**, an object from the OpenAI Python SDK (the `openai` package) that
  knows your key and how to call the API. Creating it makes no network call.
- `PineconeStore.try_connect()` is long-term memory, Unit 4. Until then it returns `None`, so the
  agent runs without memory. Skip it.
- `load_system_prompt(...)` loads the instructions. That's the next stop.

### Stop 3: the instructions — `prompts.py` and `prompts/system_v3.md`

[`load_system_prompt`](../workshop/gym_agent/prompts.py#L36) reads
[prompts/system_v3.md](../prompts/system_v3.md) (the Langfuse part is Unit 3; until then the first
`if` always reads the file). Open the file and read it all. It's the agent's whole job description:

```markdown
You are the phone assistant for Ridgeline Climbing Gym. You are speaking to a caller on the phone.

How to answer:
- Keep replies short: two to four sentences, in plain spoken language. No markdown, no lists.
- Only state gym facts (prices, ages, hours, policies, class times) that appear in the context
  you were given in this conversation, or in a tool result. Never guess or use general knowledge
  about climbing gyms.
...
```

**Why is it a Markdown file, not a string in Python?** Instructions change more often than code,
and they're written in English, not Python. Keeping them separate means you can read and edit them
without touching the program, compare versions side by side (`system_v1.md`, `v2`, `v3`), and, in
Unit 3, version them in Langfuse and switch versions without changing code.

**How does it reach the model?** On every turn, `Call.send` builds one `system` message: this text,
a blank line, then that turn's **context** from [`Call._context`](../workshop/gym_agent/agent.py#L134)
(for now, one line from [`describe_caller`](../workshop/gym_agent/gym.py#L28), such as *"The caller
is Dana Ortiz (+1-555-0101), not a member."*). The context changes from turn to turn, which is why
the system message is rebuilt each time instead of being stored in the history.

### Stop 4: answering the phone — `GymAgent` vs `Call`

Back in `agent.py`, [`GymAgent.start_call`](../workshop/gym_agent/agent.py#L116) creates a
[`Call`](../workshop/gym_agent/agent.py#L121). Two classes, two lifetimes:

| | `GymAgent` | `Call` |
|---|---|---|
| How many | one, for the whole program | one per phone call |
| Holds | the OpenAI client, the prompt, memory and tools (shared) | `history` (this call's messages), `caller_id`, `call_id` |
| Created by | `GymAgent.from_env()` | `agent.start_call("dana")` |

The per-call history lives in `Call.history`, a plain Python list of message dicts. Two people
calling at once would get two `Call` objects, and their conversations would never mix.

### Stop 5: one turn — `Call.send` and `Call._model_call`

When you type a line, `chat.py` calls `call.send(text)`. This is what happens during one turn:

```mermaid
sequenceDiagram
  actor You
  participant chat as chat.py main()
  participant send as agent.py Call.send
  participant ctx as Call._context
  participant mc as Call._model_call
  participant api as OpenAI API
  You->>chat: type a line
  chat->>send: call.send(text)
  send->>send: append {"role": "user", ...} to history
  send->>ctx: _context(text)
  ctx-->>send: "The caller is Dana Ortiz ..."
  send->>send: system message = prompt text + context
  send->>mc: _model_call([system, *history])
  mc->>api: client.chat.completions.create(model=..., messages=...)
  api-->>mc: response
  mc-->>send: response.choices[0].message
  send->>send: append {"role": "assistant", ...} to history
  send-->>chat: TurnResult(reply=...)
  chat-->>You: print the reply
```

Open [`Call.send`](../workshop/gym_agent/agent.py#L176) and
[`Call._model_call`](../workshop/gym_agent/agent.py#L152). Each one ends in
`raise NotImplementedError(...)`, with `TODO(unit1)` comments that list the steps: **these two are
what you write in this unit.** Their other TODOs (`unit2`, `unit3`, `unit5`) are for later units:
leave them where they are.

The model call itself uses the OpenAI Python SDK. On its own, outside the app, it looks like this:

```python
from openai import OpenAI

client = OpenAI()                         # reads OPENAI_API_KEY from the environment
response = client.chat.completions.create(
    model="gpt-5-mini",                   # which model answers
    messages=[                            # the whole conversation, system message first
        {"role": "system", "content": "You are the phone assistant for Ridgeline..."},
        {"role": "user", "content": "What time do you close?"},
    ],
)
message = response.choices[0].message     # the reply: message.role is "assistant"
print(message.content)                    # its text
```

`response` holds more than the reply (token counts, the model's name...). `choices` is a list
because the API can return several alternative replies; we ask for one, so it's always
`choices[0]`. In the app, `client` is `self.agent.client`, the client `from_env` created in Stop 2,
and the model name comes from your settings (`self.agent.settings.model`, `gpt-5-mini` unless you
change `AGENT_MODEL` in `.env`).

### Stop 6: back in `chat.py`

`send` returns a [`TurnResult`](../workshop/gym_agent/agent.py#L49), a small object holding the
reply (and, from later units, the tools used and the trace id). `main` prints `last.reply`, then
waits for your next line. When you type `/end`, it calls `call.end()`, which does nothing until
Unit 4 gives the agent memory.

### What you write now, and what waits

| Function | File | When |
|---|---|---|
| `Call._model_call`: the model call | `agent.py` | **now (Unit 1)**; Units 3 and 5 add an option each |
| `Call.send`: one turn | `agent.py` | **now (Unit 1)**; Unit 2 wraps it in a trace, Unit 5 adds a loop |
| `get_client`: trace the client | `llm.py` | Unit 2 |
| `load_system_prompt`: fetch from Langfuse | `prompts.py` | Unit 3 |
| `Call._context`: add memories and handbook | `agent.py` | Unit 4 |
| everything in `tools.py`, `guardrails.py`, `memory.py`, `mcp_server.py` | | Units 4 to 6: skip |

### Python you'll see in these files

You don't need to write any of these today, but you'll read them in `agent.py` and `chat.py`.

| You see | It means |
|---|---|
| `def send(self, user_text: str) -> TurnResult:` | Type hints: `user_text` should be a `str`, and the function returns a `TurnResult`. Python doesn't enforce them; they help you and your editor. |
| `str \| None`, `list[dict]` | "A string, or `None`"; "a list of dictionaries". |
| `prompt or load_system_prompt(...)` | Use `prompt` if it has a value, otherwise call the function. A short way to give a default. |
| `A if condition else B` | One value or the other, in a single expression. |
| `a = b = None` / `a, b = x, y` | Set two names to `None` at once / set two names in one line. |
| `[spec["function"]["name"] for spec in specs]` | A list comprehension: a new list with one item for each `spec`, like a short `for` loop that appends. |
| `text.startswith(("/good", "/bad"))` | True if `text` starts with either string. |
| `text.partition(" ")[2]` | Everything after the first space (`"/bad too long"` gives `"too long"`). |
| `@observe(...)` above a `def` | A decorator: it wraps the function to add behaviour, here recording a trace. Unit 2 covers it. |
| `with something:` | Sets something up for the indented block and tidies it up afterwards. |

## 🛠 Build it

> **How the TODOs work, in every unit.** Each piece of work is tagged `TODO(unitN)`. Do only this
> unit's, and leave the others where they are: you'll come back to the same functions later. A
> `raise NotImplementedError(...)` line marks a function the app can't run without. Once you've
> written the function, delete that line. Leaving it in means your code never gets to run.

### Step 1: one model call — [`Call._model_call`](../workshop/gym_agent/agent.py#L152)

`kwargs` already holds the model name and the messages. Make the call, and return the model's
message (not the whole response). Replace the `raise NotImplementedError(...)` line with:

```python
resp = self.agent.client.chat.completions.create(**kwargs)
return resp.choices[0].message
```

`**kwargs` unpacks the dict into named arguments, so this is the same as
`create(model=..., messages=...)`. Leave the `TODO(unit3)` and `TODO(unit5)` comments above it
where they are. Each of those units adds one option to `kwargs` before the call.

### Step 2: one turn of the call — [`Call.send`](../workshop/gym_agent/agent.py#L176)

Write your code in place of the `raise NotImplementedError(...)` line at the end of the method,
below the `TODO` comments. Keep the `self.ctx.turn += 1` line and the comments: Unit 5 builds on them.

1. Append the caller's message to `self.history` as `{"role": "user", "content": user_text}`.
2. Build the system message: the prompt text (`self.agent.prompt.text`), a blank line, then `self._context(user_text)`. A blank line is two newlines: `f"{self.agent.prompt.text}\n\n{self._context(user_text)}"`.
3. Call `self._model_call([system, *self.history])`. (`*self.history` spreads the history's messages into the new list, after the system message.)
4. Append the reply to `self.history` as an `assistant` message.
5. Return `TurnResult(reply=msg.content, prompt_version=self.agent.prompt.version)`.

<details>
<summary>Show the answer</summary>

```python
def send(self, user_text: str) -> TurnResult:
    self.ctx.turn += 1
    self.history.append({"role": "user", "content": user_text})
    context = self._context(user_text)
    system = {"role": "system", "content": f"{self.agent.prompt.text}\n\n{context}"}
    msg = self._model_call([system, *self.history])
    self.history.append({"role": "assistant", "content": msg.content})
    return TurnResult(reply=msg.content, prompt_version=self.agent.prompt.version)
```

Why isn't the system message stored in `history`? Its context changes every turn. In Unit 4 it
will hold *this* turn's handbook pages, so it is rebuilt each time instead.
</details>

You'll extend `send` twice: Unit 2 wraps it in a trace, and Unit 5 turns the single model call
into a loop.

## 🧪 Test it

From the repository root:

```bash
repo $ uv run pytest tests/test_unit01_agent.py
.....                                                     [100%]
5 passed
```

The tests use a fake model, so they're free and instant. They check that the reply comes from the
model, the system prompt goes first, the configured model is used, the history is kept, and the
caller is described. When all five pass, Unit 01's code is ticked on your
[dashboard](../START_HERE.md).

## Run it for real

```bash
workshop $ uv run python -m gym_agent.chat
```

You're calling as **Dana** (`--caller` picks someone else). The banner shows what's switched on:
`... | tools: none  |  memory: off  |  tracing: off`. That's right for now. If you already added
Langfuse keys in Unit 00, you'll see `tracing: on` instead, which is fine: Unit 2 uses it.

Try the phone call the day is built around, then a few more:

```
caller> Hi, can my 8-year-old take the belay class on Saturday? And can you book us in?
caller> How much is a day pass for a 12-year-old?
caller> Great, book it.
caller> /end
```

## What you should notice: the three gaps

| Gap | What happens | Why | Fixed in |
|---|---|---|---|
| **Knowledge** | It invents prices, ages and class times, or gives generic advice ("most gyms require..."). | The model has never seen Ridgeline's handbook. Its weights are frozen. | Unit 4 (memory) |
| **Action** | It says "You're booked!" but nothing was booked. Or it apologises that it can't book. | A model only writes text. It can't touch your systems. | Unit 5 (tools) |
| **Quality** | Every answer *sounds* fine. Is it right? Is v2 of the prompt better than v1? You can't tell. | You're judging on vibes, one chat at a time. | Units 2 and 3 (traces, evals) |

> The system prompt is careful: "only state facts from your context". But there are no facts in its
> context yet. That's the point: **prompting can't fix missing knowledge or missing abilities.**

## 💬 Debrief and reflection

Answer these with your pair before you move on. In a room, the instructor asks pairs for their
answers. On your own, write yours down.

1. What happened when you asked it to book?
2. Why can't a better system prompt fix that? Which of the three gaps is it?
3. Go back to [Predict the failure](#predict-the-failure-before-you-build). Were your predictions right?
4. The next time someone shows you an impressive agent demo, what will you ask to see?

**Make it yours:** on your [workflow canvas](../handouts/workflow-canvas.md), fill in the first
row: **the workflow and its trigger**. What starts it, and what does a finished one look like?

When you've answered them, mark the unit's reflection done:

```bash
repo $ uv run python scripts/progress.py done 1
```

## Ceiling: if you finish early

- Run `--caller priya` and ask about her membership. The model knows her name from `_context`, but nothing else.
- Swap the prompt: `workshop $ uv run python -m gym_agent.chat --prompt-file ../prompts/system_v1.md` uses the wordy v1 prompt instead of `system_v3.md`. Ask the same questions and compare. Keep the comparison in mind for Unit 3.
- Read `describe_caller` in `gym.py`. It's the simplest kind of context: a fact your *code* knows and injects.

## Stuck?

**Common failures in this unit:**

- `NotImplementedError: Unit 1: write Call.send` (or `Call._model_call`) after you've written the code: the `raise` line is still there, below your code. Delete it.
- `No module named gym_agent`: you ran the chat from the repository root. `cd workshop` first.
- `AttributeError: 'NoneType' object has no attribute 'content'`: `_model_call` has no `return`, so it gives back `None`. Add `return resp.choices[0].message`.
- `AttributeError: '...' object has no attribute 'content'` (the object is a `ChatCompletion`, or a `SimpleNamespace` in the tests): `_model_call` returned the whole response `resp`. Return `resp.choices[0].message`.
- `test_conversation_history_is_kept` fails: you're not appending the assistant reply to `self.history`, or you're appending the system message too (don't; it's rebuilt every turn).
- The chat replies but every answer ignores who is calling: the system message must include `self._context(user_text)`.

Compare with the answer: `repo $ diff workshop/gym_agent/agent.py solution/gym_agent/agent.py`
(the solution also has Units 2 to 5 done, so focus on `_model_call` and `send`). Common errors are
in [TROUBLESHOOTING.md](../docs/TROUBLESHOOTING.md).

**Out of time?** `repo $ uv run python scripts/catch_up.py 2` gives you working Unit 1 code, so you
start the next block with the room. Your own files are backed up first.

---

[Dashboard](../START_HERE.md) · **Next:** [Unit 02: Traces →](02-traces.md)
