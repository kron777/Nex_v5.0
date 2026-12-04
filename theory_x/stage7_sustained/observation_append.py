"""One-pen observation append shared by problem feedback and FocusLoop."""
from __future__ import annotations

import json
import time


def parse_observations(raw):
    """Read legacy text and attributed entries without rewriting bad history."""
    try:
        entries = json.loads(raw if raw is not None else "[]")
    except (ValueError, TypeError, RecursionError) as exc:
        raise ValueError("malformed problem observations; original history preserved") from exc
    if not isinstance(entries, list):
        raise ValueError("problem observations must be a list; original history preserved")
    for item in entries:
        text = item.get("text") if isinstance(item, dict) else item
        if not isinstance(text, str) or not text.strip():
            raise ValueError("invalid observation text; original history preserved")
    return entries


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
    if max_observations is not None and (type(max_observations) is not int or max_observations < 1):
        raise ValueError("observation limit must be a positive integer")

    def apply(conn):
        row = conn.execute(
            "SELECT observations, state, title FROM open_problems WHERE id = ?", (problem_id,)
        ).fetchone()
        if row is None:
            return False, 0
        entries = parse_observations(row[0])
        if not isinstance(observation, str) or not observation.strip():
            return False, len(entries)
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
        previous_count = len(entries)
        entries.append(entry)
        if max_observations is not None and len(entries) > max_observations:
            entries = entries[-max_observations:]
        changed = conn.execute(
            "UPDATE open_problems SET observations = ?, "
            "last_touched_at = MAX(last_touched_at, ?) WHERE id = ?",
            (json.dumps(entries), now, problem_id),
        ).rowcount
        if changed != 1:
            return False, previous_count
        return True, len(entries)

    return writer.transaction(apply)
