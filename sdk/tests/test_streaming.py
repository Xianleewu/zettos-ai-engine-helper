from zettos_ai.streaming import iter_sse, stream_tokens


class _FakeResponse:
    """Mimics requests.Response.iter_lines + close for unit tests."""

    def __init__(self, text):
        self._text = text
        self.closed = False

    def iter_lines(self, decode_unicode=True):
        for line in self._text.split("\n"):
            yield line

    def close(self):
        self.closed = True


SSE = (
    "event: ready\n"
    "\n"
    'data: {"v":"Hello"}\n'
    "\n"
    'data: {"v":" world"}\n'
    "\n"
    "event: finish\n"
    "\n"
    "event: close\n"
    "\n"
)


def test_iter_sse_parses_events():
    events = list(iter_sse(_FakeResponse(SSE)))
    assert events[0] == ("ready", None)
    assert events[1] == ("message", '{"v":"Hello"}')
    assert events[2] == ("message", '{"v":" world"}')
    assert ("finish", None) in events
    assert ("close", None) in events


def test_stream_tokens_yields_text_until_finish():
    resp = _FakeResponse(SSE)
    tokens = list(stream_tokens(resp))
    assert tokens == ["Hello", " world"]
    assert resp.closed is True


def test_stream_tokens_skips_ready_and_backpressure():
    text = (
        "event: ready\n\n"
        "event: backpressure\n"
        'data: {"status":5001,"retry_after_ms":100}\n\n'
        'data: {"v":"X"}\n\n'
        "event: finish\n\n"
    )
    assert list(stream_tokens(_FakeResponse(text))) == ["X"]
