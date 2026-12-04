"""Cross-wire regression: resumption -> rendered memory -> restraint -> receiver.

Use the actual generator, builder, selector, seeder and canonical stores.
Readiness and model transport are controlled; unrelated substrate-voice,
crystallization, activation writes and residue are not part of this fixture.
A fresh generator instance is not a complete process restart.
"""
from dataclasses import replace
import json
import time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from tests.test_fountain import _make_env, _cleanup, _mock_dynamic_state


@pytest.mark.parametrize("arm", ["repeat", "changed", "tracked", "tracked_abort", "exempt"])
def test_resumption_and_stillness_composed_receiving_path(arm, monkeypatch):
    # Control feature variants rather than depending on the operator's flags.
    flags = {
        "NEX5_OWN_CONTENT_RENDER": "1",
        "NEX5_WARRANT_RECORD": "0",  # valid history must survive even without warrant logging
        "NEX5_ASSOC_RECALL": "0",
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
    }
    for key, value in flags.items():
        monkeypatch.setenv(key, value)

    from theory_x.stage6_fountain import generator
    from theory_x.stage6_fountain.stillness import OWN_CONTENT_SLOTS
    from theory_x.memory.resumption import ResumptionSeeder
    from theory_x.signals.detectors import CoOccurrenceDetector
    from theory_x.world_bridge.selector import WorldBridgeSelector
    from theory_x.modes.modes import get_mode
    from voice.llm import VoiceClient
    from substrate import db_paths

    monkeypatch.setattr(generator, "_WIDE_MODES_ON", False)
    writers, readers, tmp = _make_env()
    try:
        paths = db_paths()
        now = int(time.time())
        old = now - 7200
        # Three distinct rendered texts; old pair shares an entity across branches.
        past = [
            ("Orion calibration remembered from encoder observations", "robotics"),
            ("Orion measurement recalled from telescope observations", "physics"),
            ("Quiet maintenance routines preserve mechanical reliability", "systems"),
        ]
        newer = [
            ("Garden irrigation follows the rainfall schedule", "ecology"),
            ("Archive indexing benefits from consistent document names", "language"),
            ("Ceramic insulation reduces heat transfer between surfaces", "materials"),
        ]
        def insert(items, created_at):
            return [writers["beliefs"].write(
                "INSERT INTO beliefs (content, tier, confidence, created_at, source, branch_id, locked) "
                "VALUES (?, 6, 0.7, ?, 'fountain_insight', ?, 0)",
                (content, created_at, branch),
            ) for content, branch in items]

        old_ids = set(insert(past, old))
        prompts = []
        replies = iter([
            "The old observations invite a measured comparison.",
            "A different observation can now guide the next inquiry.",
        ])
        def transport(url, payload):
            prompts.append(payload["messages"][1]["content"])
            return {"choices": [{"message": {"content": next(replies)}}]}

        # Keep a real voice transport boundary, but supply deterministic responses.
        mode = replace(get_mode("normal"), retrieval_own_n=3, retrieval_seed_n=0)
        def make_generator():
            selector = WorldBridgeSelector(
                str(paths["sense"]), str(paths["beliefs"]),
                sense_reader=readers["sense"], beliefs_writer=writers["beliefs"],
            )
            return generator.FountainGenerator(
                sense_writer=writers["sense"], dynamic_writer=writers["dynamic"],
                dynamic_reader=readers["dynamic"], voice_client=VoiceClient(request_fn=transport),
                beliefs_reader=readers["beliefs"], sense_reader=readers["sense"],
                mode_state=SimpleNamespace(current=lambda: mode),
                world_bridge_selector=selector,
            )

        ds = _mock_dynamic_state()
        def fire(gen):
            with patch.object(gen._evaluator, "score", return_value=0.75), \
                    patch.object(gen, "_maybe_substrate_voice", return_value=None):
                return gen.generate(ds, readers["beliefs"])

        def own_ids(fire_id):
            return {row["belief_id"] for row in readers["dynamic"].read(
                "SELECT belief_id, slot FROM fountain_retrieval_log WHERE fire_id=?",
                (fire_id,),
            ) if row["slot"] in OWN_CONTENT_SLOTS}

        def events():
            return readers["dynamic"].read(
                "SELECT id, thought, stillness_reason FROM fountain_events ORDER BY id"
            )

        original = make_generator()
        assert fire(original) == "The old observations invite a measured comparison."
        assert len(prompts) == 1
        first_id = events()[-1]["id"]
        assert own_ids(first_id) == old_ids
        new_ids = set(insert(newer, now - 60))

        if arm != "changed":
            snapshot = Path(tmp) / "state_snapshot.json"
            snapshot.write_text(json.dumps({
                "snapshot_ts": now, "recent_belief_ids": sorted(old_ids),
            }), encoding="utf-8")
            result = ResumptionSeeder(
                str(paths["beliefs"]), str(paths["probes"]), str(snapshot),
                beliefs_writer=writers["beliefs"], probes_writer=writers["probes"],
            ).run()
            assert result["executed"] and result["promoted_count"] == 3

        # Compare a newly constructed receiver with the persisted prior fire.
        gen = make_generator()
        assert own_ids(first_id) == old_ids
        for bid in old_ids:
            row = readers["beliefs"].read_one(
                "SELECT created_at, last_resumed_at FROM beliefs WHERE id=?", (bid,),
            )
            assert row["created_at"] == old
            assert (row["last_resumed_at"] is not None) == (arm != "changed")
        assert not any("Orion" in s.entities for s in CoOccurrenceDetector(
            readers["beliefs"]).detect())

        if arm in ("tracked", "tracked_abort", "exempt"):
            stream = "internal.temporal" if arm == "exempt" else "ai_research.arxiv"
            payload = ({"iso_local": "2026-12-03T12:00:00"} if arm == "exempt"
                       else {"title": "Distinctive new encoder calibration report"})
            writers["sense"].write(
                "INSERT INTO sense_events (stream, payload, provenance, timestamp) VALUES (?,?,?,?)",
                (stream, json.dumps(payload), "fixture", int(time.time())),
            )

        if arm == "tracked_abort":
            from threading import Event
            stop = Event()
            original_build = gen._build_prompt

            def aborted_build(*args, **kwargs):
                result = original_build(*args, **kwargs)
                stop.set()
                return result

            with patch.object(gen._evaluator, "score", return_value=0.75), \
                    patch.object(gen, "_maybe_substrate_voice", return_value=None), \
                    patch.object(gen, "_build_prompt", side_effect=aborted_build):
                assert gen.generate(ds, readers["beliefs"], stop_event=stop) is None
            assert len(prompts) == 1
            assert not gen._world_bridge_selector._recent_fingerprints
            receipt = readers["beliefs"].read_one(
                "SELECT injected FROM world_bridge_log ORDER BY id DESC LIMIT 1"
            )
            assert receipt["injected"] == 0

        if arm in ("repeat", "exempt"):
            for count in range(1, 4):
                assert fire(gen) is None
                assert len(prompts) == 1
                assert gen._consecutive_stillness == count
                assert events()[-1]["thought"] == ""
                assert events()[-1]["stillness_reason"] == "duplicate_retrieval"
            assert fire(gen) == "A different observation can now guide the next inquiry."
            assert len(prompts) == 2
            assert "quiet for the last 3 cycles" in prompts[-1]
            assert events()[-1]["stillness_reason"] == "force_fire"
            assert gen._consecutive_stillness == 0
            assert own_ids(events()[-1]["id"]) == old_ids
            holds = readers["dynamic"].read(
                "SELECT reason, consecutive_stillness_count, jaccard "
                "FROM stillness_log ORDER BY id"
            )
            assert [h["reason"] for h in holds] == [
                "duplicate_retrieval", "duplicate_retrieval", "duplicate_retrieval", "force_fire",
            ]
            assert [h["consecutive_stillness_count"] for h in holds] == [1, 2, 3, 3]
            assert all(h["jaccard"] == 1.0 for h in holds)
        else:
            assert fire(gen) == "A different observation can now guide the next inquiry."
            assert len(prompts) == 2
            assert events()[-1]["stillness_reason"] is None
            assert own_ids(events()[-1]["id"]) == (new_ids if arm == "changed" else old_ids)
            if arm in ("tracked", "tracked_abort"):
                assert "Distinctive new encoder calibration report" in prompts[-1]
                receipt = readers["beliefs"].read_one(
                    "SELECT injected,notes FROM world_bridge_log ORDER BY id DESC LIMIT 1"
                )
                assert receipt["injected"] == 1
                assert "response_acknowledged" in receipt["notes"]
                # The real selector consumes the fingerprint once. No third model
                # request should occur when that same event is selected again.
                assert fire(gen) is None
                assert len(prompts) == 2
                assert events()[-1]["stillness_reason"] == "duplicate_retrieval"

        # Original acquisition time remains intact after all receiver decisions.
        for bid in old_ids:
            assert readers["beliefs"].read_one(
                "SELECT created_at FROM beliefs WHERE id=?", (bid,)
            )["created_at"] == old
    finally:
        _cleanup(writers, tmp)
