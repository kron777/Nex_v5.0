# NEX sentence-to-operation boundary refresh — 29 November 2026

**NEX source snapshot:** `main` at `b0b1171dce7757daa20ce1f417de2530b789b6cc`  
**Separate Sentience source:** `kron777/Sentience_5.5` at `1767acf1fdb321d046261eb3c3059084c85fc0c8`  
**Scope:** read-only source trace and documentation. No runtime, host, database, feature flag, cognitive policy or execution authority changed.

## 1. Current NEX sentence-to-tool edge

The current NEX source path is:

```text
POST /api/chat
  -> ordered faculty/context assembly
  -> ToolCaller.should_use_tool(raw_user_prompt)
  -> ToolCaller.build_tool_kwargs(raw_user_prompt, tool_name)
  -> ToolRegistry.execute(tool_name, **kwargs)
  -> ToolResult
  -> ToolCaller.build_tool_prompt(...)
  -> appended response context
  -> VoiceClient / model response
```

Current source anchors:

- `gui/server.py` (around lines 1913–1938): invokes `should_use_tool(prompt)`, passes that same raw prompt to `build_tool_kwargs`, executes through the registry, and appends a successful result to `belief_text`.
- `theory_x/stage_capability/tool_caller.py`: `should_use_tool(self, query)` takes one string argument and returns a tool-name string or `None`; `build_tool_kwargs` creates a small tool-specific keyword dictionary.
- `theory_x/stage_capability/tools.py`: the registry exposes three bounded tools. `ToolResult` is a dataclass carrying `tool_name`, `input`, `output`, `success` and `error`. It is a result record, not a request/operation schema.

### Historical correction

An earlier paragraph in `research/SENTENCE_TO_TOOL_WIRE_TRACE_2026-11-28.md` describes an older call as `should_use_tool(prompt, [])`. That is not the current interface. At this snapshot, both the ToolCaller definition and GUI call site use a single raw-prompt argument. Do not carry the old “empty belief list” observation forward as a current defect. The present selector does not accept belief context by design of its current signature; `beliefs_query` performs its own bounded retrieval in the registry.

The selector runs after other context/faculty blocks have been assembled, but it does not receive those blocks or the assembled `belief_text`: it receives the original `prompt`. The cognitive interpretation path and the capability selection path therefore remain separate and converge later in the response context. This is a verified boundary, not automatically a defect.

## 2. What the NEX edge does and does not represent

The arithmetic route extracts a numeric expression from a recognised sentence prefix and interprets an AST allowlist in-process. It is not arbitrary Python execution. The other tools perform bounded belief retrieval and allowlisted HTTP retrieval.

The current request path has no general typed operation object. Selection is represented by a tool-name string plus a plain kwargs dictionary. The result dataclass describes the tool result, not the requested operation. The inspected interface has no stable operation ID, operation schema/version, explicit preconditions, side-effect classification, idempotency contract, independent approval record or post-action verification record.

The route-level test `tests/test_gui.py::test_chat_calculation_uses_safe_tool_wire` checks a real Flask chat request using `calculate 15 * 37`, asserts the selected tool is `python_exec`, and checks that `Result: 555` reaches the captured voice request. This verifies the narrow sentence → bounded calculation → response-context edge. It does not verify Mind Aspect interpretation entering the operation, general sentence compilation, physical execution or external-state verification.

## 3. Separate Sentience 5.5 comparison — no substitution

The separate `kron777/Sentience_5.5` repository remains a distinct codebase. A current-tree inventory and source re-read covered `Voice_Interaction_Node.py`, `Cognitive_Reasoning_Node.py`, `Action_Execution_Node.py`, `Cognitive_Control_Node.py`, `Integration_Node.py`, `Control_Node.py` and `Orchestrator.py`.

The inspected pieces are not one verified sentence-to-execution pipeline:

- `Voice_Interaction_Node.submit_command()` queues a raw string; `_generate_response()` places it into a conversational LLM prompt and returns language. This path does not emit a typed machine operation.
- `Cognitive_Reasoning_Node` has an instructions placeholder and a directive callback. The instruction placeholder writes a `directive` entry into `latest_states`; the inspected `_async_perform_reasoning()` reads sensory, attention, emotion, motivation, value-drift and world-model state, but not that `directive` entry or a raw sentence. It returns a tuple of decision type, action, rationale, confidence and factors.
- Its `perform_reasoning()` schedules the coroutine with `asyncio.run_coroutine_threadsafe()` and discards the returned Future. In the inspected file, `current_decision` is initialized but not subsequently assigned, the reasoning-log table is created but no write call is present, and the ROS publisher is assigned but no publish call is present. This is a source-level dropped-output concern in this separate prototype; no claim is made about a live deployment.
- `Action_Execution_Node.execute_action()` accepts a generic dictionary and performs simple rule/LLM-advice checks. Its `_perform_action()` returns a random simulated boolean; it is explicitly a placeholder, not actuator execution.
- `Cognitive_Control_Node.evaluate()` is a separate dictionary-in/boolean-out sketch. The inspected code does not connect it to `Action_Execution_Node`.
- `Integration_Node` accepts HTTP posts for generic component outputs and composes a versioned frame with a `final_action` field. Its inspected inputs do not call the Cognitive Reasoning node or the Action Execution node.
- The root `Orchestrator.py` shown at this source snapshot uses the older `ReasoningNode` and `ConversationalIntelligenceNode` for normal chat, not the above CognitiveReasoning/ActionExecution pair.

