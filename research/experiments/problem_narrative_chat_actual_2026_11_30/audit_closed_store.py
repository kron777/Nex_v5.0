"""Independent readback of retained study stores using the pinned Reader only.

This does not construct the application, call producers, or repeat requests.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def snapshot(folder):
    result = {}
    for path in sorted(folder.rglob("*")):
        name = str(path.relative_to(folder))
        if path.is_symlink():
            result[name] = {"kind": "symlink", "target": os.readlink(path)}
        elif path.is_file():
            result[name] = {"kind": "file", "bytes": path.stat().st_size,
                            "sha256": sha(path.read_bytes())}
        elif path.is_dir():
            result[name] = {"kind": "directory"}
        else:
            raise AssertionError(name)
    return result


def main():
    parser = argparse.ArgumentParser()
    for key in ("runtime", "run", "receipt", "output"):
        parser.add_argument("--" + key, type=Path, required=True)
    args = parser.parse_args()
    assert not args.output.exists()
    result = json.loads(args.receipt.read_text())
    assert args.runtime.resolve() == Path(result["runtime_path"])
    assert subprocess.check_output(["git", "-C", str(args.runtime), "rev-parse", "HEAD"], text=True).strip() == result["runtime_head"]
    before_runtime = snapshot(args.runtime)
    data = args.run / "data"
    before = snapshot(data)
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(args.runtime))
    from substrate.reader import Reader

    actual = {}
    queries = []
    for db in result["closed_store_readback"]:
        db_path = data / (db + ".db")
        expected_file = result["closed_database_files_after_readback"][db]
        assert {"bytes": db_path.stat().st_size, "sha256": sha(db_path.read_bytes())} == expected_file
        reader = Reader(db_path)
        tables = reader.read("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")
        queries.append({"db": db, "sql": "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name",
                        "result": [dict(row) for row in tables]})
        actual[db] = {}
        for row in tables:
            table = row["name"]
            sql = 'SELECT * FROM "' + table.replace('"', '""') + '"'
            rows = [dict(row) for row in reader.read(sql)]
            queries.append({"db": db, "sql": sql, "result": rows})
            actual[db][table] = sorted(rows, key=canonical)
    after = snapshot(data)
    after_runtime = snapshot(args.runtime)
    assert actual == result["canonical_logical_store_final"] == result["closed_store_readback"]
    assert before_runtime == after_runtime
    db_files_unchanged = all(before[db + ".db"] == after[db + ".db"] for db in actual)
    assert db_files_unchanged
    imported = {}
    for module in tuple(sys.modules.values()):
        path = getattr(module, "__file__", None)
        if path and Path(path).suffix == ".py" and Path(path).resolve().is_relative_to(args.runtime.resolve()):
            p = Path(path).resolve()
            imported[str(p.relative_to(args.runtime.resolve()))] = sha(p.read_bytes())
    report = {"scope": "Fresh independent canonical Reader readback of six retained stores; no application construction or additional requests. Full actual table-query results retained separately from sorted logical tables.",
              "runtime": str(args.runtime), "receipt": str(args.receipt),
              "receipt_sha256": sha(args.receipt.read_bytes()),
              "reader_source_sha256": sha((args.runtime / "substrate/reader.py").read_bytes()),
              "imported_runtime_sources": imported,
              "data_files_before": before, "data_files_after": after,
              "all_data_files_unchanged": before == after,
              "six_primary_database_files_unchanged": db_files_unchanged,
              "runtime_entry_count": len(before_runtime), "runtime_unchanged": before_runtime == after_runtime,
              "actual_queries": queries, "actual_logical_store": actual,
              "actual_logical_store_sha256": sha(canonical(actual)),
              "equals_original_final_and_original_closed_readback": True,
              "table_counts": {db: len(tables) for db, tables in actual.items()},
              "row_counts": {db: {table: len(rows) for table, rows in tables.items()} for db, tables in actual.items()}}
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"output": str(args.output), "sha256": sha(args.output.read_bytes()),
                      "queries": len(queries), "all_data_files_unchanged": before == after,
                      "six_primary_database_files_unchanged": db_files_unchanged,
                      "actual_logical_store_sha256": report["actual_logical_store_sha256"]}))


if __name__ == "__main__":
    main()
