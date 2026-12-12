# Unit 06 — MCP: one tool, many AI clients

[Dashboard](../START_HERE.md) · Previous: [Unit 05: Tools](05-tools.md) · Next: [Unit 07: Make it yours →](07-make-it-yours.md)

> ⏱ **About 40 minutes on your own:** 8 min concepts, 30 min build and connect, 5 min debrief · 💲 free · 🔑 Needs: nothing new (Pinecone optional, for `search_handbook`)
> **In a room (Block 6):** 5 min explain and demo, 12 min build, 3 min debrief.

> 🎬 **Watch first (optional):** [Episode 6: MCP: One Plug for Every AI Tool](https://youtu.be/EXZszWHVfP4) (2:22).

## 🎯 Learning objectives

By the end of this unit you can:

- 🎯 **Explain** the problem MCP solves (N apps × M tools → N + M).
- 🎯 **Write** an MCP server whose tools reuse your existing code and guardrails.
- 🎯 **Connect** to it from code, from the MCP Inspector, and from a desktop AI app, and **show** that your guardrails still hold.

## ✅ Checkpoint

| | You're there when |
|---|---|
| **Floor** (every pair, before the debrief) | `workshop $ uv run python -m gym_agent.mcp_client` lists your three tools, and its booking comes back asking for confirmation |
| **Target** (most pairs) | You have called a tool from the MCP Inspector, Claude Desktop or Claude Code, and read the validation error for an age of 400 |
| **Ceiling** (if you finish early) | The tasks under [Ceiling](#ceiling-if-you-finish-early), below |

## Concept overview

### What problem does MCP solve?

You built tool functions for your own gym assistant. Now imagine a coding assistant, a desktop chat
client, or another agent wants to check the same schedule. Without a shared protocol, each app
needs its own custom integration.

**MCP (Model Context Protocol) provides a standard way for clients to discover tools and call them
through a server.** The server advertises names, descriptions and argument schemas (the same three
things as Unit 5); the client chooses a tool and sends arguments.

```mermaid
flowchart LR
  A["Workshop assistant"] --> Server["MCP server"]
  B["Python test client"] --> Server
  C["Desktop assistant"] --> Server
  Server --> Rules["Existing validation, business rules, confirmation"]
  Rules --> Tools["Schedule / handbook / local booking tools"]
```

The business logic is the same Python you built in Unit 5.

### The actual flow

1. A client connects to the MCP server.
2. The server lists available tool names, descriptions and argument schemas.
3. The client calls `check_schedule` with a day.
4. Your server runs the code and returns the result.
5. If a client requests `book_class`, your server still validates the input and enforces confirmation.

**The model on the other side is not your model.** That is precisely why important rules need to
live in the service executing the action. MCP itself is not a permission boundary or a substitute
for authentication. The unit is a local demonstration; an internet-facing deployment would need
identity checks, access control, auditing and protection against untrusted clients.

> This repo uses **MCP Python SDK 2.x**. Older tutorials import `FastMCP` from
> `mcp.server.fastmcp`. In 2.x it's `MCPServer` from `mcp.server.mcpserver`. Same idea, new name.

### Your turn

- What does MCP standardize that previously needed custom glue?
- If the external model ignores your recommended prompt, which constraints still hold?
- What would you add before exposing this server to real customers?

## Where this unit fits

<!-- architecture:start unit=6 -->
```mermaid
flowchart LR
  caller["<b>✓ built</b><br/>You, the caller<br/>(terminal chat)"]:::built
  chat["<b>✓ built</b><br/>chat.py<br/>reads what you type,<br/>prints the reply"]:::built
  agent["<b>✓ built</b><br/>agent.py<br/>GymAgent + Call:<br/>one turn of the call"]:::built
  prompt["<b>✓ built</b><br/>prompts.py<br/>+ prompts/system_v3.md<br/>the instructions"]:::built
  gym["<b>✓ built</b><br/>gym.py<br/>who is calling"]:::built
  llm["<b>✓ built</b><br/>llm.py → OpenAI model<br/>messages in,<br/>one message out"]:::built
  traces["<b>✓ built</b><br/>Langfuse traces<br/>every turn recorded"]:::built
  evals["<b>✓ built</b><br/>Langfuse prompts + evals<br/>versions, test set,<br/>experiments"]:::built
  memory["<b>✓ built</b><br/>memory.py → Pinecone<br/>handbook + caller<br/>memories"]:::built
  tools["<b>✓ built</b><br/>tools.py + guardrails.py<br/>schedule, booking, text<br/>checked in code"]:::built
  mcp["<b>▶ THIS UNIT</b><br/>mcp_server.py<br/>the same tools for<br/>other AI apps"]:::now
  apps["<b>▶ THIS UNIT</b><br/>Other AI apps<br/>Claude, MCP Inspector"]:::now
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

## Find your way in the code

| What | Where | Status |
|---|---|---|
| The server and an example tool | [`check_schedule`](../workshop/gym_agent/mcp_server.py#L60) in `mcp_server.py` | written for you: read it first |
| Two more tools | `search_handbook`, `book_class`, below the `TODO(unit6)` in [mcp_server.py](../workshop/gym_agent/mcp_server.py) | **you write them** |
| Calls your Unit 5 code | [`_call`](../workshop/gym_agent/mcp_server.py#L53) in `mcp_server.py` → [`run_tool`](../workshop/gym_agent/tools.py#L196) in `tools.py` | written for you |
| A client that lists and calls the tools | [mcp_client.py](../workshop/gym_agent/mcp_client.py) | written for you |

## 🛠 Build it

`check_schedule` is done as an example: a decorated function whose **type hints become the JSON
schema** and whose **docstring becomes the description**.

Add the other two tools the same way, below the `TODO(unit6)` comment. There's no placeholder to
delete. Use these exact names and parameters, because the test looks for them:

```python
@mcp.tool()
def search_handbook(query: str) -> dict:
    """Search the gym handbook: policies, prices, hours, waivers, parties, safety."""
    return _call("search_handbook", query=query)


@mcp.tool()
def book_class(class_id: str, participant_name: str, participant_age: int,
               confirmation_code: str | None = None) -> dict:
    """Book a class in two steps. First call without confirmation_code to get a summary and a code.
    Show the summary to the user. Only after they confirm in a new message, call again with the code."""
    CTX.turn += 1  # each MCP request is a new step, so a code can't be used in the same request
    return _call("book_class", class_id=class_id, participant_name=participant_name,
                 participant_age=participant_age, confirmation_code=confirmation_code)
```

`_call` goes through the same `run_tool`, which means the same allow-list, Pydantic validation,
business rules and Langfuse tracing as your agent. Note what's **not** an argument: the caller's
identity. It's fixed when the server starts (`RIDGELINE_CALLER_ID`, default `dana`). That's least
privilege again.

## 🧪 Test it

```bash
repo $ uv run pytest tests/test_unit06_mcp.py
```

**Success:** `1 passed`. The test starts your server, lists its tools and calls them.

## Run it for real

### 1. From Python

```bash
workshop $ uv run python -m gym_agent.mcp_client
Tools the server offers:
  - check_schedule: List Ridgeline's weekly classes (day, time, ages, price, seats left)...
  - search_handbook: Search the gym handbook: policies, prices, hours, waivers, parties, safety.
  - book_class: Book a class in two steps...

check_schedule(day='Saturday', age=8):
{ "classes": [ { "class_id": "youth-sat-1000", "name": "Youth Climbing", ... "seats_left": 3 } ] }

book_class(...) without a code -> needs confirmation:
{ "status": "needs_confirmation", "summary": "Youth Climbing, Saturday at 10:00, for Sam (age 8), $35.", ... }
```

The client launched the server as a subprocess and talked to it over **stdio**, exactly as desktop
apps do. **The failure to look for:** an outside client tries to book. It hits your confirmation
step, and an age of 400 is rejected, although the model on the other side is not yours.

### 2. In the MCP Inspector (needs Node.js)

```bash
workshop $ npx @modelcontextprotocol/inspector uv run python -m gym_agent.mcp_server
```

A browser tab opens (the terminal also prints the link, with a one-time auth token). Flip the
server's **Connected** switch, open the **Tools** tab, pick `check_schedule`, choose `Saturday`,
type age `8`, and press **Execute Tool**:

<img src="../docs/img/mcp-inspector.png" alt="MCP Inspector connected to ridgeline-gym, showing the three tools and a check_schedule result" width="760">

Then try `book_class` with an age of 400, and read the validation error.

### 3. In Claude Desktop

Open **Settings → Developer → Edit Config** and add this (use the *absolute* path to your
`workshop` folder):

```json
{
  "mcpServers": {
    "ridgeline-gym": {
      "command": "uv",
      "args": ["--directory", "/ABSOLUTE/PATH/TO/LLM-Agents-Workshop/workshop",
               "run", "python", "-m", "gym_agent.mcp_server"]
    }
  }
}
```

Restart Claude Desktop, then ask: *"What classes can an 8-year-old take at Ridgeline on Saturday?
Book one for Sam."* Watch it call your tools, and hit your confirmation step.

> If Claude Desktop can't find `uv`, use its full path (`which uv` on macOS/Linux, `where uv` on Windows).

### 4. In Claude Code

```bash
workshop $ claude mcp add ridgeline-gym -- uv --directory "$PWD" run python -m gym_agent.mcp_server
```

### 5. Over HTTP (optional)

```bash
workshop $ uv run python -m gym_agent.mcp_server --http
```

It serves `http://127.0.0.1:8000/mcp`. Remote clients connect by URL. To deploy this for real you'd
add authentication. The SDK supports OAuth, and the server constructor takes `auth=` settings.

## What you should notice

- The model on the other side (Claude, in this case) is **not yours**. Your guardrails are the only thing that protects your systems, so they *must* live in the server, not in a prompt.
- Good tool descriptions matter even more over MCP: they're the only instructions the other agent gets.

## 💬 Debrief and reflection

Answer these with your pair before you move on. In a room, the instructor asks pairs for their
answers. On your own, write yours down.

1. What happened when the outside client tried to book?
2. Why did the confirmation step still hold, when the model calling it wasn't yours?
3. If you published your workflow's tools to other teams, what would you check first?

**Make it yours:** no new canvas row for this unit. Reread the **actions** row of your
[workflow canvas](../handouts/workflow-canvas.md): would you let another team's agent call those
tools as they stand?

```bash
repo $ uv run python scripts/progress.py done 6
```

## Ceiling: if you finish early

- Expose the handbook as an MCP **resource** (read-only content) instead of a tool. When is each one right?
- Point your *own* agent at the MCP server instead of calling `run_tool` directly: list the tools, convert them to OpenAI specs, and call them through `Client.call_tool`.

## Stuck?

**Common failures in this unit:**

- `test_mcp_server_lists_and_runs_tools` fails: the three functions must be decorated with `@mcp.tool()` and named exactly `check_schedule`, `search_handbook`, `book_class`.
- The Inspector shows only one tool: the other two aren't decorated, or the server crashed on import (run `workshop $ uv run python -c "import gym_agent.mcp_server"` to see the error).

`repo $ diff workshop/gym_agent/mcp_server.py solution/gym_agent/mcp_server.py` ·
[TROUBLESHOOTING.md](../docs/TROUBLESHOOTING.md#mcp)

**Out of time?** `repo $ uv run python scripts/catch_up.py 7` gives you working Unit 6 code, so you
start the last block with the room. Your own files are backed up first.

---

[Dashboard](../START_HERE.md) · **Next:** [Unit 07: Make it yours →](07-make-it-yours.md)
