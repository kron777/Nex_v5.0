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
