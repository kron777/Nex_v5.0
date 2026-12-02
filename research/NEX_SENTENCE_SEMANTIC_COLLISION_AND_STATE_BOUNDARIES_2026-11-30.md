# NEX independent extrapolation: sentence polarity and state-transition boundaries

Date: 30 November 2026
Repository snapshot: main b0b1171dce7757daa20ce1f417de2530b789b6cc
Status: Phase 0 source investigation; no runtime changes.

## Question

Do NEX faculties share enough semantic structure to avoid contradictory consequences when they independently interpret one sentence? This pass follows Claude's earlier cross-boundary work, but tests a separate hypothesis: the interaction between commitment polarity parsing and release matching, plus the event boundary for affect state writes.

## Finding A — candidate commitment self-release

Source: theory_x/stage_world/commitments.py.

- _COMMIT accepts “I will …” and captures the body; parse() does not represent grammatical polarity separately.
- _THINK can match the verb “reflect”; _deadline can parse “by tomorrow”; _tokens can produce the topic words “threshold” and “problem”.
- _RELEASE separately recognises “I will not”.
- scan() records parsed commitments before calling _release_matching() for a matching release phrase.
- _release_matching() selects open, future-deadline commitments by topic overlap and does not exclude a row inserted from the current utterance.

Therefore, “I will not reflect on the threshold problem by tomorrow” can be parsed as a commitment and then match the release path. It may release its own new row, and may also release an earlier same-topic commitment. The release trigger and parser are individually understandable, but their composition lacks explicit polarity/target semantics.

This is a source-level candidate, not a confirmed runtime defect: no executable reproducer was run against a checkout in this pass. Existing tests cover positive commitments, hedges, explicit deadlines, uncheckable conditions and explicit release statements; the inspected test file has no negative-polarity/self-release case.

### Test plan

1. Negative “I will not … by tomorrow” with no prior row: inspect parsed row and final state after one scan.
2. Same utterance with a prior same-topic commitment.
3. Same utterance with a prior different-topic commitment.
4. Negative phrase without deadline.
5. Explicit “I release …” control.
6. Assert IDs, release attribution, created/released counts and cursor idempotency on a second scan.

Do not simply remove “I will not” from _RELEASE; first preserve legitimate release semantics and distinguish refusal, withdrawal, negative commitment and quoted/hypothetical speech.

## Finding B — state updates during composition

Source: gui/server.py, theory_x/stage_affect/compassion.py, theory_x/stage_affect/affect_carry.py.

The chat route stores the incoming user message before model composition. In the enabled admin path, compassion.stance_for() calls _advance_level() and persists compassion_state; affect_carry.stance_for() calls update_and_carry() and persists per-session carry. Both are prompt-facing stance/tone producers, but their computation also mutates state.

This may be the intended semantics: a user turn is an event when received, regardless of whether generation later succeeds. The unresolved boundary is whether an identical duplicate POST constitutes another turn. The inspected route entry reads prompt/is_probe/register and inserts a new user message; no request identity/idempotency key was observed there. Duplicate requests may therefore advance decay/integration twice. Repeated neutral turns can apply decay more often; repeated distress can keep the signal elevated. This remains a hypothesis because no client retry or runtime duplicate was observed.

### Test plan

- Compare one POST with two identical POSTs and inspect message count, compassion level and affect carry.
- Simulate generation failure after state update and inspect whether state advances.
- Repeat with a stable turn ID/idempotency key in a test harness only; do not add it to runtime yet.
- Decide explicitly whether state transition occurs on user-turn receipt, accepted/committed turn, or successful response.

## Architectural extrapolation

The issue is not that every faculty needs one universal parser. It is that independent interpreters can emit consequences without a shared, inspectable event identity and without explicit polarity/target/state-change semantics. A candidate typed semantic event could carry:

- utterance/event identity and source reference;
- speaker and authority context;
- polarity, speech-act type and target;
- temporal scope/deadline;
- confidence/ambiguity and alternative interpretations;
- faculty interpretation provenance;
- proposed consequence and explicit eligibility for persistent state change.

