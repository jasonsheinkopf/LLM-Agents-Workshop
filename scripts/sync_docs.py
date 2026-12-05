"""Maintainer tool: keep the unit pages in step with the code, and check every link.

    repo $ uv run python scripts/sync_docs.py          # rewrite diagrams and code line numbers
    repo $ uv run python scripts/sync_docs.py --check  # change nothing; exit 1 if anything is stale

It does three things:

1. Architecture map. Every unit page has the same diagram of the whole system between
   `<!-- architecture:start unit=N -->` and `<!-- architecture:end -->`. This script draws it, with
   the parts built in earlier units, the part this unit adds, and the parts still to come.
2. Code links. A link like [`Call.send`](../workshop/gym_agent/agent.py#L180) points at the line
   where that function is defined. The script finds the definition and fixes the number, so the
   links survive edits to the code.
3. Link check (--check). Every relative link in every Markdown file must point at a file that
   exists, and every #anchor at a heading that exists.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

# ------------------------------------------------------------------ 1. the architecture map
# (node id, label, the unit that builds it). Labels name the file, so the map doubles as a guide
# to the code.
NODES = [
    ("caller", "You, the caller<br/>(terminal chat)", 1),
    ("chat", "chat.py<br/>reads what you type,<br/>prints the reply", 1),
    ("agent", "agent.py<br/>GymAgent + Call:<br/>one turn of the call", 1),
    ("prompt", "prompts.py<br/>+ prompts/system_v3.md<br/>the instructions", 1),
    ("gym", "gym.py<br/>who is calling", 1),
    ("llm", "llm.py → OpenAI model<br/>messages in,<br/>one message out", 1),
    ("traces", "Langfuse traces<br/>every turn recorded", 2),
    ("evals", "Langfuse prompts + evals<br/>versions, test set,<br/>experiments", 3),
    ("memory", "memory.py → Pinecone<br/>handbook + caller<br/>memories", 4),
    ("tools", "tools.py + guardrails.py<br/>schedule, booking, text<br/>checked in code", 5),
    ("mcp", "mcp_server.py<br/>the same tools for<br/>other AI apps", 6),
    ("apps", "Other AI apps<br/>Claude, MCP Inspector", 6),
]
# (from, to, label, observation?) Solid arrows are what runs; dotted arrows observe or measure it.
EDGES = [
    ("caller", "chat", "", False),
    ("chat", "agent", "send(text)", False),
    ("prompt", "agent", "", False),
    ("gym", "agent", "", False),
    ("agent", "llm", "", False),
    ("agent", "memory", "", False),
    ("agent", "tools", "", False),
    ("apps", "mcp", "", False),
    ("mcp", "tools", "", False),
    ("agent", "traces", "observed by", True),
    ("evals", "agent", "runs and grades", True),
    ("evals", "prompt", "versions", True),
]
UNIT_NAMES = {0: "Setup", 1: "Your first agent", 2: "Traces", 3: "Evals", 4: "Memory", 5: "Tools",
              6: "MCP", 7: "Make it yours"}


def architecture(unit: int) -> str:
    """The Mermaid map for `unit`: built parts solid, this unit's parts thick, later parts dashed."""
    lines = ["```mermaid", "flowchart LR"]
    for node, label, built_in in NODES:
        if built_in < unit or unit == 7:
            state, tag = "built", "✓ built"
        elif built_in == unit:
            state, tag = "now", "▶ THIS UNIT"
        else:
            state, tag = "later", f"later: Unit {built_in}"
        lines.append(f'  {node}["<b>{tag}</b><br/>{label}"]:::{state}')
    for a, b, label, observes in EDGES:
        arrow = "-.->" if observes else "-->"
        if label:
            arrow = f'-. "{label}" .->' if observes else f'-- "{label}" -->'
        lines.append(f"  {a} {arrow} {b}")
    lines += [
        "  classDef built fill:#e8f5e9,stroke:#2e7d32,stroke-width:1px,color:#1b1b1b",
        "  classDef now fill:#fff3cd,stroke:#b8860b,stroke-width:4px,color:#1b1b1b",
        "  classDef later fill:#f5f5f5,stroke:#9e9e9e,stroke-width:1px,stroke-dasharray:5 5,color:#6b6b6b",
        "```",
        "",
        "**How to read the map:** **▶ THIS UNIT** (thick border) is what you work on now. **✓ built** "
        "(thin solid border) is finished in an earlier unit. **later** (dashed border, grey text) is "
        "shown so you can see where you're heading, and you can ignore it for now. Solid arrows are "
        "what runs when a caller speaks; dotted arrows watch or measure it without changing the reply.",
    ]
    return "\n".join(lines)


