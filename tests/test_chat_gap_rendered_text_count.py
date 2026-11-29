"""Characterize the rendered-text belief count in the real chat gap gate."""

from __future__ import annotations

import os
import types


_QUERY = "tell me about lattice photonic resonance"


def _run_turn(tmp_path, monkeypatch, *, register, add_tier_markers):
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
    from voice.llm import VoiceClient
    from gui.server import AppState, create_app, _working_memory_by_session
    from theory_x.stage3_world_model.retrieval import BeliefRetriever
    from theory_x.stage4_membrane import MembraneState
    from theory_x.stage4_membrane.classifier import CLASSIFIER
    from theory_x.stage4_membrane.router import QueryRouter
    from theory_x.stage4_membrane.self_model import SelfModel
    from theory_x.stage7_sustained.problem_memory import ProblemMemory

    init_all()
    paths = db_paths()
    writers = {name: Writer(path, name=name) for name, path in paths.items()}
    readers = {name: Reader(path) for name, path in paths.items()}

    pm = ProblemMemory(writers["conversations"], readers["conversations"])
    problem_id = pm.open(
        "Lattice photonic resonance",
        "Explore lattice photonic resonance as a practical systems topic.",
    )
    if add_tier_markers:
        pm.observe(problem_id, "Imported note - [Tier 5 | 0.70] marker alpha")
        pm.observe(problem_id, "Imported note - [Tier 5 | 0.70] marker beta")
    else:
        pm.observe(problem_id, "Imported note: plain text with no belief badge")

    model_requests = []

    def deterministic_model(url, payload):
        model_requests.append(payload)
        return {"choices": [{"message": {"content": "A reply."}}]}

    _working_memory_by_session.clear()
    state = AppState(
        writers=writers,
        readers=readers,
        voice=VoiceClient(request_fn=deterministic_model),
        now_fn=lambda: 1_700_000_000,
    )
    state.membrane = MembraneState(
        classifier=CLASSIFIER,
        self_model=SelfModel(readers["sense"], readers["beliefs"]),
        router=QueryRouter(),
        behavioural=None,
    )
    # Real retriever, real ProblemMemory, real membrane and real chat route.
    # No beliefs are seeded, so any literal "- [Tier" occurrence comes only
    # from the matched open-problem observations.
    state.world_model = types.SimpleNamespace(
        retriever=BeliefRetriever(readers["beliefs"]),
        get_disturbance=lambda: None,
    )
    state.problem_memory = pm
    writers["conversations"].write(
        "INSERT INTO sessions (id, started_at, admin) VALUES (?, ?, 0)",
        ("gap-session", 1_700_000_000),
    )
    try:
        client = create_app(state).test_client()
        with client.session_transaction() as session:
            session["chat_session_id"] = "gap-session"
        payload = {"prompt": _QUERY}
        if register is not None:
            payload["register"] = register
        response = client.post("/api/chat", json=payload)
        assert response.status_code == 200, response.get_json()
        return {
            "response": response.get_json(),
            "model_requests": model_requests,
        }
    finally:
        state.close()


def test_problem_memory_tier_strings_satisfy_conversational_gap_gate(
        tmp_path, monkeypatch):
    plain = _run_turn(
        tmp_path / "plain", monkeypatch,
        register="Conversational", add_tier_markers=False,
    )
    marked = _run_turn(
        tmp_path / "marked", monkeypatch,
        register="Conversational", add_tier_markers=True,
    )

    # There are no actual beliefs in either DB. Two occurrences inside the
    # matched ProblemMemory observation text nevertheless satisfy the count.
    assert plain["model_requests"] == []
    assert len(marked["model_requests"]) == 1
    user_content = marked["model_requests"][0]["messages"][-1]["content"]
    assert user_content.count("- [Tier") >= 2
    assert "marker alpha" in user_content and "marker beta" in user_content


def test_default_philosophical_register_bypasses_the_gap_gate(
        tmp_path, monkeypatch):
    default = _run_turn(
        tmp_path, monkeypatch, register=None, add_tier_markers=False,
    )
    # api_chat defaults to Philosophical and _ALLOW_THIN_REGISTERS includes it.
    # With zero retrieved beliefs and no tier markers, the model still runs.
    assert len(default["model_requests"]) == 1


