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


def test_changed_evidence_invalidates_stuck_decision(focus, monkeypatch):
    w = focus.writers["conversations"]
    def change(*args, **kwargs):
        w.write("UPDATE open_problems SET observations='[1]'")
        return True
    monkeypatch.setattr(fl, "_check_stuck", change)
    result = fl.focus_tick(focus)
    assert not result["stuck"] and result["focus"] == 1
    assert not focus.readers["conversations"].read("SELECT * FROM messages")


@pytest.mark.parametrize("table", ["messages", "sessions"])
def test_ignored_ping_rolls_back_state_and_session(focus, table):
    w, r = focus.writers["conversations"], focus.readers["conversations"]
    w.write(f"CREATE TRIGGER miss BEFORE INSERT ON {table} BEGIN SELECT RAISE(IGNORE); END")
    with pytest.raises(RuntimeError):
        fl._surface_to_chat(w, 1, "test focus")
    assert r.read_one("SELECT state FROM open_problems")[0] == "open"
    assert not r.read("SELECT * FROM sessions")


def test_invalid_similarity_never_counts_as_stuck(focus, monkeypatch):
    from theory_x.diversity import embeddings
    monkeypatch.setattr(embeddings, "embed", lambda t: t)
    monkeypatch.setattr(embeddings, "cosine", lambda *_: float("nan"))
    r = focus.readers["conversations"]
    assert not fl._check_stuck(r, 1, snapshot=json.dumps([{"text": "a"}] * 3))
    assert not fl._check_stuck(r, 1, snapshot='[{},null,5]')


def test_future_ping_does_not_silence_present(focus, monkeypatch):
    w, r = focus.writers["conversations"], focus.readers["conversations"]
    monkeypatch.setattr(time, "time", lambda: 9000)
    assert fl._surface_to_chat(w, 1, "test focus")
    w.write("UPDATE open_problems SET state='open'")
    monkeypatch.setattr(time, "time", lambda: 1000)
    assert fl._global_ping_age(r) == fl._last_ping_age(r, 1) == 1e12
    assert fl._surface_to_chat(w, 1, "test focus", global_cooldown=1200)


@pytest.mark.parametrize("value", ["bad", "nan", "inf", "-1"])
def test_invalid_cooldown_reverts_to_default(monkeypatch, value):
    monkeypatch.setenv("NEX5_FOCUS_PING_GLOBAL_COOLDOWN", value)
    assert fl._configured_cooldown() == fl.GLOBAL_PING_COOLDOWN_SECONDS
