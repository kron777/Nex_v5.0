"""Canonical Writer controls for retrieval-history migration and preservation."""
import sqlite3
import pytest

from substrate import Reader, Writer, connect
from theory_x.stage6_fountain.retrieval_history import ensure_retrieval_history


@pytest.mark.parametrize("legacy", [False, True])
def test_existing_retrieval_history_survives_reconstruction(tmp_path, legacy):
    path = tmp_path / "dynamic.db"
    cx = connect(path)
    try:
        cx.execute("PRAGMA foreign_keys=OFF")
        cx.execute("CREATE TABLE fountain_events (id INTEGER PRIMARY KEY)")
        cx.execute("INSERT INTO fountain_events VALUES (1)")
        extra = ", FOREIGN KEY (belief_id) REFERENCES beliefs(id)" if legacy else ""
        cx.execute(
            "CREATE TABLE fountain_retrieval_log (id INTEGER PRIMARY KEY AUTOINCREMENT,"
            "fire_id INTEGER NOT NULL, belief_id INTEGER NOT NULL, slot TEXT NOT NULL,"
            "rank INTEGER, boost_value REAL, ts REAL NOT NULL,"
            "FOREIGN KEY (fire_id) REFERENCES fountain_events(id)" + extra + ")"
        )
        cx.execute("INSERT INTO fountain_retrieval_log VALUES (42,1,9,'own_render',1,0.4,100)")
        cx.commit()
    finally:
        cx.close()
    w = Writer(path, name="retrieval-history-test")
    r = Reader(path)
    try:
        before = [tuple(row) for row in r.read("SELECT * FROM fountain_retrieval_log")]
        ensure_retrieval_history(w)
        ensure_retrieval_history(w)
        assert [tuple(row) for row in r.read("SELECT * FROM fountain_retrieval_log")] == before
        assert {row["table"] for row in r.read("PRAGMA foreign_key_list(fountain_retrieval_log)")} == {"fountain_events"}
        assert not r.read("SELECT name FROM sqlite_master WHERE name='fountain_retrieval_log_replacement'")
        w.write("INSERT INTO fountain_retrieval_log (fire_id,belief_id,slot,ts) VALUES (1,10,'own_sense',101)")
        assert len(r.read("SELECT id FROM fountain_retrieval_log")) == 2
    finally:
        w.close()


def test_incompatible_legacy_copy_rolls_back_without_data_loss(tmp_path):
    path = tmp_path / "dynamic.db"
    cx = connect(path)
    try:
        cx.execute("PRAGMA foreign_keys=OFF")
        cx.execute("CREATE TABLE fountain_events (id INTEGER PRIMARY KEY)")
        cx.execute(
            "CREATE TABLE fountain_retrieval_log (id INTEGER PRIMARY KEY AUTOINCREMENT,"
            "fire_id INTEGER NOT NULL, belief_id INTEGER NOT NULL, slot TEXT NOT NULL,"
            "rank INTEGER, boost_value REAL, ts REAL NOT NULL,"
            "FOREIGN KEY (fire_id) REFERENCES fountain_events(id),"
            "FOREIGN KEY (belief_id) REFERENCES beliefs(id))"
        )
        cx.execute("INSERT INTO fountain_retrieval_log VALUES (42,999,9,'own_render',1,0.4,100)")
        cx.commit()
    finally:
        cx.close()
    w = Writer(path, name="retrieval-history-refusal-test")
    r = Reader(path)
    try:
        with pytest.raises(sqlite3.IntegrityError):
            ensure_retrieval_history(w)
        assert [tuple(row) for row in r.read("SELECT * FROM fountain_retrieval_log")] == [(42,999,9,"own_render",1,0.4,100.0)]
        assert any(row["table"] == "beliefs" for row in r.read("PRAGMA foreign_key_list(fountain_retrieval_log)"))
        assert not r.read("SELECT name FROM sqlite_master WHERE name='fountain_retrieval_log_replacement'")
    finally:
        w.close()


