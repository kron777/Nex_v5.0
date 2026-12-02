# Next Phase 0 question: Interoception sample age at the INSIDE prompt

**Status:** read-only recommendation, not an executed experiment or an approved remedy.
**Runtime examined:** exact #505, `997d8dac1a2272ba2a8219f2a966a1bda84abba8`.
**Documentation/ownership examined:** #506 at `15e272906446cb736cbbf7277e7eca79438da200`, INDEX through §193.
**Prepared for:** the root continuation owner, after the separate beliefs_query result-state study.

## One concrete question

When an actual `internal.interoception` sample is retained while the assembly clock advances, does the real INSIDE chat path transmit any evidence of that sample's age, or does it present the same sampled counts under a newly assembled “current inner state” description? Confirm responsiveness separately with a newly measured and persisted count change.

This is the unfinished controlled old-sample question explicitly retained in INDEX §87, the 29 November continuity handoff, the continuity research report's §5, and the manual's snapshot/interoception supplement. It concerns the evidence available to NEX's self-description, beyond the completed GUI polling variations and the auxiliary tool result-state study. E-04's incomplete producer/consumer audit is the relevant backlog scope. No new defect classification is implied.

## Current source chain and important distinctions

| Boundary | Exact file/function | What the inspected source establishes |
|---|---|---|
| Measurement | `theory_x/stage1_sense/internal/interoception.py::Interoception.poll` | Four canonical Reader queries measure tier counts, locked count, total count and maximum belief creation time. The payload also has `beliefs_since_last_poll`. A returned SenseEvent has `timestamp=self.now()`. The declared cadence is 30 seconds; no scheduler was run here. |
| Persistence | `theory_x/stage1_sense/base.py::Adapter.submit` | The original event's stream, payload, provenance and timestamp are inserted through the supplied canonical Writer. `submit` catches write exceptions, so a future fixture must independently read the committed row instead of trusting its count alone. |
| Sample selection | `theory_x/stage4_membrane/self_model.py::_last_payload` | SQL selects only `payload`, ordered by descending row ID, with no age predicate. “Latest” here means latest inserted row, not greatest sample timestamp. The proposed fixture uses ordered commits and does not add an out-of-order sampling case. |
| Self-state projection | `SelfModel.snapshot` | Sets a new top-level timestamp from `time.time()`. Interoception keeps only belief count, tier distribution and locked count. It does not propagate the sample row timestamp, `last_created_at` or delta. |
| Text | `self_model.py::format_self_state` | Emits the heading `NEX's current inner state:` and `- Belief graph: N beliefs, L locked`, without sample-age text. |
| Core consumer | `theory_x/stage4_membrane/router.py::QueryRouter._inside_route` | Calls `self_model.snapshot()` directly, formats it into `belief_text`, performs the separate actual inside-belief retrieval, and returns the exact snapshot as `self_model_snap`. |
| Chat/model request | `theory_x/stage4_membrane/__init__.py::MembraneState.route`; `gui/server.py::api_chat` | The real route uses the Membrane result, logs the returned snapshot without requesting another one, assembles the prompt, and calls `VoiceClient.speak`. This is the consumer to observe in the next experiment. |

All six core production paths above are byte-identical between exact #505 and the inspected #506 head. The adjacent source receipt records their full hashes and the tests/documents read.

**Do not confuse two ages.** `SelfModel.tick()` has a 30-second cache and `state()` exposes `snapshot_age_s`; INSIDE routing calls `snapshot()` directly. That cache age is not the age of a persisted sensor sample. The recorded `SELF_MODEL_DESIGN.md` and `SELF_MODEL_B1_DESIGN.md` support the direct per-request path, but they do not establish a sample-expiry rule. A fresh database read can still read an old observation.

## What already has evidence, and what was not located

- `tests/test_interoception_fixes.py` checks real count field names, formatter output, producer delta over consecutive polls, and the distinct Fountain selector parser. Its producer tests use a real beliefs Reader with a mock sense Writer; the SelfModel tests seed JSON directly. They do not join actual poll, submit, stored sample age and a chat model request.
- `tests/test_self_model.py` checks protocol, cache population/TTL and snapshot shape. Its cache tests do not establish the source of an INSIDE prompt.
- `tests/test_membrane.py` checks snapshot shape, empty-data behavior and reading a stored proprioception payload. No old Interoception sample comparison was located there.
- `tests/test_chat_belief_epistemic_render_characterization.py` on exact #505 supplies a useful real Membrane/router/SelfModel/Flask fixture pattern, but tests OUTSIDE belief provenance. It is not an age experiment and is absent from the older documentation branch baseline.
- The prior continuity reports establish the age-loss source path and explicitly queue a controlled old-sample fixture. An executed old-sample-to-actual-chat comparison was not located in the inspected current INDEX, handoff, manual, research reports or relevant tests. No tests were rerun in this audit.

