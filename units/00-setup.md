# Unit 00 — Setup

[Dashboard](../START_HERE.md) · Next: [Unit 01: Your first agent →](01-first-agent.md)

> ⏱ **About 20 minutes** · 💲 Free, except OpenAI usage (well under $2 for the whole workshop) · 🔑 Needs: an OpenAI account
> **In a room:** this is the pre-work. Do it before the day, not on it. A laptop that is ready at 9:00 is worth ten minutes of building. If a step fails, send the instructor what you see.

> 🎬 **Watch first (optional):** [Episode 1: What Makes an AI Agent?](https://youtu.be/lHHGY8NDNT0) (8:13). It sets up the course, then sends you here and on to Unit 01.

## 🎯 Learning objectives

By the end of this unit you can:

- 🎯 **Install** the workshop's exact Python environment with one command, `uv sync`.
- 🎯 **Configure** your API keys in a `.env` file that never leaves your computer.
- 🎯 **Run** the doctor and the offline tests, and **tell apart** "my setup works" from "I've finished a unit".

## ✅ Checkpoint

| | You're there when |
|---|---|
| **Floor** | `uv run python -m gym_agent.doctor` prints PASS for Python and OpenAI. Langfuse and Pinecone may say SKIP for now |
| **Target** | All three services you've configured say PASS, and `uv run python scripts/progress.py` ticks Unit 00 on your dashboard |
| **Ceiling** | Your editor is set up with the project's Python (see [Editor tips](#optional-editor-tips)) |

## Two folders you'll work from

Every command in this course says **where** to run it, with a prompt in front:

| Prompt | Folder | What runs there |
|---|---|---|
| `repo $` | the **repository root**, `LLM-Agents-Workshop/`, the folder you cloned | `uv sync`, the tests (`uv run pytest ...`), `scripts/progress.py`, `scripts/catch_up.py` |
| `workshop $` | **`LLM-Agents-Workshop/workshop/`**, one level down | the app: `uv run python -m gym_agent.chat`, `.doctor`, `.memory`, `.evals...` |

Type only what comes after the `$`. To switch, `cd workshop` goes down and `cd ..` comes back up.
The app commands use `python -m gym_agent...`, which only finds the `gym_agent` package from inside
`workshop/`: run one from the root and you get `No module named gym_agent`.

What you'll set up:

| | What | Why | Plan |
|---|---|---|---|
| 1 | **uv** | installs Python and the exact library versions this repo was tested with | free, open source |
| 2 | **OpenAI API key** | the model that talks, the judge that grades, the embeddings for memory | pay as you go |
| 3 | **Langfuse** | traces, prompt versions, datasets, experiments (Units 2 to 7) | free *Hobby* plan |
| 4 | **Pinecone** | the vector database for long-term memory (Units 4 to 7) | free *Starter* plan |

> You don't need everything on day one. Unit 1 needs only OpenAI. You can add the Langfuse keys
> before Unit 2 and the Pinecone key before Unit 4. The doctor shows SKIP for anything not set yet.

## Step 1: Install uv and get the code

[uv](https://docs.astral.sh/uv/) is a fast Python package and project manager. One tool replaces
`pyenv`, `venv` and `pip`, and it reads the repo's `uv.lock`, so you get exactly the versions the
workshop was tested with.

<img src="../docs/img/uv-install.png" alt="The uv installation page, showing the one-line installers" width="640">

**macOS / Linux**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows (PowerShell)**

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Open a **new** terminal (so it finds `uv`), go to the folder where you keep projects, then copy
these one at a time:

```bash
uv --version
git clone https://github.com/jasonsheinkopf/LLM-Agents-Workshop.git
cd LLM-Agents-Workshop
```

You're now at the **repository root** (`repo $`). Install everything and create your `.env`:

```bash
uv sync
cp .env.example .env
```

On Windows PowerShell, the second line is `Copy-Item .env.example .env`.

**What success looks like:** `uv --version` prints a version (any recent one is fine). `uv sync`
lists the packages it installed, ends without an error, and creates a `.venv/` folder. It downloads Python
3.12 by itself if you don't have a suitable version. You never need to "activate" the environment:
`uv run <command>` always uses it.

<details>
<summary>Prefer pip?</summary>

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install openai "langfuse>=5,<6" pinecone "mcp>=2.3,<3" pydantic python-dotenv rich pytest ruff
```

Then drop the `uv run` prefix from every command in the workshop.
</details>

## Step 2: OpenAI API key

1. Sign in at **[platform.openai.com](https://platform.openai.com)**.
2. Add a payment method under **Settings → Billing**. API usage is billed separately from a ChatGPT subscription.
3. **Recommended:** set a monthly budget under **Settings → Limits**, for example $5. The workshop uses far less.
4. Go to **[API keys](https://platform.openai.com/api-keys)**, then **Create new secret key**. Give it a name such as `llm-agents-workshop`.
   <img src="../docs/img/openai-api-keys.png" alt="Illustration of the API keys page and the one-time 'save your key' dialog" width="640">

   *Illustration: the real page is laid out differently, but the steps are the same.*

5. Open `.env` (at the repository root) in your editor and paste the key (it starts with `sk-`):

```bash
OPENAI_API_KEY=sk-...
```

The key is shown only once. If you lose it, delete it and make a new one. `.env` is git-ignored:
never commit it, paste it into chat, or put real keys anywhere else.

**Models used** (change them in `.env` if you like):

| Setting | Default | Used for |
|---|---|---|
| `AGENT_MODEL` | `gpt-5-mini` | the phone agent |
| `JUDGE_MODEL` | `gpt-5-mini` | the LLM-as-a-judge in Unit 3 |
| `EMBEDDING_MODEL` | `text-embedding-3-small` (1536 dims) | turning text into vectors in Unit 4 |

> If your account can't use a default model, set `AGENT_MODEL` and `JUDGE_MODEL` to a model listed
> on your [Limits page](https://platform.openai.com/settings/organization/limits). The doctor tells
> you if the call fails.

## Step 3: Langfuse (needed from Unit 2)

[Langfuse](https://langfuse.com) is an open-source LLM engineering platform: tracing, prompt
management, datasets and evals. This workshop uses **Langfuse Cloud**, which is free for this amount
of usage. You can also [self-host it](https://langfuse.com/self-hosting) with Docker; the code doesn't change.

1. Sign up at **[cloud.langfuse.com](https://cloud.langfuse.com)** (EU region) or
   **[us.cloud.langfuse.com](https://us.cloud.langfuse.com)** (US region). Pick one and remember which.
   <img src="../docs/img/langfuse-signup.png" alt="Langfuse sign-up page with the Data Region picker at the top" width="560">

2. Create an **organization**, then a **project**, for example `llm-agents-workshop`.
3. In the project, open **Settings → API Keys → Create new API keys**.
   <img src="../docs/img/langfuse-api-keys.png" alt="Langfuse project settings: API Keys, with the Create API key dialog open" width="640">

4. Copy all three values into `.env`:

```bash
LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_SECRET_KEY=sk-lf-...
LANGFUSE_BASE_URL=https://cloud.langfuse.com
```

Use `https://us.cloud.langfuse.com` for the last line if you signed up in the US region.

> **The #1 setup bug:** the keys are valid but `LANGFUSE_BASE_URL` points at the other region. The
> doctor catches this.

## Step 4: Pinecone (needed from Unit 4)

[Pinecone](https://www.pinecone.io) is a managed vector database. You'll store the gym handbook's
embeddings there, along with each caller's memories.

1. Sign up at **[app.pinecone.io](https://app.pinecone.io)**. The free **Starter** plan is enough.
   <img src="../docs/img/pinecone-signup.png" alt="Pinecone sign-up and log-in page" width="360">

2. Open **API Keys** in the left sidebar. Copy the default key, or create one.
   <img src="../docs/img/pinecone-api-keys.png" alt="Illustration of a vector database console's API keys page" width="640">

   *Illustration: the real console is laid out differently.*

3. Add it to `.env`:

```bash
PINECONE_API_KEY=pcsk_...
```

You don't create the index by hand. Unit 4's `ingest` command creates a serverless index called
`ridgeline-agent` (1536 dimensions, cosine, `aws` / `us-east-1`, which the free plan supports).

## Step 5: Check your setup

There are three different checks. They answer different questions, so it helps to know which is which:

| Check | Where | Question it answers | Costs |
|---|---|---|---|
| **The doctor** | `workshop $` | Do my keys work against the real services? | a fraction of a cent |
| **The reference tests** | `repo $` | Does the finished agent (`solution/`) run on my computer? | free, offline |
| **Your unit tests** | `repo $` | Have I written the code for a unit? | free, offline |

### The doctor

```bash
cd workshop
uv run python -m gym_agent.doctor
```

You're now in `workshop/` (`workshop $`). You want something like:

```
Workshop doctor  (reading /…/LLM-Agents-Workshop/.env)

PASS  Python 3.12.x
PASS  OpenAI: gpt-5-mini replied 'ok'; text-embedding-3-small -> 1536 dims
PASS  Langfuse: authenticated with https://cloud.langfuse.com
PASS  Pinecone: key works; index 'ridgeline-agent' not created yet (Unit 4 creates it)

All set.
```

SKIP for Langfuse or Pinecone is fine until the unit that needs them. A FAIL line prints the real
error message. The common ones are in [TROUBLESHOOTING.md](../docs/TROUBLESHOOTING.md), and the
what-ifs in [FAQ.md](../docs/FAQ.md). The doctor also notes its result in `.runtime/doctor.json`
(PASS or FAIL per service, no keys) so your dashboard can tick off setup.

### The offline tests

Go back up to the repository root:

```bash
cd ..
uv run pytest --impl solution
```

**Success:** every test passes (a line of green dots, then `45 passed, 2 skipped`, with no `failed`; the two skipped are checks for the course maintainers). This runs the finished
agent in `solution/`, with a fake model: it proves your Python environment works. It is **not** your
progress, and it never ticks a unit.

Now run your own code's tests for Unit 1:

```bash
uv run pytest tests/test_unit01_agent.py
```

**Success, for now, is red:** `5 failed`, each with `NotImplementedError: Unit 1: write ...`. That
is Unit 1's job. When you've written the code, the same command turns green, and that is what
ticks Unit 1 on your dashboard.

### Your dashboard

```bash
uv run python scripts/progress.py
```

It checks your setup and runs every unit's tests on **your** code, then updates the table in
[START_HERE.md](../START_HERE.md). Unit 00 is ticked when the doctor has passed OpenAI and the starter
code imports. Running a unit's tests (as above) updates the dashboard too.

## Optional: editor tips

You **don't** need any of this to do the course: `uv run` always finds the right Python. Telling
your editor about the project's Python (`.venv/`) gives you three things: autocomplete for the
libraries (`openai`, `langfuse`, `pydantic`...), import checking without red squiggles, and the
debugger.

- Open the **repository root** in your editor (VS Code, Cursor, PyCharm), not `workshop/`.
- Keep two panes: the unit page on one side, the code file it links to on the other.

**VS Code on macOS:**

1. Press **Command+Shift+P** and run **Python: Select Interpreter**.
2. Choose the entry whose path ends in `.venv/bin/python` (often marked *Recommended*).
3. Not in the list? Choose **Enter interpreter path…**, then **Find…**. In the file dialog, press
   **Command+Shift+Period** to show hidden folders, open `.venv/bin/` inside the repository and
   select `python`.
4. Don't choose **Create Virtual Environment**: `uv sync` already made one.

**VS Code on Windows:** the same, with **Ctrl+Shift+P**, and the file is `.venv\Scripts\python.exe`.
Hidden folders show in the dialog already.

You need the Python extension (ms-python.python) for the **Python:** commands.

## 💬 Reflection

1. Which keys do you have now, and which unit first needs each of the others?
2. In your own words: what's the difference between the doctor passing, `--impl solution` passing, and your unit tests passing?

There's nothing to mark for this unit: it's ticked automatically when the doctor passes.

---

[Dashboard](../START_HERE.md) · **Next:** [Unit 01: Your first agent →](01-first-agent.md)
