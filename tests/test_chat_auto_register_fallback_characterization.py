"""Characterize the empty AUTO register route with genuinely zero retrievals.

The UI's first option is value="" / AUTO; the browser omits that field from
POST /api/chat. The route currently falls back to Philosophical. This test
uses a unique-token query and asserts the real BeliefRetriever returns no
rows, then captures the real route's model request. It also records that the
shared register helper and classifier stub both return Conversational.
"""
from __future__ import annotations

import os


_QUERY = "Quuxion zorbital fluminal?"


def test_no_register_auto_path_defaults_to_philosophical_and_bypasses_gap_gate(
    tmp_path, monkeypatch
):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    for key in list(os.environ):
        if key.startswith("NEX5_"):
            monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("NEX5_DATA_DIR", str(data_dir))
    monkeypatch.setenv("NEX5_ADMIN_HASH_FILE", str(data_dir / "admin.argon2"))
    monkeypatch.setenv("NEX5_SPEECH_ENABLED", "false")
    monkeypatch.setenv("NEX5_SEMANTIC_RETRIEVAL", "0")

    from substrate.init_db import init_all
    from substrate import Reader, Writer, db_paths
    from gui.server import AppState, create_app, _working_memory_by_session
    from voice.llm import VoiceClient
    from voice.registers import classify, default_register
    from theory_x.stage3_world_model.retrieval import BeliefRetriever
    from theory_x.stage4_membrane import MembraneState
    from theory_x.stage4_membrane.classifier import CLASSIFIER
    from theory_x.stage4_membrane.router import QueryRouter
    from theory_x.stage4_membrane.self_model import SelfModel

    init_all()
    paths = db_paths()
    writers = {name: Writer(path, name=name) for name, path in paths.items()}
    readers = {name: Reader(path) for name, path in paths.items()}
    retriever = BeliefRetriever(readers["beliefs"])

    # init_all() installs seed beliefs. Prove this specific query has no
    # retrieval matches rather than assuming an empty beliefs database.
    retrieved = retriever.retrieve(_QUERY, limit=8)
    assert retrieved == [], [row.get("content") for row in retrieved]

    model_requests = []

    def deterministic_model(_url, payload):
        model_requests.append(payload)
        return {"choices": [{"message": {"content": "A default-register reply."}}]}

    _working_memory_by_session.clear()
    state = AppState(
        writers=writers,
        readers=readers,
        voice=VoiceClient(request_fn=deterministic_model),
        now_fn=lambda: 1_700_000_000,
    )
    # Use the real production Membrane/QueryRouter path. This synthetic query
    # is OUTSIDE, so the router returns no register hint and the API's initial
    # Philosophical fallback remains in force.
    assert CLASSIFIER.classify_query(_QUERY).value == "OUTSIDE"
    state.membrane = MembraneState(
        classifier=CLASSIFIER,
        self_model=SelfModel(readers["sense"], readers["beliefs"]),
        router=QueryRouter(),
        behavioural=None,
    )
    state.world_model = type("WorldModelStub", (), {
        "retriever": retriever,
        "get_disturbance": staticmethod(lambda: None),
    })()
    writers["conversations"].write(
        "INSERT INTO sessions (id, started_at, admin) VALUES (?, ?, 0)",
        ("auto-register-session", 1_700_000_000),
    )

    try:
        client = create_app(state).test_client()
        with client.session_transaction() as session:
            session["chat_session_id"] = "auto-register-session"

        # Same shape as the UI's empty AUTO option: register is omitted.
        response = client.post("/api/chat", json={"prompt": _QUERY})
        assert response.status_code == 200, response.get_json()
        assert response.get_json()["register"] == "Philosophical"

        # Shared helper and placeholder classifier have different semantics
        # from the route's explicit no-register fallback.
        assert default_register().name == "Conversational"
        assert classify(_QUERY).name == "Conversational"

        # Zero retrieved beliefs would hit the gap refusal for non-exempt
        # registers. The route proceeds because Philosophical is exempt.
        assert len(model_requests) == 1
        prompt = "\n".join(
            message.get("content", "")
            for message in model_requests[-1]["messages"]
        )
        assert _QUERY in prompt
    finally:
        state.close()
