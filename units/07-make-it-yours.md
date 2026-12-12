# Unit 07 — Make it yours: from the gym to your own work

[Dashboard](../START_HERE.md) · Previous: [Unit 06: MCP](06-mcp.md)

> ⏱ **About 40 minutes on your own, plus an hour in the following week:** 8 min reading, 30 min on your canvas · 💲 cents · 🔑 Needs: all keys
> **In a room (last block):** 25 min on your canvas, then 15 min of demos and the exit ticket.

> 🎬 **Optional:** [Episode 6: MCP: One Plug for Every AI Tool](https://youtu.be/EXZszWHVfP4) (2:22) closes the course and leads into this unit.

## 🎯 Learning objectives

By the end of this unit you can:

- 🎯 **Map** a workflow of your own onto the pattern you built: knowledge, actions, confirmation, tests.
- 🎯 **Adapt** what you built to a changed requirement, and **find** the layer that has to change.
- 🎯 **Decide** what you would not automate, and **explain** why.
- 🎯 **Name** who owns the next step, and what number will show it is working.

## ✅ Checkpoint

There are no tests for this unit: it's about your work, not Ridgeline's. There is an outcome, and a
page to put it on.

| | You're there when |
|---|---|
| **Floor** (every pair, before the demos) | Every row of your [workflow canvas](../handouts/workflow-canvas.md) is filled in, and the last row has a person's name and a date |
| **Target** (most pairs) | Another pair has read your canvas and asked one question you couldn't answer. You wrote the question down |
| **Ceiling** (if you finish early) | [The changed-requirement check](#an-independent-changed-requirement-check), or [one improvement, the right way](#after-the-day-one-improvement-the-right-way), started on your Ridgeline agent |

## Concept overview

### Put the whole agent together

An agent combines a model with instructions, appropriate knowledge, tool access, state, and an
execution loop. Observability and evaluations let you investigate what happened and compare
changes.

```mermaid
flowchart TD
  Goal["Real user goal"] --> Context["Instructions + retrieved context"]
  Context --> Model["Model"]
  Model --> Guard["Guarded tool execution"]
  Guard --> Result["Observable result"]
  Result --> Model
  Model --> Reply["Answer or finished task"]
  Model -.-> Trace["Traces and evaluations"]
  Guard -.-> Trace
  Trace --> Improve["Diagnose → change → test again"]
```

When something breaks, **find the responsible layer**, change it, and measure again. A more
enthusiastic prompt cannot supply missing company data; a better retriever cannot replace
permission checks for risky actions.

The gym assistant remains a **teaching prototype**, not a production telephone service. Real
deployment would need authentication, operational monitoring, rate limits, data-handling policies,
broader evaluations, and protection against duplicate actions (see
[the production checklist](#the-production-checklist)).

## Where this unit fits

Every part is built. This is the system you can now explain, measure and change, one layer at a time.

<!-- architecture:start unit=7 -->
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
  mcp["<b>✓ built</b><br/>mcp_server.py<br/>the same tools for<br/>other AI apps"]:::built
  apps["<b>✓ built</b><br/>Other AI apps<br/>Claude, MCP Inspector"]:::built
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

## 🛠 Part 1: check what you built

```bash
repo $ uv run pytest
workshop $ uv run python -m gym_agent.doctor
```

`uv run pytest` runs every unit's tests on **your** code, and refreshes your
[dashboard](../START_HERE.md). Then read your scoreboard from
[Unit 3](03-evals.md#step-10-write-down-your-baseline) from top to bottom. It should tell a clear
story:

| Run | What changed | What it fixed |
|---|---|---|
| v1, bare model | careful but wordy instructions | (baseline) |
| v2 prompt | "be brief" | nothing: a **regression** the experiment caught |
| v3 prompt | brief *and* keeps the rules | wordiness, without losing honesty or safety |
| + memory | handbook RAG, caller memories | **knowledge** |
| + tools | schedule, booking, transfer + guardrails | **action** |
| + evals and traces | throughout | **quality**: you can *prove* each step helped |

Those are the three gaps from Unit 1, closed one at a time, with numbers.

## 🛠 Part 2: your workflow

Open your [workflow canvas](../handouts/workflow-canvas.md). You filled in a row after each unit, so
most of it is drafted. Finish it:

| Row | The question to settle now |
|---|---|
| The workflow and its trigger | Is it one workflow, or three? Pick the smallest one that would still be worth having. Who needs help, and what observable result counts as success? |
| A good outcome | Could two people disagree about whether an answer was good? If so, tighten it |
| Five test cases | Is there one where the right answer is "I don't know", and one hostile one? |
| Knowledge it needs | What documents or records? Who keeps them current? Is that data green, yellow or red under [the data rule](../handouts/workflow-canvas.md#the-data-rule)? |
| Actions it takes | Which action would you least want to see happen by mistake? That one needs confirmation in code |
| What we will not automate | If this row is empty, look harder |
| **Owner and next step** | A name, a first safe pilot, a date, and the number that tells you it is working |

The last row is the one that matters. A plan with no owner is a demo.

Then swap canvases with another pair. Read theirs, and ask the one question it doesn't answer.

## An independent changed-requirement check

Guided completion can mean you followed the instructions correctly. To test transfer, give
yourself an unfamiliar condition before looking at any solution:

> New Ridgeline requirement: if the handbook doesn't state who may sign a particular type of
> waiver, the agent must say it cannot verify that permission and offer escalation. It must not
> invent an exception.

Without copying an existing example, write two ordinary and one tricky caller scenario with
expected behaviors. Decide whether handbook data, a prompt, tool logic, or a test case needs to
change. Make a **small change**, then run the affected tests or experiment and inspect a trace.
Describe what passed, what failed, and what the small test set cannot prove.

The goal isn't another elaborate feature. It's evidence you can **adapt what you built**.

## Part 3: demos and the exit ticket

In a room, three pairs demo, two minutes each:

1. The phone call from Unit 1, answered and booked.
2. Your scoreboard.
3. One failing case you would fix next, and **which layer it lives in**: the prompt, the knowledge, a tool, or the model. A layer, not a prompt tweak.

Then everyone fills in the [exit ticket](../handouts/exit-ticket.md) and hands it in with the pair's
canvas.

On your own: record a 60-second version of that demo for a colleague, and answer the exit ticket's
four questions in writing.

## 💬 Debrief and reflection

1. Which of the course's failures taught you the most?
2. Why did the numbers move when you added memory and tools, and not when you rewrote the prompt?
3. What is the first thing you will do differently on Monday?
4. **The 30-day question:** what did someone actually use? What changed in their workflow? If the experiment stalled, what blocked it? An impressive demo is not the same as improved work.

Write your answers down, on the back of your canvas or wherever you keep notes:

- A failure that taught me something:
- A test I would add before using an agent with real customers:
- My workplace use case:
- Owner, first safe experiment, and date:

When your canvas has an owner and a date, mark the course done:

```bash
repo $ uv run python scripts/progress.py done 7
```

## After the day: one improvement, the right way

This is the loop real teams run. Do it once on your Ridgeline agent in the week after the
workshop, while it is fresh. It takes about an hour.

Pick a failing case in your last run (there's usually one). Then:

1. **Read its trace.** Which step went wrong: retrieval, the prompt, a tool, or the model?
2. **Fix the right layer.** A retrieval miss isn't fixed by prompt wording. A missing rule isn't fixed by more context.
3. **If it's the prompt:** write `prompts/system_v4.md`, then `prompts push ... --label staging`.
4. **Run the experiment on staging**, then compare with production. Did your fix break anything else?
5. **Promote** only if it wins: `workshop $ uv run python -m gym_agent.prompts promote <version>`.

```bash
workshop $ uv run python -m gym_agent.evals.upload_dataset
workshop $ uv run python -m gym_agent.evals.run_experiment --label staging --name "v4 candidate"
```

(The first line is only needed if you added cases in the red-team round.) Then do the first step on
your canvas. To try the pattern on your own workflow, swap Ridgeline for something you know: change
`data/`, rewrite the test cases, and the rest of the code stays the same.

## The production checklist

What this workshop covered, and what you'd add before real customers call:

| Area | In this repo | Before production |
|---|---|---|
| Observability | Every turn, retrieval and tool call traced; sessions; user feedback scores | Alerts on error rate, latency and cost; PII masking in traces (Langfuse supports masking functions) |
| Evals | 19 cases, code checks, a calibrated judge, experiments | Hundreds of cases grown from production traces; run in CI on every prompt or code change; online evaluators scoring live traffic |
| Prompts | Versioned, labelled, fetched at runtime with a fallback | Review process for promotions; rollback runbook (it's one `promote` command) |
| Memory | Handbook RAG; per-caller memories with a filter | Re-ingest when the handbook changes; retention and deletion policy for memories; access logs |
| Tools | Allow-list, Pydantic validation, least privilege, two-step confirmation, step limit | Rate limits; idempotency keys on writes; audit log; human approval for high-risk actions |
| Security | Tool results as data; no high-risk tools exposed | Red-team test set for prompt injection; auth on the MCP server; secrets in a vault, not `.env` |

## What happens next

- **Tomorrow:** a recap, with a photo of your canvas.
- **Week one:** an office hour. Bring a trace of something that went wrong.
- **Day 30:** one email asking what happened to the plan on your canvas. An honest "it stalled, and here is where" is a useful answer.

You didn't just call an LLM. You built an agent, measured it, tried to break it, and you know what
you would do next with your own.

---

[Dashboard](../START_HERE.md) · [Back to the start](../START_HERE.md)
