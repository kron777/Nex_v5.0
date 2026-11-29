# NEX cognitive causal participation — source validation and reusable evidence method
29 November 2026

**NEX source snapshot:** `main` at `b0b1171dce7757daa20ce1f417de2530b789b6cc`.
**Scope:** source/call-path audit and development-method refinement. No tests executed, no runtime code changed, no host behaviour or flag state inferred.

## 1. Why this study was triggered

Earlier traces contained several easy-to-conflate statements: a node is registered, a node is called, a node contributes text, and a node changes an outcome. Those are different levels of evidence. A fresh read of the active route and the corresponding node implementations was used to test whether the distinction is merely theoretical or materially changes the interpretation of current NEX wiring.

## 2. Source findings

### 2.1 Registry presence does not schedule lifecycle calls

`theory_x/__init__.py` defines the `SentienceNode` protocol and a process-lifetime registry. The module describes registration as process-level monitoring; `register()` checks structural conformance and appends the object; `all_nodes()` returns the list. No scheduler or tick/decay dispatcher is defined there.

The active `gui/server.py` constructs and registers FocalSet, ExecutiveControl and some Stage-4 nodes. Registration therefore establishes discoverability/monitoring presence, not automatic per-turn invocation. Any actual effect must be traced to a direct call or a separately identified scheduler.

### 2.2 FocalSet: the log-only label is only a partial description

The active `api_chat` route retrieves up to ten World Model candidates, calls `FocalSet.next_tick()`, `update()` and `get_focal_ids()`, then writes a focal summary to `/tmp/nex5_focal_set.log`.

The same IDs are also passed to a session-keyed WorkingMemory object: the route calls `decay()`, `add()` for selected candidate records, and `get_active()`. A later block reads active WorkingMemory items and appends up to five as “Recently attended (cross-turn)” when the effective register is `Conversational` and the initial `belief_count` is at least `CHAT_GAP_MIN_BELIEFS`.

This can occur within the same `api_chat` request: the focal/WorkingMemory population block precedes the later prompt-injection block in the same handler. The block therefore is not purely “cross-turn”, although the buffer also persists across turns for that session. The primary RAG belief set is not replaced by the focal subset in the inspected segment; the focal selection contributes through the conditional WorkingMemory append. The source comment “log-only” accurately describes the FocalSet telemetry and part of its immediate block, but is incomplete as a description of the downstream WorkingMemory path.

This is a real but narrowly gated prompt-consumer edge. It does not establish that the language model attends to or benefits from the appended items.

### 2.3 ExecutiveControl: present and registered, but bypassed by current chat register selection

`gui/server.py` constructs an `ExecutiveControl` object and registers it. The class has a `select(prompt, session_id)` method that scores the prompt and updates internal counters/session state.

The active `api_chat` route currently selects an explicit requested register if supplied; otherwise it selects `Philosophical` (falling back to the default). The source comment explicitly says “Revert: restore the _executive.select branch below.” The route's active path at this source snapshot does not call `_executive.select()`. Thus the component is constructed/registered and has a tested method, but its selection output is not the current chat register decision.

This is not grounds to reactivate it, change register policy or delete it. The source records an intentional historical routing choice. Whether monitoring endpoints consume its state is a separate question; it does not change the active chat-selection finding.

### 2.4 ConversationMemory: instantiated, but not the active chat-history read path

The module-level `ConversationMemory` instance is constructed in `gui/server.py`. It exposes `tick(context)` and `state(session_id=...)`, which read the conversations table. In the inspected GUI file, the instance is only constructed (or set to `None` on import failure); no call to its `tick()` or `state()` appears in the active route.

Chat dialogue replay uses a separate `_recent_dialogue(readers, session_id, current_prompt)` function and is included when the `NEX5_CHAT_MEMORY`/admin gate is met. This is a distinct reader and contract, not evidence that the ConversationMemory node supplies the prompt. The tagged-thought and WorkingMemory routes are separate continuity stores again.

Do not call ConversationMemory redundant or dead without tracing every external caller and its intended monitoring/consumer role. The current chat-route statement is narrower: the instance's protocol methods are not the source of `_convo_block`.

## 3. Reusable causal-participation ladder

For every cognitive component or proposed wire, record the highest evidence level actually demonstrated:

1. **Defined** — module/type and contract exist.
2. **Instantiated** — the relevant process/request actually constructs it.
3. **Registered or scheduled** — monitoring registry or scheduler knows it; specify which. These are not equivalent.
4. **Invoked** — a named live caller invokes the mechanism on the relevant path.
5. **Output retained** — the result/state is captured and not discarded.
6. **Consumed** — a named downstream interface reads or uses that output.
7. **Conditionally eligible** — the exact flag, route, register, threshold and data predicates under which consumption occurs are stated.
8. **Decision-relevant** — a controlled counterfactual demonstrates that changing/removing the output changes the intended downstream choice, without breaching authority boundaries.
9. **Behaviourally observed** — the change is seen at the real runtime/model/task boundary under a recorded condition.
10. **Replicated** — the effect holds over predeclared repeats and counter-cases.

A code path reaching level 6 is not level 8. Prompt presence is not model conditioning. Model conditioning is not task benefit. Test fixture success is not a host observation. Log presence is not a causal consumer. Registry membership is not a scheduler.

For each claimed wire, the evidence record should include:

- producer and exact output field/value;
- construction and ownership scope;
- registry/scheduler versus direct-call path;
- invocation location and ordering relative to other stages;
- retained object/value and mutation semantics;
- consumer and how it uses the value;
- flags, route/register/session/data thresholds;
- side effects and adjacent readers/callers;
- test boundary and what the test does not prove;
- current host evidence status (or UNKNOWN).

## 4. Research trigger — when to study again

Return to STUDY rather than adding a wire when any of these appears:

- a component is called “wired” based only on construction, registration, a unit test or a log;
- code comments say “log-only”, “cross-turn”, “disabled” or “active” but another callsite suggests a different lifecycle or prompt effect;
- an output is captured but no named consumer can be found;
- two continuity mechanisms read the same substrate through different ordering, filters, flags or session scopes;
- route ordering makes same-turn use possible even when labels imply future-turn use;
- source-level prompt contribution is being treated as measured model influence;
- a change in one node may alter shared state, context ordering, prompt budget or another consumer.

This is not a trigger to change the system. It is a trigger to refresh the causal model and evidence boundary before proceeding.

## 5. “How could this be better?” review

The smallest useful improvement is to make “causal participation” a required line in every wiring claim and handover. Replace vague status words such as `wired`, `integrated` or `active` with a precise pair:

`SOURCE LEVEL: invoked / retained / consumed at <consumer>; conditions <...>.`
`EFFECT LEVEL: unmeasured / controlled / observed / replicated.`

This makes dormant registrations, intentionally bypassed nodes, log-only paths, conditional prompt additions and measured behavioural influence distinguishable without building another registry, trace store or orchestration layer.

## 6. Boundaries and next action

This source review confirms method-level distinctions and several active-route examples; it does not establish host activation rates, model attention, task quality or consciousness. No flags, prompts, thresholds, databases, node wiring or action permissions changed. No ablation or behavioural experiment was run. Keep the Tibetan Mind Map descriptive and Mind Aspects interpretive; neither acquires action authority.

**Next bounded action:** use this causal-participation ladder to continue the current Mind Aspect producer→consumer census, recording each faculty's exact invocation, non-empty output, prompt location, guards and effect level. Only propose a new wire when an existing authoritative contract and a demonstrated missing consumer require it. Phase 0 / Gate 0 remains in force.
