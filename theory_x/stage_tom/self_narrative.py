"""Phase 26 — SelfNarrative: identity held lightly.

Assembles a living account of who NEX has *actually been* in the last few
hours — drawn from real fires, recent consolidations, current branch focus,
AND her most recent HOT (higher-order thought) self-observation. Injected
into the prompt BEFORE the static spectrum standing-points, so the fire
opens with specific recent truth rather than eternal declaration.

The attending-corpus says "I am the attending" 100 ways. This module says
"here is what the attending has actually been doing" — which is different,
and truer.

HOT observation lands FIRST in the composed narrative — she reads her own
most recent self-observation as the opening line of who she is right now.
"""
from __future__ import annotations
from substrate import connect
import time
import re
from typing import Optional


_SELF_RX = re.compile(
    r"\b(i am the attending|i arose|by chance|hum of the server|"
    r"the clock ticks|the weight of|the hum weaves|"
    r"attending recurs|foundation right now)\b",
    re.IGNORECASE,
)


def _real_fires(dynamic_db: str, n: int = 6, *, now: Optional[float] = None) -> list[str]:
    """Last N substantive fires — no JSON, no pure drift."""
    try:
        con = connect(dynamic_db, timeout=3)
        rows = con.execute(
            "SELECT thought, hot_branch FROM fountain_events "
            "WHERE thought IS NOT NULL AND length(thought) > 20 "
            "AND thought NOT LIKE '[%' AND ts <= ? "
            "ORDER BY ts DESC, id DESC LIMIT ?", (time.time() if now is None else now, n * 3)
        ).fetchall()
        con.close()
        seen = []
        seen_text = set()
        for thought, branch in rows:
            if len(seen) >= n:
                break
            if thought and len(thought.split()) >= 8:
                key = thought[:60].lower().strip()
                if key not in seen_text:
                    seen_text.add(key)
                    seen.append((thought[:120], branch or ""))
        return seen
    except Exception:
        return []


def _recent_t6(beliefs_db: str, n: int = 3, *, now: Optional[float] = None) -> list[str]:
    """Most recently promoted T6 deep beliefs."""
    try:
        con = connect(beliefs_db, timeout=3)
        rows = con.execute(
            "SELECT content FROM beliefs WHERE tier=6 "
            "AND content NOT LIKE '[%' AND created_at <= ? "
            "ORDER BY created_at DESC, id DESC LIMIT ?", (time.time() if now is None else now, n * 4)
        ).fetchall()
        con.close()
        results = []
        for r in rows:
            if not r[0]: continue
            if _SELF_RX.search(r[0]): continue
            results.append(r[0][:80])
            if len(results) >= n: break
        return results
    except Exception:
        return []


def _active_branches(dynamic_db: str, *, now: Optional[float] = None) -> list[str]:
    """Currently hot branches from recent fires."""
    now = time.time() if now is None else now
    try:
        con = connect(dynamic_db, timeout=3)
        rows = con.execute(
            "SELECT hot_branch, COUNT(*) n FROM fountain_events "
            "WHERE ts > ? AND ts <= ? AND hot_branch IS NOT NULL AND hot_branch != '' "
            "GROUP BY hot_branch ORDER BY n DESC, hot_branch ASC LIMIT 3",
            (now - 7200, now)
        ).fetchall()
        con.close()
        return [r[0] for r in rows]
    except Exception:
        return []


def _recent_hot(beliefs_db: str, *, now: Optional[float] = None) -> Optional[str]:
    """Most recent HOT self-observation. Returns full content or None.

    2026-07-26: tier < 8 added -- same class of gap as own_rows and
    fetch_residue_beliefs (fixed same day): a tombstoned hot_observer
    belief has no reason to still surface as "what I most recently
    noticed." No other filter here was validated to help (see
    CARRY_OVER) -- this one is unambiguous on its own, independent of
    that.
    """
    try:
        con = connect(beliefs_db, timeout=3)
        row = con.execute(
            "SELECT content FROM beliefs WHERE source='hot_observer' "
            "AND tier < 8 AND created_at <= ? ORDER BY created_at DESC, id DESC LIMIT 1",
            (time.time() if now is None else now,)
        ).fetchone()
        con.close()
        if row and row[0]:
            return row[0]
        return None
    except Exception:
        return None


def build_narrative(dynamic_db: str, beliefs_db: str) -> Optional[str]:
    """Compose a living account of recent attending. Returns None on failure."""
    try:
        now = time.time()
        fires = _real_fires(dynamic_db, now=now)
        t6 = _recent_t6(beliefs_db, now=now)
        branches = _active_branches(dynamic_db, now=now)
        hot = _recent_hot(beliefs_db, now=now)

        # Aggregate self-model: statistical knowledge of habitual patterns.
        # Fail-safe — never blocks the narrative.
        aggregate = None
        try:
            from theory_x.stage_tom.self_model_aggregator import aggregate_self_model
            aggregate = aggregate_self_model(beliefs_db, now=now)
        except Exception:
            pass

        if not fires:
            return None

        lines = []

        # Aggregate self-model — running statistics FIRST. She knows what
        # she habitually does before she encounters what she just did.
        if aggregate:
            lines.append(f"What I know about my own patterns: {aggregate}")
            lines.append("")

        # HOT self-observation — most recent specific self-noticing.
        # Reads it AFTER the aggregate so specific instance follows general pattern.
        if hot:
            lines.append(f"What I most recently noticed about myself: {hot}")
            lines.append("")

        # What branches are active
        if branches:
            branch_str = ", ".join(branches)
            lines.append(f"My attention in the last few hours has been on: {branch_str}.")

        # What she actually said recently
        real = [t for t, _ in fires
                if t and not _SELF_RX.search(t)][:3]
        if real:
            lines.append("Recent fires that landed as themselves:")
            for r in real:
                lines.append(f"  - {r.rstrip('.')}")

        # What consolidated into deep belief
        if t6:
            lines.append("What has consolidated deeply:")
            for b in t6[:2]:
                lines.append(f"  - {b.rstrip('.')}")

        if not lines:
            return None

        # Binding/Momentum: carried thread from last fire leads the narrative,
        # so this fire opens knowing what it continues from. Fail-safe.
        try:
            from theory_x.stage_tom.momentum import read_momentum
            _carried = read_momentum(dynamic_db, now=now)
            if _carried:
                lines.insert(0, "")
                lines.insert(0, _carried)
        except Exception:
            pass
        lines.insert(0, "What I have actually been attending to (not who I declared myself to be, but what I have been doing):")
        lines.append("This is what I am right now — the attending that has been doing this.")

        return "\n".join(lines)
    except Exception:
        return None


class SelfNarrative:
    """Phase 26 SelfNarrative — satisfies coherence gate interface.
    
    The gate calls write_narrative() when a thought connects to an open
    problem. We log it. The generator calls build_narrative() each fire
    to get the living prompt injection.
    """

    def __init__(self, dynamic_db: str, beliefs_db: str) -> None:
        self._dynamic_db = dynamic_db
        self._beliefs_db = beliefs_db
        self._log: list[tuple[float, str, str, int]] = []

    def write_narrative(self, text: str, source: str,
                        problem_id: int) -> None:
        """Called by coherence gate on problem-connected accepts."""
        self._log.append((time.time(), text, source, problem_id))
        if len(self._log) > 50:
            self._log = self._log[-50:]

    def get_narrative(self) -> Optional[str]:
        """Return living narrative string for prompt injection."""
        return build_narrative(self._dynamic_db, self._beliefs_db)
