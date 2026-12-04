import json
import time

import pytest

from substrate import Reader, Writer
from tests.test_focus_loop import _open_problem_db
from theory_x.stage7_sustained.observation_append import append_observation


@pytest.fixture
def history(tmp_path):
    path = tmp_path / "history.db"
    _open_problem_db(path)
    w = Writer(path)
    try:
        yield w, Reader(path)
    finally:
        w.close()


@pytest.mark.parametrize("raw", ["", '[{"text":null}]', '[1,"legacy"]', '[{}]', '[" "]'])
def test_damaged_entries_are_never_rewritten(history, raw):
    w, r = history
    w.write("UPDATE open_problems SET observations=?", (raw,))
    with pytest.raises(ValueError, match="original history preserved"):
        append_observation(w, 1, "new", max_observations=1)
    assert r.read_one("SELECT observations FROM open_problems")[0] == raw


def test_blank_input_does_not_touch_history(history):
    w, r = history
    assert append_observation(w, 1, " \n\t") == (False, 0)
    assert r.read_one("SELECT last_touched_at FROM open_problems")[0] == 0


def test_ignored_update_reports_committed_count(history):
    w, r = history
    w.write("CREATE TRIGGER miss BEFORE UPDATE ON open_problems BEGIN SELECT RAISE(IGNORE); END")
    assert append_observation(w, 1, "new") == (False, 0)


def test_clock_rollback_keeps_lru_monotonic_and_legacy_text(history, monkeypatch):
    w, r = history
    w.write("""UPDATE open_problems SET last_touched_at=50, observations='["older"]'""")
    monkeypatch.setattr(time, "time", lambda: 42)
    assert append_observation(w, 1, "new") == (True, 2)
    row = r.read_one("SELECT last_touched_at,observations FROM open_problems")
    assert row[0] == 50
    assert json.loads(row[1]) == ["older", {"text": "new", "ts": 42}]


@pytest.mark.parametrize("limit", [0, -1, True, 1.5])
def test_invalid_retention_cannot_truncate_history(history, limit):
    w, r = history
    assert append_observation(w, 1, "old") == (True, 1)
    with pytest.raises(ValueError):
        append_observation(w, 1, "new", max_observations=limit)
    assert len(json.loads(r.read_one("SELECT observations FROM open_problems")[0])) == 1
