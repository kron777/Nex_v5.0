"""TaggingBeliefWriter — wraps a beliefs Writer to auto-inject tags on INSERT.

Intercepts explicit-column-list INSERT [OR IGNORE] INTO beliefs statements,
extracts the content value, generates tags via tag_protocol.generate(), and
appends the tags column+value to the statement.

Pass-through (unchanged + stderr log) when:
- Not an INSERT INTO beliefs
- Column list already contains 'tags' (caller set it)
- No explicit column list (positional INSERT)
- 'content' not in the column list
- Parsing fails for any reason

INSERTs that arrive from non-cognition paths (seed scripts, admin tools) that
use positional form or lack 'content' are logged once per occurrence so the
count is visible for follow-up.
"""
from __future__ import annotations

import json
import re
import sys
from typing import Any, Sequence

from theory_x.tag_protocol.tag_ops import generate

# Matches any INSERT [OR IGNORE] INTO beliefs statement
_INSERT_BELIEFS_RE = re.compile(
    r"INSERT\s+(?:OR\s+IGNORE\s+)?INTO\s+beliefs\b",
    re.IGNORECASE,
)

# Matches explicit-column-list form and captures (col_list, val_list)
_COL_LIST_RE = re.compile(
    r"INSERT\s+(?:OR\s+IGNORE\s+)?INTO\s+beliefs\s*"
    r"\(\s*([^)]+?)\s*\)\s*VALUES\s*\(\s*([^)]+?)\s*\)",
    re.IGNORECASE | re.DOTALL,
)


def _parse_insert(sql: str) -> tuple[list[str], list[str]] | None:
    """Extract (col_names, val_tokens) from a beliefs INSERT, or None."""
    m = _COL_LIST_RE.search(sql)
    if not m:
        return None
    col_names = [c.strip().lower() for c in m.group(1).split(",")]
    val_tokens = [v.strip() for v in m.group(2).split(",")]
    if len(col_names) != len(val_tokens):
        return None
    return col_names, val_tokens


def _content_param_index(col_names: list[str], val_tokens: list[str]) -> int | None:
    """Return the params[] index for the 'content' column, or None."""
    if "content" not in col_names:
        return None
    col_idx = col_names.index("content")
    param_count = 0
    for i, tok in enumerate(val_tokens):
        if i == col_idx:
            return param_count if tok == "?" else None
        if tok == "?":
            param_count += 1
    return None


def _inject_tags_into_sql(
    sql: str, params: tuple, content: str
) -> tuple[str, tuple]:
    """Rewrite sql+params to append 'tags' column and its JSON value."""
    m = _COL_LIST_RE.search(sql)
    if not m:
        return sql, params

    try:
        tags_json = json.dumps(generate(content))
    except Exception as exc:
        print(f"TaggingBeliefWriter: generate() failed: {exc}", file=sys.stderr)
        tags_json = "[]"

    # m.end(1) = position right after the column list content
    # m.end(2) = position right after the VALUES content
    # Inserting at these positions appends to each list without disturbing
    # the surrounding parentheses or whitespace.
    new_sql = (
        sql[: m.end(1)]
        + ", tags"
        + sql[m.end(1) : m.end(2)]
        + ", ?"
        + sql[m.end(2) :]
    )
    return new_sql, tuple(params) + (tags_json,)


class TaggingBeliefWriter:
    """Wraps a beliefs Writer to auto-generate tags on INSERT.

    Drop-in replacement at the writers["beliefs"] slot in run.py /
    gui/server.py. All other Writer API methods are delegated unchanged.
    """

    def __init__(self, inner_writer) -> None:
        self._inner = inner_writer
        self.db_path = inner_writer.db_path
        self.name = getattr(inner_writer, "name", "beliefs")
        self._intake_probe = None
        self._probe_tried = False  # lazy init guard

    def write(self, sql: str, params: Sequence[Any] = ()) -> Any:
        sql, params = self.prepare_write(sql, params)
        return self._inner.write(sql, params)

    def prepare_write(self, sql: str, params: Sequence[Any] = ()) -> tuple[str, tuple]:
        """Prepare the usual tagged INSERT before a canonical Writer transaction.

        Run on the caller thread: the optional intake probe can use the inner
        Writer. Never call this from inside that Writer's transaction callback.
        """
        params = tuple(params)

        # 1 — only intercept INSERT INTO beliefs
        if not _INSERT_BELIEFS_RE.search(sql):
            return sql, params

        # 2 — parse the column list
        parsed = _parse_insert(sql)
        if parsed is None:
            print(
                f"TaggingBeliefWriter: no explicit col list, pass-through: "
                f"{sql[:100]!r}",
                file=sys.stderr,
            )
            return sql, params

        col_names, val_tokens = parsed

        # 3 — skip if caller already provided tags
        if "tags" in col_names:
            return sql, params

        # 4 — locate content in params
        content_idx = _content_param_index(col_names, val_tokens)
        if content_idx is None or content_idx >= len(params):
            print(
                f"TaggingBeliefWriter: content not extractable, pass-through: "
                f"{sql[:100]!r}",
                file=sys.stderr,
            )
            return sql, params

        # 4b — §8 intake resonance probe (UNIVERSAL chokepoint:
        # every belief from every writer passes here). Observational,
        # never raises. Writes via self._inner to avoid recursion.
        try:
            import os as _os
            if _os.environ.get('NEX5_INTAKE_RESONANCE_OFF') != '1':
                if not self._probe_tried:
                    self._probe_tried = True
                    try:
                        from substrate.reader import Reader as _Reader
                        from theory_x.stage2_dynamic.intake_resonance import IntakeResonance
                        self._intake_probe = IntakeResonance(_Reader(self.db_path), self._inner)
                    except Exception as _e:
                        import sys as _sys
                        print('TaggingBeliefWriter: probe init failed: %r' % (_e,), file=_sys.stderr)
                        self._intake_probe = None
                if self._intake_probe is not None:
                    self._intake_probe.compute(str(params[content_idx]))
        except Exception as _pe:
            import sys as _sys
            print('TaggingBeliefWriter: probe compute failed: %r' % (_pe,), file=_sys.stderr)

        # 5 — rewrite SQL+params with injected tags
        new_sql, new_params = _inject_tags_into_sql(
            sql, params, str(params[content_idx])
        )
        return new_sql, new_params

    def transaction(self, callback):
        """Delegate a transaction over explicitly prepared statements."""
        return self._inner.transaction(callback)

    def write_many(self, statements) -> list[Any]:
        return self._inner.write_many(statements)

    def write_many_with_counts(
        self, statements, *, continue_on_integrity_error: bool = False
    ) -> list[tuple[Any, int]]:
        """Delegate counted batches to the canonical Writer.

        These batches are used for non-belief tables in beliefs.db (for example
        belief_edges); preserve the Writer's atomicity and per-statement counts.
        """
        return self._inner.write_many_with_counts(
            statements,
            continue_on_integrity_error=continue_on_integrity_error,
        )

    def queue_depth(self) -> int:
        return self._inner.queue_depth()

    def close(self, timeout: float = 10.0) -> None:
        self._inner.close(timeout=timeout)

    def start(self) -> None:
        self._inner.start()
