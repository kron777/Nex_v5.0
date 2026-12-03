"""Actual Fountain caller regression for R52's prior-focal recall wire."""
from dataclasses import replace
from threading import Event
from types import SimpleNamespace
from unittest.mock import patch
import time

import pytest

from tests.test_fountain import _make_env, _cleanup, _mock_dynamic_state


@pytest.mark.parametrize("enabled", [False, True])
@pytest.mark.parametrize("render_second", [False, True])
def test_prior_completed_focal_reaches_recall_and_survives_aborted_attempt(
        enabled, render_second, monkeypatch):
    flags = {
        "NEX5_ASSOC_RECALL": "1" if enabled else "0",
        "NEX5_ASSOC_N": "1",
        "NEX5_ASSOC_POOL": "1500",
        "NEX5_OWN_CONTENT_RENDER": "1",
        "NEX5_EDGE_WEIGHTED_FOUNTAIN": "0",
        "NEX5_GOVERNOR_OFF": "1",
        "NEX5_TRACE_OVERLAY": "0",
        "NEX5_RECONCILE": "0",
        "NEX5_SUBSTRATE_EMIT": "0",
        "NEX5_FIRE_LANG_GUARD": "0",
        "NEX5_FRAME_GATE": "0",
        "NEX5_FOUNTAIN_DEDUP": "0",
        "NEX5_QUALITY_SYNTH": "0",
        "NEX5_SELF_NARRATIVE": "0",
        "NEX5_MOMENTUM": "0",
        "NEX5_L4_STAKES": "0",
        "NEX5_RETRIEVAL_TEETH": "0",
        "NEX5_HOT_OBSERVER": "0",
        "NEX5_TOPIC_GATE_SHADOW": "0",
        "NEX5_WARRANT_RECORD": "1",
    }
    for key, value in flags.items():
        monkeypatch.setenv(key, value)

    from theory_x.stage6_fountain import generator
    from theory_x.modes.modes import get_mode
    from voice.llm import VoiceClient

    monkeypatch.setattr(generator, "_WIDE_MODES_ON", True)
    writers, readers, tmp = _make_env()
    try:
        now = int(time.time())
        related = [
            "Orion encoder calibration improved the measurement",
            "Orion telemetry helped identify an earlier fault",
        ]
        unrelated = [
            "Garden watering follows the rainfall schedule",
            "Ceramic insulation reduces heat transfer",
        ]
        ids = []
        for i, content in enumerate(related + unrelated):
            ts = now - 7200 + i if i < 2 else now - 60 + i
            ids.append(writers["beliefs"].write(
                "INSERT INTO beliefs (content, tier, confidence, created_at, source, branch_id, locked) "
                "VALUES (?, 6, 0.7, ?, 'fountain_insight', ?, 0)",
                (content, ts, "branch_" + str(i)),
            ))
        stop = Event()
        prompts = []
        def transport(url, payload):
            prompts.append(payload["messages"][1]["content"])
            if len(prompts) == 2:
                stop.set()  # after receipt, before output persistence
            return {"choices": [{"message": {"content": "This observation warrants a careful comparison."}}]}

        mode = replace(get_mode("normal"), retrieval_own_n=2, retrieval_seed_n=0)
        gen = generator.FountainGenerator(
            sense_writer=writers["sense"], dynamic_writer=writers["dynamic"],
            dynamic_reader=readers["dynamic"], voice_client=VoiceClient(request_fn=transport),
            beliefs_reader=readers["beliefs"], sense_reader=readers["sense"],
            mode_state=SimpleNamespace(current=lambda: mode),
        )
        topics = ["Orion encoder calibration", "Archive indexing", "Thermal insulation"]
        choices = [(generator._MODE_EXPLAIN, {"item": topic}) for topic in topics]
        ds = _mock_dynamic_state()
        # Control the selected subject and readiness, but do not replace
        # generate(), prompt construction, associative selection, or retrieval.
        with patch.object(generator, "_select_wide_mode", side_effect=choices), \
                patch.object(gen._evaluator, "score", return_value=0.95), \
                patch.object(gen, "_maybe_substrate_voice", return_value=None):
            assert gen.generate(ds, readers["beliefs"])
            assert gen._recall_focal_item == topics[0]
            assert all(text not in prompts[0] for text in related)

            monkeypatch.setenv("NEX5_OWN_CONTENT_RENDER", "1" if render_second else "0")
            assert gen.generate(ds, readers["beliefs"], stop_event=stop) is None
            assert stop.is_set()
            assert gen._last_focal_item == topics[1]
            assert gen._recall_focal_item == topics[0]
            assert readers["dynamic"].read_one(
                "SELECT COUNT(*) AS n FROM fountain_events"
            )["n"] == 1
            stop.clear()
            monkeypatch.setenv("NEX5_OWN_CONTENT_RENDER", "1")

            assert gen.generate(ds, readers["beliefs"])
            assert gen._recall_focal_item == topics[2]
            assert len(prompts) == 3
            assert (related[0] in prompts[1]) == (enabled and render_second)
            # Transport acknowledged the first recall only if it was rendered.
            # An unrendered selection must remain eligible on the next attempt.
            expected = 1 if render_second else 0
            assert (related[expected] in prompts[2]) == enabled
            assert related[1 - expected] not in prompts[2]
            rows = readers["dynamic"].read(
                "SELECT id, focal_item FROM fountain_events ORDER BY id"
            )
            assert [r["focal_item"] for r in rows] == [topics[0], topics[2]]
            received = {r["belief_id"] for r in readers["dynamic"].read(
                "SELECT belief_id FROM fountain_retrieval_log WHERE fire_id=? AND slot='own_render'",
                (rows[-1]["id"],),
            )}
            assert (ids[expected] in received) == enabled

            # Explicit cadence control for the no-focal quiescent route.
            gen._total_fires = 4
            assert gen.generate(ds, readers["beliefs"])
            assert len(prompts) == 3
            assert gen._recall_focal_item is None
            assert gen._last_focal_item is None
    finally:
        _cleanup(writers, tmp)


def test_sparse_recency_fallback_does_not_duplicate_dedicated_recall(monkeypatch):
    monkeypatch.setenv("NEX5_ASSOC_RECALL", "1")
    monkeypatch.setenv("NEX5_ASSOC_N", "1")
    monkeypatch.setenv("NEX5_GOVERNOR_OFF", "1")
    monkeypatch.setenv("NEX5_EDGE_WEIGHTED_FOUNTAIN", "0")
    monkeypatch.setenv("NEX5_QUALITY_SYNTH", "0")
    monkeypatch.setenv("NEX5_SELF_NARRATIVE", "0")
    from theory_x.stage6_fountain.generator import FountainGenerator
    from voice.llm import VoiceClient
    writers, readers, tmp = _make_env()
    try:
        bid = writers["beliefs"].write(
            "INSERT INTO beliefs (content, tier, confidence, created_at, source, branch_id, locked) "
            "VALUES (?, 6, 0.7, ?, 'fountain_insight', 'robotics', 0)",
            ("Orion encoder calibration", int(time.time()) - 3600),
        )
        gen = FountainGenerator(
            sense_writer=writers["sense"], dynamic_writer=writers["dynamic"],
            dynamic_reader=readers["dynamic"], voice_client=VoiceClient(request_fn=lambda *_: None),
            beliefs_reader=readers["beliefs"],
        )
        gen._recall_focal_item = "Orion encoder"
        rows = gen._retrieve_context_beliefs(own_n=3, seed_n=0)
        assert [r["id"] for r in rows].count(bid) == 1
    finally:
        _cleanup(writers, tmp)
