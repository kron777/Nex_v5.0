"""Characterize surprise weighting, confidence propagation, and retrieval impact at real crystallization."""

from __future__ import annotations

import os
import time


_THOUGHT_Y = "I notice a pull toward complexity that I cannot fully name."
_PREDICTED_X = "The harbour water will remain clear through noon."
_ACTUAL_X = "A volcanic ash plume darkens the mountain horizon."


def _crystallize(tmp_path, monkeypatch, *, insert_surprise: bool,
                 with_gate: bool = False, with_retrieval: bool = False):
    data_dir = tmp_path / "data"
    data_dir.mkdir(parents=True)
    for key in list(os.environ):
        if key.startswith("NEX5_"):
            monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("NEX5_DATA_DIR", str(data_dir))
    monkeypatch.setenv("NEX5_ADMIN_HASH_FILE", str(data_dir / "admin.argon2"))
    monkeypatch.setenv("NEX5_SPEECH_ENABLED", "false")
    monkeypatch.setenv("NEX5_INTAKE_RESONANCE_OFF", "1")
    monkeypatch.setenv("NEX5_SURPRISE_WEIGHT", "1")

    from substrate.init_db import init_all
    from substrate import Reader, Writer, db_paths
    from theory_x.stage6_fountain.crystallizer import FountainCrystallizer
    from theory_x.tag_protocol.writer_wrapper import TaggingBeliefWriter

    init_all()
    paths = db_paths()
    writers = {name: Writer(path, name=name) for name, path in paths.items()}
    readers = {name: Reader(path) for name, path in paths.items()}
    writers["beliefs"] = TaggingBeliefWriter(writers["beliefs"])
    try:
        competitor_id = None
        if with_retrieval:
            competitor_id = writers["beliefs"].write(
                "INSERT INTO beliefs (content, tier, confidence, created_at, "
                "source, branch_id, locked) VALUES (?, 6, 0.80, ?, "
                "'retrieval_competitor', NULL, 0)",
                ("A pull toward complexity remains visible in this analysis.",
                 int(time.time())),
            )
        if insert_surprise:
            writers["dynamic"].write(
                "INSERT INTO surprise_events "
                "(triggered_at, prediction_id, prediction_type, surprise_score, "
                "surprise_flag, big_surprise, predicted_content, actual_content) "
                "VALUES (?, 1, 'internal_belief', 0.9, 1, 1, ?, ?)",
                (time.time(), _PREDICTED_X, _ACTUAL_X),
            )

        gate = None
        if with_gate:
            from theory_x.stage_gate.coherence_gate import CoherenceGate
            gate = CoherenceGate(
                beliefs_reader=readers["beliefs"],
                beliefs_writer=writers["beliefs"],
                conversations_reader=readers["conversations"],
            )
        crystallizer = FountainCrystallizer(
            beliefs_writer=writers["beliefs"],
            beliefs_reader=readers["beliefs"],
            coherence_gate=gate,
        )
        belief_id = crystallizer.crystallize(
            thought=_THOUGHT_Y,
            fountain_event_id=1,
            ts=time.time(),
        )
        assert belief_id is not None, "fixture thought must pass the real quality gate"
        row = readers["beliefs"].read_one(
            "SELECT content, confidence, source FROM beliefs WHERE id=?",
            (belief_id,),
        )
        assert row is not None
        result = dict(row)
        if with_gate:
            gate_row = readers["beliefs"].read_one(
                "SELECT confidence FROM gate_decisions "
                "WHERE source_node = 'fountain' ORDER BY id DESC LIMIT 1"
            )
            assert gate_row is not None
            result["gate_confidence"] = float(gate_row["confidence"])
        if with_retrieval:
            # Remove graph edges in this disposable fixture so the test isolates
            # the documented keyword-overlap * confidence ordering contract.
            writers["beliefs"].write("DELETE FROM belief_edges")
            from theory_x.stage3_world_model.retrieval import BeliefRetriever
            retrieved = BeliefRetriever(readers["beliefs"]).retrieve(
                "complexity pull", limit=100
            )
            result["retrieval_ids"] = [int(row["id"]) for row in retrieved]
            result["competitor_id"] = int(competitor_id)
            result["belief_id"] = int(belief_id)
        return result
    finally:
        for writer in writers.values():
            writer.close()


