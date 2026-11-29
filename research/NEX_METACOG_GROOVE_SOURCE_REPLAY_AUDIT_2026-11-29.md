# Metacognition re-consumes an unacknowledged GrooveSpotter alert — Phase 0

**Source snapshot:** main at `b0b1171dce7757daa20ce1f417de2530b789b6cc` (29 November 2026).  
**Purpose:** trace one existing groove alert through the Metacognition adapter and persistence boundary, then characterize repeated consumption.  
**Scope:** research and isolated test only. No runtime code, schema, flags, prompt policy, host state, live DB or action authority changed.

## Source path

1. `run.py` constructs and starts `DiversityLoop` (`run.py:828-830`). Its worker reuses one `GrooveSpotter` instance, calls `detect_all()` and then waits 60 seconds between cycles (`theory_x/diversity/loop.py:44-65`). `GrooveSpotter` writes a row to `beliefs.db:groove_alerts`; its per-instance fingerprints suppress reinserting an unchanged detector result while that instance stays alive (`theory_x/diversity/groove.py:63-80`). The source alert remains a durable row with nullable `acknowledged_at` (`substrate/schema/beliefs.sql:218-226`).
2. `Metacognition._detect_groove()` uses a 600-second lookback and selects up to three alerts where `acknowledged_at IS NULL` (`metacognition.py:46, 412-443`). The result object includes the source row's `id` as `groove_id`. The GUI calls `Metacognition.tick()` in the chat request path (`gui/server.py:1794-1799`), so its polling cadence is per request rather than the producer's 60-second loop cadence.
3. `Metacognition.tick()` invokes this detector on every call, and writes every returned item (`metacognition.py:242-248`).
4. `_write_event()` inserts only `event_type`, `description`, `severity`, `source` and `created_at` into `meta_cognition_events` (`metacognition.py:1016-1034`). The `groove_id` carried by the detector result is not part of that insert, so this adapter does not preserve the source-row identity.
5. The GUI chat route calls `state.metacognition.tick()` on the request path before asking `format_for_prompt()` for the one-line observation (`gui/server.py:1794-1799`).
6. `format_for_prompt()` maps `event_type == 'groove'` to a fixed generic sentence and does not include the stored event description or its pattern (`metacognition.py:369-408`). The source pattern is therefore present in the source alert and persisted downstream description, but is not passed verbatim through this model-facing observation formatter. Whether that abstraction is intentional remains UNKNOWN.

A bounded read of the relevant producer/consumer paths found no acknowledgement write in Metacognition, GrooveSpotter, GrooveBreaker, `gui/server.py` or `run.py`. This is not a universal repository-wide absence claim; the tested point is narrower: successive Metacognition ticks alone do not acknowledge the source row.

## Characterization

`tests/test_metacognition_groove_source_replay.py` seeds one unacknowledged alert in the temporary beliefs DB, then calls the real Metacognition tick twice. It checks that:
- the same alert is still unacknowledged after both calls;
- two `meta_cognition_events` rows are written with the same event type and description, but distinct timestamps.

This verifies repeat materialization at the consumer/persistence seam. It also asserts the formatter emits the current generic groove sentence rather than the seeded pattern text. The fixture does not run the full GrooveSpotter producer loop, the GUI server process, or any live host. It does not establish how frequently this occurs in production.

## Contract questions, not selected fixes

- Is `acknowledged_at` intended to be set by a separate actor after the Metacognition observation is consumed?
- Should a repeated source observation be materialized per tick, only on source-row transition, or with a bounded reminder cadence?
- Should the source row ID remain traceable in the existing event model, or is intentional identity discard the contract?
- What is the intended ownership of acknowledgement, given the producer's in-memory duplicate suppression and this consumer's repeated read?

Do not add an acknowledgement write, deduplication key, cooldown, schema field or prompt policy from this evidence alone. First locate the authoritative acknowledgement owner and intended reminder semantics.

**Evidence classification:** source trace and test characterization; exact-head CI pending. Host activation, frequency, user-visible effect and behavioural effect remain UNKNOWN. Phase 0 / Gate 0 only.
