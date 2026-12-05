"""The model client.

Unit 1 uses the plain OpenAI client. Unit 2 swaps in Langfuse's drop-in wrapper, which has the same
API but also records every call (prompt, response, tokens, cost, latency) as a trace.
"""

from __future__ import annotations  # lets type hints name classes before they're defined

from .config import langfuse_enabled, require  # noqa: F401  (you'll use langfuse_enabled in Unit 2)


def get_client():
    """Return the OpenAI client the app uses for chat, embeddings and the judge.

    The client comes from the OpenAI Python SDK (the `openai` package). Creating it is cheap and
    makes no network call; `OpenAI()` reads OPENAI_API_KEY from the environment, which config.py
    loaded from your .env. agent.py then calls `client.chat.completions.create(...)` on it.

    From Unit 2 it is Langfuse's drop-in wrapper, so every call through it is traced.
    """
    require("OPENAI_API_KEY")  # stop with a friendly message if the key is missing
    # TODO(unit2): when langfuse_enabled(), import OpenAI from langfuse.openai instead of openai.
    #   Replace the import below with an if/else that picks one of the two. The wrapper has the
    #   same class and methods, so nothing else in the app changes.
    from openai import OpenAI  # imported inside the function, so Unit 2 can choose which OpenAI

    return OpenAI()
