# NEX WorkingMemory cross-session source trace — 29 November 2026

## Scope and authority

This is a source-level Phase 0 trace of the chat pathway from query retrieval through FocalSet into per-session WorkingMemory and subsequent prompt injection. It does not inspect host runtime, user data, databases or process state. It does not change runtime code, flags, schemas or behaviour. Phase 0 / Gate 0 remains in force.

**Source snapshot:** `main` at `b0b1171dce7757daa20ce1f417de2530b789b6cc`.

## Actual source path

1. `gui/server.py` creates one module-level `FocalSet(K=4)` at import time and registers that object with the process-lifetime Theory X registry. It is not created per chat session.
2. During `api_chat`, when the FocalSet and world model exist, the route calls `state.world_model.retriever.retrieve(query=prompt, limit=10)`. The result is converted into the current request's `_candidates` dictionary keyed by belief ID.
3. The same process-global FocalSet receives `next_tick()`, updates from that request's candidates and returns focal IDs. Its normal mode is `focused`; the constructor defaults include `K=4` and a five-tick minimum hold.
4. The route intersects focal IDs with the current request's `_candidates` by looking up each ID in that dictionary. Only matching candidate records are added to the current session's WorkingMemory, with content truncated to 200 characters.
5. `WorkingMemory` objects are created lazily in the module-global `_working_memory_by_session` dictionary, keyed by `session_id`. The buffer itself is per session and in-memory, not database-backed.
6. WorkingMemory holds at most seven belief IDs. Its activation is exponential from `last_seen` with a 300-second half-life, multiplied by a refresh-count boost and capped at 1. Re-adding an existing ID updates `last_seen` and `refresh_count`, but does not replace the stored content snapshot.
7. The route calls `decay()` on WorkingMemory when it performs the focal update. `get_active()` defaults to a minimum activation of 0.1. Decay prunes below 0.05; items between 0.05 and 0.1 can remain stored but will not be returned by the default active query.
8. Later in the same chat route, up to five active WorkingMemory contents are appended to `belief_text` only when there is a session ID, WorkingMemory is available, the register is `Conversational`, and the earlier `belief_count` is at least `CHAT_GAP_MIN_BELIEFS = 2`.

This is an implemented cross-turn *attended-belief* pathway, not a raw dialogue-history store. It can influence a later model prompt under the stated predicates. The source does not establish how often it injects on the user's host or whether it improves continuity.

## Scope mismatch: shared attention, session-local buffer

FocalSet state is process-global while the WorkingMemory dictionary is session-keyed. Each request updates the same focal membership, smoothed priorities, last-shift tick and hold window. The candidate dictionary, however, is built from the current request's retrieval result, and the WorkingMemory insertion only copies focal IDs found in that current candidate dictionary.

This supports a narrower conclusion than cross-user memory leakage: an earlier session's query can affect the shared FocalSet's priority/hold history and therefore potentially influence which *shared belief IDs* are selected in a later session when they are also present in that later query's candidate set. The inspected insertion code does not copy arbitrary content from a prior session's candidate dictionary into the current session's WorkingMemory. No private dialogue text is stored in this WorkingMemory path.

Whether process-global attention across sessions is intended is not established by the inspected source. Treat this as a scope/ownership contract to clarify, not a reproduced privacy defect.

## Lifecycle and stale-content questions

- `_working_memory_by_session` is a module-global dictionary. In the inspected `gui/server.py`, its only operations are initialization, lookup and lazy creation; no removal, TTL or maximum-session-count cleanup path was found. This is a potential process-lifetime retention/growth question, not a measured memory leak.
- The WorkingMemory buffer is volatile and disappears on process restart. It is not the durable conversation record.
- Re-adding an existing belief ID refreshes activation but retains its original stored content. If belief content can be updated under a stable ID, the buffer can carry a stale text snapshot; whether that mutation occurs for these rows was not established in this trace.
- The focal update and later WorkingMemory injection are separate append operations. Because WorkingMemory is seeded from the current retrieval candidates and then injected into `belief_text`, overlapping content with the current turn's normal belief grounding is possible. No deduplication is performed at the shown append site. The actual overlap rate and prompt impact need an isolated route fixture.
- The source comments at `gui/server.py` call FocalSet/WorkingMemory “log-only” or refer to injection as a future phase, but the same file currently appends the active WorkingMemory contents to the chat prompt. These comments are stale relative to the inspected call path; do not edit them as part of this trace without the relevant Phase 0 authority.

