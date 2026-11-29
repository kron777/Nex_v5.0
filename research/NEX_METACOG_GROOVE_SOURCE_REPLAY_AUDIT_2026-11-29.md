# Metacognition repeated GrooveSpotter consumption and narrative projection — Phase 0

**Source snapshot:** main at `b0b1171dce7757daa20ce1f417de2530b789b6cc` (29 November 2026).  
**Purpose:** trace one persistent GrooveSpotter alert through Metacognition, its parallel narrative write, persistence and prompt projections; characterize repeated reads without selecting a fix.  
**Scope:** research and isolated test only. No runtime code, schema, flags, prompt policy, host state, live DB or action authority changed.

## Source path

1. `run.py` constructs and starts `DiversityLoop` (`run.py:828-830`). Its worker reuses one `GrooveSpotter` instance, calls `detect_all()`, then waits 60 seconds (`theory_x/diversity/loop.py:44-65`). Per-instance fingerprints suppress re-inserting an unchanged detector result while that object remains alive (`theory_x/diversity/groove.py:63-80`). The source alert remains a durable `beliefs.db:groove_alerts` row with a primary-key ID and nullable `acknowledged_at` (`substrate/schema/beliefs.sql:218-226`).

2. `Metacognition._detect_groove()` uses a 600-second lookback and selects up to three rows where `acknowledged_at IS NULL` (`theory_x/stage9_metacognition/metacognition.py:46, 412-443`). Its returned event dict includes the source row ID as `groove_id`. The GUI chat route calls `Metacognition.tick()` per chat request (`gui/server.py:1794-1799`), so this consumer can poll the still-fresh source row more frequently than the producer's 60-second loop.

3. On each tick, Metacognition writes a `meta_cognition_events` row. The `_write_event()` INSERT contains `event_type`, `description`, `severity`, `source` and `created_at`, but not `groove_id` (`metacognition.py:1016-1034`). **Correction to the first draft:** this is loss at the event-ledger projection, not total loss of source identity across the system.

4. In the normal `run.py` construction, Metacognition also receives `narrative=self_narrative` (`run.py:338-348`). For each groove event, `tick()` calls `SelfNarrative.write_narrative()` with the groove pattern in the content and `groove_id` as `source_id` (`metacognition.py:246-256`). The narrative writer persists both fields in `narrative_log` (`theory_x/stage_self_narrative/self_narrative.py:59-75`). Thus the event ledger omits the ID while the parallel narrative record preserves it. The two rows are separate projections; this audit has not established a direct foreign-key/join contract between a particular event-ledger row and its narrative row.

5. The two prompt formatters behave differently:
   - `Metacognition.format_for_prompt()` turns a `groove` event into a fixed generic sentence (`metacognition.py:369-408`).
   - `SelfNarrative.format_for_prompt(context)` can return the specific narrative content, but when `context.current_topic` is supplied it uses a literal SQL substring match against the narrative content (`self_narrative.py:76-112`).
   
   The GUI route supplies `current_topic=prompt[:100]` and appends any returned narrative text to `belief_text` (`gui/server.py:1848-1855`). So the source pattern is preserved in storage and can be returned by the narrative formatter, but the regular route's literal filter can exclude it for an unrelated user prompt. A route-equivalent negative control and matching positive control are included in the test. Whether literal-substring topic matching is intentional remains UNKNOWN.

6. The regular `run.py` path assigns the same `self_narrative` instance to `state.self_narrative` and passes that state to `create_app` (`run.py:879-880, 990-1018`). The alternate `gui.server.create_default_state(with_tools=True)` construction creates Metacognition without a narrative argument (`gui/server.py:1050-1090`); this is a distinct construction path and its live use is UNKNOWN.

A bounded read of the relevant paths found no acknowledgement write in Metacognition, GrooveSpotter, GrooveBreaker, `gui/server.py` or `run.py`. This is not a universal repository-wide absence claim. Existing `tests/test_metacognition.py::test_acknowledged_groove_alert_ignored` is a negative control showing that an already-acknowledged source row is not materialized by the detector.

## Characterization

`tests/test_metacognition_groove_source_replay.py` seeds one unacknowledged source alert in temporary databases, constructs Metacognition with a real `SelfNarrative` instance (matching the normal `run.py` wiring), and calls the real Metacognition tick twice. It checks that:

- the same source alert remains unacknowledged;
- two identical `meta_cognition_events` descriptions are written at distinct timestamps;
- two narrative rows are written with the same `source_id` (the original groove alert ID) and pattern-bearing content;
- Metacognition's own formatter returns the generic groove line;
- a route-equivalent unrelated raw prompt returns no narrative rows through the literal topic filter, while a matching prompt substring returns the specific narrative entries.

The test uses the real temporary Writer/Reader persistence, Metacognition tick and SelfNarrative formatter. It seeds the producer row rather than running the full GrooveSpotter loop, and it does not instantiate the full HTTP chat route, call the model, or observe a live host. The GUI/run.py wiring has been source-traced separately. Production frequency and behavioural effect remain UNKNOWN.

## Contract questions, not selected fixes

- Is re-materializing one still-unacknowledged alert on every chat tick intended as a per-turn reminder, or should it be transition/cadence limited?
- Is the parallel `meta_cognition_events` + `narrative_log` representation intentional, and is `narrative_log.source_id` sufficient provenance without a direct relation to the event-ledger row?
- Is literal substring filtering with the full `prompt[:100]` the intended topic-matching contract for narrative injection?
- Is the generic Metacognition line plus a possible specific narrative entry intended dual presentation?
- Which component owns acknowledgement, and what is the intended lifecycle for unacknowledged source rows?

Do not add acknowledgement writes, deduplication, a cooldown, schema fields, semantic matching or prompt policy from this evidence alone. First locate the authoritative ownership and intended reminder/topic-matching contracts.

**Evidence classification:** source-traced producer, consumer, parallel narrative and prompt projections; isolated test characterization; exact-head CI pending. Host activation, occurrence frequency, model-visible pattern frequency and behavioural effect remain UNKNOWN. Phase 0 / Gate 0 only.