def test_recent_surprise_about_topic_x_boosts_unrelated_topic_y_crystallization(
        tmp_path, monkeypatch):
    baseline = _crystallize(
        tmp_path / "baseline", monkeypatch, insert_surprise=False
    )
    unrelated = _crystallize(
        tmp_path / "unrelated", monkeypatch, insert_surprise=True
    )

    assert baseline["content"] == _THOUGHT_Y
    assert unrelated["content"] == _THOUGHT_Y
    assert unrelated["source"] == "fountain_insight"
    assert "harbour" not in _THOUGHT_Y.lower()
    assert "volcanic" not in _THOUGHT_Y.lower()
    assert baseline["confidence"] == 0.70
    assert unrelated["confidence"] > baseline["confidence"]
    assert abs(unrelated["confidence"] - (0.70 + 0.22 * 0.9)) < 1e-9



def test_coherence_gate_records_pre_weight_confidence_before_final_belief_write(
        tmp_path, monkeypatch):
    baseline = _crystallize(
        tmp_path / "baseline", monkeypatch,
        insert_surprise=False, with_gate=True,
    )
    weighted = _crystallize(
        tmp_path / "weighted", monkeypatch,
        insert_surprise=True, with_gate=True,
    )

    # The Gate receives and records the current provisional 0.70 packet
    # confidence; surprise weighting is applied afterwards at the belief write.
    assert baseline["gate_confidence"] == 0.70
    assert weighted["gate_confidence"] == 0.70
    assert baseline["confidence"] == 0.70
    assert abs(weighted["confidence"] - (0.70 + 0.22 * 0.9)) < 1e-9



def test_unrelated_surprise_can_change_real_retrieval_order_for_topic_y(
        tmp_path, monkeypatch):
    baseline = _crystallize(
        tmp_path / "baseline", monkeypatch,
        insert_surprise=False, with_retrieval=True,
    )
    weighted = _crystallize(
        tmp_path / "weighted", monkeypatch,
        insert_surprise=True, with_retrieval=True,
    )

    # Both candidates share the same two query tokens, so their keyword-overlap
    # fractions are equal. The fixed competitor remains at 0.80 confidence.
    # Without surprise, it outranks topic Y at 0.70; with unrelated surprise,
    # topic Y's persisted 0.898 confidence puts it first in the real retriever.
    assert baseline["retrieval_ids"].index(baseline["competitor_id"]) < (
        baseline["retrieval_ids"].index(baseline["belief_id"])
    )
    assert weighted["retrieval_ids"].index(weighted["belief_id"]) < (
        weighted["retrieval_ids"].index(weighted["competitor_id"])
    )


_CHAT_QUERY = "Tell me about lattice photonic resonance."
_CHAT_THOUGHT = "I notice a pull toward lattice photonic resonance that I cannot fully name."
_CHAT_COMPETITOR = "Lattice photonic resonance appears in several engineered optical cavities."


