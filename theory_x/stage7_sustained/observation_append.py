"""One-pen observation append shared by problem feedback and FocusLoop."""
from __future__ import annotations

import json
import time


def append_observation(writer, problem_id: int, observation: str, *,
                       source: str | None = None,
                       max_observations: int | None = None,
                       expected_title: str | None = None,
                       require_open: bool = False) -> tuple[bool, int]:
    """Return (appended, count) from one committed read/modify/write.

    Duplicate last text keeps its original attribution and timestamp. The
    existing FocusLoop retention limit applies only when its caller requests
    it; ProblemMemory's unbounded append contract remains unchanged.
    """
    def apply(conn):
        row = conn.execute(
            "SELECT observations, state, title FROM open_problems WHERE id = ?", (problem_id,)
        ).fetchone()
        if row is None:
            return False, 0
        try:
            entries = json.loads(row[0] or "[]")
        except (json.JSONDecodeError, TypeError) as exc:
            raise ValueError("malformed problem observations; original history preserved") from exc
        if not isinstance(entries, list):
            raise ValueError("problem observations must be a list")
        if require_open and row[1] != "open":
            return False, len(entries)
        if expected_title is not None and row[2] != expected_title:
            return False, len(entries)
        if entries:
            last = entries[-1]
            last_text = last.get("text", "") if isinstance(last, dict) else str(last)
            if observation.strip() == last_text.strip():
                return False, len(entries)
        now = time.time()
        entry = {"text": observation, "ts": now}
        if source:
            entry["source"] = source
        entries.append(entry)
        if max_observations is not None and len(entries) > max_observations:
            entries = entries[-max_observations:]
        conn.execute(
            "UPDATE open_problems SET observations = ?, last_touched_at = ? WHERE id = ?",
            (json.dumps(entries), now, problem_id),
        )
        return True, len(entries)

    return writer.transaction(apply)
