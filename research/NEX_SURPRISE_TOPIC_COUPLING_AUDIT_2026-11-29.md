# Surprise-to-belief topic coupling — Phase 0 characterization

**Source snapshot:** `main` at `b0b1171dce7757daa20ce1f417de2530b789b6cc` (29 November 2026).  
**Purpose:** test whether a recent prediction error about one topic can alter the confidence assigned to a new belief about an unrelated topic.  
**Scope:** isolated test and source note only. No runtime code, flags, thresholds, prompts, schemas, live DB, host state or authority changed.

## Source path

1. `PredictiveSubstrate` persists prediction outcomes to `dynamic.db:surprise_events`, including the prediction type, score, flag, predicted content and actual content (`theory_x/stage_prediction/predictive_substrate.py:518-543`; table created in `substrate/init_db.py:455-468`).
2. `FountainCrystallizer.crystallize(thought, ...)` passes its quality and optional coherence gates, then—when `NEX5_SURPRISE_WEIGHT` is `1` (default)—calls `confidence_for_fire()` without passing the thought, topic or prediction identity (`theory_x/stage6_fountain/crystallizer.py:490-495)).
3. `confidence_for_fire()` selects the latest surprise row from the preceding 60 seconds, ordered by `triggered_at DESC LIMIT 1` (`theory_x/stage_prediction/surprise_weighting.py:37-55`). The inspected query has no predicate for `surprise_flag`, `prediction_type`, or topical correspondence.
4. The selected score is converted to `0.70 + 0.22 * clamp(score, 0, 1)`, capped at 0.92, and that confidence is written on the new tier-6 belief (`surprise_weighting.py:59-65`; `crystallizer.py:519-543`).

The call boundary therefore receives no source/target topic data for matching. This is more than a temporal coincidence in a prose description: the live crystallizer calls a global latest-row helper that cannot distinguish the new thought's subject.

## Characterization

`tests/test_surprise_topic_coupling_characterization.py` uses two isolated temporary data directories:

- **Baseline:** no `surprise_events` row; crystallize the same valid thought Y through the real `FountainCrystallizer.crystallize()`.
- **Unrelated surprise:** insert a recent producer-consistent flagged row whose predicted/actual content concern harbour water and a volcanic ash plume (topic X), then crystallize the identical thought Y through the same real crystallizer. The inserted event is producer-consistent: score 0.9 implies `surprise_flag=1` (>0.5) and `big_surprise=1` (>0.8) under `PredictiveSubstrate._verify()`.

The fixture disables the unrelated `IntakeResonance` embedding probe (`NEX5_INTAKE_RESONANCE_OFF=1`), matching the tracked launcher and keeping this test focused on the surprise-to-confidence wire. Speech output is also disabled.

The test reads the persisted belief rows and asserts that:
- both crystallizations store the same topic-Y text as `source='fountain_insight'`;
- no-surprise confidence is 0.70;
- the recent topic-X surprise raises topic-Y confidence to 0.70 + 0.22 × 0.9 = 0.898.

This test demonstrates the observed global latest-row coupling for the pinned source snapshot. It does not establish whether the behaviour is intended, whether prediction metadata is sufficiently reliable for semantic matching, whether the same event is used in production at a material frequency, or whether the confidence change alters behaviour. The earlier #491 test separately characterizes how `surprise_flag` affects crystallizer confidence and AffectState arousal; this test isolates topic relevance at the real belief-write boundary.

## Contract questions

- Is the surprise score intended as a global novelty/intensity signal, deliberately independent of topic?
- Or should the confidence effect require a stable relationship between the prediction target and the new thought?
- If a relationship is required, what is the authoritative identity/topic representation—prediction ID, belief ID, branch, tags, embedding, or another existing contract?
- Should unflagged surprise rows influence crystallization, as the current source query permits?

Do not implement topical filtering, change the lookback, alter the score curve, or introduce correlation IDs on this evidence alone. First locate the governing signal contract and confirm it against the frozen authority.

**Evidence classification:** source-confirmed call path + isolated real-crystallizer test, exact-head CI pending. Host activation, production occurrence, intended policy and behavioural effect remain UNKNOWN. Phase 0 / Gate 0 only.

## Additional boundary — gate packet confidence versus persisted belief confidence

The same path has a second, distinct confidence boundary:

1. `FountainCrystallizer.crystallize()` runs `CoherenceGate.check()` before calling `confidence_for_fire()`. It constructs the `ThoughtPacket` with a fixed `confidence=0.70`.
2. `CoherenceGate._log_decision()` persists that packet confidence to `gate_decisions.confidence`. The only inspected behavioural read of `packet.confidence` in `_evaluate()` is the SelfNarrative trigger for problem-linked ACCEPTs, whose threshold is 0.60; the fixed 0.70 is already above it.
3. After the Gate returns ACCEPT, the crystallizer obtains the latest surprise score and uses the adjusted value (for example 0.898) in the actual T6 belief INSERT.

The new real-gate characterization uses the production `TaggingBeliefWriter` wrapper, a real `CoherenceGate`, the real crystallizer and isolated temporary DBs. It observes `gate_decisions.confidence=0.70` in both the no-surprise and high-surprise conditions, while the persisted belief changes from 0.70 to 0.898 in the high-surprise condition.

**Disposition:** this is a source/test-confirmed distinction between provisional gate-packet confidence and final persisted confidence, not yet a defect. Current Gate evaluation uses the packet's 0.70, with its sole confidence threshold at 0.60; the final adjusted belief confidence is assigned after Gate acceptance. Whether that separation is the intended contract is UNKNOWN. Do not move surprise weighting before the Gate or change its packet confidence on this evidence. No runtime policy change is proposed.

## Downstream retrieval consequence — same signal, actual ranked consumer

The confidence write is not only stored metadata. `BeliefRetriever.retrieve()` scores keyword matches as `(overlap / query_token_count) * confidence` (`theory_x/stage3_world_model/retrieval.py:218`). The existing isolated `tests/test_belief_confidence_retrieval_pathway.py::test_confidence_multiplies_relevance_ordering` already verifies that otherwise matched beliefs rank by confidence.

A third characterization now links the surprise event to that consumer through the real components:
- Insert a fixed competing belief at confidence 0.80 with the same two query-token overlap as the topic-Y Fountain thought.
- Without a surprise row, topic Y is persisted at 0.70 and the competitor ranks above it.
- With the unrelated topic-X surprise row, topic Y is persisted at 0.898 and ranks above the same competitor in the real `BeliefRetriever`.
- The test clears `belief_edges` only inside the disposable test database so the comparison isolates the documented keyword-overlap × confidence path; it does not touch any live database.

**What this adds:** source + isolated test evidence that the global latest-surprise signal can change retrieval ordering for a belief about an unrelated topic. It demonstrates a real downstream substrate-ranking effect under the controlled fixture; it does not demonstrate that the changed ranking reaches a live chat/Fountain prompt or changes model output, and it does not establish production frequency or intended policy.

## Source continuation into the chat prompt — not yet an integrated test

The retrieval result has a source-reachable user-facing consumer:
- `theory_x/stage4_membrane/router.py::QueryRouter._inside_route()` calls `belief_retriever.retrieve(..., limit=5, side_filter="INSIDE")`; `_outside_route()` calls it with `limit=8`. Both format the returned rows with `format_beliefs_for_prompt()`.
- `gui/server.py` passes `state.world_model.retriever` into `state.membrane.route(query=prompt, ...)` and copies `route_result["belief_text"]` into the chat's `belief_text`.
- The INSIDE voice-prompt builder places `belief_text` under “Your interior right now” in the `voice_prompt` sent to `state.voice.speak(VoiceRequest(...))`.

Thus the source path is: surprise event → confidence assignment at T6 belief insertion → confidence-weighted retrieval ranking → membrane formatting → chat prompt assembly. The new test verifies the first three stages in temporary DBs; this source trace verifies the subsequent production call chain. There is **not yet one integrated test** that injects a surprise, makes an actual `/api/chat` request and asserts the selected belief in the captured `VoiceRequest`. No claim is made about a live host turn or LLM uptake.

## Evidence identity at the surprise → belief boundary

The producer preserves a richer evidence identity than the weighting consumer carries forward:

- `surprise_events` stores `id`, `prediction_id`, `prediction_type`, `surprise_score`, `surprise_flag`, `big_surprise`, `predicted_content`, `actual_content` and `tags` (`substrate/init_db.py`, Phase-35 schema).
- `confidence_for_fire()` selects only `surprise_score`, `surprise_flag` and `big_surprise`; it does not select the event ID, prediction ID/type or content. It returns only `(confidence, surprise_score)`.
- `FountainCrystallizer.crystallize()` assigns the returned score to `_surp`, but a full-file source scan finds no subsequent read of `_surp`. The final `beliefs` INSERT persists `_conf` only. Its trace writer-delta metadata records tier, confidence and source; the trace parents are the preceding quality/coherence-gate records, not a reference to the surprise row.
- `fountain_crystallizations` links `fountain_event_id` to `belief_id` and records `ts`/`content`; its current schema has no `surprise_event_id` or `prediction_id` field.

**Disposition:** the explicit prediction/surprise identity is not carried through this inspected confidence-weighting edge into the new belief/crystallization record. A temporal reconstruction may be possible from timestamps and the 60-second window, but it is not a stable event-to-belief join, and same-tick timestamp ties further weaken that reconstruction. This is a source-confirmed lineage gap, not evidence of an incorrect confidence value or a live behavioural defect. The current task does not select a repair, add columns, or create another store. Before proposing any lineage extension, inspect whether the existing Fountain event/influence-trace substrate can carry a causal reference under the approved contract.

## Continuous surprise score versus binary eligibility flags

The producer writes a continuous distance score and derives two binary classifications: `surprise_flag = 1` above 0.5 and `big_surprise = 1` above 0.8 (`PredictiveSubstrate._verify()`). The consumers use those fields differently:

- `AffectState` only applies surprise-related arousal from rows where `surprise_flag = 1` (characterized by `tests/test_surprise_signal_contract_characterization.py`).
- `confidence_for_fire()` does not filter on `surprise_flag`; it applies the linear score formula to the latest event. In the producer-consistent moderate test, score 0.3 / both flags 0 still lifts confidence from 0.70 to 0.766 while arousal remains unchanged. Score 0.9 / both flags 1 lifts confidence to 0.898 and arousal as well.

The module description says high-surprise events deposit heavier beliefs and routine confirmation stays at the 0.70 baseline. The code clearly establishes a continuous effect for any positive recent score, including below the binary surprise threshold; whether score 0.3 represents a routine confirmation that should remain at baseline, or a meaningful graded prediction error that should still contribute, is UNKNOWN. No score floor, flag filter, or policy adjustment is selected here.

## Existing causal-trace substrate — possible reuse, currently unwired at this edge

There is no need to assume that a new event store is required to investigate lineage. The repository already has an optional parent-linked trace mechanism:

- `influence_trace.py::TraceContext.record()` accepts explicit `parent_ids`; `writer_delta()` accepts the same and records the resulting SQLite row ID. It writes an append-only JSONL sidecar, not a NEX SQLite database, and hashes text-bearing metadata.
- `NEX5_TRACE_OVERLAY` is explicitly default-off (`0`). Runtime evidence context requires an explicit authorised `NEX5_TRACE_OVERLAY_CONTEXT=runtime`; otherwise fixture traces are L3.
- `FountainGenerator.generate()` creates a `TraceContext` only when the overlay switch is enabled, passes it through `_generate()`, and the normal crystallizer call passes `trace` into `FountainCrystallizer.crystallize()`. The crystallizer already records quality/coherence-gate and belief-write deltas in that context.
- `PredictiveSubstrate` currently has no `influence_trace`/`trace` references, and its `_verify()` writes `surprise_events` without emitting a trace event. The crystallizer's current confidence-weighting point likewise emits no event for which surprise row was selected.

**Research implication:** if an authorised future phase requires explicit lineage, the existing sidecar has the parent-link and writer-delta primitives, and the Fountain trace context already reaches the crystallizer. But a single-read selected-event reference would first have to cross `confidence_for_fire()` (or an equivalent bounded result contract) into that trace. Re-querying the database after weighting to guess the selected row would introduce a race and would be especially ambiguous in a batch with tied timestamps. This is only an architectural reuse possibility, not a recommendation to enable or modify the overlay now. No new store, runtime instrumentation, flags or live evidence are introduced by this study.

## Design history, regression gap and chat-route closure

### Why global temporal weighting is not automatically a defect

The repository's Prediction Protocol (theory_x/PREDICTION_PROTOCOL.md, commit 3d565af7, 12 May 2026) defines surprise as substrate state available to other components that want to consume it. AffectState is the initial named consumer; the protocol does not itself specify belief-confidence weighting.

The later PEW consumer was introduced separately by commit adf0eeb0 on 30 June 2026. Its commit message explicitly says: when a Fountain fire crystallizes into a T6 belief, check for a recent (last 60 seconds) surprise; high surprise increases the next belief's confidence; novelty drives belief-formation strength. The same commit explicitly arms NEX5_SURPRISE_WEIGHT=1 in the tracked launcher. The current module also defaults the flag to on.

Therefore global temporal coupling (including X affecting a later Y) is consistent with the PEW implementation rationale. This is not a confirmed defect merely because the topics differ. No topical/type filter, score floor, flag filter, or confidence-policy change is proposed. The narrower unresolved contract is whether a sub-threshold score such as 0.3 (surprise_flag=0) should still contribute; the current linear formula says yes, while “routine confirmation stays at baseline” is not precisely defined.

### Previously missing regression seam

- tests/test_predictive_substrate.py covers producer-side prediction creation/verification, distance score, flags and idempotency; it does not exercise PEW consumption.
- tests/test_fountain_crystallizer.py covers T6 belief creation but not the surprise-event-to-confidence join.
- The existing crystallizer trace noninterference test and complete Fountain-cycle trace test explicitly set NEX5_SURPRISE_WEIGHT=0.
- Before this study, no current-main test directly exercised confidence_for_fire() through crystallization with a surprise event.

The tests added in this Phase 0 branch now cover the missing seam and its consequences:

1. Crystallizer: a producer-consistent surprise event about X raises an unrelated Y belief from 0.70 to 0.898.
2. Coherence Gate: the Gate logs the pre-weight packet confidence of 0.70; the final belief is written later at 0.898. The current Gate threshold is 0.60, so this distinction does not change the inspected acceptance outcome.
3. Retriever: an equally relevant fixed competitor at 0.80 is ahead of Y at 0.70 without surprise; Y at 0.898 moves ahead in the real BeliefRetriever.
4. Actual chat route: the test uses the real OUTSIDE MembraneState / QueryRouter, real retriever and formatter, Flask POST /api/chat, and a deterministic VoiceClient capture. It asserts the order in the actual outbound model request changes: competitor first without surprise, Y first with the unrelated X event. The only stand-in is an AppState.world_model namespace containing the real retriever; this is not a full boot or build_world_model() factory test. No live model or network call occurs.

Exact-head validation: commit ec0eec001786a5b2d583a2d7d35ddd1fbeeeacf6, workflow 46294716701: 3,083 passed, 7 skipped, 5 xfailed, 86 subtests passed; sandbox probe passed; baseline OK; mind map 30 nodes, 0 unverified, 12 dark, 2 blocked. This validates the four added tests and current documentation at that head, not live-host activation, model uptake or behavioural benefit.

### Same-tick tie — upstream order is also unspecified

The producer-side tie is stronger than simply sharing a timestamp:
- PredictiveSubstrate._verify() captures one now per batch.
- Its pending-predictions SELECT has no ORDER BY.
- The loop passes the same now into each _verify_one(), which writes triggered_at = now.
- The consumer orders only by triggered_at DESC LIMIT 1.

A controlled in-memory SQLite 3.46.1 probe using the same descending timestamp index inserted two events at the same timestamp. The query selected the first inserted event (lowest row ID); EXPLAIN QUERY PLAN showed an index search on idx_surprise_events_triggered_at. This is a local implementation observation, not a SQL guarantee or an assertion about the exact SQLite version on the live host/CI. Since producer batch order itself is unspecified, the effective tied-event priority is not a defined policy. No ID sort, score-max selection or prediction-type priority is chosen.


## Follow-up: producer-consistent sub-threshold event reaches PEW (29 November 2026)

A separate test-only follow-up adds `tests/test_surprise_subthreshold_producer_consumer_characterization.py`.

The test creates a real `PredictiveSubstrate` prediction row and an in-window sense event in a fresh temporary database. It keeps `_verify()`, its cosine-distance calculation, the `surprise_events` write, `confidence_for_fire()`, and `FountainCrystallizer.crystallize()` real; only the embedding output is deterministic/offline. The cosine geometry produces a score of 0.3:

- the producer writes `surprise_flag=0` and `big_surprise=0` (the protocol's thresholds are >0.5 and >0.8);
- the actual Fountain crystallizer nevertheless stores confidence 0.766 (= 0.70 + 0.22 × 0.3), rather than the 0.70 baseline.

This closes a specific missing seam: the earlier test used a manually inserted unflagged score of 0.9, which was not producer-consistent because the producer would flag that score. The new test exercises a genuinely producer-generated sub-threshold event through to the persisted belief.

**Interpretation remains unresolved, not a defect verdict.** The Prediction Protocol defines the continuous score and the >0.5 flag. The PEW origin commit says “routine confirmation stays at 0.70 baseline”, but does not explicitly identify whether “routine” means all unflagged scores or only a zero score. Current source applies a graded boost to every positive score; current documentation and commit rationale leave the policy boundary ambiguous. Do not add a flag filter, minimum score, threshold or formula change without the governing contract and founder decision.

**Method correction:** distinguish (1) producer-generated/consistent event fields from hand-inserted contradictory fixtures, and (2) a continuous signal's raw value from its binary eligibility flag. Whenever testing a producer→consumer path, generate the event using the real producer where practical; if a hand-built row is necessary, state whether its fields satisfy the producer's own invariants. Add this as a checklist item in the manual when the active manual branch is reconciled.

**Status:** test-only file committed at `96e842294e3f40de019ebf81a51706a6930167ca`; exact-head CI not yet observed. No runtime, flag, schema, prompt, threshold, host, live DB or authority changed. The follow-up branch is based on `phase0/surprise-topic-coupling-2026-11-29`; it is not merged.


### Exact-head CI fixture correction — NEX cosine normalization (29 November 2026)

The first follow-up run, workflow `46299429895`, failed only in the new test's expected score assertion. The fixture assumed plain cosine distance `1 - raw_cosine`; NEX's `theory_x/diversity/embeddings.py::cosine()` first maps raw cosine to `(cosine + 1) / 2`, and `distance()` then returns one minus that mapped value. The initial raw dot product 0.7 therefore produced 0.15, not 0.30.

The test vector is corrected to raw cosine 0.4, which yields the intended distance 0.3 under NEX's actual normalization. This is a test-only geometry correction; no production source or finding changed. Corrected test commit: `5a4a145d28fcdf4d47c860e9a8491601f9dc8ce5`. A fresh exact-head CI run is required; no pass is claimed yet.
