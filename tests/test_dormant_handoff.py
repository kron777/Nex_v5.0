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
