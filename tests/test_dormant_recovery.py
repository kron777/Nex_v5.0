import pytest

from substrate import Reader, Writer
from theory_x.diversity import reanimate as wake


@pytest.fixture
def store(tmp_path, monkeypatch):
    monkeypatch.setattr(wake, "_pending_reanimation", None)
    path = tmp_path / "beliefs.db"
    w, r = Writer(path), Reader(path)
    try:
        w.write("CREATE TABLE beliefs(id INTEGER PRIMARY KEY,content TEXT,tier INTEGER)")
        w.write("CREATE TABLE dormant_beliefs(belief_id INTEGER PRIMARY KEY,dormancy_score REAL,reanimated_at REAL)")
        w.write("INSERT INTO beliefs VALUES(1,'first',3),(2,'second',4)")
        w.write("INSERT INTO dormant_beliefs VALUES(1,1,NULL),(2,.9,NULL)")
        yield w, r
    finally:
        w.close()


def test_restart_recovers_without_reserving_another(store):
    w, r = store
    original = wake.wake_one(w, r)
    w.close()
    replacement = Writer(w.db_path)
    try:
        wake._pending_reanimation = None
        recovered = wake.peek_reanimated(replacement)
        assert recovered == original
        assert wake.wake_one(replacement, r) is None
        assert r.read_one("SELECT reanimated_at FROM dormant_beliefs WHERE belief_id=2")[0] is None
        assert wake.acknowledge_reanimated(recovered)
        assert wake.peek_reanimated(replacement) is None
    finally:
        replacement.close()


def test_reservation_rolls_back_on_ignored_handoff(store):
    w, r = store
    wake.peek_reanimated(w)
    w.write("CREATE TRIGGER miss BEFORE INSERT ON dormant_handoff BEGIN SELECT RAISE(IGNORE); END")
    with pytest.raises(RuntimeError):
        wake.wake_one(w, r)
    assert not r.read("SELECT * FROM dormant_beliefs WHERE reanimated_at IS NOT NULL")


def test_stale_receipt_cannot_remove_replacement(store):
    w, r = store
    old = wake.wake_one(w, r)
    w.write("UPDATE dormant_handoff SET receipt='replacement'")
    assert not wake.acknowledge_reanimated(old)
    assert wake.peek_reanimated(w) is not old


def test_ignored_ack_is_retryable(store):
    w, r = store
    candidate = wake.wake_one(w, r)
    w.write("CREATE TRIGGER miss BEFORE DELETE ON dormant_handoff BEGIN SELECT RAISE(IGNORE); END")
    assert wake.pop_reanimated() is None
    assert wake.peek_reanimated(w) is candidate
    w.write("DROP TRIGGER miss")
    assert wake.pop_reanimated() is candidate


def test_retirement_does_not_block_next_wake(store):
    w, r = store
    wake.wake_one(w, r)
    w.write("UPDATE beliefs SET tier=8 WHERE id=1")
    wake._pending_reanimation = None
    assert wake.wake_one(w, r)["belief_id"] == 2