## Distinguish neighbouring continuity mechanisms

| Mechanism | What carries forward | Scope / gate | Role |
|---|---|---|---|
| `_recent_dialogue` | Prior user/NEX message turns | Admin session and `NEX5_CHAT_MEMORY=1` | Dialogue transcript |
| `ConversationMemory` | Recent `messages` rows ordered by timestamp | Object exists, but no active `api_chat` consumer found | Separate component API |
| Tagged-thought retrieval | Human-labelled Fountain event text | `NEX_TAG_FEEDBACK_ON=1` | Conditional tagged-memory context |
| WorkingMemory | Selected belief IDs/content | Per-session buffer; later conversational register + at least two belief matches | Attended-belief carryover |
| Persistent SelfNarrative | Narrative-log entries | Prompt topic substring match | Autobiographical/narrative context |
| Metacognition | Recent meta-cognition event summary | `state.metacognition` present; route invokes tick/formatter | Self-observation context |
| Fountain SelfNarrative | Newly assembled Fountain context | Separate `NEX5_SELF_NARRATIVE` path | Fountain prompt context |

Do not collapse these into one generic “memory” feature. They carry different source objects, selection rules, lifetimes, activation gates and prompt semantics.

## Next bounded evidence step

Use an isolated Flask-route fixture with two synthetic sessions and a controlled WorldModel retriever. Capture the exact model-facing prompts and assert:

1. a belief selected in session A enters only A's WorkingMemory content;
2. session B receives only IDs/content in its own current candidate set, while recording whether shared FocalSet hold/priority state changes the selection;
3. the same belief appearing in both primary grounding and WorkingMemory is identified and quantified as duplicate prompt material;
4. a same-ID content update either is impossible by the belief contract or demonstrates whether WorkingMemory's retained content becomes stale;
5. the conversational-register and `belief_count >= 2` gates suppress injection outside their intended scope.

Do not introduce a per-session FocalSet, new cleanup policy, deduplication, persistence or content-refresh behaviour until the intended ownership and lifecycle contracts are established and the evidence justifies a bounded proposal.

## Learning pulse

- **Expected:** FocalSet is the upstream attention selector; WorkingMemory is a separate session-local buffer.
- **Observed:** source confirms a global FocalSet and per-session buffer, plus a later live prompt append.
- **Delta:** older comments/docstrings understate the current consumer; WorkingMemory is not merely log-only.
- **Confidence:** source-wired; test-verified at component level only; actual route frequency, cross-session selection impact and host behaviour remain UNKNOWN.
- **Next mode:** STUDY — establish shared-attention ownership and use an isolated route fixture before proposing a code change.


---

# Phase 0 addendum — side boundary, prompt timing, causal lineage and concurrency (29 November 2026)

## 1. Secondary FocalSet retrieval bypasses the INSIDE filter

The current QueryRouter uses BeliefRetriever.retrieve(..., side_filter="INSIDE") on its INSIDE path. MembraneClassifier.classify_belief() maps sources outside _INSIDE_SOURCES to OUTSIDE; for example, web_scrape is OUTSIDE. Existing tests/test_membrane.py separately verifies the explicit INSIDE and OUTSIDE retrieval filters.

The same api_chat request then enters a second retrieval path in gui/server.py: the process-global FocalSet asks the same World Model retriever for up to ten candidates using retrieve(query=prompt, limit=10) with no side_filter. The candidate dictionary from that call is passed into FocalSet. Each selected ID is looked up in that same dictionary and the candidate text is added to the current session's WorkingMemory.