def test_fresh_creation_has_canonical_columns_and_no_replacement_table(tmp_path):
    path = tmp_path / "dynamic.db"
    cx = connect(path)
    try:
        cx.execute("CREATE TABLE fountain_events (id INTEGER PRIMARY KEY)")
        cx.execute("INSERT INTO fountain_events VALUES (1)")
        cx.commit()
    finally:
        cx.close()
    w = Writer(path, name="retrieval-history-fresh-test")
    r = Reader(path)
    try:
        ensure_retrieval_history(w)
        ensure_retrieval_history(w)
        assert [row["name"] for row in r.read("PRAGMA table_info(fountain_retrieval_log)")] == [
            "id", "fire_id", "belief_id", "slot", "rank", "boost_value", "ts",
        ]
        assert {row["table"] for row in r.read("PRAGMA foreign_key_list(fountain_retrieval_log)")} == {"fountain_events"}
        assert not r.read("SELECT name FROM sqlite_master WHERE name='fountain_retrieval_log_replacement'")
        w.write("INSERT INTO fountain_retrieval_log (fire_id,belief_id,slot,ts) VALUES (1,9,'own_render',101)")
        assert len(r.read("SELECT id FROM fountain_retrieval_log")) == 1
    finally:
        w.close()


@pytest.mark.parametrize("prune_all", [False, True])
def test_legacy_migration_preserves_actual_warrant_use_cursor(tmp_path, prune_all):
    from tests.test_warrant_recorder import _beliefs, _T0, _DAY
    from theory_x.stage_warrant.recorder import WarrantRecorder

    dp, bp = tmp_path / "dynamic.db", tmp_path / "beliefs.db"
    _beliefs(str(bp))
    cx = connect(dp)
    try:
        cx.execute("PRAGMA foreign_keys=OFF")
        cx.execute("CREATE TABLE fountain_events (id INTEGER PRIMARY KEY, ts REAL, anchor_belief_id INTEGER)")
        cx.execute("INSERT INTO fountain_events VALUES (1,?,NULL)", (_T0,))
        cx.execute(
            "CREATE TABLE fountain_retrieval_log (id INTEGER PRIMARY KEY AUTOINCREMENT,"
            "fire_id INTEGER NOT NULL, belief_id INTEGER NOT NULL, slot TEXT NOT NULL,"
            "rank INTEGER, boost_value REAL, ts REAL NOT NULL,"
            "FOREIGN KEY(fire_id) REFERENCES fountain_events(id),"
            "FOREIGN KEY(belief_id) REFERENCES beliefs(id))"
        )
        cx.executemany(
            "INSERT INTO fountain_retrieval_log VALUES (?,1,5,'own_render',1,1,?)",
            [(1, _T0), (9, _T0 + _DAY)],
        )
        cx.commit()
    finally:
        cx.close()
    dw, bw = Writer(dp, name="retrieval-sequence-test"), Writer(bp, name="warrant-use-test")
    dr, br = Reader(dp), Reader(bp)
    try:
        recorder = WarrantRecorder(bw, br, dr)
        recorder.use_cycle(now=_T0 + _DAY)
        assert recorder._cursor("use_retrieval_id") == 9
        assert br.read_one("SELECT days FROM belief_use_days WHERE belief_id=5")[0] == 2

        # Legacy DB cannot delete under its broken cross-file FK. Reproduce
        # retention before migration with the historical writer's FK-off state.
        cx = connect(dp)
        try:
            cx.execute("PRAGMA foreign_keys=OFF")
            cx.execute("DELETE FROM fountain_retrieval_log" if prune_all else
                       "DELETE FROM fountain_retrieval_log WHERE id=9")
            cx.commit()
        finally:
            cx.close()
        before = [tuple(r) for r in dr.read("SELECT * FROM fountain_retrieval_log ORDER BY id")]
        ensure_retrieval_history(dw)
        ensure_retrieval_history(dw)
        assert [tuple(r) for r in dr.read("SELECT * FROM fountain_retrieval_log ORDER BY id")] == before
        assert dr.read_one("SELECT seq FROM sqlite_sequence WHERE name='fountain_retrieval_log'")[0] == 9
        new_id = dw.write(
            "INSERT INTO fountain_retrieval_log (fire_id,belief_id,slot,ts) VALUES (1,5,'own_render',?)",
            (_T0 + 2 * _DAY,),
        )
        assert new_id == 10
        assert recorder.use_cycle(now=_T0 + 2 * _DAY) == 1
        assert recorder._cursor("use_retrieval_id") == new_id
        assert br.read_one("SELECT days FROM belief_use_days WHERE belief_id=5")[0] == 3
        assert recorder.use_cycle(now=_T0 + 3 * _DAY) == 0
    finally:
        dw.close()
        bw.close()
