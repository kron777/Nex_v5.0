# Narrow sentence-to-operation path — bounded arithmetic positive control

**Source snapshot:** `main` at `b0b1171dce7757daa20ce1f417de2530b789b6cc`.  
**Question:** what part of NEX's human sentence → machine operation path is already implemented and testable today?  
**Scope:** one real-route positive-control test and source audit. No runtime code, operation schema, prompt, flag, threshold, action authority, host state or live database changed.

## Actual path — the bounded arithmetic family

1. **Human sentence enters:** Flask `POST /api/chat` receives `payload["prompt"]` in `gui.server.api_chat()`.
2. **Tool selection:** `ToolCaller.should_use_tool()` applies `_MATH_PATTERNS` and the recognised prefix parser. For `calculate 15 * 37`, it selects the literal capability name `python_exec`.
3. **Expression extraction:** `_extract_math_expression()` strips the recognised natural-language prefix and accepts only numeric characters/operators. It checks length, a small AST node budget, and parses in expression mode. A free-form sentence is not passed to an interpreter.
4. **Operation argument construction:** `build_tool_kwargs()` returns a plain mapping `{"code": "print(15 * 37)"}`. This is a bounded string argument, not a typed domain operation object with a durable identity.
5. **Capability validation/execution:** `ToolRegistry.execute()` dispatches to the registered `python_exec` capability. `_python_exec()` parses the wrapper in exec mode, enforces a maximum length and AST node count, then `_eval_numeric()` interprets a constrained set of numeric AST nodes and functions. It never calls Python `eval()`, `exec()` or `compile()`; imports other than the narrow `math` form, file access, loops, arbitrary calls and other AST nodes are rejected.
6. **Result:** the actual interpreter returns `ToolResult(output="555", success=True)`.
7. **Prompt hand-off:** `ToolCaller.build_tool_prompt()` formats tool name + result into text; `gui.server.api_chat()` appends it to `belief_text`, and later places the assembled `voice_prompt` in a `VoiceRequest`. `VoiceClient.speak()` sends that prompt in a user-role model message.
8. **Durable record:** the assistant message stores `messages.tool_used="python_exec"` on success. With the optional fixture trace, `tool_execution` records tool name, success and error type; `tool_prompt_injected` records tool name and injection length. Neither stores the extracted operation argument or a result digest.

## Test evidence

Existing `tests/test_tools.py::TestToolCaller.test_calculation_sentence_traces_through_registry` is a unit-level positive control for:
- the sentence being selected as `python_exec`;
- the argument becoming `print(15 * 37)`;
- the real `ToolRegistry` returning `555`;
- the formatted tool prompt carrying that result.

The existing `tests/test_chat_turn_lineage_characterization.py` runs the real chat route with a calculation sentence and links the input, execution, injection and reply in the fixture trace, but its principal assertions focus on event lineage and missing metadata.

New `tests/test_chat_sentence_arithmetic_operation_characterization.py` joins these layers in a single isolated Flask route test:
- real `POST /api/chat`;
- real `ToolCaller`, `ToolRegistry.execute()` and bounded arithmetic interpreter;
- a recording wrapper that captures the actual argument but delegates to the original arithmetic function;
- deterministic model capture;
- actual persisted user/reply rows and tool-used marker;
- fixture trace written to a temporary JSONL file.

The new test asserts: sentence = `calculate 15 * 37`; operation argument = `print(15 * 37)`; result = `555`; model request contains the real tool-result block; durable assistant row says `python_exec`; trace connects the operation/injection path. It does not execute arbitrary Python or invoke a real model.

## What this does and does not demonstrate

**Demonstrated:** NEX has a small, real, inspectable sentence-to-capability path for one arithmetic sentence family. It transforms the natural-language prefix into a constrained numeric expression, invokes a capability with validation, and passes the result into the next chat prompt. This is more than a diagram or proposed component.

**Not demonstrated:** a general human-sentence compiler, the canonical Sentence Code artifact, typed semantic intent or operation identity across components, a multi-step operation graph, user approval/consent semantics, post-execution semantic verification, or a verified effect on the external world. The only available operations are the bounded `web_fetch`, bounded arithmetic `python_exec`, and read-only `beliefs_query` paths; this arithmetic case does not generalize to arbitrary machine control.

The arithmetic registry's internal AST allowlist is a **capability-level input validation boundary**. It is not a separate approval authority, nor is it equivalent to a general operation policy. The route invokes the selected tool immediately; no independent approval step appears in this inspected path. Because the current tools are narrow, that fact alone is not a defect verdict.

## Development conclusion

The next synthesis milestone should not be described as "add code execution". NEX already has a bounded example of sentence-to-tool translation. The research question is how to generalize the *inspectable contract* without losing the distinctions between:

- original user sentence;
- interpreted intent;
- typed operation representation;
- capability selection and input validation;
- approval authority (where the operation warrants it);
- execution result;
- independent verification and resulting state change.

The current arithmetic path collapses several of those into a regex-selected tool name, string-valued kwargs, and a success/result object. This is a useful seed example, not the missing canonical Sentence Code and not permission to invent a replacement schema.

**Status:** Phase 0 test/research only; exact-head CI pending. Sentence-to-machine progress remains 20% (1 of 5) until the canonical owner artifact, full traceable operation contract, authority path, execution verification and end-to-end criterion are established.


## Ambiguous natural-language surface — single-digit date-shaped expression

The actual source pattern is narrower than the initial hypothesis. `_MATH_PATTERNS` contains the alternative `what is \\d\\b`, which matches one digit followed immediately by a word boundary. Thus `what is 29/11/2026?` is **not** selected as `python_exec`: the first digit is followed by another digit, so the required word boundary is absent. The first characterization expected that multi-digit form to match and failed; that was a test-author inference error, not a production failure.

