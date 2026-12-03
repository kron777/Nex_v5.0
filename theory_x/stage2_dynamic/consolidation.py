"""Consolidation — quiet-triggered memory consolidation pass.

When a recorded user message is older than 300s, the runtime consolidation
loop may run its existing decay and prune pass. Runtime eligibility uses a
fresh conversation-store read, not an assumed field in the clock payload.
"""
from __future__ import annotations

import json
import time
from typing import Optional

import errors
from substrate import Reader
from .bonsai import BonsaiTree

THEORY_X_STAGE = 2

_QUIET_THRESHOLD_SECONDS = 300
_LOG_SOURCE = "consolidation"


def _external_quiet(sense_reader: Reader) -> bool:
    """Check if external activity has been quiet for > 300s."""
    try:
        row = sense_reader.read_one(
            "SELECT payload FROM sense_events "
            "WHERE stream = 'internal.temporal' "
            "ORDER BY id DESC LIMIT 1",
        )
        if row is None:
            return False
        payload = json.loads(row["payload"])
        seconds_since = payload.get("seconds_since_last_user_message")
        if seconds_since is not None:
            return float(seconds_since) > _QUIET_THRESHOLD_SECONDS
        return False
    except Exception as exc:
        errors.record(f"consolidation quiet check error: {exc}", source=_LOG_SOURCE, exc=exc)
        return False


def _conversation_quiet(conversations_reader: Reader) -> bool:
    """Use the canonical message history; unknown activity is not quiet."""
    try:
        row = conversations_reader.read_one(
            "SELECT MAX(timestamp) AS last_user_ts FROM messages WHERE role='user'"
        )
        if row is None or row["last_user_ts"] is None:
            return False
        return time.time() - float(row["last_user_ts"]) > _QUIET_THRESHOLD_SECONDS
    except Exception as exc:
        errors.record(f"consolidation conversation check error: {exc}",
                      source=_LOG_SOURCE, exc=exc)
        return False


def consolidation_pass(tree: BonsaiTree, sense_reader: Reader,
                       *, conversations_reader: Optional[Reader] = None) -> bool:
    """Run the existing consolidation pass if quiet.

    The live loop supplies the conversations reader. Preserve the explicitly
    supplied legacy sense-only path for older callers and fixtures.
    """
    quiet = (_conversation_quiet(conversations_reader)
             if conversations_reader is not None else _external_quiet(sense_reader))
    if not quiet:
        return False

    # During consolidation: decay tree more aggressively
    try:
        tree.decay_pass()
        pruned = tree.prune_pass()
        if pruned:
            errors.record(
                f"consolidation pruned {len(pruned)} branches: {pruned}",
                source=_LOG_SOURCE,
                level="INFO",
            )
    except Exception as exc:
        errors.record(f"consolidation pass error: {exc}", source=_LOG_SOURCE, exc=exc)
        return False
    return True
