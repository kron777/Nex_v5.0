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


## Adjacent typed-sentence precedent — commitments are NEX-authored claims, not user command compilation

A second in-repository sentence-to-typed-record path exists in `theory_x/stage_world/commitments.py`, but it is directionally different from the arithmetic ToolCaller:

- `SelfPredictionLoop.tick()` calls `commitments.scan()` only when `commitments.enabled()` (`NEX5_COMMITMENTS=1`). `run.py` starts SelfPredictionLoop when `NEX5_SELF_PRED=1`; the tracked `nex_keepalive.sh` launch sets both flags and also sets `NEX5_RECONCILER=1` and `NEX5_COMMITMENT_VALENCE=1`.
- `commitments.scan()` reads new `fountain_events` and conversation `messages`. It passes Fountain thoughts with role `nex` into `parse()`; it passes chat rows into the same iterator but only parses role `nex`. User/admin rows are checked only for the narrow counterparty-release patterns.
- `parse()` recognises a limited family of unhedged NEX-authored "I will / I'll / I am going to / I commit to / I promise to ..." phrases. It requires an explicit deadline pattern to create kind `commitment`; without one or with a hedge it creates an intention. It derives a typed discharge kind (`think`, `speak`, or `uncheckable`), topic tokens, counterparty and deadline.
- `_record()` freezes the claim, discharge, deadline, counterparty, cost band and provenance basis into a commitments row. The expectation reconciler later verifies it against positive evidence: a related Fountain thought or a NEX reply in an operator session within the deadline window. No opportunity or uncheckable discharge remains unresolved, not breached.
- Commitments have a strong isolation rule: they do not write to the belief graph; `expectations._learn()` returns zero for producer `commitments`. Their optional valence is gated by `NEX5_COMMITMENT_VALENCE`; it writes event_valence/affect_nudges, not belief confidence.

The tracked launcher includes `NEX5_SELF_PRED=1`, `NEX5_COMMITMENTS=1`, `NEX5_RECONCILER=1` and `NEX5_COMMITMENT_VALENCE=1`. This is launcher-armed/source-reachable evidence, not proof those exact values are active on the live host.

### New author-role characterization

The added `tests/test_commitments.py::TestProducer.test_only_nex_authored_utterances_create_commitment_rows` sends the identical sentence — "I will reflect on the threshold problem by tomorrow." — first as an admin/user message and then as a NEX message. The real `commitments.scan()` ignores it as a user obligation (zero rows), then creates one typed commitment when the same words are authored by NEX. This establishes the source-direction boundary through the real scanner and temporary DB, not just the parser helper.

### Comparison with arithmetic ToolCaller

These are two distinct precedents:

| Property | Arithmetic ToolCaller | Commitments parser |
|---|---|---|
| Source sentence | User input | NEX-authored output |
| Entry | `POST /api/chat` | New Fountain events / NEX chat messages |
| Selection | Regex for explicit arithmetic wording | Regex for NEX intention/commitment wording |
| Typed representation | String-valued `{"code": ...}` kwargs | Frozen commitment/intention row with discharge/deadline/basis |
| Validation | Numeric AST allowlist | Hedge, explicit deadline, discharge and counterparty rules |
| Authority | Capability selection; no separate approval gate on this path | NEX's own stated obligation; counterparty/self release rules |
| Execution/effect | Pure arithmetic or fetch/query tool runs | No external operation is executed; a future claim is verified |
| Verification | Tool success/result only | Independent later evidence window and reconciler verdict |

The commitments faculty is therefore a precedent for **NEX-authored sentence → typed claim → independent verification**, not a general human-sentence-to-machine-operation compiler. The arithmetic adapter is a precedent for **user sentence → bounded capability argument → execution/result**, not a general typed claim system. Their contracts should not be conflated or merged by name.

**Synthesis implication:** the missing bridge is not simply "parse a sentence." NEX already has two different specialized transformations with opposite direction and different terminal semantics. A future founder-approved general interface would have to preserve actor/source identity, distinguish claim from command, keep capability validation separate from approval, and record execution separately from later outcome verification. No common schema or replacement Sentence Code is proposed. Canonical Sentence Code remains NOT LOCATED.


## Commitment verdict downstream — typed verification does not guarantee later interpretive influence

The commitments precedent has a second, distinct boundary after typed record creation. PR #491's `tests/test_commitment_outcome_consumers_characterization.py` exercises the real commitment scanner, expectations reconciler, AffectState background tick, actual `/api/chat` route and real `FountainGenerator._build_prompt()` on isolated databases, with only the model stubbed.

