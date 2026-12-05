"""Talk to the agent in your terminal, as if you were phoning the gym.

    uv run python -m gym_agent.chat                 # call as Dana (a parent, not a member)
    uv run python -m gym_agent.chat --caller priya  # call as a family member
    uv run python -m gym_agent.chat --prompt-label staging
    uv run python -m gym_agent.chat --prompt-file ../prompts/system_v1.md
    uv run python -m gym_agent.chat --no-tools --no-memory   # the agent as it was in Unit 1
    uv run python -m gym_agent.chat -m "Hi" -m "Book it"     # send these messages, then hang up

While chatting:
    /good, /bad <why>   score the last turn in Langfuse (this is how real traces become test cases)
    /trace              print the Langfuse link for the last turn
    /end                hang up (writes long-term memories), then exit
"""

from __future__ import annotations  # the same first line in every file here (agent.py explains it)

import argparse  # reads the --caller, --prompt-file ... options you type after the command
from pathlib import Path  # file paths that work on every OS

from langfuse import get_client  # Unit 2: Langfuse's client, for /good, /bad and /trace
from rich.console import Console  # coloured terminal output
from rich.panel import Panel  # the boxed banner at the top of the chat

# A leading dot means "from this same package": .agent is gym_agent/agent.py.
from .agent import GymAgent  # the agent itself: everything below just talks to it
from .config import langfuse_enabled  # is tracing on? (are Langfuse keys in .env?)
from .gym import load_callers  # the fictional callers you can phone as (data/callers.json)
from .tools import tool_specs  # Unit 5: which tools the model is offered, for the banner

console = Console()  # print through this instead of print() to get colours


def main() -> None:
    """The entry point: `uv run python -m gym_agent.chat`, run from the workshop/ folder.

    Builds the agent, starts one phone call, then loops: read a line, send it, print the reply.
    """
    # 1. Read the command-line options.
    p = argparse.ArgumentParser(prog="python -m gym_agent.chat")
    p.add_argument("--caller", default="dana", choices=sorted(load_callers()))
    p.add_argument("--prompt-label", default=None, help="Langfuse prompt label (default: production)")
    p.add_argument("--prompt-file", type=Path, default=None, help="use a local prompt file instead of Langfuse")
    p.add_argument("--no-tools", action="store_true", help="talk to the agent without tools (like Units 1-4)")
    p.add_argument("--no-memory", action="store_true", help="don't use Pinecone even if the index exists (like Units 1-3)")
    p.add_argument("--message", "-m", action="append", help="send these messages and exit (non-interactive)")
    args = p.parse_args()

    # 2. Build the agent from .env (OpenAI client, prompt, memory), then answer the phone.
    agent = GymAgent.from_env(prompt_label=args.prompt_label, prompt_file=args.prompt_file,
                              tools=[] if args.no_tools else None, memory=not args.no_memory)
    call = agent.start_call(args.caller)  # a Call: this conversation's history lives in it
    lf = get_client()  # Langfuse; harmless when tracing is off
    # Only the tools the model is actually offered (none until Unit 5 writes tool_specs).
    # A list comprehension: one name for each spec, the same as a for loop that appends.
    offered = [spec["function"]["name"] for spec in tool_specs(agent.tools)]
    console.print(Panel.fit(
        f"[bold]Ridgeline Climbing Gym[/] phone line  |  caller: [cyan]{args.caller}[/]  |  "
        f"prompt: {agent.prompt.version}  |  tools: {', '.join(offered) or 'none'}  |  "
        f"memory: {'on' if agent.handbook else 'off'}  |  tracing: {'on' if langfuse_enabled() else 'off'}",
        title="gym_agent.chat"))

    # 3. The conversation loop: one pass per line you type.
    last = None  # the last TurnResult, so /good, /bad and /trace know which turn you mean
    queue = list(args.message or [])  # messages given with -m, sent without waiting for typing
    while True:
        # The next message: the next -m message if any are left; if you used -m and they've all
        # been sent, None (hang up); otherwise wait for you to type a line.
        if queue:
            text = queue.pop(0)
        elif args.message:
            text = None
        else:
            text = console.input("[bold blue]caller>[/] ").strip()
        if text is None or text in ("/end", "/quit", "/exit"):
            break
        if not text:
            continue
        if text.startswith(("/good", "/bad")):  # a tuple: true if it starts with either
            if last and last.trace_id and langfuse_enabled():
                good = text.startswith("/good")
                comment = text.partition(" ")[2] or None  # the words after "/bad", or None if none
                lf.create_score(trace_id=last.trace_id, name="user_feedback", value=1 if good else 0,
                                data_type="BOOLEAN", comment=comment)
                console.print(f"[dim]scored the last turn {'good' if good else 'bad'} in Langfuse[/]")
            else:
                console.print("[dim]nothing to score (is Langfuse set up? see Unit 2)[/]")
            continue
        if text == "/trace":
            url = lf.get_trace_url(trace_id=last.trace_id) if last and last.trace_id else None
            console.print(url or "[dim]no trace yet (is Langfuse set up? see Unit 2)[/]")
            continue

        if args.message:
            console.print(f"[bold blue]caller>[/] {text}")
        last = call.send(text)  # one turn: agent.py's Call.send asks the model and returns its reply
        for tc in last.tool_calls:
            console.print(f"  [orange3]tool[/] {tc['name']}({tc['arguments']}) -> {str(tc['result'])[:140]}")
        console.print(f"[bold magenta]agent>[/] {last.reply}\n")

    # 4. Hang up. From Unit 4 this saves what the agent learned about the caller.
    facts = call.end()
    if facts:
        console.print("[teal]remembered:[/] " + "; ".join(facts))
    lf.flush()  # send any buffered traces before the process exits
    console.print(f"[dim]call {call.call_id} ended.[/]")


if __name__ == "__main__":
    main()
