"""Shared interpretation of rendered own-content slots for Fountain restraint."""
from __future__ import annotations

# Accept historical ``own`` rows without rewriting them. The current builder
# records sense-derived and rendered distilled content under distinct labels.
# Keep seed, spectrum and disturbance out of the repetition signature.
OWN_CONTENT_SLOTS = ("own", "own_sense", "own_render")


def own_signature(retrieval_manifest):
    return frozenset(
        belief_id for belief_id, slot, *_ in retrieval_manifest
        if belief_id and slot in OWN_CONTENT_SLOTS
    )


def recent_own_overlap(reader, current_ids):
    """Maximum own-content Jaccard against the last three nonempty logged fires.

    An unavailable history is not grounds to suppress a new fire. Preserve the
    original best-effort read behaviour and the three-fire history window.
    """
    if reader is None or not current_ids:
        return 0.0
    max_jaccard = 0.0
    placeholders = ", ".join("?" for _ in OWN_CONTENT_SLOTS)
    try:
        prev_fires = reader.read(
            "SELECT DISTINCT frl.fire_id "
            "FROM fountain_retrieval_log frl "
            "JOIN fountain_events fe ON frl.fire_id = fe.id "
            "WHERE fe.thought != '' "
            "ORDER BY frl.fire_id DESC LIMIT 3"
        )
        for pf in prev_fires:
            prev_rows = reader.read(
                "SELECT DISTINCT belief_id FROM fountain_retrieval_log "
                f"WHERE fire_id = ? AND slot IN ({placeholders})",
                (pf["fire_id"], *OWN_CONTENT_SLOTS),
            )
            prev_ids = frozenset(r["belief_id"] for r in prev_rows)
            if prev_ids:
                union = current_ids | prev_ids
                if union:
                    max_jaccard = max(
                        max_jaccard, len(current_ids & prev_ids) / len(union)
                    )
    except Exception:
        pass
    return max_jaccard


def has_tracked_world_input(events, excluded_streams):
    """Whether WorldBridge selection consumed a tracked nonempty fingerprint.

    Dedup-exempt streams do not spend a fingerprint and must not, by themselves,
    disable stillness. The selector has already recorded its kept fingerprints
    when the builder returns. Give newly selected tracked content a chance to
    reach the generation path rather than dropping it at the restraint gate.
    """
    return any(
        event.get("formatted_text")
        and event.get("stream") not in excluded_streams
        for event in (events or ())
    )


def should_compare(current_ids, readiness, cap, tracked_world_input):
    """Only compare at low firing readiness and without consumed fresh input."""
    return bool(current_ids) and readiness < cap and not tracked_world_input
