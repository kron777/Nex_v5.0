"""Normal Fountain transport is the receiving boundary for a dormant handoff."""
from threading import Event
from unittest.mock import patch
import time

import pytest

from tests.test_fountain import _make_env, _cleanup, _mock_dynamic_state
from theory_x.diversity import reanimate


@pytest.mark.parametrize("restart", [False, True])
def test_dormant_candidate_survives_abandoned_real_prompt_and_reaches_transport(monkeypatch, restart):
    for key, val in {
        "NEX5_GOVERNOR_OFF": "1", "NEX5_TRACE_OVERLAY": "0",
        "NEX5_RECONCILE": "0", "NEX5_SUBSTRATE_EMIT": "0",
        "NEX5_FIRE_LANG_GUARD": "0", "NEX5_FRAME_GATE": "0",
        "NEX5_FOUNTAIN_DEDUP": "0", "NEX5_QUALITY_SYNTH": "0",
        "NEX5_SELF_NARRATIVE": "0", "NEX5_MOMENTUM": "0",
        "NEX5_L4_STAKES": "0", "NEX5_RETRIEVAL_TEETH": "0",
        "NEX5_HOT_OBSERVER": "0", "NEX5_TOPIC_GATE_SHADOW": "0",
        "NEX5_OWN_CONTENT_RENDER": "0", "NEX5_ASSOC_RECALL": "0",
        "NEX5_EDGE_WEIGHTED_FOUNTAIN": "0",
    }.items():
        monkeypatch.setenv(key, val)
    monkeypatch.setattr(reanimate, "_pending_reanimation", None)
    from theory_x.stage6_fountain.generator import FountainGenerator
    from voice.llm import VoiceClient
    writers, readers, tmp = _make_env()
    try:
        content = "A dormant encoder reading from the archived actuator calibration."
        bid = writers["beliefs"].write(
            "INSERT INTO beliefs (content,tier,confidence,created_at,source,locked) "
            "VALUES (?,5,0.7,?,'dormant_fixture',0)",
            (content, int(time.time()) - 7200),
        )
        candidate = {"belief_id": bid, "content": content}
        if restart:
            writers["beliefs"].write(
                "INSERT INTO dormant_beliefs(belief_id,last_active_at,dormancy_score,flagged_at) "
                "VALUES(?,?,1,?)", (bid, time.time() - 7100, time.time()),
            )
            assert reanimate.wake_one(writers["beliefs"], readers["beliefs"]) == candidate
            monkeypatch.setattr(reanimate, "_pending_reanimation", None)
        else:
            monkeypatch.setattr(reanimate, "_pending_reanimation", candidate)
        prompts = []
        def transport(url, payload):
            prompts.append(payload["messages"][1]["content"])
            return {"choices": [{"message": {"content": "The archived calibration deserves another comparison."}}]}
        gen = FountainGenerator(
            sense_writer=writers["sense"], dynamic_writer=writers["dynamic"],
            dynamic_reader=readers["dynamic"], voice_client=VoiceClient(request_fn=transport),
            beliefs_reader=readers["beliefs"], sense_reader=readers["sense"],
            beliefs_writer=writers["beliefs"] if restart else None,
        )
        gen._emphasis_engine = None
        gen._total_fires = 20
        ds = _mock_dynamic_state()
        stop = Event()
        real_build = gen._build_prompt
        built = []
        def abandon(*args, **kwargs):
            result = real_build(*args, **kwargs)
            built.append(result)
            stop.set()
            return result
        with patch.object(gen._evaluator, "score", return_value=0.95), \
                patch.object(gen, "_maybe_substrate_voice", return_value=None):
            with patch.object(gen, "_build_prompt", side_effect=abandon):
                assert gen.generate(ds, readers["beliefs"], stop_event=stop) is None
            assert content in built[0][0]
            assert not prompts
            assert reanimate.peek_reanimated() == candidate
            if restart:
                assert readers["beliefs"].count("dormant_handoff") == 1
            else:
                assert reanimate.peek_reanimated() is candidate
            stop.clear()
            assert gen.generate(ds, readers["beliefs"], stop_event=stop)
        assert content in prompts[0]
        assert reanimate.peek_reanimated() is None
        assert readers["beliefs"].count("dormant_handoff") == 0
        assert readers["dynamic"].read_one(
            "SELECT belief_id FROM fountain_retrieval_log "
            "WHERE belief_id=? AND slot='dormant_reanimation'", (bid,)
        ) is not None
    finally:
        _cleanup(writers, tmp)