Each faculty keeps its own domain interpretation. Shared event identity and typed consequence proposals allow interactions to be audited without merging interpretation, operation representation, capability validation, approval, execution and verification.

Mind Aspects remain cognitive interpretation. The Tibetan mind map remains descriptive; neither is a gate, score, block or veto based on map position.

## Evidence limits and governance

Evidence level: source-inspected candidate; test coverage inspected; no new runtime reproducer, host observation or behavioural experiment. No code, test, schema, prompt, flag, threshold, authority, frozen specification or roadmap change. No defect classification, merge or Gate 0 advancement. Phase 0 remains active.


## Finding C — commitment vocabulary and runtime placement

The inspected chat Apramada module reads dynamic momentum and open ProblemMemory entries; it does not read the stage_world commitments table. gui.server.api_chat calls Apramada stance_for(prompt). The separate stage_world commitments ledger parses NEX-authored utterances into deadline-bearing commitments/intentions. These are distinct mechanisms sharing a word. A prompt cue from Apramada does not prove that the separate ledger has been consulted.

The inspected run.py boot references to “commitment” are to stage5 SelfLocationCommitment. The inspected primary entry points run.py, gui/server.py and stage_world/world_loop.py did not expose a caller of stage_world.commitments.scan() or expectations.reconcile(). This is not proof of repository-wide absence or host-level inactivity: another caller, external script or host service could exist. A full-tree and host-unit census is required before calling the ledger active, dormant or unconnected.

Adjacent primitive: stage3_world_model/harmonizer.py has a dark semantic-conflict path that uses embedding cosine to establish same-topic belief pairs and a negation signal to distinguish polarity, only when token conflict score is zero. This is a belief-to-belief contradiction detector, not a sentence speech-act interpreter or commitment parser. It is a bounded existing design reference, not a universal solution.

Architectural implication: audit the vocabulary, source records, writers/readers, invocation paths and utterance identity for each commitment mechanism before adding anything. Do not create a second event store; InfluenceRecord remains observational only and must not become decision authority.

Evidence: source-inspected in the named primary entry points; full-tree caller census and host service inspection remain outstanding. No code/runtime/spec/roadmap change; no Gate 0 advancement.


## Finding D — verification layers have different contracts

The repository includes a read-only source-recovery probe (verifier_probe_stage1.py), a standalone belief-to-source fidelity script (verifier_stage2.py), and a chat provenance module that measures user-turn mirroring. verifier_stage2.py writes a separate offline verification.db and its CONFIRMED verdict means faithful to a source headline, not true in the world. NO_SOURCE_FOUND means the verifier could not recover a source, not that the belief is false. stage_provenance/provenance.py deliberately has no self-grounded verdict because prior grounding tests did not discriminate. api_chat's anti-repeat and provenance retries select by repetition and mirror metrics, not factual consistency with the tool result.

These are not interchangeable. A verifier must name its object and claim: source recovery, source fidelity, reply non-mirroring, operation-result consistency or external truth. The narrow missing contract for sentence-to-operation is consistency between typed operation, actual result and final answer. No generic verifier score or new store is proposed.


## Finding E — current capability bridge versus general sentence compiler

ToolCaller selects one of three capabilities and recognises a small arithmetic sentence-prefix grammar. It extracts a numeric expression and builds a string such as print(15 * 37). ToolRegistry parses the string into an AST and interprets an allowlist of numeric operations under explicit bounds; it does not use Python eval/exec and does not accept arbitrary natural-language text as executable source. ToolResult is a dataclass envelope, but input/output are strings, success is boolean and error is text. The final language model receives a plain-text wrapper, not a structured execution receipt.

Therefore the current route is a bounded capability bridge, not a general typed sentence compiler. Preserve that safety boundary. A future experiment could use an ephemeral OperationIntent for one validated family, with typed arguments/units/constraints/source utterance reference and expected result type; keep execution behind the existing capability allowlist, approval separate, and final-answer checking tied to the actual receipt. This is a research concept, not an implementation proposal or new store.


## Test verification update — finding A

