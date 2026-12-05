"""The agent: a model + instructions + memory + tools, running in a loop, observed by traces.

    agent = GymAgent.from_env()           # sets up the OpenAI client, the prompt, and memory if ready
    call = agent.start_call("dana")       # one phone call = one Langfuse session
    print(call.send("Can my 8-year-old take the belay class on Saturday?").reply)
    call.end()                            # writes long-term memories about the caller

Who does what: chat.py is the terminal (it reads what you type and prints replies). This file is
the agent itself (it decides what to send to the model, and keeps the conversation).

Unit by unit, this file grows:
  Unit 1  one model call with a system prompt           -> Call._model_call, Call.send
  Unit 2  every turn traced in Langfuse                 -> Call.send (@observe + propagate_attributes)
  Unit 3  each model call linked to its prompt version  -> Call._model_call (prompts.py fetches it)
  Unit 4  handbook RAG + per-caller memories            -> Call._context
  Unit 5  tools in a think -> act -> observe loop       -> Call._model_call, Call.send

How the TODOs work: each piece of work is tagged TODO(unitN). Do only the current unit's TODOs and
leave the rest where they are: you'll come back to this file. A `raise NotImplementedError` marks
a function the app can't run without. Delete it once you've written the function. Code marked for
a later unit is there so the app runs; you can skip reading it until that unit.
"""

# Lets a type hint name a class defined further down this file (GymAgent's from_env returns a
# GymAgent, and GymAgent.start_call returns a Call, before Call exists). Hints only, no behavior.
from __future__ import annotations

import uuid  # random ids: each phone call gets a unique call_id
from dataclasses import dataclass, field  # @dataclass writes __init__ for you
from pathlib import Path  # file paths that work on macOS, Linux and Windows

# Langfuse is the tracing service from Unit 2. Imported here so the decorator and helpers exist
# from the start; they do nothing until Langfuse keys are in .env. (get_client here is Langfuse's
# client, not the OpenAI client from llm.py.)
from langfuse import get_client, observe, propagate_attributes

# A leading dot means "from this same package" (gym_agent): .config is gym_agent/config.py.
from .config import SETTINGS, Settings, langfuse_enabled  # model name and limits; is tracing on?
from .guardrails import as_tool_message  # Unit 5: turns a tool result into text for the model
from .gym import BookingStore, describe_caller  # the gym's bookings, and "who is calling?"
from .prompts import SystemPrompt, load_system_prompt  # the instructions (prompts/system_v3.md)
from .tools import CallContext, run_tool, tool_specs  # Unit 5: what the agent may do, and how

ALL_TOOLS = ["check_schedule", "book_class", "lookup_member", "send_text", "search_handbook", "transfer_to_staff"]
GIVE_UP = "Sorry, I'm having trouble with that one. Let me transfer you to someone at the front desk."


@dataclass  # writes __init__(reply, tool_calls=<a new empty list>, trace_id=None, prompt_version="")
class TurnResult:
    """What one turn of a call returns: the reply, and from Unit 5 the tools used to reach it."""

    reply: str  # what the agent says back to the caller
    # field(default_factory=list) gives every TurnResult its own new list (a plain `= []` would
    # be shared by all of them).
    tool_calls: list[dict] = field(default_factory=list)  # [{"name", "arguments", "result"}]
    trace_id: str | None = None  # Unit 2: the Langfuse trace of this turn, for /good and /bad
    prompt_version: str = ""  # which prompt produced the reply, e.g. "file:system_v3.md"