## Smallest discriminating next experiment

Use one fresh exact-runtime checkout, canonical disposable sense/beliefs/conversations stores, one real Interoception adapter, shared real Readers, a real SelfModel and Membrane/QueryRouter, and the actual `/api/chat` route. Supply a deterministic model request function. Use an actual self-inquiry sentence verified by the real classifier, such as `Describe your current inner state.` Observe tool selection rather than assuming no tool call.

Three observations are sufficient:

1. **Recent sample:** with explicitly controlled fixture time T, run actual `poll()` and `submit()`. Read the exact persisted event back, including ID, complete payload, provenance and sample timestamp. Make an INSIDE chat request at T and capture the returned snapshot, formatted SelfModel text and complete model payload.
2. **Same sample, older at assembly:** advance only the disclosed fixture assembly clock to T+3,600, without polling, replacing the row, or changing beliefs. Make another INSIDE request using the same SelfModel/Reader/store. Independently prove that the selected event ID, timestamp and payload are unchanged. This is the age-only control. The offset is a controlled elapsed time, not an invented validity threshold or a live scheduler failure.
3. **Responsive measurement control:** add one canonical belief row deliberately excluded from prompt belief retrieval, for example a valid paused Tier-7 row. Run actual Interoception poll/submit at T+3,600 and independently verify the new row and count/delta. Make the third INSIDE request. Its sampled count and belief-graph line should respond to N→N+1 if this consumer is active. Keep the original event intact.

Capture the sample's own timestamp separately from `SelfModel.snapshot.timestamp` and any cache timestamp. Observe exact sample SQL and row identities, actual `self_model_snap`, formatting, routing side, the interoception-derived line in the real model request, model/retry counts and any errors. Preserve complete payloads/prompts/traces and compare only the named sample-derived projection; whole-prompt equality is not needed. Use distinct non-admin sessions and explicit memory/provenance settings to keep unrelated history/retries observable and bounded.

**Prediction, not a result:** the first two requests carry identical interoception projections and belief-graph text despite different sample ages and newly assembled snapshot timestamps; the third carries the new count. An age-bearing field or age-dependent text on the real path would falsify that prediction. The content control must pass before treating age equality as consumer behavior rather than a disconnected instrument.

Reuse the reviewed containment pattern for real error logging, session secrets, server hardcoded logs and complete runtime snapshots; also redirect `interoception._INTEROCEPTION_LOG`. Isolate any fixture clock at explicitly named source clock-provider boundaries and restore it. Keep ordinary retrieval and its side effects visible. Construct real state objects without starting background workers. No scheduler, live service, native browser, production flag or runtime-source change is required. Do not claim universal absence of I/O from a few observed counters.

## Decision value

A confirmed result would close an existing producer-to-model-input evidence gap: the self-state surface communicates last-sampled belief counts while omitting their sample age. That would inform a later, separately authorized freshness/provenance contract before the surface is treated as evidence of current machine state. It would not establish that the host has served stale data, that the model relied on it, or that any particular expiry, warning or remeasurement policy is correct.

If age reaches the actual consumer through an overlooked route, revise the narrower source conclusion. If the changed-count control fails, stop at that newly located transport boundary instead of claiming age invariance. The result changes what evidence the self-description can support; it does not select production remediation or advance Gate 0.

## Ownership and saved audit receipts

At the source-audit checkpoint, the authenticated #506 body reserved §194 / Supplement 117 for Work's beliefs_query study and marked display studies complete. Its active marker did not claim this Interoception question. Scoped GitHub PR searches for `interoception` (all states) and `freshness` (open) found no separate active implementation of this exact question. Search coverage is bounded; refresh the live marker before claiming execution. The subsequent root assignment is separate from this historical ownership observation.

- `receipts/interoception_sample_age_protocol_ownership_2026_11_30.json`: exact active marker, lookup time and compact search results.
- `receipts/interoception_sample_age_protocol_sources_2026_11_30.json`: exact source/document snapshots and full SHA-256 values.

At the source-audit checkpoint only the private note and receipts were created; no experiment was executed. The root continuation subsequently saved this protocol and receipts in the repository and assigned the actual three-observation study. Its future runtime evidence belongs in a separate report; no predicted result here is promoted to a measurement.
