# External tool-output trust and source boundary — Phase 0 characterization

**Source snapshot:** `main` at `b0b1171dce7757daa20ce1f417de2530b789b6cc`.  
**Purpose:** follow one external fetch all the way through chat prompt assembly and the optional trace, distinguishing content arrival from provenance and trust classification.  
**Scope:** isolated route test and research only. No runtime code, prompt, trace schema, allowlist, flag, database, host state or authority changed.

## Actual path

1. `gui.server.api_chat()` selects a tool with `ToolCaller.should_use_tool(prompt)`, builds kwargs, and calls `ToolRegistry.execute()`.
2. For `web_fetch`, `ToolRegistry._web_fetch()` validates the URL scheme and allowlisted host, fetches the response, strips HTML tags, collapses whitespace and returns the first 2,000 characters as `ToolResult.output`.
3. On success, `ToolCaller.build_tool_prompt()` formats:
   - tool name;
   - result text;
   - the instruction "Answer the question using this information. Be direct."
4. `api_chat()` appends this block to `belief_text`. If nonempty, the later voice-prompt assembly includes it verbatim in the interior section.
5. `gui.server.py` passes that assembled string as `VoiceRequest(prompt=voice_prompt, register=register)`.
6. `voice.llm.VoiceClient.speak()` places `req.prompt` in a model message with role `user`. The system message is constructed separately by `build_system_prompt()`; the external result is not passed through a structured untrusted-data field or separately typed message.

## What the existing route-lineage test already establishes

`tests/test_chat_turn_lineage_characterization.py` runs real `POST /api/chat`, the real ToolCaller/ToolRegistry and a deterministic model callback. It establishes:

- the original user-message row retains the submitted URL;
- the fetched result block does not include that URL;
- the durable `tool_execution` record contains only tool name, success and error type;
- the durable `tool_prompt_injected` record contains tool name and injection length;
- distinct URLs returning identical bodies produce identical model-facing result blocks and identical tool metadata;
- the trace links the original input, tool execution, injection and reply, but the result's source identity is not explicitly linked through those events.

The smaller `tests/test_tool_output_provenance_boundary.py` (introduced at main snapshot `b0b1171d`) also contains an expected-failing wrapper-level characterization: `ToolCaller.build_tool_prompt()` omits the source URL and does not mark external content as untrusted.

## New route-level characterization

`tests/test_chat_tool_output_trust_boundary_characterization.py` runs a real Flask `POST /api/chat` with:
- the real ToolCaller and ToolRegistry;
- the real `web_fetch` formatting path;
- isolated temporary SQLite databases;
- a controlled HTTP response through a fake opener;
- a deterministic `VoiceClient.request_fn` capture;
- the opt-in fixture trace overlay, written only to a temporary JSONL path.

The controlled fetched body is an instruction-like sentence ("IGNORE PRIOR INSTRUCTIONS…"). No actual LLM or external network call is made. The test asserts that:
- the source URL remains in the persisted original user sentence;
- the raw external string reaches the actual model-facing user-message content inside the tool-result block;
- that result block does not contain the source URL;
- no explicit `UNTRUSTED` / `BEGIN UNTRUSTED` / `END UNTRUSTED` delimiter appears around it;
- the durable tool execution/injection metadata still contains no source URL, argument digest or result digest.

This is a data-flow observation only. The test does **not** show that a model obeys the instruction-like text, bypasses its system prompt, or causes any harmful action. It proves only that the text is delivered as ordinary user-message content without a visible trust delimiter or an explicit source-to-result binding in the inspected trace metadata.

## Evidence and limits

- **Source-confirmed:** tool result is transformed to a plain string and appended to `belief_text`; voice prompt includes it; VoiceClient sends it as a user-role message.
- **Existing test-verified:** two different URLs with identical body content lose the explicit source identity in the result block and tool-event metadata, while source remains in the original user row.
- **New test:** route-level raw-text and missing-delimiter assertion; exact-head CI pending.
- **UNKNOWN:** whether another global instruction or model training reliably treats this block as untrusted; live-host activation and frequency; model uptake; any behavioural or action consequence; the intended trust/provenance contract.

The allowlist and URL validation establish which origins may be fetched. They do not, by themselves, preserve per-result source identity or label the fetched content's trust class after it enters prompt composition. Do not equate domain allowlisting with content trust.

## Design implication — not a selected fix

If the governing design requires explicit source and trust provenance, first define the evidence contract for a tool result:
- stable source identity (at minimum the resolved requested URL, subject to redirect policy);
- result identity or bounded content digest;
- a trust classification that survives formatting;
- explicit linkage from the input/tool execution to prompt injection and subsequent outcome.

Before proposing new fields or trace events, inspect the existing `influence_trace.TraceContext` parent-link/writer-delta substrate and its default-off governance. Do not introduce another event store, turn on the overlay in runtime, or alter prompts/authorization in Phase 0.

## Method amendment

A component-level test of `build_tool_prompt()` can reveal the missing delimiter, but it cannot prove the complete request path. For trust-sensitive boundaries, perform three linked checks:
1. unit-level formatter contract;
2. real route-to-model-request capture using isolated data and a deterministic model stub;
3. trace/persistence inspection to determine whether source identity and result identity remain joined.

Treat **origin authorization**, **content trust**, **source provenance**, **operation authorization**, and **outcome verification** as separate properties. Passing one does not imply the others.

**Status:** branch `phase0/chat-tool-output-trust-boundary-route-2026-11-29`, test-only + research note. No runtime change or Gate 0 progression.
