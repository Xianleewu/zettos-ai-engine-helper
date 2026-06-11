"""Server-Sent Events parsing for /chat_stream.

Event sequence (see docs/contract): `ready` -> `data:{"v":"<token>"}`* ->
optional `backpressure` -> `finish` -> `close`. Unnamed data events use the
SSE default name "message".
"""

from __future__ import annotations

import json
from collections.abc import Iterator

import requests


def iter_sse(response: requests.Response) -> Iterator[tuple[str, str | None]]:
    """Yield (event_name, data_str_or_None) tuples from a streaming response."""
    event: str | None = None
    data_lines: list[str] = []
    for raw in response.iter_lines(decode_unicode=True):
        if raw is None:
            continue
        line = raw
        if line == "":
            if event is None and not data_lines:
                continue
            data = "\n".join(data_lines) if data_lines else None
            yield (event or "message", data)
            event = None
            data_lines = []
            continue
        if line.startswith(":"):
            continue  # comment line
        if line.startswith("event:"):
            event = line[len("event:"):].strip()
        elif line.startswith("data:"):
            data_lines.append(line[len("data:"):].lstrip())
    if event is not None or data_lines:
        data = "\n".join(data_lines) if data_lines else None
        yield (event or "message", data)


def stream_tokens(response: requests.Response) -> Iterator[str]:
    """Yield decoded token strings from a /chat_stream SSE response."""
    try:
        for event, data in iter_sse(response):
            if event in ("ready", "backpressure"):
                continue
            if event in ("finish", "close"):
                break
            if not data:
                continue
            try:
                obj = json.loads(data)
            except ValueError:
                continue
            token = obj.get("v")
            if token:
                yield token
    finally:
        response.close()
