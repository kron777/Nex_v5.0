"""One outstanding dormant handoff per beliefs database, durable until receipt."""
from __future__ import annotations

import logging
import threading
import time
import uuid

log = logging.getLogger("theory_x.diversity.reanimate")
_pending_reanimation: dict | None = None
_pending_lock = threading.Lock()

# Also installed lazily for existing databases and standalone consolidation.
_SCHEMA = """CREATE TABLE IF NOT EXISTS dormant_handoff (
    slot INTEGER PRIMARY KEY CHECK(slot=1),
    belief_id INTEGER NOT NULL,
    receipt TEXT NOT NULL
)"""


class _Handoff(dict):
    """Keep receipt and Writer out of public payloads and consolidation logs."""
    def __init__(self, writer, row):
        super().__init__(belief_id=row[0], content=row[1])
        self.writer = writer
        self.receipt = row[2]


def _recover(conn):
    conn.execute(_SCHEMA)
    row = conn.execute(
        "SELECT h.belief_id,b.content,h.receipt FROM dormant_handoff h "
        "JOIN beliefs b ON b.id=h.belief_id AND b.tier<8 "
        "JOIN dormant_beliefs d ON d.belief_id=h.belief_id "
        "WHERE h.slot=1 AND d.reanimated_at IS NOT NULL AND trim(b.content)<>''"
    ).fetchone()
    if row is None:
        # A deleted or retired candidate must not block the slot forever.
        conn.execute("DELETE FROM dormant_handoff WHERE slot=1")
    return row


def wake_one(writer, reader, *, stop_event=None) -> dict | None:
    """Recover before reserving. Publish only after both writes commit."""
    global _pending_reanimation

    def stopping():
        return stop_event is not None and stop_event.is_set()

    def reserve(conn):
        if stopping():
            return None
        pending = _recover(conn)
        if pending is not None:
            return pending
        # Standalone stores may only have the original three reservation
        # columns. When activity is tracked, reject flags superseded by use.
        tracks_activity = any(col[1] == "last_active_at"
                              for col in conn.execute("PRAGMA table_info(dormant_beliefs)"))
        active_guard = ("AND COALESCE(b.last_referenced_at,b.created_at)<=d.last_active_at "
                        if tracks_activity else "")
        row = conn.execute(
            "SELECT d.belief_id,b.content FROM dormant_beliefs d "
            "JOIN beliefs b ON d.belief_id=b.id "
            "WHERE d.reanimated_at IS NULL AND b.tier<8 AND trim(b.content)<>'' "
            + active_guard + "ORDER BY d.dormancy_score DESC,d.belief_id ASC LIMIT 1"
        ).fetchone()
        if row is None or stopping():
            return None
        changed = conn.execute(
            "UPDATE dormant_beliefs SET reanimated_at=? "
            "WHERE belief_id=? AND reanimated_at IS NULL", (time.time(), row[0])
        ).rowcount
        if changed != 1:
            return None
        token = uuid.uuid4().hex
        if conn.execute("INSERT INTO dormant_handoff VALUES (1,?,?)",
                        (row[0], token)).rowcount != 1:
            raise RuntimeError("dormant handoff reservation was ignored")
        return row[0], row[1], token

    with _pending_lock:
        if stopping():
            return None
        previous = _pending_reanimation
        if previous is not None and not isinstance(previous, _Handoff):
            return None
        row = writer.transaction(reserve)
        if row is None:
            if isinstance(previous, _Handoff) and previous.writer is writer:
                _pending_reanimation = None
            return None
        if (isinstance(previous, _Handoff) and previous.writer is writer
                and previous.receipt == row[2]):
            return None
        _pending_reanimation = _Handoff(writer, row)
        return _pending_reanimation


def peek_reanimated(writer=None) -> dict | None:
    """Recover an outstanding receipt on the first prompt after restart."""
    global _pending_reanimation
    with _pending_lock:
        current = _pending_reanimation
        if writer is None or (current is not None and not isinstance(current, _Handoff)):
            return current
        row = writer.transaction(_recover)
        if row is None:
            if current is not None and current.writer is writer:
                _pending_reanimation = None
            return None
        if current is None or current.writer is not writer or current.receipt != row[2]:
            _pending_reanimation = _Handoff(writer, row)
        return _pending_reanimation


def _consume(candidate):
    global _pending_reanimation
    if candidate is None or candidate is not _pending_reanimation:
        return False
    if isinstance(candidate, _Handoff):
        try:
            deleted = candidate.writer.transaction(lambda conn: conn.execute(
                "DELETE FROM dormant_handoff WHERE slot=1 AND belief_id=? AND receipt=?",
                (candidate["belief_id"], candidate.receipt),
            ).rowcount)
        except Exception:
            log.warning("Dormant receipt failed, retaining handoff", exc_info=True)
            return False
        if deleted != 1:
            return False
    _pending_reanimation = None
    return True


def pop_reanimated() -> dict | None:
    """Compatibility consumer. Return a candidate only after a successful ack."""
    with _pending_lock:
        candidate = _pending_reanimation
        return candidate if _consume(candidate) else None


def acknowledge_reanimated(candidate: dict) -> bool:
    with _pending_lock:
        return _consume(candidate)
