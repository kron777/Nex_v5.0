"""Characterize producer-consistent sub-threshold surprise through the real consumer.

The prediction protocol defines surprise_flag at score > 0.5. PEW's original
commit message says routine confirmation stays at the 0.70 confidence baseline.
This test crosses the real PredictiveSubstrate._verify() -> surprise_events ->
FountainCrystallizer.crystallize() path with a controlled score below 0.5.

It records whether a producer-generated score of 0.3 (flag=0) still raises the
new belief's confidence. No runtime policy is changed; the intended contract
remains for review.
"""
from __future__ import annotations

import json
import os
import time

import numpy as np


def test_real_subthreshold_prediction_error_still_weights_fountain_belief(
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
    monkeypatch.setenv("NEX5_INTAKE_RESONANCE_OFF", "1")
    monkeypatch.setenv("NEX5_SURPRISE_WEIGHT", "1")

    from substrate.init_db import init_all
    from substrate import Reader, Writer, db_paths
    from theory_x.stage_prediction import PredictiveSubstrate
    from theory_x.stage6_fountain.crystallizer import FountainCrystallizer
    from theory_x.tag_protocol.writer_wrapper import TaggingBeliefWriter

    init_all()
    paths = db_paths()
    writers = {name: Writer(path, name=name) for name, path in paths.items()}
    readers = {name: Reader(path) for name, path in paths.items()}
    writers["beliefs"] = TaggingBeliefWriter(writers["beliefs"])

    predicted = "The harbour water will remain clear through noon."
    actual = "The harbour water shifts slightly before noon."
    thought = "I notice a pull toward complexity that I cannot fully name."
    now = time.time()

    # NEX maps raw cosine similarity to [0,1] as (cos + 1)/2,
    # then distance = 1 - mapped_cosine. Raw cosine 0.4 therefore
    # yields the intended producer score 0.3.
    centroid = np.zeros(384, dtype=np.float32)
    centroid[0] = 1.0
    moderate = np.zeros(384, dtype=np.float32)
    moderate[0] = 0.4
    moderate[1] = np.sqrt(1.0 - 0.4 ** 2)

    try:
        prediction_id = writers["dynamic"].write(
            "INSERT INTO predictions "
            "(made_at, target_window_end, prediction_type, centroid_embedding, "
            "representative_content, tags) VALUES (?, ?, 'external_input', ?, ?, ?)",
            (now - 20.0, now - 1.0, centroid.tobytes(), predicted, json.dumps([])),
        )
        writers["sense"].write(
            "INSERT INTO sense_events (stream, payload, timestamp) VALUES (?, ?, ?)",
            ("external.fixture", actual, now - 10.0),
        )

        producer = PredictiveSubstrate(
            dynamic_reader=readers["dynamic"],
            dynamic_writer=writers["dynamic"],
            beliefs_reader=readers["beliefs"],
            conversations_reader=readers["conversations"],
            sense_reader=readers["sense"],
        )
        # Keep producer verification and cosine-distance calculation real;
        # only the embedding output is deterministic and offline.
        producer._embed = lambda _content: moderate.copy()
        assert producer._verify() == 1

        event = readers["dynamic"].read_one(
            "SELECT prediction_id, prediction_type, surprise_score, "
            "surprise_flag, big_surprise, predicted_content, actual_content "
            "FROM surprise_events WHERE prediction_id = ?",
            (prediction_id,),
        )
        assert event is not None
        assert event["prediction_type"] == "external_input"
        assert event["predicted_content"] == predicted
        assert event["actual_content"] == actual
        assert abs(float(event["surprise_score"]) - 0.3) < 1e-6
        assert int(event["surprise_flag"]) == 0
        assert int(event["big_surprise"]) == 0

        crystallizer = FountainCrystallizer(
            beliefs_writer=writers["beliefs"],
            beliefs_reader=readers["beliefs"],
            dynamic_writer=writers["dynamic"],
        )
        belief_id = crystallizer.crystallize(
            thought=thought,
            fountain_event_id=1,
            ts=time.time(),
        )
        assert belief_id is not None
        belief = readers["beliefs"].read_one(
            "SELECT content, confidence, source FROM beliefs WHERE id = ?",
            (belief_id,),
        )
        assert belief is not None
        assert belief["content"] == thought
        assert belief["source"] == "fountain_insight"
        # Current PEW formula applies 0.22 * 0.3 even though surprise_flag=0.
        assert abs(float(belief["confidence"]) - 0.766) < 1e-6
    finally:
        for reader in readers.values():
            try:
                reader.close()
            except Exception:
                pass
        for writer in writers.values():
            try:
                writer.close()
            except Exception:
                pass
