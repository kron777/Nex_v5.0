"""Characterize topic-blind surprise weighting at real crystallization."""

from __future__ import annotations

import os
import time


_THOUGHT_Y = "I notice a pull toward complexity that I cannot fully name."
_PREDICTED_X = "The harbour water will remain clear through noon."
_ACTUAL_X = "A volcanic ash plume darkens the mountain horizon."


def _crystallize(tmp_path, monkeypatch, *, insert_surprise: bool):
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

    init_all()
    paths = db_paths()
    writers = {name: Writer(path, name=name) for name, path in paths.items()}
    readers = {name: Reader(path) for name, path in paths.items()}
    try:
        if insert_surprise:
            writers["dynamic"].write(
                "INSERT INTO surprise_events "
                "(triggered_at, prediction_id, prediction_type, surprise_score, "
                "surprise_flag, big_surprise, predicted_content, actual_content) "
                "VALUES (?, 1, 'internal_belief', 0.9, 1, 1, ?, ?)",
                (time.time(), _PREDICTED_X, _ACTUAL_X),
            )

        crystallizer = FountainCrystallizer(
            beliefs_writer=writers["beliefs"],
            beliefs_reader=readers["beliefs"],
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
        return dict(row)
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
