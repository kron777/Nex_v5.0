"""Normal prompt attribution is not inherited by alternate emitters."""
from unittest.mock import Mock, patch
from tests.test_fountain import _make_env, _cleanup, _mock_dynamic_state


def test_substrate_emit_does_not_credit_unused_normal_prompt(monkeypatch):
    for key, value in {
        "NEX5_RECONCILE": "0", "NEX5_SUBSTRATE_EMIT": "0",
        "NEX5_TRACE_OVERLAY": "0", "NEX5_QUALITY_SYNTH": "0",
        "NEX5_SELF_NARRATIVE": "0", "NEX5_GOVERNOR_OFF": "1",
        "NEX5_MOMENTUM": "0", "NEX5_HOT_OBSERVER": "0",
        "NEX5_RETRIEVAL_TEETH": "0", "NEX5_FRAME_GATE": "0",
        "NEX5_FIRE_LANG_GUARD": "0", "NEX5_FOUNTAIN_DEDUP": "0",
        "NEX5_L4_STAKES": "0",
    }.items():
        monkeypatch.setenv(key, value)
    from theory_x.stage6_fountain.generator import FountainGenerator
    from voice.llm import VoiceClient

    writers, readers, tmp = _make_env()
    try:
        dw, dr = writers["dynamic"], readers["dynamic"]
        br = readers["beliefs"]
        transport = Mock(return_value={"choices": [{"message": {
            "content": "The measured encoder observation is concrete and repeatable."
        }}]})
        gen = FountainGenerator(
            sense_writer=writers["sense"], dynamic_writer=dw, dynamic_reader=dr,
            voice_client=VoiceClient(request_fn=transport),
            beliefs_reader=br, sense_reader=readers["sense"],
        )
        gen._total_fires = 1
        gen._emphasis_engine = None
        gen._crystallizer = Mock()
        gen._crystallizer.crystallize.return_value = None

        def build(*args, **kwargs):
            gen._last_fire_mode = "EXPLAIN"
            gen._last_focal_item = "unused normal focal item"
            gen._last_prompt_blocks = gen._prompt_block_manifest("Normal prompt")
            return "Normal prompt", [(123, "own_sense", 1, None)]

        with patch.object(gen._evaluator, "score", return_value=0.95), \
                patch.object(gen, "_maybe_substrate_voice", return_value=None), \
                patch.object(gen, "_build_prompt", side_effect=build):
            assert gen.generate(_mock_dynamic_state(), br)
            first = dr.read_one("SELECT id,mode,focal_item FROM fountain_events ORDER BY id DESC LIMIT 1")
            assert first["focal_item"] == "unused normal focal item"
            assert len(dr.read("SELECT id FROM fountain_retrieval_log WHERE fire_id=?", (first["id"],))) == 1
            assert len(dr.read("SELECT fire_id FROM fountain_prompt_blocks WHERE fire_id=?", (first["id"],))) == 1
            assert gen._crystallizer.crystallize.call_args.kwargs["retained_candidate_id"] == 123
            assert transport.call_count == 1

            monkeypatch.setenv("NEX5_SUBSTRATE_EMIT", "1")
            with patch("theory_x.substrate.activation.get_top_activated", return_value=[
                {"belief_id": 321, "content": "A different activated observation",
                 "eff_activation": 0.9, "tier": 3}
            ]):
                assert gen.generate(_mock_dynamic_state(), br).startswith("[substrate emit]")
            second = dr.read_one("SELECT id,mode,focal_item FROM fountain_events ORDER BY id DESC LIMIT 1")
            assert second["id"] != first["id"]
            assert second["mode"] is None and second["focal_item"] is None
            assert not dr.read("SELECT id FROM fountain_retrieval_log WHERE fire_id=?", (second["id"],))
            assert not dr.read("SELECT fire_id FROM fountain_prompt_blocks WHERE fire_id=?", (second["id"],))
            assert gen._crystallizer.crystallize.call_args.kwargs["retained_candidate_id"] is None
            assert gen._crystallizer.crystallize.call_args.kwargs["focal_item"] is None
            assert transport.call_count == 1
    finally:
        _cleanup(writers, tmp)
