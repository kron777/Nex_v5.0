import pytest

from substrate import Reader, Writer
from theory_x.diversity.dormancy import DormancyScanner


@pytest.fixture
def scan(tmp_path, monkeypatch):
    path = tmp_path / "beliefs.db"
    w, r = Writer(path), Reader(path)
    try:
        w.write("CREATE TABLE beliefs(id INTEGER PRIMARY KEY,content TEXT,tier INTEGER,source TEXT,created_at REAL,last_referenced_at REAL)")
        w.write("CREATE TABLE dormant_beliefs(belief_id INTEGER PRIMARY KEY,last_active_at REAL,dormancy_score REAL,flagged_at REAL,reanimated_at REAL)")
        w.write_many([("INSERT INTO beliefs VALUES(?,'memory',3,'synergized',?,NULL)", (i, i*10)) for i in range(1, 62)])
        monkeypatch.setattr("theory_x.diversity.dormancy.time.time", lambda: 10000)
        yield DormancyScanner(w, r), w, r
    finally:
        w.close()


def test_mean_gap_is_between_observations(scan):
    scanner, w, r = scan
    assert scanner._average_gap() == 10


def test_future_data_cannot_starve_scan(scan):
    scanner, w, r = scan
    w.write("INSERT INTO beliefs VALUES(62,'future',3,'synergized',9999999,NULL)")
    assert scanner.scan_incremental() == 50


def test_scan_rotates_past_initial_batch(scan):
    scanner, w, r = scan
    assert scanner.scan_incremental() == 50
    scanner.scan_incremental()
    assert r.count("dormant_beliefs") == 61


def test_recent_rows_do_not_hide_small_eligible_tail(scan):
    scanner, w, r = scan
    w.write("UPDATE beliefs SET last_referenced_at=9999 WHERE id<60")
    assert scanner.scan_incremental() == 2
    w.write("UPDATE beliefs SET last_referenced_at=10000 WHERE id=60")
    assert [row["belief_id"] for row in scanner.pick_dormant()] == [61]
    from theory_x.diversity import reanimate
    assert reanimate.wake_one(w, r)["belief_id"] == 61
    assert reanimate.pop_reanimated()["belief_id"] == 61


def test_reference_between_read_and_write_is_not_counted(scan, monkeypatch):
    scanner, w, r = scan
    real = w.write_many_with_counts
    def race(statements):
        w.write("UPDATE beliefs SET last_referenced_at=10000 WHERE id=1")
        return real(statements)
    monkeypatch.setattr(w, "write_many_with_counts", race)
    assert scanner.scan_incremental() == 49
    assert not r.read("SELECT * FROM dormant_beliefs WHERE belief_id=1")