PR #508 adds six test-only characterization cases for the negative-polarity collision. Exact test head 2b1622d555860169fc2fb299e29a1e587bafa766, workflow 46321194590 passed: 3,085 passed, 7 skipped, 5 xfailed, 86 subtests; sandbox baseline OK. The fixture confirms the negative “I will not reflect … by tomorrow” sentence is parsed as a deadline-bearing commitment and then releases its own row; a prior same-topic row is also released. Different-topic and no-deadline controls pass, and a second scan is cursor-idempotent.

This elevates the evidence from source-inspected candidate to test-verified in isolated fixtures. It is not runtime-observed, does not establish host activation, and does not define the desired speech-act semantics. The separate PR remains draft/test-only and unmerged. Before any fix, distinguish refusal/negative intention from withdrawal of a prior promise and explicitly identify the release target.


## Finding F — typed interfaces serve separate layers

CoherenceGate consumes ThoughtPacket and makes ACCEPT/REJECT/HOLD/RESHAPE decisions about admission of internal thoughts to the belief substrate. Its documented evaluation-error fallback is ACCEPT, explicitly fail-open, so it is not an external action authorization boundary. ToolCaller/ToolRegistry selects and executes three bounded capabilities. StrikeProtocol uses explicit StrikeType enum values through a manually fired GUI endpoint; it is an observation instrument, not a natural-language action parser.

These should not be merged. For future external operations, keep interpretation, typed operation proposal, capability/schema validation, approval authority, execution, effect verification and user reporting as separate stages. Mind Aspects and the descriptive mind map do not become gates or approval authorities.


## Finding G — concurrent affect-state update candidate

The browser sendChat() handler issues one POST per submission but does not disable the send control or maintain an in-flight guard. Flask is started with threaded=True. No automatic retry loop was found, but another submission can occur while an earlier request is pending. api_chat inserts a user message per POST.

compassion._advance_level() and affect_carry.update_and_carry() each read prior state, calculate decay/integration, then write/upsert through the shared conversations Writer. In the inspected functions the read-calculate-write is not one atomic transaction or protected by a per-state lock. Two concurrent requests can read the same previous state and serialize writes; a neutral value computed from stale baseline can overwrite a higher distress value written first. This is a candidate race, not a live runtime observation.

Test-only PR #509 adds two deterministic concurrency characterization tests that force overlapping reads and high-then-neutral write order. CI is pending. No production changes. The UI does not automatically retry; the concern is possible concurrent submissions.


## Finding H — bounded transaction primitive for the candidate race

substrate.Writer.transaction(callback) executes on the single Writer worker after BEGIN IMMEDIATE and allows reads/writes through the supplied SQLite connection in one transaction. The callback must not call the same Writer's synchronous methods (deadlock) and must not let connection/cursors escape. This may support an atomic read-modify-write without a new store or lock manager: ensure schema first, then read prior value, compute decay/integration and upsert within the transaction. For affect_carry key by session_id; compassion_state is id=1. This is a candidate remediation only. First reproduce the race and demonstrate the transaction alternative in tests; no runtime change now.


## Finding I — concurrent conversation-history contamination candidate

The browser sendChat() handler sends one POST per submission, with no in-flight guard; Flask is started with threaded=True. api_chat inserts the user message before prompt composition. _recent_dialogue() reads the newest messages by id and removes current_prompt only if its matching user row is the final row. If another concurrent request inserts a later user row before the first request queries history, the first request's own row is not removed and both it and the later request can appear as prior dialogue. The current prompt is also supplied separately, so the earlier request may see itself duplicated and a later request as already spoken.

The messages schema has no turn_id or reply_to_message_id. Assistant messages are inserted after generation completes, so concurrent replies may be persisted in completion order without an explicit turn link. This is a source-level candidate, not a live observation. Existing test_chat_memory tests cover sequential history only.

Test the helper with A inserted, then B inserted, then _recent_dialogue(..., current_prompt=A); if practical, test route-level interleaving with independent clients and controlled response delays. A possible later design is to bound history by current user_message_id and link the assistant row to that turn; per-session serialization is another option with latency cost. No new event store or runtime change.
