"""Detached synthetic databases only: no live host paths or runtime imports."""
import hashlib
import json
import os
import sqlite3

import pytest

from watcher import learning_history as history
from watcher.safety import read_only_connect


DDL = """CREATE TABLE expectation_learning_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT, expectation_id INTEGER NOT NULL,
    belief_id INTEGER NOT NULL, ts REAL NOT NULL, before REAL NOT NULL,
    after REAL NOT NULL, basis_kind TEXT, source_kind TEXT, factor REAL, skipped INTEGER)"""


def make_copy(path, rows=(), ddl=DDL):
    conn = sqlite3.connect(path)
    try:
        if ddl:
            conn.execute(ddl)
        if rows:
            conn.executemany("INSERT INTO expectation_learning_log "
                             "(expectation_id, belief_id, ts, before, after, basis_kind, source_kind, skipped) "
                             "VALUES (1, 444, ?, ?, ?, ?, ?, ?)", rows)
        conn.commit()
    finally:
        conn.close()
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_aggregate_and_provenance_preserve_noops(tmp_path):
    path = tmp_path / "copy #?%.db"
    digest = make_copy(path, [
        (10, .5, .49, "owned", "authored", None),
        (20, .5, .48, "external", "authored", 0),
        (30, .5, .47, "external", "external", None),
        (40, .5, .46, None, None, None),
        (50, .5, .5, "owned", "authored", None),
        (60, .5, .5, "external", "authored", 1),
    ])
    before = path.stat()
    result = history.inspect_learning_snapshot(path, digest)
    assert result["status"] == "OBSERVED_COPY"
    assert result["sha256"] == digest
    assert result["counts"] == {
        "recorded_rows": 6, "changed_rows": 4, "first_change_at": 10, "last_change_at": 40,
        "cap_skipped_rows": 1, "owned_basis_changed_rows": 1,
        "nonowned_basis_on_authored_changed_rows": 1, "missing_provenance_changed_rows": 1,
    }
    assert "belief_id" not in json.dumps(result)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    assert path.stat().st_mtime_ns == before.st_mtime_ns
    assert path.stat().st_ctime_ns == before.st_ctime_ns
    assert list(tmp_path.iterdir()) == [path]


def test_empty_table_is_measured_zero(tmp_path):
    path = tmp_path / "empty.db"
    result = history.inspect_learning_snapshot(path, make_copy(path))
    assert result["status"] == "OBSERVED_COPY"
    assert result["counts"]["changed_rows"] == 0
    assert result["counts"]["first_change_at"] is None
    assert result["counts"]["last_change_at"] is None


@pytest.mark.parametrize("ddl,reason", [(None, "LEARNING_TABLE_UNAVAILABLE"),
                                       ("CREATE TABLE expectation_learning_log(ts REAL)", "LEARNING_SCHEMA_UNAVAILABLE")])
def test_missing_table_or_schema_is_not_zero(tmp_path, ddl, reason):
    path = tmp_path / "incomplete.db"
    # Ensure a real empty SQLite file even when the learning table is absent.
    digest = make_copy(path, ddl=ddl or "CREATE TABLE unrelated(x)")
    result = history.inspect_learning_snapshot(path, digest)
    assert result["status"] == "UNAVAILABLE"
    assert result["reason"] == reason
    assert "counts" not in result


def test_missing_corrupt_and_wrong_digest_do_not_create_or_report_counts(tmp_path):
    path = tmp_path / "missing.db"
    assert history.inspect_learning_snapshot(path, "0" * 64)["status"] == "UNAVAILABLE"
    assert not path.exists()
    path.write_bytes(b"not sqlite")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    assert history.inspect_learning_snapshot(path, digest)["status"] == "UNAVAILABLE"
    result = history.inspect_learning_snapshot(path, "0" * 64)
    assert result["reason"] == "COPY_HASH_MISMATCH"
    assert "counts" not in result


@pytest.mark.parametrize("suffix", ["-wal", "-shm", "-journal"])
def test_sidecar_refusal_before_connect(tmp_path, monkeypatch, suffix):
    path = tmp_path / "copy.db"
    digest = make_copy(path)
    sidecar = path.with_name(path.name + suffix)
    sidecar.write_bytes(b"untouched")
    def forbidden(*args, **kwargs):
        raise AssertionError("must refuse before SQLite")
    monkeypatch.setattr(history, "read_only_connect", forbidden)
    assert history.inspect_learning_snapshot(path, digest)["reason"] == "SQLITE_SIDECAR_PRESENT"
    assert sidecar.read_bytes() == b"untouched"


def test_links_refused(tmp_path):
    path = tmp_path / "copy.db"
    digest = make_copy(path)
    symlink = tmp_path / "symlink.db"
    symlink.symlink_to(path)
    assert history.inspect_learning_snapshot(symlink, digest)["reason"] == "NOT_DETACHED_REGULAR_FILE"
    hardlink = tmp_path / "hardlink.db"
    os.link(path, hardlink)
    assert history.inspect_learning_snapshot(path, digest)["reason"] == "NOT_DETACHED_REGULAR_FILE"


def test_inconsistent_skipped_row_not_counted(tmp_path):
    path = tmp_path / "copy.db"
    digest = make_copy(path, [(10, .5, .4, "owned", "authored", 1)])
    result = history.inspect_learning_snapshot(path, digest)
    assert result["reason"] == "INCONSISTENT_LEARNING_LOG"
    assert "counts" not in result


def test_mutation_during_observation_discards_result(tmp_path, monkeypatch):
    path = tmp_path / "copy.db"
    digest = make_copy(path)
    original = history._read_totals
    def mutate(p):
        result = original(p)
        p.write_bytes(p.read_bytes() + b"changed")
        return result
    monkeypatch.setattr(history, "_read_totals", mutate)
    result = history.inspect_learning_snapshot(path, digest)
    assert result["reason"] == "COPY_CHANGED"
    assert "counts" not in result


def test_immutable_connection_denies_write(tmp_path):
    path = tmp_path / "copy.db"
    digest = make_copy(path)
    conn = read_only_connect(path, immutable_snapshot=True)
    try:
        with pytest.raises(sqlite3.DatabaseError):
            conn.execute("DELETE FROM expectation_learning_log")
    finally:
        conn.close()
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    assert list(tmp_path.iterdir()) == [path]


def test_cli_explicit_arguments_and_exit_status(tmp_path, capsys):
    path = tmp_path / "copy.db"
    digest = make_copy(path)
    with pytest.raises(SystemExit) as exc:
        history.main([])
    assert exc.value.code == 2
    capsys.readouterr()
    args = ["--offline-copy", str(path), "--expected-sha256", digest]
    assert history.main(args) == 0
    assert json.loads(capsys.readouterr().out)["status"] == "OBSERVED_COPY"
    assert history.main(args[:-1] + ["0" * 64]) == 2
    assert json.loads(capsys.readouterr().out)["status"] == "UNAVAILABLE"


@pytest.mark.parametrize("timestamp,before,after", [
    ("private unexpected string", .5, .4), (10, "not numeric", .4),
    (float("inf"), .5, .4), (10, .5, float("inf")),
])
def test_malformed_values_are_refused_without_raw_content(tmp_path, timestamp, before, after):
    path = tmp_path / "copy.db"
    digest = make_copy(path, [(timestamp, before, after, "owned", "authored", None)])
    result = history.inspect_learning_snapshot(path, digest)
    assert result["reason"] == "INCONSISTENT_LEARNING_LOG"
    assert "counts" not in result
    assert "private unexpected string" not in json.dumps(result)
