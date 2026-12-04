import json
import time

import pytest

from substrate import Reader, Writer, db_paths
from substrate.init_db import init_all
from theory_x.world_bridge import selector as wb


@pytest.fixture
def bridge(tmp_path, monkeypatch):
    monkeypatch.setenv("NEX5_DATA_DIR", str(tmp_path))
    init_all()
    paths = db_paths()
    w, s = Writer(paths["beliefs"]), Writer(paths["sense"])
    def make():
        return wb.WorldBridgeSelector(str(paths["sense"]), str(paths["beliefs"]),
                                      beliefs_writer=w)
    def add(stream="news.test", payload=None, offset=0):
        s.write("INSERT INTO sense_events(stream,payload,provenance,timestamp) VALUES(?,?,?,?)",
                (stream, json.dumps(payload if payload is not None else {"title": "encoder"}),
                 "test", int(time.time()) + offset))
    try:
        yield make, add, w, Reader(paths["beliefs"])
    finally:
        w.close()
        s.close()


def render(stage):
    return "\n".join("  - " + e["formatted_text"] for e in stage.events)


def test_only_deliveries_survive_restart(bridge):
    make, add, w, r = bridge
    add()
    make().stage_for_prompt()
    sel = make()
    a = sel.stage_for_prompt()
    assert a.events and sel.acknowledge_delivery(a, render(a))
    assert make().stage_for_prompt().events == []


def test_receipt_failure_rolls_back_and_retries(bridge):
    make, add, w, r = bridge
    add()
    sel = make()
    a = sel.stage_for_prompt()
    w.write("CREATE TRIGGER miss BEFORE INSERT ON world_bridge_recent BEGIN SELECT RAISE(IGNORE); END")
    assert not sel.acknowledge_delivery(a, render(a))
    assert not a.acknowledged and not sel._recent_fingerprints
    assert r.read_one("SELECT injected FROM world_bridge_log")[0] == 0
    w.write("DROP TRIGGER miss")
    assert sel.acknowledge_delivery(a, render(a))


def test_receipt_requires_exact_rendered_line(bridge):
    make, add, _, _ = bridge
    add()
    sel = make()
    a = sel.stage_for_prompt()
    assert not sel.acknowledge_delivery(a, render(a) + " extra")
    assert sel.acknowledge_delivery(a, render(a))


def test_receipt_bound_to_selector_and_logged_payload(bridge):
    make, add, w, r = bridge
    add()
    sel = make()
    a = sel.stage_for_prompt()
    assert not make().acknowledge_delivery(a, render(a))
    a.events[0]["formatted_text"] = "changed"
    assert not sel.acknowledge_delivery(a, render(a))
    assert not r.read("SELECT * FROM world_bridge_log WHERE injected=1")


def test_competing_stages_cannot_both_claim_delivery(bridge):
    make, add, w, r = bridge
    add()
    left, right = make(), make()
    a, b = left.stage_for_prompt(), right.stage_for_prompt()
    assert left.acknowledge_delivery(a, render(a))
    assert not right.acknowledge_delivery(b, render(b))
    assert right.stage_for_prompt().events == []
    assert len(r.read("SELECT * FROM world_bridge_log WHERE injected=1")) == 1


def test_same_second_poll_batch_does_not_collapse_cadence(bridge):
    make, add, _, _ = bridge
    for _ in range(10):
        add(offset=-150)
    add(offset=-90)
    sel = make()
    assert sel._compute_stream_cadences(time.time())["news.test"] == 60
    assert sel.stage_for_prompt().events


def test_identity_frozen_even_for_equal_timestamp_insert(bridge, monkeypatch):
    make, add, _, _ = bridge
    monkeypatch.setattr(time, "time", lambda: 10000)
    add()
    sel = make()
    streams = sel._identify_active_streams()
    add(payload={"title": "different"})
    assert sel._pick_events(streams)[0]["id"] == streams[0]["id"]
    assert "encoder" in sel._pick_events(streams)[0]["payload"]
    assert "different" in sel.stage_for_prompt().events[0]["formatted_text"]


def test_dedup_does_not_spend_selection_slots(bridge):
    make, add, _, _ = bridge
    add("news.eligible", {"title": "older unique report"}, -10)
    for i in range(6):
        add(f"news.duplicate{i}")
    events = make().stage_for_prompt().events
    assert len(events) == 2 and "older unique" in events[-1]["formatted_text"]


def test_budget_includes_bullets_and_skips_oversized_entries(bridge, monkeypatch):
    make, add, _, _ = bridge
    add("news.huge", {"title": "x" * 100})
    add("news.ok", {"title": "small"}, -1)
    add("news.last", {"title": "last"}, -2)
    monkeypatch.setattr(wb, "TOTAL_INJECTION_CHAR_BUDGET", 24)
    stage = make().stage_for_prompt()
    assert render(stage) == "  - [news] small"


def test_only_renderable_internal_events_spend_quota(bridge):
    make, add, _, _ = bridge
    add("internal.meta_awareness", [])
    add("internal.temporal", {"iso": "today"}, -1)
    add("internal.interoception", {"total_beliefs": 7, "locked_beliefs": 1}, -2)
    add("internal.proprioception", {"title": "later"}, -3)
    assert [e["stream"] for e in make().stage_for_prompt().events] == [
        "internal.temporal", "internal.interoception"]


def test_replay_history_is_bounded_by_ack_order(bridge, monkeypatch):
    make, add, w, r = bridge
    monkeypatch.setattr(wb, "DEDUP_HISTORY_SIZE", 2)
    sel = make()
    for title in ("first", "second", "third"):
        add(payload={"title": title})
        stage = sel.stage_for_prompt()
        assert sel.acknowledge_delivery(stage, render(stage))
    assert r.count("world_bridge_recent") == 2
    add(payload={"title": "first"})
    assert make().stage_for_prompt().events[0]["formatted_text"] == "[news] first"
