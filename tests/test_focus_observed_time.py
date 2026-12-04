"""The real focus tick reports appends at capacity and ignores future thoughts."""
import json
import time
from types import SimpleNamespace
from unittest.mock import patch

from substrate import Reader, Writer, connect
from tests.test_focus_loop import _open_problem_db
from theory_x.sustained import focus_loop as fl


def test_focus_tick_records_real_append_at_capacity_and_stable_latest(tmp_path):
    cp, dp = tmp_path / "conversations.db", tmp_path / "dynamic.db"
    _open_problem_db(cp)
    conn = connect(dp)
    try:
        conn.execute("CREATE TABLE current_focus (id INTEGER PRIMARY KEY, problem_id INTEGER, picked_at REAL, observations_at_pick INTEGER)")
        conn.execute("CREATE TABLE fountain_events (id INTEGER PRIMARY KEY, ts REAL, thought TEXT)")
        now = time.time()
        old = "test focus earlier " + "a " * 160
        fresh = "test focus current " + "b " * 160
        future = "test focus future " + "c " * 160
        conn.executemany("INSERT INTO fountain_events VALUES (?,?,?)", [
            (1, now - 2, old), (2, now - 2, fresh), (3, now + 3600, future),
        ])
        conn.commit()
    finally:
        conn.close()
    cw, dw = Writer(cp, name="focus-cap"), Writer(dp, name="focus-time")
    cr, dr = Reader(cp), Reader(dp)
    try:
        cw.write("UPDATE open_problems SET observations=? WHERE id=1",
                 (json.dumps([{"text": f"old {i}", "ts": now - 100} for i in range(fl.MAX_OBSERVATIONS)]),))
        state = SimpleNamespace(readers={"beliefs": object(), "conversations": cr, "dynamic": dr},
                                writers={"conversations": cw, "dynamic": dw})
        assert fl._latest_fountain_thought(dr) == fresh
        with patch.object(fl, "_pick_focus", return_value=(1, "test focus", 1)), \
                patch.object(fl, "_check_stuck", return_value=False):
            assert fl.focus_tick(state)["obs_added"] == 1
            assert fl.focus_tick(state)["obs_added"] == 0
        entries = json.loads(cr.read_one("SELECT observations FROM open_problems WHERE id=1")[0])
        assert len(entries) == fl.MAX_OBSERVATIONS
        assert entries[-1]["text"] == fresh
        assert entries[0]["text"] == "old 1"
    finally:
        cw.close()
        dw.close()
