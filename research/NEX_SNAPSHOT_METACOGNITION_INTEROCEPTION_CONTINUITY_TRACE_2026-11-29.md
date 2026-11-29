# NEX snapshot, metacognition and interoception continuity trace

**Source baseline:** `kron777/Nex_v5.0` main at `b0b1171dce7757daa20ce1f417de2530b789b6cc` (29 November 2026).  
**Scope:** source-level trace of restart snapshot production, metacognition post-tick delivery, and interoception freshness.  
**Disposition:** Phase 0 characterization. No runtime fix or behavioural claim.

## 1. State snapshot: producer, cadence and shutdown ownership

### Producer-to-file path

- `run.py` constructs `StateSnapshotWriter` with the beliefs, dynamic and probes database paths and the shared data directory.
- It attaches `mode_state` and passes the writer into `build_fountain(..., snapshot_writer=snapshot_writer)`.
- `theory_x/stage6_fountain/__init__.py` closes over that writer in the Fountain loop.
- After `generator.generate(...)` returns, the loop logs only when `thought` is truthy, but the snapshot call is outside that conditional. Therefore an eligible Fountain loop pass writes a snapshot even when generation returns no thought. It is not strictly “after each successful fire”, as the class docstring says.
- The write is skipped when the loop exits, has no DynamicState, or the mode gate continues before generation; exceptions before the call also prevent it.
- `StateSnapshotWriter.write_snapshot()` builds a best-effort snapshot from the three databases and atomically replaces `state_snapshot.json` via a sibling `.tmp` file.

### SIGTERM ownership conflict

- Before constructing the snapshot writer, `run.py` installs `_boot_shutdown` for SIGTERM and SIGINT. This handler sets `state._boot_shutdown_requested`; startup checkpoints then unwind through the normal ownership/cleanup path.
- `StateSnapshotWriter.__init__()` independently calls `signal.signal(SIGTERM, self._on_sigterm)`. It therefore replaces the already-installed SIGTERM handler during the remainder of boot.
- Its handler writes a snapshot, resets SIGTERM to the default disposition, and re-raises SIGTERM. A signal received in this boot interval can therefore terminate the process instead of setting the boot-shutdown request and allowing the intended rollback/cleanup path.
- After the Flask app is constructed, `run.py` installs `_graceful_standby`, replacing the snapshot writer's SIGTERM handler for normal operation. The conflict is specifically the interval between snapshot-writer construction and that final handler installation.

### Final-snapshot gap on normal graceful standby

- The normal `_graceful_standby` handler drains requests, calls `state.close()`, marks clean shutdown and terminates with `os._exit(0)`.
- The inspected handler does not explicitly call `snapshot_writer.write_snapshot()`.
- `os._exit()` bypasses Python `atexit` callbacks, including the snapshot writer's registered `_on_atexit`.
- Consequently, the documented “final snapshot on graceful shutdown” is not established on the normal standby path. The latest per-tick snapshot may be older than the final state. This is a source-derived gap; no host shutdown was induced.

## 2. Metacognition: the post-tick consumer is connected

- The active `POST /api/chat` route calls `state.metacognition.tick()`.
- `tick()` runs the enabled detectors, writes any resulting `meta_cognition_events`, and then refreshes its recent-event cache before returning.
- `_write_event()` synchronously writes through the conversations Writer and invalidates `_cached_recent`; the end-of-tick cache refresh therefore sees a newly committed event in the same turn rather than waiting for the 60-second cache TTL.
- The route immediately calls `format_for_prompt()`. A non-empty line is appended to `belief_text`, and a `metacognition_check` log records whether text was injected and what text was selected.
- The route later includes the accumulated context in the `VoiceRequest` sent through `state.voice.speak()`. Existing route-level fixture work in PR #450 checks metacognitive text in the exact user-message content passed to the mocked voice transport.
- This closes the source/fixture question of whether the post-tick output has a consumer. It does not establish model uptake, semantic reliance, improved cognition or beneficial behaviour.

## 3. Interoception: sample timestamp exists, but SelfModel drops freshness

- Stage-1 `Interoception` is an internal adapter with a 30-second poll interval. The scheduler starts internal adapters as enabled; the feed is not dependent on the external-feed global run switch.
- Each poll separately reads tier counts, locked count, total count and maximum belief `created_at` through the beliefs Reader.
- The payload includes `last_created_at` (the newest belief's creation time) and `beliefs_since_last_poll`. The enclosing `SenseEvent.timestamp` is set to the poll time.
- Stage-4 `SelfModel._last_payload()` selects only the latest payload from `sense_events`; it does not select the row timestamp.
- `SelfModel.snapshot()` maps only total count, tier distribution and locked count into its interoception object. It drops both `last_created_at` and `beliefs_since_last_poll`, and it has no age/freshness field.
- `format_self_state()` presents the belief and locked counts without a sample-age qualifier. The SelfModel consumer does not consult the scheduler's `last_poll_at` or `last_error` status.
- Thus the source contains a timestamped sample, but the SelfModel prompt surface cannot distinguish a fresh sample from an old last-known sample. This is a freshness-observability gap, not evidence that the host has actually served stale data.
- The four belief queries are separate Reader operations, so a concurrent write could also make the fields represent slightly different read instants. No inconsistent sample was reproduced; treat that as a separate temporal question, not a defect verdict.

## 4. Evidence classification

| Claim | Evidence | Limit |
|---|---|---|
| Fountain passes snapshot writer to its loop | Source-inspected | Does not establish live loop cadence |
| Snapshot call occurs after generation attempt, even with no thought | Source-inspected | No runtime frequency measured |
| Snapshot writer temporarily replaces boot SIGTERM handler | Source-inspected call order | No induced boot-time SIGTERM reproduction |
| Normal standby skips explicit final snapshot and exits via `os._exit` | Source-inspected | No host shutdown experiment |
| Metacognition output reaches chat prompt construction | Source + route fixture evidence | No proof of model uptake |
| Interoception sample timestamp is dropped by SelfModel | Source-inspected | No stale host sample observed |

## 5. Next discriminating work

1. Add isolated characterization for the signal-handler replacement/order and the normal shutdown final-snapshot omission. Keep the test narrowly about ownership and call order; do not change runtime signal policy in the characterization pass.
2. Add a controlled SelfModel fixture with an intentionally old `sense_events.timestamp` to establish that the current prompt snapshot carries no freshness indication. This should characterize, not silently prescribe a threshold.
3. Record the result in the verified defect backlog only if the test establishes a concrete contract violation; otherwise retain it as an unresolved design/observability question.
4. If a remediation is later authorized, keep signal ownership centralized in `run.py`, preserve bounded shutdown semantics, and define whether the final snapshot belongs before or after producer quiescence and Writer drain.
5. Do not infer a consciousness, memory-quality or behavioural benefit from these data paths.

**Boundaries:** no runtime source, tests, flags, schema, database, host state, mind map, frozen S-01–S-25/M1.8, Master Roadmap, Gate 0 or Phase 1 authority changed. Phase 0 only.
