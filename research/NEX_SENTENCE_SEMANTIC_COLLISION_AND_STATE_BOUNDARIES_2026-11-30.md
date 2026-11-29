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
