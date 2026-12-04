"""HOT observer must see only committed Fountain events."""
import sqlite3
from unittest.mock import patch

import pytest
from tests.test_fountain import _make_env, _cleanup, _mock_dynamic_state


def test_hot_cadence_and_belief_wait_for_committed_fire(monkeypatch):
    for key, value in {
        "NEX5_RECONCILE": "0", "NEX5_SUBSTRATE_EMIT": "0",
        "NEX5_TRACE_OVERLAY": "0", "NEX5_QUALITY_SYNTH": "0",
        "NEX5_SELF_NARRATIVE": "0", "NEX5_GOVERNOR_OFF": "1",
        "NEX5_MOMENTUM": "0", "NEX5_HOT_OBSERVER": "1",
        "NEX5_RETRIEVAL_TEETH": "0", "NEX5_FRAME_GATE": "0",
        "NEX5_FIRE_LANG_GUARD": "0", "NEX5_FOUNTAIN_DEDUP": "0",
        "NEX5_L4_STAKES": "0",
    }.items():
        monkeypatch.setenv(key, value)
    from theory_x.stage6_fountain.generator import FountainGenerator
    from theory_x.stage_tom import hot_observer
    from voice.llm import VoiceClient

    monkeypatch.setitem(hot_observer._state, "counter", 2)
    writers, readers, tmp = _make_env()
    try:
        dw, dr = writers["dynamic"], readers["dynamic"]
        br = readers["beliefs"]
        response = ("The encoder measurement changed when the reference fixture moved; "
                    "repeat the calibration under the original mounting conditions to isolate the cause.")
        gen = FountainGenerator(
            sense_writer=writers["sense"], dynamic_writer=dw, dynamic_reader=dr,
            voice_client=VoiceClient(request_fn=lambda *_: {
                "choices": [{"message": {"content": response}}]
            }), beliefs_writer=writers["beliefs"], beliefs_reader=br,
            sense_reader=readers["sense"],
        )
        gen._total_fires = 1
        gen._emphasis_engine = None
        dw.write("CREATE TRIGGER refuse_hot_fire BEFORE INSERT ON fountain_events "
                 "BEGIN SELECT RAISE(ABORT,'fixture refusal'); END")
        with patch.object(gen._evaluator, "score", return_value=0.95), \
                patch.object(gen, "_maybe_substrate_voice", return_value=None), \
                patch.object(gen, "_build_prompt", return_value=("Prepared prompt.", [])):
            with pytest.raises(sqlite3.IntegrityError):
                gen.generate(_mock_dynamic_state(), br)
            assert hot_observer._state["counter"] == 2
            assert not br.read("SELECT id FROM beliefs WHERE source='hot_observer'")
            assert not dr.read("SELECT id FROM fountain_events")
            dw.write("DROP TRIGGER refuse_hot_fire")
            assert gen.generate(_mock_dynamic_state(), br) == response
        assert hot_observer._state["counter"] == 3
        assert len(br.read("SELECT id FROM beliefs WHERE source='hot_observer'")) == 1
        assert len(dr.read("SELECT id FROM fountain_events")) == 1
    finally:
        _cleanup(writers, tmp)
