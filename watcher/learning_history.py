"""Aggregate expectations-learning evidence from an explicitly detached copy.

Never discover runtime paths, open a live database, create a copy, or run NEX.
The caller must supply a consistent, checkpointed, quiescent copy and its
independently recorded digest. File checks are defense in depth, not proof of
snapshot consistency or an OS sandbox. Output is historical log evidence only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import stat

from .safety import guard_sql, read_only_connect


class _Refused(Exception):
    pass


def _stamp(path):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise _Refused("NOT_DETACHED_REGULAR_FILE")
    if any(os.path.lexists(str(path) + suffix) for suffix in ("-wal", "-shm", "-journal")):
        raise _Refused("SQLITE_SIDECAR_PRESENT")
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def _digest(path, stamp):
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), "rb") as stream:
        info = os.fstat(stream.fileno())
        if (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns) != stamp:
            raise _Refused("COPY_CHANGED")
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if _stamp(path) != stamp:
        raise _Refused("COPY_CHANGED")
    return digest


def _read_totals(path):
    conn = read_only_connect(path, immutable_snapshot=True)
    try:
        table = conn.execute(guard_sql("SELECT type FROM sqlite_master WHERE name=?"),
                             ("expectation_learning_log",)).fetchone()
        if table is None or table[0] != "table":
            raise _Refused("LEARNING_TABLE_UNAVAILABLE")
        columns = {row[1] for row in conn.execute(guard_sql("PRAGMA table_info(expectation_learning_log)"))}
        if not {"ts", "before", "after", "basis_kind", "source_kind", "skipped"} <= columns:
            raise _Refused("LEARNING_SCHEMA_UNAVAILABLE")
        row = conn.execute(guard_sql("""
            WITH observed AS (
                SELECT ts, basis_kind, source_kind,
                    CASE WHEN after <> before AND COALESCE(skipped, 0) = 0 THEN 1 ELSE 0 END AS changed,
                    CASE WHEN skipped = 1 THEN 1 ELSE 0 END AS cap_skipped,
                    CASE WHEN COALESCE(skipped, 0) NOT IN (0, 1)
                         OR (skipped = 1 AND after <> before)
                         OR typeof(before) NOT IN ('integer', 'real')
                         OR typeof(after) NOT IN ('integer', 'real')
                         OR typeof(ts) NOT IN ('integer', 'real')
                         OR before NOT BETWEEN -1.7976931348623157e308 AND 1.7976931348623157e308
                         OR after NOT BETWEEN -1.7976931348623157e308 AND 1.7976931348623157e308
                         OR ts NOT BETWEEN -1.7976931348623157e308 AND 1.7976931348623157e308
                         THEN 1 ELSE 0 END AS invalid
                FROM expectation_learning_log
            )
            SELECT COUNT(*) AS recorded_rows,
                COUNT(CASE WHEN changed = 1 THEN 1 END) AS changed_rows,
                MIN(CASE WHEN changed = 1 THEN ts END) AS first_change_at,
                MAX(CASE WHEN changed = 1 THEN ts END) AS last_change_at,
                COUNT(CASE WHEN cap_skipped = 1 THEN 1 END) AS cap_skipped_rows,
                COUNT(CASE WHEN changed = 1 AND basis_kind = 'owned' THEN 1 END) AS owned_basis_changed_rows,
                COUNT(CASE WHEN changed = 1 AND basis_kind <> 'owned' AND source_kind = 'authored'
                           THEN 1 END) AS nonowned_basis_on_authored_changed_rows,
                COUNT(CASE WHEN changed = 1 AND (basis_kind IS NULL OR source_kind IS NULL)
                           THEN 1 END) AS missing_provenance_changed_rows,
                COUNT(CASE WHEN invalid = 1 THEN 1 END) AS invalid_rows
            FROM observed
        """)).fetchone()
        totals = dict(row)
        if totals.pop("invalid_rows"):
            raise _Refused("INCONSISTENT_LEARNING_LOG")
        return totals
    finally:
        conn.close()


def inspect_learning_snapshot(offline_copy, expected_sha256):
    """Return aggregate historical evidence, or UNAVAILABLE with no counts."""
    result = {"schema": "watcher.learning_history.v1", "scope": "operator_supplied_detached_copy"}
    try:
        if not isinstance(expected_sha256, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", expected_sha256):
            raise _Refused("EXPECTED_SHA256_REQUIRED")
        path = Path(offline_copy).absolute()
        stamp = _stamp(path)
        digest = _digest(path, stamp)
        if digest != expected_sha256.lower():
            raise _Refused("COPY_HASH_MISMATCH")
        totals = _read_totals(path)
        if _digest(path, stamp) != digest:
            raise _Refused("COPY_CHANGED")
    except _Refused as exc:
        return {**result, "status": "UNAVAILABLE", "reason": str(exc)}
    except (OSError, sqlite3.Error, ValueError, TypeError):
        return {**result, "status": "UNAVAILABLE", "reason": "COPY_READ_UNAVAILABLE"}
    return {**result, "status": "OBSERVED_COPY", "sha256": digest, "counts": totals,
            "interpretation": "Recorded nonzero unskipped deltas, not current activation, independent effects or changed choices."}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline-copy", required=True, help="detached checkpointed DB copy, never live NEX")
    parser.add_argument("--expected-sha256", required=True, help="digest from the approved snapshot capture")
    args = parser.parse_args(argv)
    report = inspect_learning_snapshot(args.offline_copy, args.expected_sha256)
    print(json.dumps(report, indent=2, allow_nan=False))
    return 0 if report["status"] == "OBSERVED_COPY" else 2


if __name__ == "__main__":
    raise SystemExit(main())