The single-digit form `what is 2/11/2026?` does match. `_MATH_PREFIX` strips "what is"; `_MATH_CHARS` permits slash; the expression passes the restricted AST parser; and the real registry interprets it as `print(2/11/2026)`, i.e. sequential division.

The corrected characterization in `tests/test_chat_sentence_arithmetic_operation_characterization.py::test_date_shaped_question_is_currently_accepted_as_arithmetic` pins this exact boundary through the real ToolCaller and ToolRegistry.

**Design lesson:** lexical patterns can create inconsistent semantic coverage at digit-count boundaries. The AST allowlist protects the execution language after selection; it does not identify whether a slash-delimited string is a date or arithmetic. A future general sentence-to-operation contract will need a distinct semantic intent/type boundary and a conservative ambiguity policy, separate from capability-level expression safety. No date recognition, routing change or confirmation prompt is introduced in Phase 0.


## Capability execution versus delivery gate — paired route evidence

The arithmetic path has two different route outcomes depending on register/evidence context. PR #459's independent route characterization, tests/test_gui.py::test_successful_tool_result_does_not_satisfy_technical_chat_gap_gate, runs `calculate 17 * 23` in Technical register with no retrieved beliefs. It proves:

- the real ToolRegistry.execute("python_exec") runs once and returns `391`;
- the result is appended to belief_text, but it contains no `- [Tier` marker;
- the later chat gap gate returns `That doesn't reach my graph right now.`;
- the JSON response reports `tool_used: null`, and no VoiceClient request is made.

Exact-head workflow `46186063413` on `db4a22d0078844992829613dbb9a4a90eb4a51e9` passed: 3,078 passed, 7 skipped, 86 subtests; sandbox and baseline passed.

The new #500 positive control, by contrast, omits the register; the current route defaults to Philosophical, which is exempt from the gap gate. The arithmetic operation's result is then inserted into the prompt and the VoiceClient is called.

**Combined interpretation:** the sentence-to-capability operation can execute independently of whether the chat route later delivers its result. The gate runs after capability execution and evaluates the rendered belief-context string, not a typed "successful tool evidence" field. A successful pure operation can therefore be carried into the prompt on the default Philosophical path, yet suppressed from the response on an explicit Technical path with insufficient graph matches. The original capability execution is still observable in the registry during the latter case, even though the HTTP response returns tool_used=null.

This is a demonstrated execution/delivery split under controlled tests. Whether a successful capability result should count as sufficient evidence for the response gate is a policy decision; no fix is selected. Do not silently increase the belief count, weaken the gate, re-run the operation or add a generic trust rule. An approved design would need to distinguish actual graph beliefs from validated capability results as different evidence classes, with their own provenance and trust semantics.


## Execution can precede delivery and durable chat attribution

The current chat route executes a selected capability before applying the graph-gap gate. PR #459's isolated route test, `tests/test_gui.py::test_successful_tool_result_does_not_satisfy_technical_chat_gap_gate`, exercises a Technical-register arithmetic request with no matching beliefs:

- `ToolRegistry.execute("python_exec")` runs once and successfully returns `391` for `17 * 23`.
- The formatted result is appended to `belief_text`, but it contains no `- [Tier` marker; the later gate refuses the response before the VoiceClient is called.
- The early refusal path persists the assistant refusal with `tool_used=NULL` and returns JSON with `tool_used: null`, despite the successful registry execution.

Exact-head workflow `46186063413` on `db4a22d0078844992829613dbb9a4a90eb4a51e9` passed: 3,078 passed, 7 skipped, 86 subtests; the disposable sandbox and baseline passed.

The source explains the attribution loss on this early path. The normal end-of-turn storage path assigns `messages.tool_used` from a successful `tool_result`, but the earlier gap-refusal branch explicitly inserts `tool_used=None` and returns before that normal storage path. `ToolRegistry.execute()` emits an `errors.record(..., level="INFO")` message containing a truncated argument, not the result/success contract; `errors.py::_to_disk()` accepts only WARNING/ERROR/CRITICAL, so INFO is not part of the rotating durable log. The optional influence trace could record a tool execution when enabled, but `NEX5_TRACE_OVERLAY` is default-off. Do not claim there is absolutely no trace in every environment; under the inspected default path, the route's conversation record does not identify the successful tool attempt.

**Combined interpretation:** NEX can translate and execute a narrow arithmetic sentence, but execution, delivery and durable attribution are separate boundaries. The default Philosophical route can carry the result to the model prompt because it bypasses the gap gate; an explicit Technical route can execute the same kind of pure operation and then suppress its delivery and ordinary chat-level tool attribution. This is a route/evidence policy mismatch candidate, not a selected defect: whether a successful capability result should satisfy the response grounding condition remains a founder-level contract question. Do not weaken the graph gate, inflate belief counts, replay operations or create a second execution ledger based on this observation.


## Production construction reachability

The ToolCaller/Registry path is wired by the normal server builder, not only by the isolated test fixtures. `gui.server.main()` calls `build_state()` with no override. `build_state()` defaults `with_tools=True`; when enabled it constructs `ToolRegistry(beliefs_reader=...)` and `ToolCaller(tool_registry)`, then passes both onto the returned `AppState`. `api_chat()` checks that both are present and then performs `should_use_tool()` → `build_tool_kwargs()` → `ToolRegistry.execute()` before the graph-gap gate. This establishes source reachability through the default server construction path. Whether the live host is currently running this revision and whether the code path is activated in a measured live process remain UNKNOWN.
