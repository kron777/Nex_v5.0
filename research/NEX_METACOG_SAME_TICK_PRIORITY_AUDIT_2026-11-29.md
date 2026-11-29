# Metacognition same-tick observation priority — Phase 0 audit

**Source snapshot:** main at `b0b1171dce7757daa20ce1f417de2530b789b6cc` (29 November 2026).  
**Purpose:** characterize the persistence-to-prompt boundary when more than one Metacognition drift signal qualifies during one chat turn.  
**Scope:** source inspection and one isolated test only. No runtime, prompt, schema, flag, threshold, host or database outside the test fixture changed.

## Confirmed source path

1. `Metacognition.tick()` captures one `now = time.time()` value at the start of the tick (`theory_x/stage9_metacognition/metacognition.py:242-245`).
2. The Phase-40 drift detector returns a list of findings. In particular, topic-diversity collapse and uncertainty stagnation can both qualify in one call (`metacognition.py:515-642`). The tick iterates over that list and passes the same `now` to each `_write_event()` call (`metacognition.py:283-286)).
3. `get_recent()` orders unresolved events by `created_at DESC` only; there is no explicit secondary key (`metacognition.py:332-340`).
4. `format_for_prompt()` selects `recent[0]` and formats one event type into one self-observation line (`metacognition.py:369-408`).
5. In the GUI chat route, the same request path calls `state.metacognition.tick()`, then `format_for_prompt()`, then appends non-empty text to `belief_text` (`gui/server.py:1794-1797`).

Thus multiple distinct signals emitted during one tick can carry an identical timestamp, while the default recent-event projection has no source-defined tie-breaker and the prompt exposes only the first selected event. This is an ordering/selection contract question, not proof of a defect. The observed row order may be stable in a particular SQLite build, but no semantic priority is declared by the inspected query.

The optional `NEX5_SALIENT_SELF_OBS` path also re-ranks by salience and then `created_at` (`metacognition.py:342-367`). Equal-score events from the same tick would still have equal recency; this audit does not establish whether that flag is active on the host.

## Test characterization

`tests/test_metacognition_same_tick_priority.py` uses:
- the existing isolated temporary SQLite Writer/Reader fixture;
- the real `Metacognition.tick()`, drift detector, event writer, cache refresh, and prompt formatter;
- deterministic test providers that make topic-diversity collapse and uncertainty stagnation qualify on the same tick.

The test asserts that both typed findings are persisted with the same `created_at` value and that the prompt formatter returns one of the two corresponding observation lines. It deliberately does **not** assert which tied event wins.

## What remains unknown

- Should simultaneous findings be prioritised by detector order, severity, an explicit source-defined priority, stable insertion identity, or a combined summary?
- Is surfacing only one finding intentional, or should multiple independent findings be represented?
- What is the intended tie-break contract when two records have the same tick timestamp?
- Are there live turns where two or more findings qualify? This test uses controlled fixtures and does not establish host activation or event frequency.
- Does the selected line alter subsequent NEX behaviour? No behavioural claim is made.

## Next bounded step

Obtain the intended same-turn priority and cardinality contract before changing SQL ordering or prompt formatting. Once specified, add a deterministic assertion for that contract and preserve a negative control in which only one finding qualifies.

**Evidence classification:** source-confirmed call path + isolated test characterization pending exact-head CI. Runtime observation and behavioural effect remain UNKNOWN. Phase 0 / Gate 0 only.
