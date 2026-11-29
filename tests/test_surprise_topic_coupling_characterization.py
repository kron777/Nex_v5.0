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
