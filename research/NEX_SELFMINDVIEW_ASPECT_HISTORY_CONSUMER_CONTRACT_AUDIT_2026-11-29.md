# SelfMindView aspect-history consumer contract audit — 29 November 2026

## Scope and method

This is a bounded source-level audit of the SelfMindView.aspect_history() projections against the actual Phase-40 consumers in Metacognition._detect_drift(). It follows each consumer's required row keys backward through the projection's SQL SELECT list to the persisted self_mind_snapshots fields. It is not a repository-wide proof that no other consumers exist, and it is not live-host observation.

## Consumer-to-projection comparison

| Consumer | Requested aspect | Keys actually read by consumer | Keys selected by aspect_history() | Result |
|---|---|---|---|---|
| _detect_drift() attention-groove detector | attention | current_themes_json | taken_at, recent_belief_count_5m, recent_gate_count_5m, current_drive_theme | Required field silently omitted |
| _detect_drift() uncertainty-stagnation detector | uncertainty | open_problem_count | taken_at, open_problem_count, review_queue_count, t3_t4_count | Required field present |

The snapshot writer persists current_themes_json from the current attention state. The real attention history projection does not select it. The attention consumer uses row.get("current_themes_json") or "[]"; therefore the missing field is converted to an empty theme set rather than raising. With the real reader attached, the recurring-theme overlap condition cannot be reached from the stored theme values. PR #488 supplies test-only characterization using four temporary snapshot rows and the real reader, and contrasts it with a controlled history provider that supplies the required key.

The uncertainty consumer's required open_problem_count is selected by its projection. This audit found no corresponding required-key mismatch in that second Phase-40 history consumer.

## Interpretation and limits

This narrows the known defect to the attention historical projection/consumer contract. It does not establish whether the intended correction belongs in the reader (expose the already-persisted field) or the consumer (use only the documented numerical projection). The method docstring describes numerical metrics, while the attention consumer expects a JSON theme field; the correct API contract is not established by naming alone.

The live current_summary() path is separate: it computes current state from live databases and can report current processing themes. That does not repair the historical aspect_history("attention") path. Likewise, the presence of a stored snapshot field is not proof that a consumer receives it.

## Development-method finding

For every cross-faculty or historical wire, build a small contract table:

1. producer value and exact persisted column;
2. reader/projection SELECT list and returned key;
3. consumer's exact key access and fallback behaviour;
4. fixture proving the real reader-to-consumer edge.

A producer-only test can pass while a projection silently drops a field. A consumer-only test with a hand-built dictionary can also pass while bypassing the real projection. The strongest bounded test uses the real persistence writer, real projection reader and real consumer, then uses a controlled provider only as a diagnostic contrast.

## Status and next step

G-97 remains OPEN / source-confirmed projection-contract mismatch. PR #488 is draft, test-only, and exact-head CI passed at 5d545085603f6607a5e2b33bce25803ca683e879 (workflow 46274342458): 3,080 passed, 7 skipped, 5 xfailed, 86 subtests; sandbox and baseline passed.

Next: locate any authoritative Phase-40 interface contract or design note that decides whether historical attention is numerical-only or includes themes. Until then, do not select a runtime fix, alter snapshot schema/cadence, change thresholds, or infer live impact. Phase 0 / Gate 0 only.