def sync_diagrams(text: str) -> str:
    pattern = re.compile(r"(<!-- architecture:start unit=(\d+) -->\n)(?:.*?\n)?(<!-- architecture:end -->)", re.S)
    return pattern.sub(lambda m: m.group(1) + architecture(int(m.group(2))) + "\n" + m.group(3), text)


# ------------------------------------------------------------------ 2. code line numbers
CODE_LINK = re.compile(r"\[`([A-Za-z_][\w.]*)(?:\(\))?`\]\(([^)#\s]+\.py)#L(\d+)\)")


def definition_line(path: Path, name: str) -> int | None:
    """The 1-based line where `name` (func, Class, Class.method or CONSTANT) is defined in `path`."""
    lines = path.read_text().splitlines()
    *outer, last = name.split(".")
    start, indent = 0, ""
    if outer:
        for i, line in enumerate(lines):
            if re.match(rf"class {re.escape(outer[0])}\b", line):
                start, indent = i, "    "
                break
        else:
            return None
    for i in range(start, len(lines)):
        if re.match(rf"{indent}(async def|def|class) {re.escape(last)}\b", lines[i]) or (
                not outer and re.match(rf"{re.escape(last)}\s*(:|=)", lines[i])):
            return i + 1
    return None


def sync_code_links(md: Path, text: str, problems: list[str]) -> str:
    def fix(m: re.Match) -> str:
        name, rel = m.group(1), m.group(2)
        target = (md.parent / rel).resolve()
        line = definition_line(target, name) if target.exists() else None
        if line is None:
            problems.append(f"{md.relative_to(REPO)}: can't find `{name}` in {rel}")
            return m.group(0)
        return m.group(0).replace(f"#L{m.group(3)})", f"#L{line})")
    return CODE_LINK.sub(fix, text)


# ------------------------------------------------------------------ 3. link check
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)|<img [^>]*src=\"([^\"]+)\"|href=\"([^\"]+)\"")


def slugs(md_text: str) -> set[str]:
    """GitHub's heading anchors for a Markdown file."""
    seen: dict[str, int] = {}
    out = set()
    in_code = False
    for line in md_text.splitlines():
        if line.startswith("```"):
            in_code = not in_code
        m = None if in_code else re.match(r"#{1,6} (.+)", line)
        if not m:
            continue
        heading = re.sub(r"<[^>]+>|`|\*", "", m.group(1)).strip().lower()
        slug = re.sub(r"[^\w\- ]", "", heading).replace(" ", "-")
        n = seen.get(slug, 0)
        seen[slug] = n + 1
        out.add(slug if n == 0 else f"{slug}-{n}")
    return out


def check_links(md: Path, text: str, problems: list[str]) -> None:
    body = re.sub(r"```.*?```", "", text, flags=re.S)
    for m in LINK.finditer(body):
        target = next(g for g in m.groups() if g)
        if re.match(r"[a-z]+:", target):  # http:, https:, mailto:
            continue
        path, _, anchor = target.partition("#")
        dest = (md.parent / path).resolve() if path else md
        if not dest.exists():
            problems.append(f"{md.relative_to(REPO)}: broken link {target}")
        elif anchor and dest.suffix == ".md" and not anchor.startswith("L") and anchor not in slugs(dest.read_text()):
            problems.append(f"{md.relative_to(REPO)}: no heading for #{anchor} in {path or md.name}")


def markdown_files() -> list[Path]:
    out = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "*.md"],
                         cwd=REPO, capture_output=True, text=True, check=True).stdout
    return [REPO / p for p in out.split() if (REPO / p).exists()]


def run(check: bool) -> list[str]:
    problems: list[str] = []
    for md in markdown_files():
        text = md.read_text()
        new = sync_code_links(md, sync_diagrams(text), problems)
        if new != text:
            if check:
                problems.append(f"{md.relative_to(REPO)}: out of date (run scripts/sync_docs.py)")
            else:
                md.write_text(new)
        check_links(md, new, problems)
    return problems


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--check", action="store_true", help="change nothing; exit 1 if anything is stale")
    args = p.parse_args()
    problems = run(args.check)
    for problem in problems:
        print(problem)
    print("Docs OK." if not problems else f"{len(problems)} problem(s).")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
