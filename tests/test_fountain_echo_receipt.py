"""Echo continuity is acknowledged by the actual rendered request, not assembly."""
from threading import Event
from unittest.mock import patch

from tests.test_fountain import _make_env, _cleanup, _mock_dynamic_state


def test_wide_replacement_and_abandoned_drift_preserve_echo_until_receipt(monkeypatch):
    flags = {
        "NEX5_RECONCILE": "0", "NEX5_SUBSTRATE_EMIT": "0",
        "NEX5_TRACE_OVERLAY": "0", "NEX5_QUALITY_SYNTH": "0",
        "NEX5_SELF_NARRATIVE": "0", "NEX5_GOVERNOR_OFF": "1",
        "NEX5_MOMENTUM": "0", "NEX5_HOT_OBSERVER": "0",
        "NEX5_RETRIEVAL_TEETH": "0", "NEX5_FRAME_GATE": "0",
        "NEX5_FIRE_LANG_GUARD": "0", "NEX5_L4_STAKES": "0",
        "NEX5_FOUNTAIN_DEDUP": "0", "NEX5_WIDE_FOCUS": "0",
        "NEX5_PHRASING_ROTATE": "0", "NEX5_FRAME_DEDUP": "0",
    }
    for k, v in flags.items():
        monkeypatch.setenv(k, v)
    from theory_x.stage6_fountain import generator as g
    from voice.llm import VoiceClient

    writers, readers, tmp = _make_env()
    try:
        prompts = []

        def transport(url, payload):
            prompts.append(payload["messages"][1]["content"])
            return {"choices": [{"message": {"content":
                "The measured observation deserves a concrete follow-up."}}]}

        gen = g.FountainGenerator(
            sense_writer=writers["sense"], dynamic_writer=writers["dynamic"],
            dynamic_reader=readers["dynamic"], voice_client=VoiceClient(request_fn=transport),
            beliefs_reader=readers["beliefs"], sense_reader=readers["sense"],
        )
        anchor = "An earlier foundation observation about tactile calibration."
        gen._pending_echo_anchor = anchor
        ds = _mock_dynamic_state()
        with patch.object(gen._evaluator, "score", return_value=0.95), \
                patch.object(gen, "_maybe_substrate_voice", return_value=None):
            with patch.object(g, "_WIDE_MODES_ON", True), patch.object(
                    g, "_select_wide_mode",
                    return_value=(g._MODE_EXPLAIN, {"item": "A new encoder design"})):
                assert gen.generate(ds, readers["beliefs"])
            assert len(prompts) == 1
            assert anchor not in prompts[-1]
            assert gen._pending_echo_anchor == anchor

            stop = Event()
            original_build = gen._build_prompt
            built = []

            def abort(*args, **kwargs):
                result = original_build(*args, **kwargs)
                built.append(result[0])
                stop.set()
                return result

            with patch.object(g, "_WIDE_MODES_ON", False), patch.object(
                    gen, "_build_prompt", side_effect=abort):
                assert gen.generate(ds, readers["beliefs"], stop_event=stop) is None
            assert anchor in built[0]
            assert len(prompts) == 1
            assert gen._pending_echo_anchor == anchor

            with patch.object(g, "_WIDE_MODES_ON", False):
                assert gen.generate(ds, readers["beliefs"])
            assert len(prompts) == 2
            assert anchor in prompts[-1]
            assert gen._pending_echo_anchor is None
    finally:
        _cleanup(writers, tmp)
