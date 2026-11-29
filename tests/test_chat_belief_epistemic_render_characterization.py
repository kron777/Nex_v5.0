"""Characterize what the model is told about a belief's epistemic standing (issue #490 H4).

Question: when the chat route puts beliefs in front of the model, can the
model tell an authored belief from a witnessed, received or probe-derived
one at the same tier and confidence?

The test runs the real /api/chat route on isolated temporary databases with
the production retrieval and formatting chain:

    MembraneState(real classifier, real QueryRouter, real SelfModel)
      → OUTSIDE route → real BeliefRetriever.retrieve()
      → real format_beliefs_for_prompt() → captured model request.

The only stand-in is a namespace that holds the real BeliefRetriever where
run.py's WorldModelState would sit; no retrieval, formatting or route code is
mocked. The model is a deterministic function.

Pinned current behaviour (not a verdict):
1. The retriever's own projection carries each belief's `source`, so the
   source kind reaches the formatter boundary.
2. The rendered lines for four sources of distinct provenance class
   (authored, witnessed, received, unmapped probe source) are identical apart
   from content: "- [Tier 5 | 0.70] <content>". The formatter drops `source`.
3. Negative control: a belief at a different tier and confidence renders a
   different badge, so the formatter does render the metadata it uses.

Verified expectation outcomes have no belief-row field at all, so they cannot
reach this formatter; that is recorded in the report, not tested here.
Not established: model uptake, behavioural effect, the intended contract or
live host flags. No runtime code is changed.
"""
from __future__ import annotations

import datetime
import os
import types

_QUERY = "tell me about lattice photonic resonance"
_SEEDS = [
    # (source, tier, confidence, content) — the four matched-standing beliefs
    ("fountain_insight", 5, 0.70, "lattice photonic resonance authored alpha"),
    ("witness_loop", 5, 0.70, "lattice photonic resonance witnessed bravo"),
    ("precipitated_from_sense", 5, 0.70, "lattice photonic resonance received charlie"),
    ("auto_probe", 5, 0.70, "lattice photonic resonance probe delta"),
]
_CONTROL = ("fountain_insight", 4, 0.90, "lattice photonic resonance control echo")


def _run_turn(tmp_path, monkeypatch):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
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
    import nex_config

    monkeypatch.setattr(nex_config, "local_now",
                        lambda: datetime.datetime(2026, 11, 29, 12, 0, 0))
    init_all()
    paths = db_paths()
    writers = {name: Writer(path, name=name) for name, path in paths.items()}
    readers = {name: Reader(path) for name, path in paths.items()}
    for source, tier, confidence, content in _SEEDS + [_CONTROL]:
        writers["beliefs"].write(
            "INSERT INTO beliefs (content, tier, confidence, created_at, source) "
            "VALUES (?, ?, ?, ?, ?)",
            (content, tier, confidence, 1_700_000_000, source),
        )
    model_requests = []

    def deterministic_model(url, payload):
        model_requests.append(payload)
        return {"choices": [{"message": {"content": "A reply."}}]}

    retriever = BeliefRetriever(readers["beliefs"])
    membrane = MembraneState(
        classifier=CLASSIFIER,
        self_model=SelfModel(readers["sense"], readers["beliefs"]),
        router=QueryRouter(),
        behavioural=None,
    )
    _working_memory_by_session.clear()
    state = AppState(writers=writers, readers=readers,
                     voice=VoiceClient(request_fn=deterministic_model),
                     now_fn=lambda: 1_700_000_000)
    state.membrane = membrane
    state.world_model = types.SimpleNamespace(retriever=retriever,
                                              get_disturbance=lambda: None)
    writers["conversations"].write(
        "INSERT INTO sessions (id, started_at, admin) VALUES (?, ?, ?)",
        ("epistemic-session", 1_700_000_000, 0),
    )
    try:
        client = create_app(state).test_client()
        with client.session_transaction() as session:
            session["chat_session_id"] = "epistemic-session"
        response = client.post("/api/chat", json={"prompt": _QUERY})
        assert response.status_code == 200, response.get_json()
        retrieved = retriever.retrieve(query=_QUERY, branch_hints=[], limit=8)
        return {"model_requests": model_requests, "retrieved": retrieved}
    finally:
        state.close()


def _belief_lines(user_content):
    return [line for line in user_content.splitlines() if line.startswith("- [Tier")]


def test_source_reaches_the_formatter_boundary(tmp_path, monkeypatch):
    run = _run_turn(tmp_path, monkeypatch)
    by_content = {b["content"]: b for b in run["retrieved"]}
    for source, _tier, _confidence, content in _SEEDS:
        assert by_content[content]["source"] == source


def test_matched_standing_beliefs_render_identically_regardless_of_source(
        tmp_path, monkeypatch):
    run = _run_turn(tmp_path, monkeypatch)
    user_content = run["model_requests"][-1]["messages"][-1]["content"]
    lines = _belief_lines(user_content)
    for _source, _tier, _confidence, content in _SEEDS:
        assert f"- [Tier 5 | 0.70] {content}" in lines, lines
    prefixes = {line[: line.index("]") + 1] for line in lines
                if any(content in line for *_, content in _SEEDS)}
    assert prefixes == {"- [Tier 5 | 0.70]"}
    for source, *_ in _SEEDS:
        assert source not in user_content


def test_negative_control_renders_its_different_badge(tmp_path, monkeypatch):
    run = _run_turn(tmp_path, monkeypatch)
    user_content = run["model_requests"][-1]["messages"][-1]["content"]
    assert f"- [Tier 4 | 0.90] {_CONTROL[3]}" in _belief_lines(user_content)
