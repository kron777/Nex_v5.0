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

## Documentary intent and test-harness gap

The tracked THEORY_OF_SELF_PROTOCOL.md describes aspect_history() as a time-series of an aspect's numerical metrics. Its §6 schema also defines current_themes_json as an attention-aspect JSON column, and its §10 future-work text names attention narrowing as a Metacognition use case. It does not specify whether the historical attention consumer is allowed to read that JSON field. The protocol document is design documentation, not Founder Sign-Off or the Frozen V2.1 authority. It therefore narrows the documentary ambiguity but does not resolve the controlling interface contract.

The existing tests explain how the mismatch escaped:
- tests/test_self_mind_view.py covers aspect_history("beliefs") and aspect_history("uncertainty"), but has no attention projection assertion.
- tests/test_metacognition_drift.py tests attention_groove using a MagicMock SelfMindView whose aspect_history() returns hand-built rows containing current_themes_json. That proves the detector algorithm works for the expected input shape, but bypasses the real SelfMindView SQL projection.
- PR #488 closes this specific gap by using the real reader over persisted temporary rows and comparing its result with a provider that supplies the expected field.

This is a concrete test-design lesson: unit tests at producer and consumer endpoints can both pass while their connecting adapter/projection drops the contract field. Add at least one integration-level seam test for every typed or semi-structured reader-consumer boundary, especially where consumer defaults convert missing fields into plausible empty values.

## Historical origin of the mismatch

The relevant file history narrows when the contract split was introduced:

- SelfMindView implementation commit 7418358c2a184cc8528e51e70305c8db3b35d81d (12 May 2026, 13:49 UTC) implemented the snapshot writer and aspect_history() projections from THEORY_OF_SELF_PROTOCOL. Its test plan included aspect_history("beliefs") but no attention projection contract test.
- Phase-40 Metacognition commit fc8a8b2fe457ef6d17c8eb390a9c27fc5a767e89 (12 May 2026, 15:14 UTC) introduced attention_groove and read current_themes_json from aspect_history("attention"). The same commit added test_metacognition_drift.py with _attention_rows() and a MagicMock SelfMindView. The detector test therefore passed against a fabricated row shape while the pre-existing real reader continued to omit the field.
- The original protocol commit 6eedd34e7ee598fab950db6a38a7b9b47aa4f798 predates both implementation and consumer. It documents the intended broad self-view and snapshot design, but does not specify the field-level contract for attention history.

This supports a provenance statement: the mismatch was introduced at the Phase-40 consumer/reader seam and escaped because the new consumer test mocked the reader. It does not establish whether the intended correction is to extend the reader or constrain the consumer.

## Source caller reachability

The current main source closes the normal chat caller chain: run.py assigns the constructed SelfMindView instance to metacognition._smv. In gui/server.py's chat route, state.metacognition.tick() is called before format_for_prompt(); Metacognition.tick() invokes _detect_drift(), whose attention branch calls the assigned object's aspect_history("attention"). Later in the same chat route, SelfMindView.current_summary() is independently appended as current cognitive state. These are two distinct reads: the live summary does not repair the historical attention projection.

This makes the G-97 path source-reachable from a normal chat request when the application state is initialized. It does not prove the current host has this revision running, that the path is active on the user's host, how often it reaches the attention branch, whether rows exist in the one-hour window, or whether a missing attention event changes model output. Those remain runtime/behavioural UNKNOWNs.