The later prompt-injection block does not re-check the Membrane side or each belief's source. Therefore an INSIDE-routed request can acquire OUTSIDE-source candidate text through this second path. This is a distinct source path from the initial Membrane retrieval, not a claim that the initial filter itself is broken.

### Exact activation conditions and timing

- The initial belief_text must already have at least two "- [Tier ...]" belief lines. belief_count is computed from the initial belief_text before WorkingMemory injection.
- The effective register must be Conversational. The route's default is Philosophical; an explicit request register can take precedence over the Membrane's philosophical hint.
- A session ID and the WorkingMemory implementation must be available.
- The FocalSet second retrieval must select candidate rows that survive into that session's active WorkingMemory entries.

A timing detail corrects the earlier "cross-turn" description: the FocalSet/WorkingMemory population block runs around gui/server.py lines 1984–2043; the WorkingMemory prompt append runs later in the same api_chat call, around lines 2160–2169; prompt assembly follows around lines 2475–2507. Thus the just-attended entries can be injected into the same turn's prompt. The same session-keyed buffer can also carry them into future turns. The prompt label "Recently attended (cross-turn)" does not describe the entire timing semantics.

### Route-level characterization

tests/test_chat_memory.py::TestWorkingMemoryMembraneBoundary drives the real Flask /api/chat handler with:
- a controlled INSIDE-route fixture containing two tiered belief lines;
- a secondary retriever that can return separate web_scrape OUTSIDE candidates;
- a real FocalSet and WorkingMemory object;
- an explicit Conversational register;
- a prompt-capturing VoiceClient.

The probe dynamically xfails when OUTSIDE-source material selected by the secondary attention path is present in the captured INSIDE prompt. It is test-only; the Membrane route itself is represented by a controlled fake, so this is not a full integration test of the production QueryRouter and classifier in the same fixture. The source comparison independently establishes the two retrieval paths and their different filters.

Validation snapshot: exact-head GitHub workflow 46249745610 passed at test commit f46463acded0463b290dc8293010005e87963dd3: 3,081 passed, 7 skipped, 7 xfailed, 86 subtests passed; sandbox probe and mind-map check passed. A subsequent refinement of the test assertion to remain forward-compatible with a future filter or equivalent exclusion was committed at 951e63f44ef1b8010dec3082a9b7c1f44bd0d15a; that newer head requires its own exact-head run before the revised test can be called validated.

This is a reproducible test-path characterization, not evidence that a particular user's current host has supplied such an OUTSIDE belief to an INSIDE prompt. It is not yet a verified requirements defect: the intended relationship between Membrane side and attended context needs an authoritative contract.

## 2. Session privilege transition: WorkingMemory is not admin-gated

The current api_admin_logout() removes only the Flask session keys admin and admin_since; it does not clear chat_session_id. api_chat reuses an existing chat_session_id and creates a new one only when absent. The process-global _working_memory_by_session dictionary remains keyed by that same ID.

The WorkingMemory injection block checks for a session ID, a buffer, active items, register.name == "Conversational" and the earlier belief_count >= CHAT_GAP_MIN_BELIEFS. It does not check session.get("admin"). By contrast, _chat_memory_active(session) explicitly requires NEX5_CHAT_MEMORY == "1" and an admin session, and gates recent dialogue replay and anti-repeat behaviour.

Source therefore allows attended-belief context accumulated in an admin chat to remain available to a later public chat in the same browser session after logout, provided the conversational and belief-count predicates are met. This is not raw dialogue-history replay: WorkingMemory stores retrieved belief content, not the user's prior message text. Continuing the same chat after logout may be intentional, so treat it as a session/privilege-scope contract question, not a privacy finding or authorization bypass. No dedicated logout-to-public route probe has been run.

