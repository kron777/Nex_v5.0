"""
World Bridge — Phase A: Selection logger.

Per Design v0.2. Selects sense events that would be injected
into the fountain composition prompt. Phase A: logs only.
Phase B (future): inject into generator.py:604.

Selection algorithm:
  1. Active external + qualitative-internal streams in freshness window
  2. One event per stream, capped at 5
  3. Stream-type variety prioritization
  4. Format with minimal generic parser

Audit corrections applied:
  - timestamp column (not ts)
  - signals/log in beliefs.db (not dynamic.db)
  - Live cadence computation (no stored table)
  - crypto.* skipped (noise-filtered upstream and here)
  - internal.meta_awareness uses specific fields, not raw truncation
"""

from __future__ import annotations

import json
import logging
import re
import threading
from substrate import Reader, Writer
import time
from collections import defaultdict, deque
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

ENABLED = True
MAX_SELECTIONS = 5
DEFAULT_FRESHNESS_WINDOW_SECONDS = 600
CADENCE_MULTIPLIER = 5
CADENCE_LOOKBACK_SECONDS = 3600
DEDUP_HISTORY_SIZE = 15  # ~3 injections × 5 external slots; evicts oldest on overflow

# Streams exempt from dedup tracking. temporal changes every minute (always fresh),
# meta_awareness changes only when adapter count shifts. Neither wastes a history
# slot usefully — excluding them leaves room for slow-cadence external content.
DEDUP_EXCLUDED_STREAMS = {
    "internal.temporal",
    "internal.meta_awareness",
    # HN re-inserts the same top-stories on every poll cycle. Dedup
    # correctly blocks them as repeats; net effect is HN content rarely
    # reaches prompts despite being the freshest external stream.
    # Treat like internal.temporal — pass through, never tracked.
    "emerging_tech.hn",
}

# Phase C: payload body extraction
INCLUDE_BODIES = True               # flip False to revert to title-only
BODY_MAX_CHARS = 150                # per-event body truncation limit
TOTAL_INJECTION_CHAR_BUDGET = 1500  # cap on total chars injected per fountain fire
BODY_FIELDS = ("summary", "description", "abstract", "content", "snippet", "excerpt")

# Compiled once — used in _parse_payload
_ARXIV_BOILERPLATE = re.compile(
    r"^arXiv:\S+\s+Announce Type:\s+\w+\s*\n?Abstract:\s*", re.IGNORECASE
)
_HTML_TAG = re.compile(r"<[^>]+>")

QUALITATIVE_INTERNAL_STREAMS = {
    "internal.temporal",
    "internal.meta_awareness",
    "internal.proprioception",
    "internal.interoception",
}
NOISY_INTERNAL_STREAMS = {
    "internal.fountain",
}
NOISE_PREFIX_PATTERN = re.compile(r"^(crypto\.|market\.)", re.IGNORECASE)


@dataclass
class StagedWorldInput:
    events: List[Dict[str, Any]]
    log_id: Optional[int]
    acknowledged: bool = False
    owner: object | None = None


