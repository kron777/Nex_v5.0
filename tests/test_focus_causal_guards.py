"""Cycle 8: real Writer controls for focus identity, state and memory integrity."""
import json
from unittest.mock import patch

import pytest

from substrate import Reader, Writer, connect
from tests.test_focus_loop import _open_problem_db
from theory_x.stage7_sustained.problem_memory import ProblemMemory
from theory_x.sustained import focus_loop as fl


def test_corrupt_history_is_not_silently_replaced(tmp_path):
    path = tmp_path / "conversations.db"
    _open_problem_db(path)
    writer, reader = Writer(path, name="history-guard"), Reader(path)
    try:
        raw = '[{"text":"preserve this"},'
        writer.write("UPDATE open_problems SET observations=? WHERE id=1", (raw,))
        pm = ProblemMemory(writer, reader)
        with pytest.raises(ValueError, match="original history preserved"):
            pm.observe(1, "new tagged observation", source="problem_injection")
        with pytest.raises(ValueError, match="original history preserved"):
            fl._append_observation(reader, writer, 1, "new focus observation")
        assert reader.read_one("SELECT observations FROM open_problems WHERE id=1")[0] == raw
        writer.write("UPDATE open_problems SET observations='[]' WHERE id=1")
        assert pm.observe(1, "valid observation")
        assert json.loads(reader.read_one("SELECT observations FROM open_problems WHERE id=1")[0])[0]["text"] == "valid observation"
    finally:
        writer.close()


def test_focus_refuses_closed_target_without_disabling_deliberate_feedback(tmp_path):
    path = tmp_path / "conversations.db"
    _open_problem_db(path)
    writer, reader = Writer(path, name="focus-state-guard"), Reader(path)
    try:
        assert fl._append_observation_result(writer, 1, "open observation") == (True, 1)
        writer.write("UPDATE open_problems SET state='closed' WHERE id=1")
        before = tuple(reader.read_one("SELECT observations,last_touched_at FROM open_problems WHERE id=1"))
        assert fl._append_observation_result(writer, 1, "stale focus") == (False, 1)
        assert tuple(reader.read_one("SELECT observations,last_touched_at FROM open_problems WHERE id=1")) == before
        assert not fl._check_stuck(reader, 1)
        # ProblemMemory explicitly allows deliberate injection into closed problems.
        pm = ProblemMemory(writer, reader)
        assert pm.observe(1, "deliberate closed-problem feedback", source="problem_injection")
        assert len(json.loads(reader.read_one("SELECT observations FROM open_problems WHERE id=1")[0])) == 2
    finally:
        writer.close()


@pytest.fixture
def ping_store(tmp_path):
    path = tmp_path / "conversations.db"
    _open_problem_db(path)
    cx = connect(path)
    try:
        cx.execute("CREATE TABLE sessions (id TEXT PRIMARY KEY, started_at INTEGER, admin INTEGER, user_label TEXT)")
        cx.execute("CREATE TABLE messages (id INTEGER PRIMARY KEY, session_id TEXT, role TEXT, content TEXT, register TEXT, timestamp INTEGER)")
        cx.execute("INSERT INTO open_problems VALUES (11,'other focus','open','[]',0)")
        cx.commit()
    finally:
        cx.close()
    writer, reader = Writer(path, name="focus-ping-guard"), Reader(path)
    try:
        yield writer, reader
    finally:
        writer.close()


def test_focus_cooldown_uses_exact_problem_and_internal_session(ping_store):
    writer, reader = ping_store
    with patch.object(fl.time, "time", return_value=1000):
        assert fl._surface_to_chat(writer, 11, "other focus")
        assert fl._last_ping_age(reader, 11) == 0
        assert fl._last_ping_age(reader, 1) == 1e12
        writer.write("INSERT INTO messages (session_id,role,content,timestamp) VALUES (?,?,?,?)",
                     ("other_session", "nex", 'I keep returning to my current focus and arriving at the same place. The problem is: "test focus" (#1). Can you help me think about it?', 1000))
        assert fl._last_ping_age(reader, 1) == 1e12
    with patch.object(fl.time, "time", return_value=1100):
        assert fl._surface_to_chat(writer, 1, "test focus")
        assert fl._last_ping_age(reader, 1) == 0
        assert fl._last_ping_age(reader, 11) == 100
        assert fl._global_ping_age(reader) == 0


def test_focus_ping_does_not_reopen_closed_problem_or_repeat_transition(ping_store):
    writer, reader = ping_store
    writer.write("UPDATE open_problems SET state='closed' WHERE id=1")
    assert not fl._surface_to_chat(writer, 1, "test focus")
    assert reader.read_one("SELECT state FROM open_problems WHERE id=1")[0] == "closed"
    assert not reader.read("SELECT id FROM messages")
    assert fl._surface_to_chat(writer, 11, "other focus")
    assert not fl._surface_to_chat(writer, 11, "other focus")
    assert reader.read_one("SELECT state FROM open_problems WHERE id=11")[0] == "stuck"
    assert len(reader.read("SELECT id FROM messages")) == 1


def test_global_cooldown_is_checked_inside_actual_ping_transaction(ping_store):
    writer, reader = ping_store
    with patch.object(fl.time, "time", return_value=1000):
        assert fl._surface_to_chat(writer, 1, "test focus", global_cooldown=1200)
    # A second caller may have observed an empty notification history earlier.
    with patch.object(fl.time, "time", return_value=1001):
        assert not fl._surface_to_chat(writer, 11, "other focus", global_cooldown=1200)
        assert reader.read_one("SELECT state FROM open_problems WHERE id=11")[0] == "stuck"
        assert len(reader.read("SELECT id FROM messages")) == 1
    writer.write("UPDATE open_problems SET state='open' WHERE id=11")
    with patch.object(fl.time, "time", return_value=2201):
        assert fl._surface_to_chat(writer, 11, "other focus", global_cooldown=1200)
        assert len(reader.read("SELECT id FROM messages")) == 2
