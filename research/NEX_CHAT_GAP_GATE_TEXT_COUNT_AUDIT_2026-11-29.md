# Chat gap-gate text-count boundary — Phase 0 characterization

**Source snapshot:** main `b0b1171dce7757daa20ce1f417de2530b789b6cc`  
**Branch:** `phase0/chat-gap-gate-text-count-2026-11-29`  
**Scope:** test and research only. No runtime, prompt, flag, schema, threshold, live DB, host state or action-authority change.

## Source path

`gui/server.py` assembles `belief_text` from the Membrane/BeliefRetriever result, then appends other material before calculating:

```python
belief_count = belief_text.count("- [Tier") if belief_text else 0
```

The result is compared with `CHAT_GAP_MIN_BELIEFS = 2`. For a non-probe, non-social turn outside the Philosophical register, fewer than two matches causes the route to persist `CHAT_GAP_REFUSAL` and bypass the VoiceClient.

One real non-belief producer can feed that counter:

- `gui.server.py` calls `state.problem_memory.find_matching(prompt)`.
- When a match exists, it appends `state.problem_memory.format_for_prompt(matching[0]["id"])` to the same `belief_text`.
- `theory_x/sustained/focus_loop.py` selects the latest Fountain thought and, when it is at least 300 characters and related to the selected focus title, stores it in `open_problems.observations` through the real `_append_observation()` Writer path. The producer stores the thought text as-is; it does not convert it into a beliefs-table row.
- `ProblemMemory.format_for_prompt()` formats each saved observation as `- {observation text}`.
- Therefore a long, focus-related Fountain thought containing a belief-shaped line can be preserved in ProblemMemory as an observation, not a row in the `beliefs` table.

Therefore a ProblemMemory observation beginning with `[Tier ...]` becomes a rendered line beginning `- [Tier ...]`, which the later substring count treats exactly like a retrieved belief. The source path is confirmed; whether this is an intended count of all evidence blocks or an unintended count of belief-shaped text is a contract question.

## Controlled test

`tests/test_chat_gap_gate_text_count_characterization.py` uses isolated temporary databases and:

- one real belief retrieved by the actual `BeliefRetriever`;
- the actual FocusLoop `_append_observation()` producer helper, exercised with its production guards (at least 300 characters and a match to the focus title);
- the real `ProblemMemory` reader, matcher and formatter;
- the real `MembraneState` / `QueryRouter`;
- the Flask `POST /api/chat` route;
- a deterministic `VoiceClient` callback that captures any outgoing model request.

Three conditions distinguish the effect:

1. One belief, no matching ProblemMemory record → gap refusal, zero model calls.
2. One belief plus a benign observation → gap refusal, zero model calls.
3. One belief plus an observation formatted as `- [Tier 6 | 0.99] ...` → two marker occurrences, one actual belief row, model is called.

The test explicitly selects the Technical register so the default Philosophical thin-register exemption does not bypass the gate. The marker-bearing observation is long enough and topic-related enough to pass the actual FocusLoop write guard; it remains one ProblemMemory observation and does not create another belief. The prompt is neither probe nor social. No actual model/network request or live database is used.

## Disposition and limits

This characterizes a false-positive possibility in the **belief-count proxy**, not a claim that the existing threshold or overall refusal policy is wrong. It does not change the marker, parser, count semantics, threshold or prompt. The intended scope—actual belief rows only vs all belief-formatted evidence—remains UNKNOWN.

A possible next Phase 0 question, after this seam is validated: should the gap gate consume a structured count already available from retrieval, or is counting all explicitly formatted belief-like evidence intentional? Do not implement either option before the contract is reviewed.

**Evidence labels:** source-confirmed projection/writer path; deterministic fixture/test-verified route effect pending exact-head CI; live frequency and behavioural consequences UNKNOWN.
