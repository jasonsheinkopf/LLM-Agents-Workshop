"""The model client.

Unit 1 uses the plain OpenAI client. Unit 2 swaps in Langfuse's drop-in wrapper, which has the same
API but also records every call (prompt, response, tokens, cost, latency) as a trace.
"""

from __future__ import annotations  # lets type hints name classes before they're defined

from .config import langfuse_enabled, require


def get_client():
    """Return the OpenAI client the app uses for chat, embeddings and the judge.

    The client comes from the OpenAI Python SDK (the `openai` package). Creating it is cheap and
    makes no network call; `OpenAI()` reads OPENAI_API_KEY from the environment, which config.py
    loaded from your .env. agent.py then calls `client.chat.completions.create(...)` on it.

    From Unit 2 it is Langfuse's drop-in wrapper, so every call through it is traced.
    """
    require("OPENAI_API_KEY")  # stop with a friendly message if the key is missing
    if langfuse_enabled():
        from langfuse.openai import OpenAI  # same interface, plus tracing
    else:
        from openai import OpenAI
    return OpenAI()
