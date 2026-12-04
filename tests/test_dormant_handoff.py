"""A second wake cannot overwrite the outstanding dormant-belief handoff."""
from substrate import Reader, Writer, connect
from theory_x.diversity import reanimate


def test_pending_wake_is_preserved_until_consumer_pop(tmp_path, monkeypatch):
    monkeypatch.setattr(reanimate, "_pending_reanimation", None)
    path = tmp_path / "beliefs.db"
    conn = connect(path)
    try:
        conn.execute("CREATE TABLE beliefs (id INTEGER PRIMARY KEY, content TEXT, tier INTEGER)")
        conn.execute("CREATE TABLE dormant_beliefs (belief_id INTEGER PRIMARY KEY, dormancy_score REAL, reanimated_at REAL)")
        conn.executemany("INSERT INTO beliefs VALUES (?,?,3)", [(1, "first"), (2, "second")])
        conn.executemany("INSERT INTO dormant_beliefs VALUES (?,?,NULL)", [(1, 0.9), (2, 0.8)])
        conn.commit()
    finally:
        conn.close()
    writer, reader = Writer(path, name="dormant-handoff"), Reader(path)
    try:
        assert reanimate.wake_one(writer, reader)["belief_id"] == 1
        assert reanimate.wake_one(writer, reader) is None
        assert reader.read_one("SELECT reanimated_at FROM dormant_beliefs WHERE belief_id=2")[0] is None
        assert reanimate.pop_reanimated()["belief_id"] == 1
        assert reanimate.wake_one(writer, reader)["belief_id"] == 2
        assert reanimate.pop_reanimated()["belief_id"] == 2
        assert reanimate.pop_reanimated() is None
        assert len(reader.read("SELECT belief_id FROM dormant_beliefs WHERE reanimated_at IS NOT NULL")) == 2
    finally:
        writer.close()


def test_staged_handoff_survives_abandoned_selection_and_stale_receipt(monkeypatch):
    first = {"belief_id": 1, "content": "first"}
    second = {"belief_id": 2, "content": "second"}
    monkeypatch.setattr(reanimate, "_pending_reanimation", first)
    assert reanimate.peek_reanimated() is first
    assert reanimate.peek_reanimated() is first
    assert not reanimate.acknowledge_reanimated(dict(first))
    assert reanimate.acknowledge_reanimated(first)
    monkeypatch.setattr(reanimate, "_pending_reanimation", second)
    assert not reanimate.acknowledge_reanimated(first)
    assert reanimate.peek_reanimated() is second
    assert reanimate.acknowledge_reanimated(second)


def test_ignored_reservation_cannot_publish_a_dormant_handoff(tmp_path, monkeypatch):
    monkeypatch.setattr(reanimate, "_pending_reanimation", None)
    path = tmp_path / "beliefs.db"
    conn = connect(path)
    try:
        conn.execute("CREATE TABLE beliefs (id INTEGER PRIMARY KEY, content TEXT, tier INTEGER)")
        conn.execute("CREATE TABLE dormant_beliefs (belief_id INTEGER PRIMARY KEY, dormancy_score REAL, reanimated_at REAL)")
        conn.executemany("INSERT INTO beliefs VALUES (?,?,?)", [
            (1, "retired", 8), (2, "ready first", 3), (3, "ready second", 3),
        ])
        conn.executemany("INSERT INTO dormant_beliefs VALUES (?,?,NULL)", [
            (1, 1.0), (2, 0.9), (3, 0.8),
        ])
        conn.execute(
            "CREATE TRIGGER ignore_wake BEFORE UPDATE ON dormant_beliefs "
            "WHEN OLD.belief_id=2 BEGIN SELECT RAISE(IGNORE); END"
        )
        conn.commit()
    finally:
        conn.close()
    writer, reader = Writer(path, name="dormant-reservation"), Reader(path)
    try:
        assert reanimate.wake_one(writer, reader) is None
        assert reanimate.peek_reanimated() is None
        assert not reader.read("SELECT belief_id FROM dormant_beliefs WHERE reanimated_at IS NOT NULL")
        writer.write("DROP TRIGGER ignore_wake")
        picked = reanimate.wake_one(writer, reader)
        assert picked["belief_id"] == 2
        assert reanimate.peek_reanimated() is picked
        assert reanimate.acknowledge_reanimated(picked)
        assert reanimate.wake_one(writer, reader)["belief_id"] == 3
        assert reanimate.pop_reanimated()["belief_id"] == 3
        assert reanimate.wake_one(writer, reader) is None
        assert reader.read_one("SELECT reanimated_at FROM dormant_beliefs WHERE belief_id=1")[0] is None
    finally:
        writer.close()