def _chat_turn(tmp_path, monkeypatch, *, insert_surprise: bool):
    """Run a real OUTSIDE /api/chat route with isolated storage and captured model request."""
    import datetime
    import types

    data_dir = tmp_path / "data"
    data_dir.mkdir(parents=True)
    for key in list(os.environ):
        if key.startswith("NEX5_"):
            monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("NEX5_DATA_DIR", str(data_dir))
    monkeypatch.setenv("NEX5_ADMIN_HASH_FILE", str(data_dir / "admin.argon2"))
    monkeypatch.setenv("NEX5_SPEECH_ENABLED", "false")
    monkeypatch.setenv("NEX5_INTAKE_RESONANCE_OFF", "1")
    monkeypatch.setenv("NEX5_SURPRISE_WEIGHT", "1")

    import nex_config
    from substrate.init_db import init_all
    from substrate import Reader, Writer, db_paths
    from gui.server import AppState, create_app, _working_memory_by_session
    from voice.llm import VoiceClient
    from theory_x.stage3_world_model.retrieval import BeliefRetriever
    from theory_x.stage4_membrane import MembraneState
    from theory_x.stage4_membrane.classifier import CLASSIFIER
    from theory_x.stage4_membrane.router import QueryRouter
    from theory_x.stage4_membrane.self_model import SelfModel
    from theory_x.stage6_fountain.crystallizer import FountainCrystallizer
    from theory_x.tag_protocol.writer_wrapper import TaggingBeliefWriter

    now = time.time()
    monkeypatch.setattr(
        nex_config, "local_now",
        lambda: datetime.datetime(2026, 11, 29, 12, 0, 0),
    )
    init_all()
    paths = db_paths()
    writers = {name: Writer(db_path, name=name) for name, db_path in paths.items()}
    readers = {name: Reader(db_path) for name, db_path in paths.items()}
    writers["beliefs"] = TaggingBeliefWriter(writers["beliefs"])
    state = None
    try:
        competitor_id = writers["beliefs"].write(
            "INSERT INTO beliefs (content, tier, confidence, created_at, "
            "source, branch_id, locked) VALUES (?, 6, 0.80, ?, "
            "'retrieval_competitor', NULL, 0)",
            (_CHAT_COMPETITOR, now),
        )
        if insert_surprise:
            writers["dynamic"].write(
                "INSERT INTO surprise_events "
                "(triggered_at, prediction_id, prediction_type, surprise_score, "
                "surprise_flag, big_surprise, predicted_content, actual_content) "
                "VALUES (?, 1, 'internal_belief', 0.9, 1, 1, ?, ?)",
                (now, _PREDICTED_X, _ACTUAL_X),
            )

        crystallizer = FountainCrystallizer(
            beliefs_writer=writers["beliefs"],
            beliefs_reader=readers["beliefs"],
            dynamic_writer=writers["dynamic"],
        )
        belief_id = crystallizer.crystallize(
            thought=_CHAT_THOUGHT,
            fountain_event_id=1,
            ts=now,
        )
        assert belief_id is not None
        belief = readers["beliefs"].read_one(
            "SELECT id, confidence FROM beliefs WHERE id = ?", (belief_id,)
        )
        assert belief is not None

        # This temp-only deletion isolates the confidence-weighted keyword
        # relevance path from any seed/fixture graph edges.
        writers["beliefs"].write("DELETE FROM belief_edges")
        retriever = BeliefRetriever(readers["beliefs"])
        membrane = MembraneState(
            classifier=CLASSIFIER,
            self_model=SelfModel(readers["sense"], readers["beliefs"]),
            router=QueryRouter(),
            behavioural=None,
        )
        model_requests = []

        def deterministic_model(_url, payload):
            model_requests.append(payload)
            return {"choices": [{"message": {"content": "A grounded fixture reply."}}]}

        _working_memory_by_session.clear()
        state = AppState(
            writers=writers,
            readers=readers,
            voice=VoiceClient(request_fn=deterministic_model),
            now_fn=lambda: now,
        )
        state.membrane = membrane
        state.world_model = types.SimpleNamespace(
            retriever=retriever,
            get_disturbance=lambda: None,
        )
        writers["conversations"].write(
            "INSERT INTO sessions (id, started_at, admin) VALUES (?, ?, ?)",
            ("surprise-chat-session", now, 0),
        )
        client = create_app(state).test_client()
        with client.session_transaction() as session:
            session["chat_session_id"] = "surprise-chat-session"
        response = client.post("/api/chat", json={"prompt": _CHAT_QUERY})
        assert response.status_code == 200, response.get_json()
        assert model_requests, "the deterministic VoiceClient was not reached"
        rendered_prompt = model_requests[-1]["messages"][-1]["content"]
        target_line = next(
            line for line in rendered_prompt.splitlines()
            if line.startswith("- [Tier") and _CHAT_THOUGHT in line
        )
        competitor_line = next(
            line for line in rendered_prompt.splitlines()
            if line.startswith("- [Tier") and _CHAT_COMPETITOR in line
        )
        return {
            "prompt": rendered_prompt,
            "target_line": target_line,
            "competitor_line": competitor_line,
            "target_confidence": float(belief["confidence"]),
            "target_id": int(belief_id),
            "competitor_id": int(competitor_id),
        }
    finally:
        if state is not None:
            state.close()
        else:
            for reader in readers.values():
                try:
                    reader.close()
                except Exception:
                    pass
            for writer in writers.values():
                writer.close()


def test_unrelated_surprise_changes_which_belief_reaches_the_real_chat_prompt(
        tmp_path, monkeypatch):
    baseline = _chat_turn(
        tmp_path / "baseline", monkeypatch, insert_surprise=False,
    )
    weighted = _chat_turn(
        tmp_path / "weighted", monkeypatch, insert_surprise=True,
    )

    assert baseline["target_confidence"] == 0.70
    assert abs(weighted["target_confidence"] - (0.70 + 0.22 * 0.9)) < 1e-9
    assert baseline["prompt"].index(baseline["competitor_line"]) < (
        baseline["prompt"].index(baseline["target_line"])
    )
    assert weighted["prompt"].index(weighted["target_line"]) < (
        weighted["prompt"].index(weighted["competitor_line"])
    )
