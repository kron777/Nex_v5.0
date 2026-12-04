"""A refused core event cannot replace the previously committed carried thought."""
import sqlite3
from unittest.mock import patch

import pytest

from tests.test_fountain import _make_env, _cleanup, _mock_dynamic_state
from theory_x.stage_tom.momentum import capture_momentum, stamp_resolution


def test_core_event_refusal_does_not_capture_uncommitted_momentum(monkeypatch):
    flags = {
        "NEX5_MOMENTUM": "1", "NEX5_CARRYOVER": "1",
        "NEX5_RECONCILE": "0", "NEX5_SUBSTRATE_EMIT": "0",
        "NEX5_TRACE_OVERLAY": "0", "NEX5_SELF_NARRATIVE": "0",
        "NEX5_QUALITY_SYNTH": "0", "NEX5_GOVERNOR_OFF": "1",
        "NEX5_HOT_OBSERVER": "0", "NEX5_RETRIEVAL_TEETH": "0",
        "NEX5_FRAME_GATE": "0", "NEX5_FIRE_LANG_GUARD": "0",
        "NEX5_FOUNTAIN_DEDUP": "0", "NEX5_L4_STAKES": "0",
    }
    for k, v in flags.items():
        monkeypatch.setenv(k, v)
    from theory_x.stage6_fountain.generator import FountainGenerator
    from voice.llm import VoiceClient

    writers, readers, tmp = _make_env()
    try:
        dw, dr = writers["dynamic"], readers["dynamic"]
        old_id = dw.write(
            "INSERT INTO fountain_events (ts,thought,readiness) VALUES (1,'old',0.8)"
        )
        assert capture_momentum("The older calibration reached its recorded conclusion.",
                                "systems", dynamic_writer=dw, dynamic_reader=dr,
                                fountain_event_id=old_id)
        assert stamp_resolution(True, dynamic_writer=dw, dynamic_reader=dr,
                                expected_event_id=old_id)
        before = tuple(dr.read_one("SELECT * FROM momentum WHERE id=1"))
        response = "The fresh sensor observation raises a new calibration question."
        gen = FountainGenerator(
            sense_writer=writers["sense"], dynamic_writer=dw, dynamic_reader=dr,
            voice_client=VoiceClient(request_fn=lambda *_: {
                "choices": [{"message": {"content": response}}]
            }), beliefs_reader=readers["beliefs"], sense_reader=readers["sense"],
        )
        gen._emphasis_engine = None
        dw.write("CREATE TRIGGER refuse_fire BEFORE INSERT ON fountain_events "
                 "BEGIN SELECT RAISE(ABORT,'fixture refusal'); END")
        with patch.object(gen._evaluator, "score", return_value=0.95), \
                patch.object(gen, "_maybe_substrate_voice", return_value=None), \
                patch.object(gen, "_build_prompt", return_value=("Prepared prompt.", [])):
            with pytest.raises(sqlite3.IntegrityError):
                gen.generate(_mock_dynamic_state(), readers["beliefs"])
            assert tuple(dr.read_one("SELECT * FROM momentum WHERE id=1")) == before
            dw.write("DROP TRIGGER refuse_fire")
            assert gen.generate(_mock_dynamic_state(), readers["beliefs"]) == response
        latest = dr.read_one("SELECT id FROM fountain_events ORDER BY id DESC LIMIT 1")["id"]
        row = dr.read_one("SELECT source_event_id,resolved,thought_fragment FROM momentum WHERE id=1")
        assert row["source_event_id"] == latest
        assert row["resolved"] is None  # no crystallizer configured: outcome unobserved
        assert "fresh sensor" in row["thought_fragment"]
    finally:
        _cleanup(writers, tmp)
