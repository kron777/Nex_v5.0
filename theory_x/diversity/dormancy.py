"""Quiet Corner Finder — tracks dormant graph regions and flags them."""
from __future__ import annotations

import logging
import time

log = logging.getLogger("theory_x.diversity.dormancy")

DORMANCY_MULTIPLIER = 4.0
MIN_BELIEFS_FOR_SCAN = 10


class DormancyScanner:
    def __init__(self, beliefs_writer, beliefs_reader):
        self._writer = beliefs_writer
        self._reader = beliefs_reader

    def scan_incremental(self, *, stop_event=None) -> int:
        """Update dormancy scores for a batch of beliefs. Returns count updated."""
        if stop_event is not None and stop_event.is_set():
            return 0
        avg_gap = self._average_gap()
        if (stop_event is not None and stop_event.is_set()) or avg_gap <= 0:
            return 0
        threshold = DORMANCY_MULTIPLIER * avg_gap
        now = time.time()
        # Count the full eligible population before limiting the silent subset.
        # Process never-scanned rows first, then rotate least-recently scored.
        rows = self._reader.read(
            "WITH pool AS (SELECT id,created_at,last_referenced_at,COUNT(*) OVER () AS n "
            "FROM beliefs WHERE source IN ('fountain_insight','synergized','behavioural_observation') "
            "AND tier<8 AND created_at<=?) "
            "SELECT b.id,b.created_at,b.last_referenced_at FROM pool b "
            "LEFT JOIN dormant_beliefs d ON d.belief_id=b.id "
            "WHERE b.n>=? AND d.reanimated_at IS NULL "
            "AND MAX(b.created_at,COALESCE(b.last_referenced_at,b.created_at))<=? "
            "ORDER BY d.flagged_at,b.created_at,b.id LIMIT 50",
            (now, MIN_BELIEFS_FOR_SCAN, now - threshold),
        )
        updated = 0
        for row in rows:
            if stop_event is not None and stop_event.is_set():
                break
            last_active = max(row["created_at"], row["last_referenced_at"] or row["created_at"])
            silence = now - last_active
            if silence < threshold:
                continue
            score = min(1.0, silence / (threshold * 5.0))
            # A reference, retirement or reservation after the read invalidates
            # this scan. Count only accepted updates.
            result = self._writer.write_many_with_counts([(
                "INSERT INTO dormant_beliefs (belief_id,last_active_at,dormancy_score,flagged_at) "
                "SELECT id,?,?,? FROM beliefs WHERE id=? AND tier<8 "
                "AND source IN ('fountain_insight','synergized','behavioural_observation') "
                "AND MAX(created_at,COALESCE(last_referenced_at,created_at))=? "
                "ON CONFLICT(belief_id) DO UPDATE SET last_active_at=excluded.last_active_at, "
                "dormancy_score=excluded.dormancy_score,flagged_at=excluded.flagged_at "
                "WHERE dormant_beliefs.reanimated_at IS NULL",
                (last_active, score, now, row["id"], last_active),
            )])
            updated += result[0][1]

        if updated:
            log.info("Dormancy scan: flagged/updated %d beliefs", updated)
        return updated

    def _average_gap(self) -> float:
        rows = self._reader.read(
            "SELECT AVG(created_at) AS avg_ts, MAX(created_at) AS max_ts, "
            "       MIN(created_at) AS min_ts, COUNT(*) AS n FROM beliefs "
            "WHERE source IN ('fountain_insight', 'synergized') AND tier < 8 AND created_at<=?", (time.time(),)
        )
        if not rows or not rows[0]["n"] or rows[0]["n"] < 2:
            return 86400.0
        r = rows[0]
        span = (r["max_ts"] or 0) - (r["min_ts"] or 0)
        return max(1.0, span / (r["n"] - 1))

    def pick_dormant(self) -> list[dict]:
        """Return top dormant beliefs not yet reanimated."""
        rows = self._reader.read(
            "SELECT d.belief_id, d.dormancy_score, b.content "
            "FROM dormant_beliefs d JOIN beliefs b ON d.belief_id = b.id "
            "WHERE d.reanimated_at IS NULL AND b.tier < 8 "
            "AND COALESCE(b.last_referenced_at,b.created_at)<=d.last_active_at "
            "ORDER BY d.dormancy_score DESC,d.belief_id LIMIT 5"
        )
        return [dict(r) for r in rows]
