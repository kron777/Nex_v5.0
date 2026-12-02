"""Canonical read-only audit helper for the retained six-store experiment.

This module performs no work on import. It is called by the independent raw
receipt validator after the accepted driver identity and run paths are checked.
It does not construct a Fountain/ProblemMemory owner or execute another case.
"""
from __future__ import annotations

import hashlib
import importlib
import json
from pathlib import Path
import subprocess
import sys

HEAD = '997d8dac1a2272ba2a8219f2a966a1bda84abba8'
DBS = ('beliefs', 'sense', 'dynamic', 'intel', 'conversations', 'probes')
PINS = {
    'substrate/__init__.py': '4d993f67bd56c9e9ccabe22474f26be91af3de732265c497c9ef4ab86ebfd690',
    'substrate/db.py': '711bc52dbc897f038c6b381204f150c9086501b47a1bbab3fae55a0841773fd9',
    'substrate/reader.py': 'e6e576438795e2151a3df5a956b1223226943a51c8e35996c41719bc90c65824',
    'substrate/writer.py': '20cb1008e64410b663ab26ad8a6867e814e60fe3df3ec9c5b8c75ebb153575e0',
    'substrate/paths.py': '964c3613828e3d3f47b6000119edc3fa6142684b5d3c1a85580fa7dc138fa27b',
}


def sha(value):
    return hashlib.sha256(value).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()


def audit_closed_stores(runtime, data, expected_store, expected_schema=None):
    """Read all tables through the pinned original Reader.connection path.

    Main DB byte identity is required across readback. WAL/SHM existence and
    hashes are observed separately because SQLite may maintain them even for a
    read-only connection; no blanket all-file immutability claim is made.
    """
    runtime, data = Path(runtime).resolve(), Path(data).resolve()
    assert not data.is_relative_to(runtime)
    actual_head = subprocess.check_output(['git', '-C', str(runtime), 'rev-parse', 'HEAD'], text=True).strip()
    assert actual_head == HEAD
    assert subprocess.check_output(['git', '-C', str(runtime), 'status', '--porcelain', '--untracked-files=all'], text=True) == ''
    for path, expected in PINS.items():
        assert sha((runtime / path).read_bytes()) == expected
        assert sha(subprocess.check_output(['git', '-C', str(runtime), 'show', HEAD + ':' + path])) == expected

    def images():
        output = {}
        for db in DBS:
            for suffix in ('.db', '.db-wal', '.db-shm'):
                path = data / (db + suffix)
                assert not path.is_symlink()
                if path.exists():
                    raw = path.read_bytes()
                    output[path.name] = {'exists': True, 'bytes': len(raw), 'sha256': sha(raw)}
                else:
                    assert suffix != '.db', str(path)
                    output[path.name] = {'exists': False}
        return output

    before = images()
    prior_path = list(sys.path)
    prior_bytecode = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(runtime))
    try:
        module = importlib.import_module('substrate.reader')
        assert Path(module.__file__).resolve() == runtime / 'substrate/reader.py'
        stores, schemas = {}, {}
        for db in DBS:
            stores[db] = {}
            with module.Reader(data / (db + '.db')).connection() as connection:
                schemas[db] = [dict(row) for row in connection.execute(
                    'SELECT type, name, tbl_name, sql FROM sqlite_master ORDER BY type, name')]
                names = [row['name'] for row in connection.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")]
                for name in names:
                    sql = 'SELECT * FROM "' + name.replace('"', '""') + '"'
                    stores[db][name] = sorted((dict(row) for row in connection.execute(sql)), key=canonical)
    finally:
        sys.path[:] = prior_path
        sys.dont_write_bytecode = prior_bytecode
    after = images()
    assert stores == expected_store
    if expected_schema is not None:
        assert schemas == expected_schema
    assert all(before[db + '.db'] == after[db + '.db'] for db in DBS)
    return {'database_count': len(DBS), 'all_complete_logical_tables_match': True,
            'schema_comparison_requested': expected_schema is not None,
            'schema_matches': True if expected_schema is not None else None,
            'main_database_bytes_unchanged': True,
            'files_before': before, 'files_after': after,
            'table_row_counts': {db: {name: len(rows) for name, rows in tables.items()} for db, tables in stores.items()},
            'logical_store_sha256': sha(canonical(stores)), 'schema_sha256': sha(canonical(schemas)),
            'original_reader_source_pins': PINS,
            'scope': 'Original canonical read-only connections over retained closed stores; no new experimental observation, producer or prompt build.'}