class GymAgent:
    """The agent: a model client, its instructions, and the memory and tools it may use.

    One agent serves many calls. Each call gets its own `Call`, with its own history.
    """

    def __init__(
        self,
        client,  # the OpenAI client from llm.py (the tests pass in a fake one)
        *,  # everything after the * must be passed by name: GymAgent(client, tools=[...])
        tools: list[str] | None = None,  # Unit 5: tool names the model may use (None = all)
        handbook=None,  # Unit 4: searches the gym handbook (None until it is ingested)
        caller_memory=None,  # Unit 4: remembers facts about each caller
        prompt: SystemPrompt | None = None,  # the instructions; None = load the default prompt
        prompt_label: str | None = None,  # Unit 3: which Langfuse prompt version to load
        bookings: BookingStore | None = None,  # Unit 5: where bookings are saved
        settings: Settings = SETTINGS,  # model name, step limit and so on, from .env
    ) -> None:
        self.client = client
        # `A if condition else B` picks one value; list(...) copies it, so removing a tool below
        # never changes ALL_TOOLS or the caller's list.
        self.tools = list(ALL_TOOLS if tools is None else tools)
        if handbook is None and "search_handbook" in self.tools:
            self.tools.remove("search_handbook")  # no handbook, no handbook tool
        self.handbook = handbook
        self.caller_memory = caller_memory
        self.prompt = prompt or load_system_prompt(label=prompt_label)  # `x or y`: y when x is None
        self.bookings = bookings if bookings is not None else BookingStore()
        self.settings = settings

    # @classmethod: called on the class itself, GymAgent.from_env(), not on an agent. `cls` is the
    # class, so `cls(...)` at the end builds and returns a new GymAgent.
    @classmethod
    def from_env(cls, *, prompt_label: str | None = None, prompt_file: Path | None = None,
                 bookings: BookingStore | None = None, tools: list[str] | None = None,
                 memory: bool = True) -> GymAgent:
        """Create a GymAgent, setting up the services it needs from your .env settings.

        .env holds keys and settings, not the agent: this function reads them to create the OpenAI
        client, load the system prompt, and connect long-term memory. Memory switches on by itself
        once the Pinecone index exists (after Unit 4's `ingest`).
        """
        # Imported here, not at the top, so that importing agent.py stays fast and works without
        # the OpenAI and Pinecone packages being set up (the offline tests rely on that).
        from .llm import get_client as get_llm  # renamed: get_client already means Langfuse's here
        from .memory import CallerMemory, Handbook, PineconeStore  # Unit 4

        client = get_llm()  # the OpenAI client; it reads OPENAI_API_KEY from .env
        handbook = caller_memory = None  # both start as None. Units 1 to 3: no long-term memory yet
        store = PineconeStore.try_connect() if memory else None  # None until Unit 4's index exists
        if store is not None:
            handbook, caller_memory = Handbook(client, store), CallerMemory(client, store)  # two at once
        prompt = load_system_prompt(label=prompt_label, prompt_file=prompt_file)  # see prompts.py
        return cls(client, tools=tools, handbook=handbook, caller_memory=caller_memory, prompt=prompt,
                   bookings=bookings)

    def start_call(self, caller_id: str) -> Call:
        """Answer the phone: a new call from `caller_id`, with an empty history."""
        return Call(self, caller_id)