class WorldBridgeSelector:
    """
    Selects sense events for World Bridge injection.
    Phase A: select + log only, no prompt modification.
    """

    def __init__(
        self,
        sense_db_path: str,
        beliefs_db_path: str,
        sense_reader: Reader | None = None,
        beliefs_writer: Writer | None = None,
    ) -> None:
        self._sense_db = sense_db_path
        self._beliefs_db = beliefs_db_path
        self._sense_reader = sense_reader or Reader(sense_db_path)
        self._beliefs_writer = beliefs_writer
        self._recent_fingerprints: deque = deque(maxlen=DEDUP_HISTORY_SIZE)
        self._receipt_lock = threading.Lock()
        self._owner = object()
        self._restored = False

    def _restore_history(self):
        """The compact receipt history is in delivery order, independent of staging."""
        with self._receipt_lock:
            if self._restored:
                return
            try:
                rows = Reader(self._beliefs_db).read(
                    "SELECT fingerprint FROM world_bridge_recent ORDER BY seq DESC LIMIT ?",
                    (DEDUP_HISTORY_SIZE,),
                )
            except Exception as exc:
                logger.debug("World Bridge history unavailable: %s", exc)
                return
            self._recent_fingerprints.extend(row[0] for row in reversed(rows))
            self._restored = True

    def select_and_log(
        self,
        fountain_event_id: Optional[int] = None,
        mark_injected: bool = False,
    ) -> Optional[List[Dict[str, Any]]]:
        """Legacy immediate-selection API; preserve its existing dedup contract."""
        result = self._select(fountain_event_id, mark_injected, staged=False)
        return result.events if result is not None else None

    def stage_for_prompt(self) -> Optional[StagedWorldInput]:
        """Select without spending fingerprints or claiming delivery."""
        if ENABLED:
            self._restore_history()
        return self._select(None, False, staged=True)

    def _select(self, fountain_event_id, mark_injected, *, staged):
        if not ENABLED:
            return None
        try:
            active_streams = self._identify_active_streams()
            if not active_streams:
                log_id = self._log_selection(
                    fountain_event_id=fountain_event_id,
                    selections=[], streams_seen=[], injected=False,
                    notes="no_active_streams",
                )
                return StagedWorldInput([], log_id)

            raw_events = self._pick_events(active_streams)
            formatted = self._format_selections(raw_events)
            pre_dedup = len(formatted)
            formatted = self._dedup(formatted, remember=not staged)
            skipped = pre_dedup - len(formatted)
            notes = f"ok_deduped_{skipped}" if skipped else "ok"
            if staged:
                notes = "staged_" + notes
            log_id = self._log_selection(
                fountain_event_id=fountain_event_id,
                selections=formatted,
                streams_seen=[s["stream"] for s in active_streams],
                injected=mark_injected,
                notes=notes,
            )
            return StagedWorldInput(formatted, log_id, owner=self._owner)
        except Exception as e:
            logger.warning("WorldBridge selector error: %s", e)
            return None

    def acknowledge_delivery(self, staged: StagedWorldInput, prompt: str, *,
                             persist: bool = True) -> bool:
        """Acknowledge rendered events after a normal VoiceClient response.

        A stage is not a delivery. Stop may forbid further optional writes,
        so the in-memory receipt can be retained without a durable ack.
        """
        if staged is None or staged.owner is not self._owner or not staged.events:
            return False
        lines = set(prompt.splitlines())
        if not all(f"  - {e['formatted_text']}" in lines for e in staged.events):
            return False
        fingerprints = [self._event_fingerprint(e) for e in staged.events
                        if e["stream"] not in DEDUP_EXCLUDED_STREAMS]

        def commit(conn):
            changed = conn.execute(
                "UPDATE world_bridge_log SET injected=1, "
                "notes=COALESCE(notes,'') || ';response_acknowledged' "
                "WHERE id=? AND injected=0 AND selected_events_json=? AND selection_count=?",
                (staged.log_id, json.dumps(staged.events, default=str), len(staged.events)),
            ).rowcount
            if changed != 1:
                return False
            for fp in fingerprints:
                if conn.execute(
                    "INSERT INTO world_bridge_recent(fingerprint) VALUES (?)", (fp,)
                ).rowcount != 1:
                    raise RuntimeError("World Bridge fingerprint write was ignored")
            conn.execute(
                "DELETE FROM world_bridge_recent WHERE seq NOT IN "
                "(SELECT seq FROM world_bridge_recent ORDER BY seq DESC LIMIT ?)",
                (DEDUP_HISTORY_SIZE,),
            )
            return True

        with self._receipt_lock:
            if staged.acknowledged or any(fp in self._recent_fingerprints for fp in fingerprints):
                return False
            if persist:
                if staged.log_id is None:
                    return False
                writer = self._beliefs_writer
                try:
                    if writer is None:
                        writer = Writer(self._beliefs_db, name="world_bridge")
                    if not writer.transaction(commit):
                        return False
                except Exception as exc:
                    logger.warning("WorldBridge delivery receipt write failed: %s", exc)
                    return False
                finally:
                    if self._beliefs_writer is None and writer is not None:
                        writer.close()
            staged.acknowledged = True
            self._recent_fingerprints.extend(fingerprints)
            return True

    # ------------------------------------------------------------------ #
    # Stream identification                                                #
    # ------------------------------------------------------------------ #

    def _identify_active_streams(self) -> List[Dict[str, Any]]:
        """
        Find streams with a recent event inside their freshness window.
        Returns list of {stream, last_ts, freshness_window, cadence}.
        """
        now = time.time()
        cadences = self._compute_stream_cadences(now)

        try:
            rows = self._sense_reader.read(
                """
                SELECT stream, MAX(timestamp) AS last_ts
                FROM sense_events
                WHERE timestamp > ? AND timestamp <= ?
                GROUP BY stream
                """,
                (now - CADENCE_LOOKBACK_SECONDS, now),
            )
        except Exception as e:
            logger.debug("WorldBridge: stream identification failed: %s", e)
            return []

        active = []
        for row in rows:
            stream = row["stream"]
            last_ts = row["last_ts"]

            if NOISE_PREFIX_PATTERN.match(stream):
                continue
            if stream in NOISY_INTERNAL_STREAMS:
                continue
            if stream.startswith("internal.") and stream not in QUALITATIVE_INTERNAL_STREAMS:
                continue

            cadence = cadences.get(stream, DEFAULT_FRESHNESS_WINDOW_SECONDS / CADENCE_MULTIPLIER)
            window = max(60, cadence * CADENCE_MULTIPLIER)

            if 0 <= (now - last_ts) <= window:
                active.append({
                    "stream": stream,
                    "last_ts": last_ts,
                    "freshness_window": window,
                    "cadence": cadence,
                })

        return active

    def _compute_stream_cadences(self, now: float) -> Dict[str, float]:
        """
        Live cadence — same math as SilenceDetector.
        Returns mean inter-event gap per stream over last hour.
        """
        try:
            rows = self._sense_reader.read(
                """
                SELECT stream, timestamp
                FROM sense_events
                WHERE timestamp > ? AND timestamp <= ?
                ORDER BY stream, timestamp ASC
                """,
                (now - CADENCE_LOOKBACK_SECONDS, now),
            )
        except Exception as e:
            logger.debug("WorldBridge: cadence calc failed: %s", e)
            return {}

        stream_times: Dict[str, List[float]] = defaultdict(list)
        for stream, ts in rows:
            stream_times[stream].append(ts)

        cadences: Dict[str, float] = {}
        for stream, times in stream_times.items():
            if len(times) < 2:
                continue
            gaps = [times[i + 1] - times[i] for i in range(len(times) - 1)]
            if gaps:
                cadences[stream] = max(1.0, sum(gaps) / len(gaps))

        return cadences

    # ------------------------------------------------------------------ #
    # Event picking                                                        #
    # ------------------------------------------------------------------ #

    def _pick_events(
        self, active_streams: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Latest observed eligible timestamp per active stream, capped at MAX_SELECTIONS.
        Do not replace an already identified event with a later, unqualified row.
        Soft variety: cap internal streams at 2 of 5.
        """
        # Freshest stream first
        sorted_streams = sorted(active_streams, key=lambda s: s["last_ts"], reverse=True)

        selected: List[Dict[str, Any]] = []
        internal_count = 0
        for s in sorted_streams:
            if len(selected) >= MAX_SELECTIONS:
                break
            is_internal = s["stream"].startswith("internal.")
            if is_internal and internal_count >= 2:
                continue
            selected.append(s)
            if is_internal:
                internal_count += 1

        events: List[Dict[str, Any]] = []
        try:
            for s in selected:
                row = self._sense_reader.read_one(
                    """
                    SELECT id, stream, timestamp, payload
                    FROM sense_events
                    WHERE stream = ? AND timestamp = ?
                    ORDER BY id DESC
                    LIMIT 1
                    """,
                    (s["stream"], s["last_ts"]),
                )
                if row:
                    events.append(dict(row))
        except Exception as e:
            logger.debug("WorldBridge: event fetch failed: %s", e)

        return events

    # ------------------------------------------------------------------ #
    # Formatting                                                           #
    # ------------------------------------------------------------------ #

    def _format_selections(
        self, events: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Returns list of {stream, formatted_text, timestamp}, within char budget."""
        formatted = []
        budget = TOTAL_INJECTION_CHAR_BUDGET
        for ev in events:
            text = self._parse_payload(ev["stream"], ev.get("payload") or "")
            if not text:
                continue
            if len(text) > budget:
                break
            formatted.append({
                "stream": ev["stream"],
                "formatted_text": text,
                "timestamp": ev["timestamp"],
            })
            budget -= len(text)
        return formatted

    def _parse_payload(self, stream: str, payload: str) -> str:
        """
        Parse a sense event payload into a formatted injection line.
        Phase C: extracts title + truncated body when INCLUDE_BODIES is on.
        Returns empty string to skip the event.
        """
        prefix = self._stream_prefix(stream)

        if stream == "internal.temporal":
            try:
                data = json.loads(payload) if payload else {}
                iso = data.get("iso_local") or data.get("iso") or ""
                return f"[{prefix}] {iso}" if iso else ""
            except (json.JSONDecodeError, TypeError):
                return ""

        if stream == "internal.meta_awareness":
            try:
                data = json.loads(payload) if payload else {}
                count = data.get("sense_adapter_count")
                running = data.get("sense_global_running")
                if count is not None:
                    state = "running" if running else "idle"
                    return f"[{prefix}] {count} adapters {state}"
            except (json.JSONDecodeError, TypeError):
                pass
            return ""

        if stream == "internal.interoception":
            if not payload:
                return ""
            try:
                data = json.loads(payload)
                total = data.get("total_beliefs", 0)
                locked = data.get("locked_beliefs", 0)
                tier_counts = data.get("tier_counts") or {}
                parts = [f"{total} beliefs held, {locked} locked"]
                if tier_counts:
                    dominant = max(tier_counts, key=lambda k: tier_counts[k])
                    parts.append(f"dominant tier: {dominant}")
                delta = data.get("beliefs_since_last_poll")
                if delta is not None and delta != 0:
                    sign = "+" if delta > 0 else ""
                    parts.append(f"{sign}{delta} since last check")
                return f"[substrate] {', '.join(parts)}"
            except (json.JSONDecodeError, TypeError):
                return ""

        try:
            data = json.loads(payload) if payload else {}
        except (json.JSONDecodeError, TypeError):
            data = {}

        if not isinstance(data, dict):
            snippet = str(payload)[:80].replace("\n", " ").strip()
            return f"[{prefix}] {snippet}" if snippet else ""

        title = str(data.get("title") or data.get("name") or "").strip()

        body = ""
        if INCLUDE_BODIES:
            for field in BODY_FIELDS:
                val = data.get(field)
                if val:
                    body = str(val).strip()
                    if body:
                        break
            if body:
                body = _ARXIV_BOILERPLATE.sub("", body)
                body = _HTML_TAG.sub("", body)
                body = re.sub(r"\s+", " ", body).strip()
                if len(body) > BODY_MAX_CHARS:
                    body = body[:BODY_MAX_CHARS].rstrip() + "..."
                # Drop body if it's too short to add value or just echoes the title
                if len(body) < 15 or body.lower().startswith(title.lower()[:40]):
                    body = ""

        if title and body:
            return f"[{prefix}] {title} — {body}"
        if title:
            return f"[{prefix}] {title}"
        if body:
            return f"[{prefix}] {body}"

        url = str(data.get("url") or data.get("link") or "").strip()
        if url:
            return f"[{prefix}] {url[:150]}"

        snippet = str(payload)[:80].replace("\n", " ").strip()
        return f"[{prefix}] {snippet}" if snippet else ""

    def _stream_prefix(self, stream: str) -> str:
        """Map stream name to readable bracket tag."""
        if stream.startswith("news."):
            return "news"
        if stream.startswith("emerging_tech."):
            return "tech"
        if stream.startswith("ai_research.") or stream.startswith("agi."):
            return "research"
        if stream.startswith("crypto."):
            return "crypto"
        if stream.startswith("cognition."):
            return "cognition"
        if stream.startswith("philosophy."):
            return "philosophy"
        if stream.startswith("science."):
            return "science"
        if stream.startswith("literature."):
            return "lit"
        if stream.startswith("mathematics."):
            return "math"
        if stream.startswith("computing."):
            return "computing"
        if stream == "internal.temporal":
            return "temporal"
        if stream == "internal.meta_awareness":
            return "awareness"
        return stream.split(".")[0]

    # ------------------------------------------------------------------ #
    # Dedup                                                               #
    # ------------------------------------------------------------------ #

    def _event_fingerprint(self, event: Dict[str, Any]) -> str:
        """
        Fingerprint is the full formatted_text (title + body under Phase C).
        Two events with same title but different summaries get distinct fingerprints.
        """
        return event.get("formatted_text", "")

    def _dedup(self, formatted: List[Dict[str, Any]], *, remember: bool = True) -> List[Dict[str, Any]]:
        """
        Drop events whose fingerprint was already injected recently.
        Streams in DEDUP_EXCLUDED_STREAMS always pass through and are
        never tracked — they either change on every fire (temporal) or
        their repetition is harmless (meta_awareness).
        """
        kept = []
        with self._receipt_lock:
            seen = set(self._recent_fingerprints)
        for ev in formatted:
            if ev.get("stream") in DEDUP_EXCLUDED_STREAMS:
                kept.append(ev)
                continue
            fp = self._event_fingerprint(ev)
            if fp and fp not in seen:
                kept.append(ev)
                seen.add(fp)
                if remember:
                    with self._receipt_lock:
                        self._recent_fingerprints.append(fp)
        return kept

    # ------------------------------------------------------------------ #
    # Logging                                                              #
    # ------------------------------------------------------------------ #

    def _log_selection(
        self,
        fountain_event_id: Optional[int],
        selections: List[Dict[str, Any]],
        streams_seen: List[str],
        injected: bool,
        notes: str,
    ) -> Optional[int]:
        owns_writer = self._beliefs_writer is None
        writer = self._beliefs_writer
        try:
            if writer is None:
                writer = Writer(self._beliefs_db, name="world_bridge")
            result = writer.write_many_with_counts([(
                """
                INSERT INTO world_bridge_log
                  (ts, fountain_event_id, selected_events_json,
                   selection_count, streams_seen, injected, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    time.time(),
                    fountain_event_id,
                    json.dumps(selections, default=str),
                    len(selections),
                    ",".join(streams_seen),
                    int(injected),
                    notes,
                ),
            )])
            return result[0][0] if result[0][1] == 1 else None
        except Exception as e:
            logger.warning("WorldBridge log write failed: %s", e)
        finally:
            if owns_writer and writer is not None:
                try:
                    writer.close()
                except Exception:
                    pass
