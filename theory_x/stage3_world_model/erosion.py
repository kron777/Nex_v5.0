"""Provenance Erosion — beliefs become NEX's own over time.

A belief starts as 'external'. Through use and reinforcement it advances:
  external → nex_absorbed → nex_integrated → nex_core

Protected sources never erode (keystone, heart_sutra, etc.).
Each stage advance gives a small confidence boost (+0.02).
"""
from __future__ import annotations

import time

import errors
from theory_x.stage3_world_model.undo_log import log_undo
from substrate import Writer, Reader

THEORY_X_STAGE = 3

_LOG_SOURCE = "erosion"
_PAGE_SIZE = 500

EROSION_STAGES = ["external", "nex_absorbed", "nex_integrated", "nex_core"]

PROTECTED_SOURCES = {
    "keystone_seed",
    "self_location",
    "heart_sutra",
    "precipitated_from_dynamic",
    "manual",
    "reification_recognition",
}

THRESHOLDS: dict[str, int | None] = {
    "external":      10,
    "nex_absorbed":  30,
    "nex_integrated": 80,
    "nex_core":      None,
}


class ProvenanceErosion:
    def __init__(self, beliefs_writer: Writer, beliefs_reader: Reader) -> None:
        self._writer = beliefs_writer
        self._reader = beliefs_reader

    def record_use(self, belief_id: int) -> None:
        """Increment use_count then check for stage advance."""
        try:
            self._writer.write(
                "UPDATE beliefs SET use_count = use_count + 1 WHERE id = ?",
                (belief_id,),
            )
            self._erosion_check(belief_id)
        except Exception as exc:
            errors.record(f"record_use error: {exc}", source=_LOG_SOURCE, exc=exc)

    def record_reinforce(self, belief_id: int) -> None:
        """Increment reinforce_count then check for stage advance."""
        try:
            self._writer.write(
                "UPDATE beliefs SET reinforce_count = reinforce_count + 1 WHERE id = ?",
                (belief_id,),
            )
            self._erosion_check(belief_id)
        except Exception as exc:
            errors.record(f"record_reinforce error: {exc}", source=_LOG_SOURCE, exc=exc)

    def _advance_if_eligible(self, belief_id: int, cause: str) -> bool:
        """Recheck and advance inside the single writer transaction."""
        def apply(conn):
            row = conn.execute(
                "SELECT source, erosion_stage, reinforce_count, locked, tier FROM beliefs "
                "WHERE id = ?", (belief_id,),
            ).fetchone()
            if row is None or row[0] in PROTECTED_SOURCES or row[3] or row[4] >= 8:
                return None
            stage = row[1] or "external"
            threshold = THRESHOLDS.get(stage)
            if threshold is None or row[2] < threshold:
                return None
            new_stage = EROSION_STAGES[EROSION_STAGES.index(stage) + 1]
            changed = conn.execute(
                "UPDATE beliefs SET erosion_stage = ?, reinforce_count = 0, "
                "confidence = MIN(1.0, confidence + 0.02) WHERE id = ?",
                (new_stage, belief_id),
            ).rowcount
            return (stage, new_stage) if changed == 1 else None
        transition = self._writer.transaction(apply)
        if transition is None:
            return False
        stage, new_stage = transition
        # Preserve the existing best-effort post-commit undo-log contract.
        log_undo(self._writer, "eroded", (belief_id,),
                 cause_ref=f"{cause}:{stage}->{new_stage}")
        return True

    def _erosion_check(self, belief_id: int) -> None:
        """Advance once, only if the currently persisted belief qualifies."""
        try:
            if self._advance_if_eligible(belief_id, "erosion_check"):
                errors.record(
                    f"belief {belief_id} eroded", source=_LOG_SOURCE, level="INFO",
                )
        except Exception as exc:
            errors.record(f"erosion_check write error: {exc}", source=_LOG_SOURCE, exc=exc)

    def erosion_pass(self) -> int:
        """Check every eligible belief in stable ID order using bounded keyset pages.

        Advancing a belief to nex_core removes it from the eligible result set.
        A keyset cursor, rather than OFFSET, ensures that this removal cannot
        cause later rows to be skipped while keeping each read bounded.
        """
        advanced = 0
        last_id = 0

        while True:
            try:
                rows = self._reader.read(
                    "SELECT id, source, erosion_stage, reinforce_count, locked FROM beliefs "
                    "WHERE locked = 0 AND tier < 8 AND erosion_stage != 'nex_core' AND id > ? "
                    "ORDER BY id ASC LIMIT ?",
                    (last_id, _PAGE_SIZE),
                )
            except Exception as exc:
                errors.record(f"erosion_pass read error: {exc}", source=_LOG_SOURCE, exc=exc)
                return advanced

            if not rows:
                break

            # Advance over every returned row, including protected and
            # below-threshold beliefs, so no page can trap the cursor.
            last_id = rows[-1]["id"]

            for row in rows:
                if row["source"] in PROTECTED_SOURCES:
                    continue
                threshold = THRESHOLDS.get(row["erosion_stage"] or "external")
                if threshold is None or row["reinforce_count"] < threshold:
                    continue
                try:
                    if self._advance_if_eligible(row["id"], "erosion_pass"):
                        advanced += 1
                except Exception as exc:
                    errors.record(f"erosion_pass write error for belief {row['id']}: {exc}",
                                  source=_LOG_SOURCE, exc=exc)

            if len(rows) < _PAGE_SIZE:
                break

        if advanced:
            errors.record(
                f"erosion_pass advanced {advanced} beliefs",
                source=_LOG_SOURCE, level="INFO",
            )
        return advanced
