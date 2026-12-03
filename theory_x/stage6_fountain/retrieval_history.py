"""Non-destructive schema maintenance for durable Fountain retrieval history."""
_COLUMNS = (
    "id, fire_id, belief_id, slot, rank, boost_value, ts"
)


def _create(conn, table):
    # table is one of two fixed local names, never supplied by an external caller.
    conn.execute(
        f"CREATE TABLE IF NOT EXISTS {table} ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT,"
        "fire_id INTEGER NOT NULL, belief_id INTEGER NOT NULL,"
        "slot TEXT NOT NULL, rank INTEGER, boost_value REAL, ts REAL NOT NULL,"
        "FOREIGN KEY (fire_id) REFERENCES fountain_events(id))"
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
            _create(conn, "fountain_retrieval_log_replacement")
            conn.execute(
                f"INSERT INTO fountain_retrieval_log_replacement ({_COLUMNS}) "
                f"SELECT {_COLUMNS} FROM fountain_retrieval_log"
            )
            conn.execute("DROP TABLE fountain_retrieval_log")
            conn.execute(
                "ALTER TABLE fountain_retrieval_log_replacement RENAME TO fountain_retrieval_log"
            )
        else:
            _create(conn, "fountain_retrieval_log")
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_fountain_retrieval_log_fire "
            "ON fountain_retrieval_log(fire_id)"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_fountain_retrieval_log_ts "
            "ON fountain_retrieval_log(ts)"
        )

    writer.transaction(apply)
