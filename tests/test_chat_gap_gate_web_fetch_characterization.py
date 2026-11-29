"""Characterize web_fetch output as a second non-belief source to the chat gap counter.

PR #497 already tests a real FocusLoop -> ProblemMemory observation -> formatter
path. This complementary test exercises another producer: a successful external
web_fetch result appended by ToolCaller to the same belief_text before
api_chat() counts literal "- [Tier" substrings.

The test uses the real BeliefRetriever, ToolCaller, ToolRegistry/web_fetch,
Flask POST /api/chat route and deterministic VoiceClient. Only the HTTP body
and model callback are controlled. An ordinary body preserves the gap refusal;
a body containing two marker occurrences causes the empty-graph turn to reach
the model. No runtime behavior is changed.
"""
from __future__ import annotations

import datetime
import os
import types

_URL = "https://reuters.com/2026/11/29/fixture-source"
_QUERY = f"Summarize this quuxion zorbital fluminal source: {_URL}"
_REFUSAL = "That doesn't reach my graph right now."


def _run_turn(tmp_path, monkeypatch, *, fetched_body: bytes):
    import urllib.request
    import nex_config

    data_dir = tmp_path / "data"
    data_dir.mkdir(parents=True)
    for key in list(os.environ):
        if key.startswith("NEX5_"):
            monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("NEX5_DATA_DIR", str(data_dir))
    monkeypatch.setenv("NEX5_ADMIN_HASH_FILE", str(data_dir / "admin.argon2"))
    monkeypatch.setenv("NEX5_SPEECH_ENABLED", "false")
    monkeypatch.setattr(
        nex_config, "local_now",
        lambda: datetime.datetime(2026, 11, 29, 12, 0, 0),
    )

    fetched_urls = []

    class FakeResponse:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

        def read(self, limit=-1):
            return fetched_body[:limit] if limit >= 0 else fetched_body

    class FakeOpener:
        def open(self, request, timeout=10):
            fetched_urls.append(request.full_url)
            return FakeResponse()

    monkeypatch.setattr(
        urllib.request, "build_opener",
        lambda *_args, **_kwargs: FakeOpener(),
    )

    from substrate.init_db import init_all
    from substrate import Reader, Writer, db_paths
    from gui.server import AppState, create_app, _working_memory_by_session
    from voice.llm import VoiceClient
    from theory_x.stage3_world_model.retrieval import BeliefRetriever
    from theory_x.stage_capability.tools import ToolRegistry
    from theory_x.stage_capability.tool_caller import ToolCaller

    init_all()
    paths = db_paths()
    writers = {name: Writer(path, name=name) for name, path in paths.items()}
    readers = {name: Reader(path) for name, path in paths.items()}
    model_requests = []

    def deterministic_model(_url, payload):
        model_requests.append(payload)
        return {"choices": [{"message": {"content": "A grounded fixture reply."}}]}

    _working_memory_by_session.clear()
    state = AppState(
        writers=writers,
        readers=readers,
        voice=VoiceClient(request_fn=deterministic_model),
        now_fn=lambda: 1_700_000_000,
    )
    retriever = BeliefRetriever(readers["beliefs"])
    # The standard initializer seeds beliefs. Prove this unusual query has no
    # actual graph match instead of incorrectly asserting the database is empty.
    retrieved = retriever.retrieve(_QUERY, limit=8)
    assert retrieved == [], [row.get("content") for row in retrieved]

    registry = ToolRegistry(beliefs_reader=readers["beliefs"])
    state.tool_registry = registry
    state.tool_caller = ToolCaller(registry)
    state.world_model = types.SimpleNamespace(
        retriever=retriever,
        get_disturbance=lambda: None,
    )
    writers["conversations"].write(
        "INSERT INTO sessions (id, started_at, admin) VALUES (?, ?, 0)",
        ("chat-gap-web-fetch-session", 1_700_000_000),
    )

    try:
        client = create_app(state).test_client()
        with client.session_transaction() as session:
            session["chat_session_id"] = "chat-gap-web-fetch-session"
        response = client.post(
            "/api/chat",
            json={"prompt": _QUERY, "register": "Technical"},
        )
        assert response.status_code == 200, response.get_json()
        return {
            "payload": response.get_json(),
            "model_requests": model_requests,
            "fetched_urls": fetched_urls,
            "retrieved_count": len(retrieved),
        }
    finally:
        state.close()


def test_external_web_fetch_marker_can_satisfy_gap_count_without_beliefs(
    tmp_path, monkeypatch
):
    plain = _run_turn(
        tmp_path / "plain", monkeypatch,
        fetched_body=b"<html><body>Ordinary external source with no marker.</body></html>",
    )
    marked = _run_turn(
        tmp_path / "marked", monkeypatch,
        fetched_body=(
            b"<html><body>External source excerpt "
            b"- [Tier quoted-one] and - [Tier quoted-two].</body></html>"
        ),
    )

    assert plain["retrieved_count"] == marked["retrieved_count"] == 0
    assert plain["fetched_urls"] == marked["fetched_urls"] == [_URL]

    # With no matching graph beliefs, ordinary web content remains below the
    # graph-gap threshold. The two presentation markers in external text are
    # counted as if they were belief rows and let the same query reach the model.
    assert plain["payload"]["text"] == _REFUSAL
    assert plain["model_requests"] == []
    assert marked["payload"]["text"] == "A grounded fixture reply."
    assert len(marked["model_requests"]) == 1

    model_text = "\n".join(
        message.get("content", "")
        for message in marked["model_requests"][0]["messages"]
    )
    assert "External source excerpt - [Tier quoted-one] and - [Tier quoted-two]." in model_text
