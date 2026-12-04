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
    assert len(r.read("SELECT * FROM world_bridge_log WHERE injected=1")) == 1
