import json
import time
from types import SimpleNamespace

import pytest

from substrate import Reader, Writer, db_paths
from substrate.init_db import init_all
from theory_x.sustained import focus_loop as fl


@pytest.fixture
def focus(tmp_path, monkeypatch):
    monkeypatch.setenv("NEX5_DATA_DIR", str(tmp_path))
    init_all()
    paths = db_paths()
    w = {name: Writer(paths[name]) for name in ("beliefs", "dynamic", "conversations")}
    r = {name: Reader(paths[name]) for name in w}
    try:
        w["conversations"].write(
            "INSERT INTO open_problems(title,description,created_at,last_touched_at) "
            "VALUES('test focus','example',1,1)")
        yield SimpleNamespace(writers=w, readers=r)
    finally:
        for writer in w.values():
            writer.close()


def test_absent_focus_clears_persisted_pointer(focus):
    assert fl.focus_tick(focus)["focus"] == 1
    focus.writers["conversations"].write("UPDATE open_problems SET state='closed'")
    assert fl.focus_tick(focus)["focus"] is None
    assert not focus.readers["dynamic"].read("SELECT * FROM current_focus")


def test_stale_selection_is_not_published(focus, monkeypatch):
    focus.writers["conversations"].write("UPDATE open_problems SET state='closed'")
    monkeypatch.setattr(fl, "_pick_focus", lambda *_: (1, "test focus", 1))
    assert fl.focus_tick(focus)["focus"] is None
    assert not focus.readers["dynamic"].read("SELECT * FROM current_focus")


def test_rename_during_observation_does_not_misattribute_thought(focus, monkeypatch):
    def rename(reader):
        focus.writers["conversations"].write("UPDATE open_problems SET title='other topic'")
        return "test focus " * 40
    monkeypatch.setattr(fl, "_latest_fountain_thought", rename)
    result = fl.focus_tick(focus)
    assert result["obs_added"] == 0 and result["focus"] is None
    assert not focus.readers["dynamic"].read("SELECT * FROM current_focus")


def test_malformed_history_is_not_published_as_zero(focus):
    focus.writers["conversations"].write("UPDATE open_problems SET observations='{}'")
    assert fl.focus_tick(focus)["focus"] is None
    assert not focus.readers["dynamic"].read("SELECT * FROM current_focus")


def test_keyword_wildcards_are_literal(focus):
    focus.writers["conversations"].write("UPDATE open_problems SET title='a_b'")
    focus.writers["beliefs"].write(
        "INSERT INTO beliefs(content,tier,confidence,created_at,source,locked) "
        "VALUES('axb',5,.8,1,'fixture',0)")
    assert fl.focus_tick(focus)["connections"] == 0
