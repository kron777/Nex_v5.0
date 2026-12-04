"""Non-destructive schema maintenance for durable Fountain retrieval history."""
_COLUMNS = (
    "id, fire_id, belief_id, slot, rank, boost_value, ts"
)


def ensure_retrieval_history(writer):
    """Create or transactionally migrate a confirmed obsolete cross-file FK.

    Unknown legacy schemas fail closed: retain their original data, report the
    error through the caller, and never drop a valid table on reconstruction.
    """
    def apply(conn):
        fks = conn.execute("PRAGMA foreign_key_list(fountain_retrieval_log)").fetchall()
        if any(row[2] == "beliefs" for row in fks):
            fields = {row[1] for row in conn.execute(
                "PRAGMA table_info(fountain_retrieval_log)"
            )}
            if fields != set(_COLUMNS.split(", ")):
                raise RuntimeError("unexpected legacy retrieval history schema; preserved")
            existing = conn.execute(
                "SELECT 1 FROM sqlite_master WHERE name='fountain_retrieval_log_replacement'"
            ).fetchone()
            if existing:
                raise RuntimeError("replacement retrieval history already exists; preserved")
            # The retained rows may have been pruned below the historical
            # AUTOINCREMENT watermark already consumed by WarrantRecorder.
            # Preserve the allocation boundary, not just MAX(id).
            sequence = None
            if conn.execute(
                "SELECT 1 FROM sqlite_master WHERE name='sqlite_sequence' AND type='table'"
            ).fetchone():
                sequence = conn.execute(
                    "SELECT seq FROM sqlite_sequence WHERE name=?",
                    ("fountain_retrieval_log",),
                ).fetchone()
            previous_sequence = int(sequence[0]) if sequence is not None else None
            # Static DDL is discoverable by the fresh-schema SQL guard.
            conn.execute(
                "CREATE TABLE IF NOT EXISTS fountain_retrieval_log_replacement ("
                "id INTEGER PRIMARY KEY AUTOINCREMENT,"
                "fire_id INTEGER NOT NULL, belief_id INTEGER NOT NULL,"
                "slot TEXT NOT NULL, rank INTEGER, boost_value REAL, ts REAL NOT NULL,"
                "FOREIGN KEY (fire_id) REFERENCES fountain_events(id))"
            )
            conn.execute(
                f"INSERT INTO fountain_retrieval_log_replacement ({_COLUMNS}) "
                f"SELECT {_COLUMNS} FROM fountain_retrieval_log"
            )
            conn.execute("DROP TABLE fountain_retrieval_log")
            conn.execute(
                "ALTER TABLE fountain_retrieval_log_replacement RENAME TO fountain_retrieval_log"
            )
            if previous_sequence is not None:
                # sqlite_sequence has no UNIQUE constraint on name. Update the
                # renamed entry or create it when no old rows survived.
                conn.execute(
                    "UPDATE sqlite_sequence SET seq=MAX(seq, ?) WHERE name=?",
                    (previous_sequence, "fountain_retrieval_log"),
                )
                conn.execute(
                    "INSERT INTO sqlite_sequence(name,seq) SELECT ?,? "
                    "WHERE NOT EXISTS (SELECT 1 FROM sqlite_sequence WHERE name=?)",
                    ("fountain_retrieval_log", previous_sequence, "fountain_retrieval_log"),
                )
        else:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS fountain_retrieval_log ("
                "id INTEGER PRIMARY KEY AUTOINCREMENT,"
                "fire_id INTEGER NOT NULL, belief_id INTEGER NOT NULL,"
                "slot TEXT NOT NULL, rank INTEGER, boost_value REAL, ts REAL NOT NULL,"
                "FOREIGN KEY (fire_id) REFERENCES fountain_events(id))"
            )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_fountain_retrieval_log_fire "
            "ON fountain_retrieval_log(fire_id)"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_fountain_retrieval_log_ts "
            "ON fountain_retrieval_log(ts)"
        )

    writer.transaction(apply)
