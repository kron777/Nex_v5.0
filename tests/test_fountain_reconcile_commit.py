"""Reconcile feedback must follow persisted core output."""
import sqlite3
from unittest.mock import patch

import pytest
from tests.test_fountain import _make_env, _cleanup, _mock_dynamic_state


def test_reconcile_feedback_waits_for_core_event(monkeypatch):
    for key, value in {
        "NEX5_RECONCILE": "1", "NEX5_RECONCILE_WB": "1",
        "NEX5_COMMIT_CLOSE": "0", "NEX5_ABSTAIN_CLOSE": "0",
        "NEX5_PARK_CAP": "0", "NEX5_DELIVER_N": "0",
        "NEX5_SUBSTRATE_EMIT": "0", "NEX5_TRACE_OVERLAY": "0",
        "NEX5_QUALITY_SYNTH": "0", "NEX5_SELF_NARRATIVE": "0",
        "NEX5_GOVERNOR_OFF": "1", "NEX5_MOMENTUM": "0",
        "NEX5_HOT_OBSERVER": "0", "NEX5_RETRIEVAL_TEETH": "0",
        "NEX5_FRAME_GATE": "0", "NEX5_FIRE_LANG_GUARD": "0",
        "NEX5_FOUNTAIN_DEDUP": "0", "NEX5_L4_STAKES": "0",
    }.items():
        monkeypatch.setenv(key, value)
    from theory_x.stage6_fountain.generator import FountainGenerator
    from theory_x.stage7_sustained.problem_memory import ProblemMemory
    from voice.llm import VoiceClient

    writers, readers, tmp = _make_env()
    try:
        pm = ProblemMemory(writers["conversations"], readers["conversations"])
        ids = [
            pm.open("Encoder repeatability", "Measure calibration drift"),
            pm.open("Temperature sensitivity", "Measure heating effects"),
        ]
        before = [pm.resume(pid) for pid in ids]
        dw, dr = writers["dynamic"], readers["dynamic"]
        response = ("Compare the encoder against a fixed reference before and after "
                    "temperature changes. Record every repeated measurement under both "
                    "conditions, including the time, reference value, and sensor reading. "
                    "Keep the same calibration reference and load for each measurement. "
                    "The paired differences distinguish thermal drift from repeatability noise.")
        gen = FountainGenerator(
            sense_writer=writers["sense"], dynamic_writer=dw, dynamic_reader=dr,
            voice_client=VoiceClient(request_fn=lambda *_: {
                "choices": [{"message": {"content": response}}]
            }), beliefs_reader=readers["beliefs"], sense_reader=readers["sense"],
            conversations_reader=readers["conversations"], problem_memory=pm,
        )
        gen._emphasis_engine = None
        with patch.object(gen._evaluator, "score", return_value=0.95), \
                patch.object(gen, "_maybe_substrate_voice", return_value=None), \
                patch.object(gen, "_build_prompt", return_value=("Normal prompt", [])):
            dw.write("CREATE TRIGGER refuse_reconcile BEFORE INSERT ON fountain_events "
                     "BEGIN SELECT RAISE(ABORT,'fixture refusal'); END")
            with pytest.raises(sqlite3.IntegrityError):
                gen.generate(_mock_dynamic_state(), readers["beliefs"])
            assert [pm.resume(pid) for pid in ids] == before
            assert not dr.read("SELECT id FROM fountain_events")
            dw.write("DROP TRIGGER refuse_reconcile")
            assert gen.generate(_mock_dynamic_state(), readers["beliefs"]) == response
        assert len(dr.read("SELECT id FROM fountain_events")) == 1
        for pid in ids:
            assert [row["text"] for row in pm.resume(pid)["observations"]] == [response]
    finally:
        _cleanup(writers, tmp)