## 3. Threading and mutable ownership are wider than the WorkingMemory lock

run.py starts Flask with threaded=True. The chat handler uses a module-level FocalSet singleton shared by all requests. In each request it performs three separate calls: next_tick(), update(candidates, current_tick=...), then get_focal_ids(). theory_x/focal_set.py contains no lock around its tick counter, priority dictionary, focal-ID set, mode, shift log or those methods.

The route-level sequence is not one request-scoped atomic operation. A second request can update the same focal set between the first request's update() and get_focal_ids(). The first request then looks up the shared focal IDs in its own candidate dictionary; IDs selected by the other request may not exist in that dictionary, causing the first request to add no item or a different subset to its own session buffer. Shared hold/priority history can also couple requests whose candidate sets overlap. This is a source-derived interleaving risk; it has not yet been reproduced with the actual class under a deterministic two-request schedule.

The session WorkingMemory objects themselves use an internal threading.Lock for add, decay, get_active and state snapshots; tests/test_working_memory.py::TestThreadSafetySmoke covers concurrent adds and decay on an already-created object. That does not protect the separate module-global _working_memory_by_session dictionary. _get_or_create_wm() performs an unsynchronized membership check, construction and assignment. The map has no removal path found in gui/server.py. Concurrent first access for one session can therefore create competing instances; the map-level lifecycle and ownership are not covered by the object's lock or existing smoke tests.

Finally, the GUI wraps the FocalSet/WorkingMemory block in a broad except Exception: pass. An interleaving exception in this block can be silently swallowed rather than producing a structured error or causal event. This is a potential observability hole, not proof that an exception has occurred.

No lock or shared-state patch is proposed. The next justified probe is a deterministic two-session interleaving around the request-level next_tick → update → get_focal_ids sequence, plus a controlled same-session first-creation test for _get_or_create_wm().

## 4. InfluenceTrace lineage gap at the attention/memory seam

When tracing is enabled, the Membrane/QueryRouter path can record the initial query candidates and explicitly remember the chat_belief_candidates event. The later FocalSet/WorkingMemory block contains no corresponding trace.candidates(), selection, WorkingMemory-add or active-items event. The final chat_prompt_ready event records the assembled voice_prompt, but its parent list includes input_arrival, chat_belief_candidates, chat_workspace_selection, chat_register_final and chat_tool_injection; it has no explicit FocalSet or WorkingMemory source parent.

The result is not that the prompt content is invisible: the final prompt metadata contains it. Rather, the causal graph omits an intermediate source edge when attended-belief text contributes to that prompt. For an INSIDE query, the remembered initial candidate event can therefore describe the side-filtered route retrieval while the final prompt also contains items from the second unfiltered retrieval, without a distinct provenance edge identifying that second path.

This gap is conditional on the optional trace being enabled. The source-level overlay default remains OFF; no current-host trace has been inspected. A future evidence increment should record candidate source IDs, selected focal IDs, session-buffer additions and the final active-item append as explicit linked events, while preserving the existing read-only/default-off trace contract. Do not introduce a second event store or use trace records as a cognitive gate.

## 5. Updated study disposition

The current evidence separates four questions that had previously been discussed as one WorkingMemory concern:

1. Retrieval side: does the INSIDE prompt accept text from the secondary unfiltered FocalSet candidate set?
2. Ownership/concurrency: can process-global focus selection be interleaved across concurrently served sessions?
3. Session scope: should attended context survive an admin logout when the same Flask session ID remains?
4. Causal observability: are the actual context-producing sources represented as parents of the final prompt event?

The immediate development mode is STUDY, not production development. Run deterministic tests for the cross-request FocalSet transaction and same-session WorkingMemory map creation; clarify the intended Membrane-side and admin-session context contracts; then compare the optional trace graph with the exact final prompt. Keep the G-109 rut-flag repair and every other runtime change outside this evidence-only increment. Phase 0 / Gate 0 remains unchanged.
