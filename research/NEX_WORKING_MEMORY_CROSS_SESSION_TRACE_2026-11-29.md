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
