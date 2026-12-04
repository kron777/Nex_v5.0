import json
from unittest.mock import Mock

import pytest

from substrate import Reader, Writer, db_paths
from substrate.init_db import init_all
from theory_x.stage7_sustained.problem_memory import ProblemMemory


@pytest.fixture
def problems(tmp_path, monkeypatch):
    monkeypatch.setenv("NEX5_DATA_DIR", str(tmp_path))
    init_all()
    path = db_paths()["conversations"]
    w, r = Writer(path), Reader(path)
    narrative = Mock()
    try:
        yield ProblemMemory(w, r, narrative), w, r, narrative
    finally:
        w.close()


def test_ignored_open_has_no_identity_or_narrative(problems):
    pm, w, r, narrative = problems
    w.write("CREATE TRIGGER miss BEFORE INSERT ON open_problems BEGIN SELECT RAISE(IGNORE); END")
    with pytest.raises(RuntimeError, match="not created"):
        pm.open("missing", "ignored insert")
    narrative.write_narrative.assert_not_called()


def test_ignored_close_has_no_resolution(problems):
    pm, w, r, narrative = problems
    pid = pm.open("real", "example")
    narrative.reset_mock()
    w.write("CREATE TRIGGER miss BEFORE UPDATE ON open_problems BEGIN SELECT RAISE(IGNORE); END")
    pm.close(pid)
    assert pm.resume(pid)["state"] == "open"
    narrative.write_narrative.assert_not_called()


def test_tick_sees_other_producers(problems):
    pm, w, r, _ = problems
    pm.open("real", "example")
    assert pm.tick()["open_count"] == 1
    w.write("UPDATE open_problems SET state='stuck'")
    assert pm.tick()["open_count"] == 0


def test_historical_clock_does_not_corrupt_age(problems):
    pm, w, r, _ = problems
    pm.open("real", "example")
    state = pm.state(now=0)
    assert state["oldest_age_days"] == 0 and state["cache_age_s"] == 0


def test_invalid_history_is_visible_and_excluded_from_prompt(problems):
    pm, w, r, _ = problems
    pid = pm.open("real", "example")
    w.write("UPDATE open_problems SET observations='[{}]'")
    assert pm.list_open()[0]["observations_invalid"]
    assert pm.resume(pid)["observations_invalid"]
    assert pm.format_for_prompt(pid) == ""
    assert r.read_one("SELECT observations FROM open_problems")[0] == "[{}]"


def seed(w, times):
    for index, ts in enumerate(times):
        w.write("INSERT INTO open_problems(title,description,created_at,last_touched_at) "
                "VALUES(?,?,?,?)", (f"How does sensor {index} respond?", "probe", ts, ts))


def test_epoch_reference_is_not_replaced_with_wall_clock(problems):
    pm, w, _, _ = problems
    seed(w, [0, 0, 0])
    assert pm.select_for_injection(now=0)["id"] == 1


def test_future_questions_cannot_satisfy_minimum_pool(problems):
    pm, w, _, _ = problems
    seed(w, [10, 20, 101])
    assert pm.select_for_injection(now=100) is None
    assert pm.select_for_injection(now=101)["id"] == 1


def test_corrupt_history_does_not_look_never_injected(problems):
    pm, w, _, _ = problems
    seed(w, [10, 20, 30, 40])
    w.write("UPDATE open_problems SET observations='bad' WHERE id=1")
    assert pm.select_for_injection(now=100)["id"] == 2


@pytest.mark.parametrize("ts", [None, True, "9", float("nan"), float("inf"), 101, 0])
def test_bad_or_recent_receipt_is_local_to_its_question(problems, ts):
    pm, w, _, _ = problems
    seed(w, [0, 10, 20, 30])
    raw = json.dumps([{"text": "earlier", "source": "problem_injection", "ts": ts}])
    w.write("UPDATE open_problems SET observations=? WHERE id=1", (raw,))
    assert pm.select_for_injection(now=100)["id"] == 2


def test_ties_use_creation_order_and_keep_closed_questions(problems):
    pm, w, _, _ = problems
    seed(w, [30, 10, 10])
    pm.close(2)
    assert pm.select_for_injection(now=100)["id"] == 2
