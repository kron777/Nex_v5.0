# NEX operation-result receipt: route, trace and persistence boundary

Date: 30 November 2026
Source snapshot: main b0b1171dce7757daa20ce1f417de2530b789b6cc (source files inspected unchanged on documentation branch)
Status: Phase 0 source/test crosswalk; no runtime changes.

## Question

Does the current arithmetic sentence-to-capability route preserve enough structured evidence to connect the original sentence, the executed operation, its actual result, the model-facing context and the final reply?

## Observed route

1. `gui.server.api_chat` receives the user sentence and writes a user message row.
2. `ToolCaller.should_use_tool()` selects one of three capabilities. For arithmetic, `_extract_math_expression()` accepts a narrow prefix plus numeric expression; `build_tool_kwargs()` returns a dictionary with a `code` string such as `print(15 * 37)`.
3. `ToolRegistry.execute()` runs the bounded AST interpreter and returns `ToolResult(tool_name, input, output, success, error)`. The current dataclass types input/output/error as strings and success as bool.
4. On success, `ToolCaller.build_tool_prompt()` creates plain text from the tool name and output. It does not expose the structured arguments as a typed operation or return a receipt object.
5. `api_chat` appends that wrapper to `belief_text`; the combined block is incorporated into `voice_prompt` under “Your interior right now”.
6. `VoiceClient.speak()` builds a separate system prompt and sends `VoiceRequest.prompt` in the user-role message. The chat route passes `beliefs=None` to the separate system-prompt argument. Thus the tool wrapper is model-facing user-role context, not a separate system-role message or structured tool-result message.
7. Anti-repeat and provenance retries may replace the initial response. The selected text is sanitized, persisted as a NEX message, returned from `/api/chat`, and rendered by the browser.

## What the existing trace does establish

When `NEX5_TRACE_OVERLAY` is explicitly enabled, the route already creates parent-linked events:

- `tool_execution` is parented to `input_arrival` and records tool_name, success and error_type.
- `tool_prompt_injected` is parented to `tool_execution` and records tool_name and injection_length.
- `chat_prompt_ready` is parented to the tool-injection event, alongside other prompt inputs.
- The selected reply candidate, sanitized reply, assistant-message write and returned output have further parent links.

The trace implementation's `_safe_metadata()` hashes text-bearing values rather than persisting their raw content. The `chat_prompt_ready` prompt is therefore represented by a digest and length, not stored verbatim in the trace. This privacy-preserving rule should be retained.

## What is not separately represented

The operation-specific event fields do not currently record a distinct digest/type tuple for:
- the normalized capability arguments actually passed to `ToolRegistry.execute()`;
- the returned `ToolResult.output` and its value type;
- the exact operation-result block injected into the model context.

The aggregate prompt digest is not an isolated digest of the tool result. `ToolResult` is request-local; the conversations message row stores `tool_used` (capability name) but not operation arguments, result, or a receipt identifier. The trace chain establishes event ancestry and sequence; it does not, by itself, establish that the final answer is consistent with the actual result.

This is a bounded observability/contract gap, not a claim that the route has no causal trace. It is also not evidence that a live host or user has encountered an incorrect result.

## Existing tests and their limits

- PR #510 restores eight test-only route-level reply-fidelity cases. Its test-local observer captures the actual ToolRegistry call/result and checks a deliberately narrow fixture grammar after the HTTP response. The tests show that accepted anti-repeat and provenance retries can replace a correct first candidate with an inconsistent final candidate. This observer is post-response; it is not an in-request production verifier or gate.
- PR #474's route-level web-fetch test captures the actual VoiceClient payload through a real Flask chat route. It establishes that hostile-looking fetched text enters the user-role message, not the system message; the tool block currently omits source URL and UNTRUSTED marker. Those missing properties are detected with imperative `pytest.xfail()`, so CI success means the test suite completed with an expected failure, not that the trust gap is fixed.
- Neither test creates a production execution receipt or changes the runtime.

## Bounded research direction (not an implementation decision)

Before any future change, define what minimum evidence a privacy-preserving, request-local receipt would need to link:
- source utterance identity/digest;
- selected capability and operation schema/version;
- normalized argument representation or digest;
- execution status and typed result classification;
- result digest;
- selected final-reply digest and the verification contract that compares them.

Reuse existing event ancestry and hashing where appropriate. Do not persist raw external page text as a shortcut; do not add a second event store; do not turn a verifier into approval authority. Keep interpretation, operation proposal, capability validation, approval, execution, effect verification and user reporting separate. Mind Aspects remain interpretive; the Tibetan mind map remains descriptive and non-gating.

## Evidence and governance

Evidence: source-inspected route and trace APIs; test-verified narrow reply-fidelity characterization in PR #510; route-level prompt placement and trust-boundary characterization in PR #474. No new test was added in this pass. No live-host observation, runtime effect, general semantic verifier or arbitrary sentence-to-code synthesis is claimed.

No production source, prompt, schema, flag, threshold, authority, host state, frozen specification or roadmap change. No verified-defect backlog classification. Phase 0 / Gate 0 remains pending.