class Call:
    """One phone call: the conversation history plus the tools' per-call state."""

    def __init__(self, agent: GymAgent, caller_id: str) -> None:
        self.agent = agent  # shared by every call: the client, prompt, memory and tools
        self.caller_id = caller_id  # who is calling, from caller ID (e.g. "dana")
        self.call_id = f"call-{uuid.uuid4().hex[:12]}"  # a unique id for this call
        self.history: list[dict] = []  # this call's messages so far; resent to the model every turn
        # Unit 5: per-call state the tools may touch (turn count, pending bookings). The model
        # never sees or sets this; the caller id comes from the phone system.
        self.ctx = CallContext(caller_id=caller_id, bookings=agent.bookings, handbook=agent.handbook)

    # ----------------------------------------------------------------- context: Unit 4
    def _context(self, user_text: str) -> str:
        """Build what goes on the model's desk this turn, besides its instructions.

        Returns one string, which `send` adds to the system message. Until Unit 4 it only says who
        is calling. Unit 4 adds what the agent remembers about the caller and the handbook sections
        that best match what they just said.
        """
        parts = [describe_caller(self.caller_id)]  # e.g. "The caller is Dana Ortiz (...), not a member."
        # TODO(unit4): add up to two more blocks to `parts`. Keep the caller line above.
        #   1. Memories: if self.agent.caller_memory is set, recall this caller's memories for
        #      user_text. If any come back, add a block that starts "What you remember about this
        #      caller", with one line per memory.
        #   2. Handbook: if self.agent.handbook is set, search it for user_text (k=3). Add a block
        #      that starts "Handbook context", with one "[<section>] <text>" line per hit.
        #   Either one is None until you've run `memory ingest`: then skip that block.
        return "\n\n".join(parts)

    # ----------------------------------------------------------------- model call: Unit 1, extended in Units 3 and 5
    def _model_call(self, messages: list[dict]):
        """Send the conversation to the model once, and return the model's reply.

        `messages` is the whole conversation, system message first. Returns the reply message
        (`response.choices[0].message`), not the whole response: `send` reads its `.content`, and
        from Unit 5 its `.tool_calls`.

        Unit 1 writes the call itself, the last step below. Units 3 and 5 each add one option to
        `kwargs` before it.
        """
        # The arguments for the API call, as a dict, so later units can add options to it.
        kwargs = {"model": self.agent.settings.model, "messages": messages}  # which model; the conversation
        # TODO(unit5): offer the tools. Build them with tool_specs(self.agent.tools), and add them as
        #   kwargs["tools"] only if the list isn't empty.
        # TODO(unit3): link the call to the prompt version that produced it. When langfuse_enabled()
        #   and self.agent.prompt.langfuse_prompt is not None, set kwargs["langfuse_prompt"] to it.
        # TODO(unit1): call self.agent.client.chat.completions.create(**kwargs) and return the first
        #   choice's message. Then delete the `raise` line below.
        #   (`**kwargs` unpacks the dict into named arguments: create(model=..., messages=...).)
        raise NotImplementedError("Unit 1: write Call._model_call (units/01-first-agent.md)")

    # ----------------------------------------------------------------- one turn: Unit 1, extended in Units 2 and 5
    # TODO(unit2): decorate send with @observe(name="phone-turn", as_type="agent"), so that each turn,
    #   and every model call, retrieval and tool call inside it, becomes one trace.
    def send(self, user_text: str) -> TurnResult:
        """Handle one turn of the call: the caller says `user_text`, and the agent replies.

        Adds the caller's message to `self.history`, builds this turn's system message, asks the
        model, adds its reply to the history and returns it.

        Unit 1 writes the turn with a single model call. Unit 2 wraps it in a trace. Unit 5 replaces
        the single call with a loop, so the model can use tools before it answers.
        """
        # TODO(unit2): put everything below inside
        #   with propagate_attributes(session_id=self.call_id, user_id=self.caller_id,
        #                             tags=["ridgeline-agent"],
        #                             metadata={"prompt_version": self.agent.prompt.version}):
        #   and pass trace_id=get_client().get_current_trace_id() to the TurnResult you return.
        #   (In this file, get_client is Langfuse's, imported at the top, not the OpenAI client.)
        self.ctx.turn += 1  # keep this line: Unit 5's booking guardrail counts the caller's turns
        # TODO(unit1): write the turn, then delete the `raise` line at the end of this method.
        #   1. Append the caller's message to self.history as {"role": "user", "content": ...}.
        #   2. Build the system message: the prompt text (self.agent.prompt.text), a blank line,
        #      then self._context(user_text). Don't add it to the history: it changes every turn.
        #   3. msg = self._model_call([system, *self.history])
        #   4. Append the reply to self.history as an "assistant" message.
        #   5. Return TurnResult(reply=msg.content, prompt_version=self.agent.prompt.version).
        # TODO(unit5): replace steps 3 to 5 with the agent loop, at most self.agent.settings.max_steps
        #   model calls. Start from result = TurnResult(reply=GIVE_UP, ...). If a reply has no
        #   tool_calls, it is the answer: stop. Otherwise add the assistant's tool calls to the
        #   history, run each one with run_tool(...), and add each result as a "tool" message.
        #   units/05-tools.md has the details. Keep steps 1 and 2.
        raise NotImplementedError("Unit 1: write Call.send (units/01-first-agent.md)")

    # ----------------------------------------------------------------- after the call: Unit 4 (written for you; skip until then)
    def end(self) -> list[str]:
        """After the call: extract durable facts about the caller and store them (Unit 4)."""
        if self.agent.caller_memory is None:
            return []  # no memory, nothing to write (and no empty trace)
        return self._write_memories()

    # @observe is a decorator: it wraps the method so each run is recorded (Unit 2 explains them).
    @observe(name="end-call")  # Unit 2: writing memories shows up as its own trace
    def _write_memories(self) -> list[str]:
        with propagate_attributes(session_id=self.call_id, user_id=self.caller_id):  # same session as the call
            facts = self.agent.caller_memory.extract_facts(self.history)  # a model picks out durable facts
            self.agent.caller_memory.remember(self.caller_id, facts)  # saved under this caller's id only
            return facts
