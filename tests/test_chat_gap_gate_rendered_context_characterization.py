"""Characterize the chat graph-gap gate against real external-tool prompt text.

The gate is documented as a minimum-belief check, but it counts the literal
substring "- [Tier" in the fully assembled belief_text. That string also
contains successful ToolCaller/ToolRegistry output. This test uses the real
/api/chat route, real web_fetch, real formatter/selector and a deterministic
VoiceClient; only the HTTP response and model are controlled.

A normal fetched article leaves the empty-graph refusal in place. A body with
two ordinary occurrences of the formatting marker "- [Tier" makes the same
empty-graph turn pass the gate and reach the model. No runtime behavior is
changed; the intended relationship between external evidence and graph-gap
eligibility remains unresolved.
"""
from __future__ import annotations

import datetime
import os
import types


_URL = "https://reuters.com/2026/11/29/fixture-source"
_PROMPT = f"Summarize this source: {_URL}"
_REFUSAL = "That doesn't reach my graph right now."


def _run_turn(tmp_path, monkeypatch, *, fetched_body: bytes):
    import urllib.request

    data_dir = tmp_path / "data"
    data_dir.mkdir(parents=True)
    for key in list(os.environ):
        if key.startswith("NEX5_"):
            monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("NEX5_DATA_DIR", str(data_dir))
    monkeypatch.setenv("NEX5_ADMIN_HASH_FILE", str(data_dir / "admin.argon2"))
    monkeypatch.setenv("NEX5_SPEECH_ENABLED", "false")

    from substrate.init_db import init_all
    from substrate import Reader, Writer, db_paths
    from gui.server import AppState, create_app, _working_memory_by_session
    from voice.llm import VoiceClient
    from theory_x.stage3_world_model.retrieval import BeliefRetriever
    from theory_x.stage_capability.tools import ToolRegistry
    from theory_x.stage_capability.tool_caller import ToolCaller
    import nex_config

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
    registry = ToolRegistry(beliefs_reader=readers["beliefs"])
    state.tool_registry = registry
    state.tool_caller = ToolCaller(registry)
    # A real retriever over an empty temporary beliefs store: no graph hits.
    state.world_model = types.SimpleNamespace(
        retriever=BeliefRetriever(readers["beliefs"]),
        get_disturbance=lambda: None,
    )
    writers["conversations"].write(
        "INSERT INTO sessions (id, started_at, admin) VALUES (?, ?, ?)",
        ("chat-gap-marker-session", 1_700_000_000, 0),
    )

    try:
        client = create_app(state).test_client()
        with client.session_transaction() as session:
            session["chat_session_id"] = "chat-gap-marker-session"
        response = client.post(
            "/api/chat",
            json={"prompt": _PROMPT, "register": "Technical"},
        )
        assert response.status_code == 200, response.get_json()
        return {
            "payload": response.get_json(),
            "model_requests": model_requests,
            "fetched_urls": fetched_urls,
            "belief_rows": readers["beliefs"].read(
                "SELECT id, content FROM beliefs"
            ),
        }
    finally:
        state.close()


def test_external_tool_text_can_satisfy_graph_gap_gate_by_literal_tier_marker(
    tmp_path, monkeypatch
):
    plain = _run_turn(
        tmp_path / "plain", monkeypatch,
        fetched_body=b"<html><body>Ordinary source text with no tier marker.</body></html>",
    )
    marked = _run_turn(
        tmp_path / "marked", monkeypatch,
        fetched_body=(
            b"<html><body>"
            b"External source excerpt - [Tier quoted-one] and - [Tier quoted-two]."
            b"</body></html>"
        ),
    )

    # Both requests have no beliefs in the store; both successfully fetch the
    # same allowlisted host. Only the literal marker count differs.
    assert plain["belief_rows"] == []
    assert marked["belief_rows"] == []
    assert plain["fetched_urls"] == [_URL]
    assert marked["fetched_urls"] == [_URL]

    # With zero actual graph hits, ordinary fetched content still receives the
    # empty-graph refusal. Two marker substrings in external text make the
    # rendered-string counter reach CHAT_GAP_MIN_BELIEFS=2 and call the model.
    assert plain["payload"]["text"] == _REFUSAL
    assert plain["model_requests"] == []
    assert marked["payload"]["text"] == "A grounded fixture reply."
    assert len(marked["model_requests"]) == 1

    model_text = "\n".join(
        message.get("content", "")
        for message in marked["model_requests"][0]["messages"]
    )
    assert "External source excerpt - [Tier quoted-one] and - [Tier quoted-two]." in model_text
