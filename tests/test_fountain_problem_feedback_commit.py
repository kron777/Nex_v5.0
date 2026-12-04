"""Problem feedback is attributed only to a completed normal Fountain event."""
import sqlite3
from unittest.mock import patch

import pytest

from tests.test_fountain import _make_env, _cleanup, _mock_dynamic_state


def test_problem_feedback_waits_for_core_event_commit(monkeypatch):
    flags = {
        "NEX5_RECONCILE": "0", "NEX5_SUBSTRATE_EMIT": "0",
        "NEX5_TRACE_OVERLAY": "0", "NEX5_QUALITY_SYNTH": "0",
        "NEX5_SELF_NARRATIVE": "0", "NEX5_GOVERNOR_OFF": "1",
        "NEX5_MOMENTUM": "0", "NEX5_HOT_OBSERVER": "0",
        "NEX5_RETRIEVAL_TEETH": "0", "NEX5_FRAME_GATE": "0",
        "NEX5_FIRE_LANG_GUARD": "0", "NEX5_FOUNTAIN_DEDUP": "0",
        "NEX5_L4_STAKES": "0",
    }
    for k, v in flags.items():
        monkeypatch.setenv(k, v)
    from theory_x.stage6_fountain import generator as g
    from theory_x.stage7_sustained.problem_memory import ProblemMemory
    from voice.llm import VoiceClient

    writers, readers, tmp = _make_env()
    try:
        pm = ProblemMemory(writers["conversations"], readers["conversations"])
        pid = pm.open("Encoder calibration question", "Which test measures repeatability?")
        assert pid is not None
        dw, dr = writers["dynamic"], readers["dynamic"]
        prompts = []
        response = "Compare repeated encoder readings against a fixed reference measurement."

        def transport(url, payload):
            prompts.append(payload["messages"][1]["content"])
            return {"choices": [{"message": {"content": response}}]}

        gen = g.FountainGenerator(
            sense_writer=writers["sense"], dynamic_writer=dw, dynamic_reader=dr,
            voice_client=VoiceClient(request_fn=transport), beliefs_reader=readers["beliefs"],
            sense_reader=readers["sense"], conversations_reader=readers["conversations"],
            problem_memory=pm,
        )
        gen._emphasis_engine = None
        with patch.object(g, "_WIDE_MODES_ON", False), \
                patch.object(gen._evaluator, "score", return_value=0.95), \
                patch.object(gen, "_maybe_substrate_voice", return_value=None), \
                patch.object(pm, "select_for_injection", return_value=pm.resume(pid)):
            dw.write("CREATE TRIGGER refuse_fire BEFORE INSERT ON fountain_events "
                     "BEGIN SELECT RAISE(ABORT,'fixture core refusal'); END")
            with pytest.raises(sqlite3.IntegrityError):
                gen.generate(_mock_dynamic_state(), readers["beliefs"])
            assert "Encoder calibration question" in prompts[-1]
            assert pm.resume(pid)["observations"] == []
            assert gen._last_problem_injection_ts == 0.0
            assert not dr.read("SELECT id FROM fountain_events")

            dw.write("DROP TRIGGER refuse_fire")
            assert gen.generate(_mock_dynamic_state(), readers["beliefs"]) == response
        observations = pm.resume(pid)["observations"]
        assert len(observations) == 1
        assert observations[0]["text"] == response
        assert observations[0]["source"] == "problem_injection"
        assert gen._last_problem_injection_ts > 0
        assert len(dr.read("SELECT id FROM fountain_events")) == 1
    finally:
        _cleanup(writers, tmp)