It establishes:
- A breached NEX-authored commitment creates an admitted negative `event_valence` row and an `affect_nudges` row.
- `AffectState` does not apply the nudge while `NEX5_EXPECT_MOOD` is unset. The tracked `nex_keepalive.sh` launcher sets `NEX5_COMMITMENT_VALENCE=1`, but does not set `NEX5_EXPECT_MOOD=1`; the affect consumer remains off under the explicit tracked launcher environment. The separate `NEX5_MOOD=1` launcher flag is not the same variable.
- The next actual chat model request and the next actual Fountain prompt contain neither the commitment statement nor verdict text.
- Positive control: a confirmed owned-belief expectation does raise its basis belief's confidence, and the real chat route renders the revised belief first. The harness therefore detects downstream influence when a consumer/learning path exists.

Exact-head workflow `46299607541` on PR #491's report head `1085dfbc7412ad86f6de3c9084f81cb396e98953` passed: **3,091 passed, 7 skipped, 5 xfailed, 86 subtests passed**; sandbox and baseline passed. The H3 code characterization itself is in `tests/test_commitment_outcome_consumers_characterization.py` on that PR branch; this is independent evidence used to qualify the commitments comparison, not a new test in this PR.

**Disposition:** the commitments path has a typed, frozen claim and an independent evidence/reconciliation step, but its verdict does not automatically become a future belief or prompt input. The result is stored as a substrate affect signal; the tracked launcher does not enable the consumer that would apply it. Live host environment, actual runtime activation and behavioural effects remain UNKNOWN. Do not turn this into a claim that commitment verification is absent, nor a claim that its outcome influences subsequent cognition. Preserve the stages: claim parsing → frozen typed record → evidence adjudication → valence/nudge recording → optional affect consumption → later prompt influence. No Phase 1 learning or mood change is selected.


## Commitment evidence semantics — topic overlap versus discharge (29 November 2026)

A further Phase 0 test, `tests/test_commitments.py::TestSemanticEvidenceLimits.test_topic_overlap_can_mark_explicit_denial_as_think_discharge`, follows the actual `commitments.evidence()` selector for a `think` commitment:

1. Create the real commitment “I will reflect on the threshold problem by tomorrow.” and run the real scanner.
2. Add a later Fountain thought: “I did not reflect on the threshold problem; I left it untouched.”
3. Call the real commitment evidence extractor over the actual temporary conversations/dynamic stores.

The extractor reports `discrepancy=0.0`, `discharged=True`, `kind="think"`. Source explains why: it reads every Fountain thought in the commitment's time window, extracts topic tokens from the frozen discharge, and treats any one thought with at least `min(2, len(topic))` overlapping tokens as discharge. It does not check negation, intent, semantic completion or an independently observed outcome.

**Disposition:** source/test demonstrates that the current `think` evidence contract is topic-overlap-based. The explicit-denial fixture shows why topic presence and semantic fulfilment are not equivalent in all readings. It is not yet a defect verdict: the owner-defined meaning of “reflect on” may intentionally accept a topic-bearing thought, and the correct evidence policy has not been established. Do not add an LLM judge, negation filter, new threshold or policy change in Phase 0. The decision is whether topic contact is the intended terminal evidence for `think`, or whether the contract requires a stronger observable. Keep `speak` separate: it uses a NEX reply in an admin session with the same topic-overlap criterion, which does not establish that a counterparty received or acted on it.

Exact-head CI for this additional characterization is pending on the new PR #500 head; the test is not yet counted as green. The previously verified PR #500 head before this test passed workflow `46303253791`: 3,094 passed, 7 skipped, 5 xfailed, 86 subtests; sandbox and baseline passed.

### Exact limit of the newest test
The new test calls the real `commitments.evidence()` extractor and asserts its `(discrepancy=0.0, discharged=True)` result; it does **not** invoke the whole expectations reconciler for that specific denial fixture. Source then shows the commitment's frozen `tolerance_basis` is `deadline`, and `expectations.adjudicate()` treats `deadline` as a label basis: zero discrepancy maps to `confirmed`. So the test verifies the lexical evidence result, while the downstream confirmed-state mapping is source-traced, not yet asserted end-to-end by this new test.

## Exact-head test fixture correction — SQLite row factory (29 November 2026)

The first exact-head PR #503 run `46305040624` reported **1 failed, 3,094 passed, 7 skipped, 5 xfailed, 86 subtests**. The failure was in the new direct `commitments.evidence()` probe: it opened `connect(self.conv)` with the default tuple row factory, then the production extractor indexed commitment fields by string key. The real `expectations.reconcile()` caller sets `cx.row_factory = Row` before calling the extractor.

The test fixture is corrected to import/use the already available `Row` contract before invoking the extractor. This is a test-harness correction, not a production failure or a change to the evidence rule. The corrected head requires a fresh exact-head full-suite run; no pass is claimed yet.