The repository's current test directory contains the six doctrine-check suites and credential-harvesting test; there is no dedicated end-to-end test named for these reasoning/action components. Do not treat separate class existence, an action dictionary, an “approved” boolean or a logged “executed” label as proof of a connected execution chain.

These components may be useful as historical design material, but they are not a verified NEX Sentence Code representation or a runtime bridge to transplant. The terms **Sentence Code** and **Sentience Code** remain distinct until the user's intended artifact is positively identified.

## 4. Current interpretation-to-operation boundary

The thirteen NEX chat-faculty blocks are source-traced into prompt assembly. They can contribute interpretive stance, context, affective continuity or retrieved material. The ToolCaller independently receives the raw user sentence. No inspected shared typed operation representation connects those faculty outputs to the tool registry.

This is the first clearly located interface boundary for the stated synthesis goal:

```text
human sentence
   | 
   +--> Mind Aspect / faculty interpretation --> response context
   |
   +--> raw-sentence capability selector --> bounded ToolRegistry
```

The boundary must not be “fixed” by making a Mind Aspect, Tibetan map position, faculty salience or workspace winner an action-approval authority. Interpretation may eventually help form or explain an operation proposal; capability validation, approval authority, execution and independent verification must remain distinct interfaces.

## 5. Sentence Code locator status

The user has confirmed that an existing Sentence Code representation should be reused. This refresh still has not positively located its canonical NEX source path, schema/type, producer and consumer. The current NEX tree path inventory has no file named `sentence_code`, `SentenceCode` or a sentence compiler, but path names and incomplete GitHub code-search results cannot prove the representation is absent. Its status remains **NOT YET LOCATED**, not **does not exist**.

Do not replace it with the RDO objective schema, RDO Recursive Extrapolator, historical Sentience translation map, Sentience 5.5 action dictionaries, or the NEX ToolResult dataclass. They solve different problems.

## 6. Next bounded research sequence

1. Continue tracing source references and consumers for the user-confirmed Sentence Code, including less-obvious names and prior design documents. Preserve UNKNOWN if the canonical artifact cannot be established.
2. Map the thirteen faculty outputs individually to their real fields and call sites, distinguishing prompt inclusion, capability selection, validation and authority.
3. Compare the positively identified Sentence Code contract against the current ToolCaller/ToolRegistry interface only after the artifact is located.
4. Identify the first required translation seam and its intended owner. Test that seam with an isolated fixture and a negative control before proposing a wire.
5. Do not add an operation schema, join the RDO development path, connect Sentience 5.5 prototypes, or broaden execution without the source contract and governance authority.

**Disposition:** source study only. No runtime change; no tests run as part of this documentation pass; no CI result claimed; no host/runtime behaviour inferred. Preserve frozen S-01–S-25/M1.8, Master Roadmap and Phase 0/Gate 0 boundaries.


## Additional sentence path — ProblemMemory lexical retrieval

The GUI chat route separately calls `state.problem_memory.find_matching(prompt)`. The implementation in `theory_x/stage7_sustained/problem_memory.py` strips stopwords and punctuation and matches open problems with at least two content-word overlaps between the raw query and the problem title plus description. `list_open()` returns most-recently-touched first; `find_matching()` preserves that order, and the route injects only `matching[0]` through `format_for_prompt()` (title, description, plan and observations). It does not rank by overlap score.

The module tests cover the threshold, empty/single-word queries, closed-problem exclusion and punctuation. The inspected `tests/test_gui.py` has no route-specific ProblemMemory injection test. This is a source-traced retrieval/context path, not a general semantic parser and not a typed operation representation.

ToolCaller independently receives the original raw prompt for both tool selection and argument construction. It does not receive the ProblemMemory match, formatted problem block, faculty outputs or assembled `belief_text`. ProblemMemory, Mind Aspects and ToolCaller are distinct paths that converge in response context. None is a verified common Sentence Code.

The canonical Sentence Code remains NOT LOCATED in the bounded repository/document/issue search. Do not reconstruct it or promote ProblemMemory, ThoughtPacket, faculty blocks or the descriptive Mind Map into a substitute.


## ProblemMemory consumer census — wider than the chat matcher

ProblemMemory is a persistent open-problem ledger constructed in `run.py`, not a single-purpose chat parser. Its distinct current source paths are:

1. GUI chat: raw prompt → `find_matching()` → first recency-ordered qualifying problem → `format_for_prompt()` → `belief_text`.
2. Throw-Net: topic → `TimeFetch.run()` → `fetch_from_problems()` → `find_matching()` → `source="gap"` candidate → RefinementEngine → `ThoughtPacket` → CoherenceGate. This is candidate-belief admission, not command execution.
3. VoiceEngine: its own TimeFetch calls `run(query)`, so ProblemMemory can contribute to its candidate pool.
4. Fountain: `select_for_injection()` can place a self-posed problem into the internal Fountain prompt; the later `observe()` writeback records a generated observation under `source="problem_injection"` when that output was not produced by another fallback.
5. CounterfactualNode: it receives a TimeFetch object that holds ProblemMemory, but the inspected `_process_one()` calls only `fetch_from_beliefs()`; it does not currently exercise `fetch_from_problems()` on that path.

The `ThoughtPacket` in Throw-Net/CounterfactualNode is a typed candidate belief with content, source node, confidence, branch and metadata. It is not a typed operation for an external capability. The ProblemMemory ledger, Mind Aspect prompt blocks, SelfMindView state summary and ToolCaller are separate systems; their outputs do not form a verified common operation object.

This reinforces the current boundary: human sentence → several retrieval/interpretation/context paths; raw sentence → separate narrow ToolCaller path; no located shared Sentence Code join. Do not create one.
