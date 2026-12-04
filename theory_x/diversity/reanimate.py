"""Wake Up Sleeping — surfaces dormant beliefs into the retrieval pool."""
from __future__ import annotations

import logging
import threading
import time
from typing import Optional

log = logging.getLogger("theory_x.diversity.reanimate")

_pending_reanimation: Optional[dict] = None
_pending_lock = threading.Lock()


def wake_one(writer, reader, *, stop_event=None) -> Optional[dict]:
    """Pick one high-dormancy belief, mark it reanimated, return it for injection."""
    global _pending_reanimation
    # One pending slot: do not mark another belief as woken until the
    # existing handoff is consumed. Serialize the producer and consumer.
    with _pending_lock:
        if _pending_reanimation is not None:
            return None
        if stop_event is not None and stop_event.is_set():
            return None
        rows = reader.read(
            "SELECT d.belief_id, b.content FROM dormant_beliefs d "
            "JOIN beliefs b ON d.belief_id = b.id "
            "WHERE d.reanimated_at IS NULL AND b.tier < 8 "
            "ORDER BY d.dormancy_score DESC LIMIT 1"
        )
        if not rows or (stop_event is not None and stop_event.is_set()):
            return None
        row = dict(rows[0])
        writer.write(
            "UPDATE dormant_beliefs SET reanimated_at=? WHERE belief_id=?",
            (time.time(), row["belief_id"]),
        )
        _pending_reanimation = row
        log.info("Reanimated dormant belief_id=%d", row["belief_id"])
        return row


def pop_reanimated() -> Optional[dict]:
    """Retrieve and clear the pending reanimation candidate."""
    global _pending_reanimation
    with _pending_lock:
        result = _pending_reanimation
        _pending_reanimation = None
        return result


def peek_reanimated() -> Optional[dict]:
    """Stage the current handoff without consuming it."""
    with _pending_lock:
        return _pending_reanimation


def acknowledge_reanimated(candidate: dict) -> bool:
    """Consume only the exact staged handoff; a stale receipt cannot clear a new one."""
    global _pending_reanimation
    with _pending_lock:
        if candidate is None or _pending_reanimation is not candidate:
            return False
        _pending_reanimation = None
        return True
