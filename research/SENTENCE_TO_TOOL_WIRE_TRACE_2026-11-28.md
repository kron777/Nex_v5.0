# NEX sentence-to-tool wire trace — 2026-11-28

**Scope:** Stage B ToolCaller → ToolRegistry → arithmetic operation → response-context injection.  
**Repository:** `kron777/Nex_v5.0`  
**Method:** source trace plus isolated tests; no live service or database access.

**Historical status note (28 November snapshot):** this wire trace originated at main snapshot `5ba30077`, before PR #369 merged. The legacy query-to-code fallback/subprocess path described in the historical defect section was removed by PR #369. PR #369 merged as `194c75c313e695b60f61d1f02b16f99434e2847d` on 28 November 2026. Its exact head `f9bd490eebab6c82f1a3704f7527291ff5489869` passed full-suite workflow `46119302748` (run #2294). Current main `b0b1171dce7757daa20ce1f417de2530b789b6cc` contains the bounded AST interpreter. Earlier snapshot statements below remain historical defect context, not descriptions of current behavior.

## 0. Governing objective and architectural boundary

The target pathway remains: human sentence intake → cognitive interpretation through the existing Mind Aspects → the existing Sentence Code representation → Recursive Extrapolator → executable interfaces → verified result.

The Mind Aspects contribute cognitive interpretation. The Tibetan mind map is a model of those aspects, not an action-control authority: an aspect must not gate, score, block or veto an action merely because of its place in that map.

This increment does not recreate, replace or claim to wire the Sentence Code or Mind Aspects. It hardens one legacy arithmetic tool interface downstream of sentence intake. It is supporting work on an existing execution edge, not evidence that the complete governing pathway is operational.

## 1. Existing wire

The current inspected path in `gui/server.py` is:

```text
/api/chat human sentence
  -> AppState.tool_caller.should_use_tool(prompt)
  -> ToolCaller.build_tool_kwargs(prompt, tool_name)
  -> AppState.tool_registry.execute(tool_name, **kwargs)
  -> ToolResult
  -> ToolCaller.build_tool_prompt(prompt, result)
  -> appended to belief_text / response context
  -> voice response
```

This is a real language-triggered capability route, but it remains narrow and heuristic. The selector receives the raw user prompt only; it does not receive Mind Aspect/faculty outputs or a Sentence Code object. The cognitive interpretation path and capability-selection path converge later in the final voice prompt but are not yet joined through a shared structured operation representation.



## 2. Pre-PR #369 execution-boundary defect (historical)

Before this increment:

- `ToolCaller` selected `python_exec` for calculation-like wording.
- `build_tool_kwargs()` passed the original sentence as `query` and an empty `code`.
- `ToolRegistry._python_exec()` replaced empty code with the query and passed it to `python3 -c`.
- The import blacklist was regex-based and therefore not a reliable execution sandbox; Python expressions such as dynamic imports are not stopped by a blacklist that only searches for import statements.

The sentence was therefore being treated as source code rather than being translated into a bounded operation.

## 3. Bounded correction — PR #369 (merged 28 November 2026)

PR #369 changed the arithmetic route to:

1. Selects the tool only when a recognised sentence prefix contains a numeric expression.
2. Extracts the expression using a strict character allowlist and syntax parse.
3. Passes an explicit arithmetic expression, never the natural-language sentence, to the registry.
4. Interprets a small AST allowlist in-process; it does not call `exec`, `eval`, `compile`, or a subprocess.
5. Allows numeric constants, bounded arithmetic, unary signs, a small allowlist of `math` constants/functions at the registry boundary, and `print(expression)`.
6. Rejects imports other than `math`, attribute traversal, file access, dynamic imports, assignments, loops, oversized expressions and excessive exponents.
7. Rejects query-only invocation instead of silently treating the query as code.
8. The sentence-level extractor is deliberately narrower than the registry: it accepts numeric operators only, not `math.*` function/constant names. Its input is capped at 990 characters and 61 AST nodes before the registry's 1,000-character/64-node limits are reached.

The output still follows the existing ToolResult → response-context path. No new node or execution authority was introduced.

## 4. PR #369 test coverage and exact-head validation

- Safe arithmetic returns the expected numeric result.
- `math.pi` and bounded `math.sqrt` work at the registry boundary.
- OS/sys imports, dynamic imports, file access, assignments, loops and excessive exponents are rejected.
- Query-only input is rejected by the registry.
- A natural-language calculation sentence is traced through ToolCaller, ToolRegistry and response-context formatting, then through the Flask `/api/chat` route into the captured voice request prompt.
- A sentence containing a dynamic-import payload is not selected as a calculation operation.
- Oversized expressions are rejected before AST parsing, parser recursion failures become non-selection, and the sentence-level AST node budget is enforced.

Exact rebased PR head `f9bd490eebab6c82f1a3704f7527291ff5489869` passed full-suite workflow `46119302748` (run #2294). This validates the bounded arithmetic implementation and tests at the merged PR head; it does not establish model-level behavioural benefit or wider Sentence Code integration.



## 5. Adjacent RDO path — related, but not yet connected

NEX also contains a more structured objective-intake path:

- rdo/OBJECTIVE_INTAKE.md defines provider-neutral rdo.objective.v1 input.
- The contract preserves the original human request, submitted intent, scope, constraints, exclusions, assumptions, acceptance criteria, proposed seed obligations and typed relationships.
- The deterministic RDO validates the input and reuses its existing expansion, reconciliation, graph and planning pipeline.
- The intake is explicitly advisory: it does not accept reconciliation outcomes, approval flags, executable commands or deployment instructions.
- The Stage-7 path is a separate, reviewed development handoff; it is not a general runtime action executor.

This is a promising objective-level intermediate representation, but it is not the user's Sentence Code and not yet a free-form sentence-to-machine-operation compiler. The inspected gui/server.py chat route has no rdo, rdo_adapters or objective_intake call. The chat-to-RDO wire is therefore absent in the inspected source.

The RDO's Recursive Extrapolator is also specifically a development-network expander: it consumes already-structured seed obligations, applies generic engineering decomposition rules, reconciles them against repository mechanisms, and produces a bounded obligation graph and work packages. It does not parse a free-form human sentence, produce executable runtime instructions, or execute the generated work. Stage-7 hands reviewed development packages to an external execution agent and verifies the resulting source/tests separately. This is valuable downstream machinery for developing NEX, but it must not be mistaken for the runtime Sentence Code pathway.

Do not connect it blindly: RDO objective obligations describe development work, while runtime tool operations describe actions NEX may perform in response to a user. Their authority, validation and execution contracts differ. Reuse may be possible at the representation/provenance layer, but that requires a deliberate mapping.

## 6. Limits and next wire

This is a narrow safety and dataflow correction, not completion of the human-sentence-to-machine-code objective. It covers simple arithmetic only. The next step is to locate and trace the user's already-existing Sentence Code representation, then follow its producer, schema/version, consumer and relation to the Recursive Extrapolator. Compare its actual contract with the capability interface only after the existing artifact is pinned. Do not design a replacement or assume the RDO development extrapolator is the runtime extrapolator. Provenance, preconditions, capability validation, approval where required, execution and post-execution verification remain distinct concerns.

## 7. Sentience 5.5 comparison — useful sketch, not a working execution bridge

The inspected Sentience 5.5 source provides three relevant but separate pieces:

- Voice_Interaction_Node.submit_command() queues a raw string; _generate_response() places it in a simple LLM prompt. No structured Sentence Code or machine-operation representation is produced in this path.
- Action_Execution_Node.execute_action() accepts a pre-structured dictionary and performs simple rule checks plus optional LLM advice. Its _perform_action() is explicitly a placeholder that returns a random simulated success value. When its local LLM is unavailable, the advisory fallback reports is_safe=True; that fallback must not be copied into a real execution authority.
- Interaction_Interface_Node receives a control dictionary and maps a few action labels to canned response strings such as task_execution_started. It emits a versioned interaction frame, but does not itself perform the requested task.

These are valuable architectural sketches of voice intake, structured action envelopes, safety review and interaction feedback. They are not an integrated human-sentence-to-machine-execution pipeline. The present NEX arithmetic route is more concrete at its narrow terminal sink, but is not a general operation compiler. Neither source justifies claiming the full target is already operational.

## 8. Governance

No cognitive node, prompt policy, salience threshold, database schema, feature flag, frozen S-01–S-25 register, M1.8 content, or M0/M1 gate order was changed. The change narrows the existing arithmetic tool boundary and adds isolated tests only.


## 9. Current-main follow-up — actual chat execution edge (29 November 2026)

The earlier sections above preserve the historical PR #369 candidate review. The source snapshot for this follow-up was `85388b87f671f384c8afeafdad2f726efeea9ebb`; PR #465 later advanced main to `5d25453457308255ad17c003df0c4ffbe56b7d52` with a test-only change. The previously described bounded arithmetic correction remains present in the current files inspected below.

### Current source path

```text
POST /api/chat
  -> ToolCaller.should_use_tool(prompt)
  -> ToolCaller.build_tool_kwargs(prompt, tool_name)
  -> ToolRegistry.execute(tool_name, **kwargs)
  -> ToolResult
  -> ToolCaller.build_tool_prompt(prompt, result)
  -> append to belief_text
  -> voice prompt / model response
```

`create_default_state(with_tools=True)` is the default and constructs the registry/caller. The chat route invokes the selected tool automatically when a heuristic matches; it does not ask for separate approval. The route is also included in the Flask `_PUBLIC_MUTATIONS` allowlist, so it is not protected by the application admin-session gate. Current tools remain bounded to arithmetic interpretation, belief retrieval and allowlisted HTTP retrieval; no general state-changing capability is exposed by this registry. This does not establish network exposure of the running host. Do not attach state-changing capabilities to this public route without a separate authentication/approval/authorization boundary.

### Current implementation and tests

- `ToolCaller` recognises a narrow set of explicit numeric calculation prefixes, belief-query wording, explicit URLs and supported CoinGecko price queries.
- The arithmetic extractor checks a strict character allowlist, a 990-character cap and 61 AST-node cap. The registry evaluates a small AST allowlist in-process. It rejects query-only invocation, arbitrary imports, assignments, loops, file access, unsupported AST elements, oversized values and excessive exponents.
- `web_fetch` restricts scheme and hostname, rejects URL credentials, disables redirects, times out and caps the response read. `beliefs_query` performs a bounded retrieval.
- `tests/test_tools.py` covers selection, bounded arithmetic, injection rejection, URL/domain boundaries and registry failure cases.
- `tests/test_gui.py::test_chat_calculation_uses_safe_tool_wire` sends a calculation through `/api/chat`, asserts `tool_used == "python_exec"`, and checks the result is present in the captured voice request.

### Architectural correction to the historical interpretation

This is a genuine but narrow sentence-to-capability bridge. It does not consume the Mind Aspect outputs or a typed Sentence Code representation in the inspected call path. It does not create a general typed operation envelope, consult a separate action-approval authority, perform arbitrary state-changing execution, or independently verify an external effect. The Stage Gate is a thought/substrate coherence gate, not an execution permission gate; RDO is a separate development-work path, not the runtime chat executor. The Tibetan mind map remains descriptive and has no action-authority role.

The next step is to inspect the existing Sentence Code and Mind Aspect source directly and map their current outputs to the ToolCaller/ToolRegistry interface. Do not replace or recreate those structures, and do not broaden the executor before operation schema, provenance, preconditions, approval and verification are separately defined.

**Scope:** source review and test review only. No runtime or policy change.


The existing chat-faculty prompt path is separately mapped in `research/NEX_CHAT_FACULTY_WIRE_MAP_2026-11-28.md`. The current ToolCaller receives the raw user sentence and does not consume those faculty outputs; the two paths meet in the final voice prompt, not in a typed operation representation. This preserves the distinction between cognitive interpretation and action authority.

Current-main replay update: PR #465 replayed this test on current main at 85388b87f671f384c8afeafdad2f726efeea9ebb. Exact-head workflow 46228917398 passed 3,078 tests, 7 skipped and 86 subtests in 211.00s; sandbox and baseline checks passed. PR #465 merged as 5d25453457308255ad17c003df0c4ffbe56b7d52. This is fixture-level continuity evidence only, not live host or behavioural proof.

Concurrency follow-up: PR #466 added three deterministic test-only interleaving probes. Workflow 46229804041 passed 3,078 tests, 7 skipped, 3 xfailed and 86 subtests; sandbox probe and baseline checker passed. The three xfails reproduce Bonsai prune-after-attend, Membrane decay dropping a concurrent append, and Membrane flush dropping a concurrent append. PR #466 merged as 3dc434439de7423db639b22d547bc103353c29c5. Main follow-up commit 52b93ddddf3e06e7701d291442f4e1992c07a862 adds the fourth deterministic probe: Bonsai decay overwriting a concurrent attendance increment. The commit message records 3,078 passed, 7 skipped, 4 xfailed and 86 subtests; GitHub currently exposes no workflow run directly attached to that commit. The equivalent standalone probe in PR #467 passed exact-head workflow 46230370327 with the same counts and was closed as superseded by the integrated mainline test. No runtime synchronization or behavioural change was made.

## 10. Sentience 5.5 execution sketches — verified limitations

A direct source re-read of the relevant Sentience 5.5 files confirms that the separate pieces are not a complete execution bridge:

- `Voice_Interaction_Node.submit_command()` queues a raw string; `_generate_response()` wraps it in a basic LLM prompt and returns language. No typed operation is created in that path.
- `Action_Execution_Node.execute_action()` combines simple rule checks with optional LLM advice, but `_perform_action()` explicitly returns a random simulated result. The LLM-unavailable fallback reports `is_safe=True`; this is advisory demo logic and must not be copied as an execution permission policy.
- `Behavior_Execution_Node._compute_action()` asks an LLM for action_type/target/parameters/confidence. `_apply_action()` updates in-memory history and writes a `behavior_log` row whose notes say `executed`; the inspected method does not call an actuator or verify a physical/external effect.
- `Interaction_Interface_Node` maps action labels to canned response strings and emits a versioned frame. It acknowledges an `execute_task` label but does not perform the task.
- `System_Safety_Node` checks CPU/memory thresholds and can request shutdown; it is not a per-operation capability validator or approval service.

These sources offer useful shapes for separating voice intake, proposed action data, system health and interaction feedback. They do not establish a trusted sentence-to-operation, approval, execution and verification chain. Reuse schemas or ideas only after their actual contracts are mapped; do not import the demo fallback semantics or treat a logged "executed" row as proof of execution.


## 11. Tool-output trust and provenance boundary

A current-source inspection of `ToolResult` and `ToolCaller.build_tool_prompt()` found:

- `ToolResult` stores `tool_name`, `input`, `output`, `success` and `error`.
- `build_tool_prompt()` formats only the tool name and raw output, followed by "Answer the question using this information." It does not include the input/source URL and does not explicitly delimit the fetched output as untrusted data.
- The GUI appends this wrapper to `belief_text`, which is later inserted under `Your interior right now:` in `VoiceRequest.prompt` (the user-role message). The route passes `beliefs=None` to `VoiceClient.speak()`, so this content is not inserted through the separate system-prompt beliefs argument. The optional trace overlay records only tool name/success/error type and tool name/injection length; it does not record the input/source URL or output content. The current selector still selects from the user's raw prompt, so fetched content does not directly invoke a second tool in the same route. However, remote text is presented as internal context and can influence the model's answer; any future operation-proposal path must prevent retrieved content from becoming instructions or authority.

This is a source-derived prompt-injection/provenance risk, not an exploit reproduced. The bounded test is now merged as PR #471 (`b0b1171d`): `tests/test_tool_prompt_trust.py` constructs a successful mocked `web_fetch` result containing a known source URL and hostile-looking external text, then inspects `ToolCaller.build_tool_prompt()` for source retention and an explicit untrusted-data marker. Exact-head workflow `46231394283` passed, and post-merge full-main workflow `46232939895` passed (3,078 passed, 7 skipped, 4 xfailed, 86 subtests). The test intentionally xfails on the current wrapper because it drops the source and omits the marker. This is detection evidence, not proof of remediation or an exploit demonstration. No runtime change was made.


## 12. Current-main continuation — 29 November 2026

**Evidence snapshot:** main at fa9cf508b21c48824fbf585ec9c77606caf2b743.

### Mind Aspect and Tibetan map status

The descriptive map at mind_map/MIND_MAP.yaml contains 30 actual nodes plus four structural placeholders. The source kinds are 18 composite, 7 direct-file, 3 absent and 2 inferred. Evidence classes are 14 implemented, 5 measured, 9 static, 1 unknown and 1 inferred. Twelve nodes are marked dark (tested code exists but the live loop does not invoke it); two are blocked (absent by principled refusal). This is not evidence that all 30 are operational. The map's own constraint remains explicit: descriptive only; no node may gate, score, block or veto an action.

The current chat-faculty trace maps thirteen faculty blocks into prompt assembly. These provide interpretation/context but are not consumed by the ToolCaller in the inspected POST /api/chat path. The ToolCaller still receives the raw user prompt; the faculty blocks and the tool result meet in the final voice context, not in a shared typed operation.

### Existing Sentence Code — locator status

The user has confirmed that the Sentence Code representation already exists and must be reused. This trace has not yet pinned its canonical source path/schema, producer or consumer. This is a locator gap, not a claim of absence. The inspected source tree has no path named `sentence_code`, `SentenceCode` or sentence compiler. GitHub reports `is_code_search_indexed=false` for `Nex_v5.0`, `Sentience_5.5` and `Nex_v5.0_research`; zero-result code searches are therefore not evidence of absence.

Do not substitute similarly named artifacts:
- SENTIENCE_PROGRAM.md is a phased functional-analogue engineering programme.
- SENTIENCE_SYNTHESIS.md is a draft conceptual memo with no code change.
- theory_x/SENTIENCE_TRANSLATION_MAP.md is a historical May 2026 Sentience 5.5-to-NEX port crosswalk.
- The RDO Recursive Extrapolator expands structured development obligations; it is not the runtime sentence-to-tool executor.

A separate `kron777/Nex_v5.0_research` repository (147 entries, last pushed 9 October 2026) contains historical analysis of Fountain output and chat-response opcode patterns, not an executable compiler. Its `ACTION_PROPOSAL` examples are reflective question-form text; `COMMITMENT_SINGULAR` has two examples and is explicitly tentative (one future-tense promise, one descriptive statement about actions). These are not typed operations or proven execution requests. `rdo.objective.v1` is a typed, external/advisory development-objective intake that excludes executable commands and approval, while RDO's extrapolator expands structured engineering obligations; it is not the runtime Sentence Code path. Continue locating the user-confirmed representation by actual source references, schema and consumers. Do not recreate it or derive it from the historical opcode taxonomy.


### Stage-world commitment records are not the runtime sentence bridge

`theory_x.stage_world.commitments.parse()` recognises NEX-authored first-person future/commitment phrases (`I will`, `I'll`, `I am going to`, `I commit to`, `I promise to`). `scan()` reads Fountain `thought` rows and NEX-role chat rows, then stores `commitment` or `intention` records with a deadline, counterparty and narrow `think`/`speak`/`uncheckable` discharge classification. User-role text is not parsed into actions; an admin-user message is considered only for release of an existing commitment.

The record is later examined by the expectation reconciler against NEX's subsequent Fountain thoughts or operator-session replies. It is a self-obligation/evidence ledger, not a user command schema or executor. The module docstring says activation is dark-by-default behind `NEX5_COMMITMENTS=1`, but `scan()` itself does not check `enabled()`. No call to `scan()` was found in current `run.py` or `gui/server.py::api_chat`; the tests call it directly. The production activation path remains NOT LOCATED.

Keep this mechanism separate from the target edge: a statement that NEX will perform something is not a command already authorized for execution. The existing Sentence Code path remains to be located by its real producer, schema and consumer.

### Remote continuity-branch comparison

The remote `claude/nex-continuity-wire` branch at `aaa11df02d744c51c1521efc13eee24008d9bbed` was compared with current main. Its branch-only Phase 0 material includes the older Chat composition/route, continuity, producer-consumer, speech-queue, goal/problem and Stage 9/10 audits. The selected documents did not identify the existing Sentence Code producer, typed representation or consumer. The broad producer-consumer tranche explicitly remains partial and does not complete its full `theory_x` inventory. This check does not establish absence; it simply did not close the locator gap.

### Stage-2 Membrane flush and F-step semantics

The Stage-2 Membrane module docstring claims that flushed entries are synthesised into pattern-sensations and fed back through the A–F pipeline. The current _accumulator_loop() only logs the number of returned entries and discards the list. The inspected GUI, Fountain generator and crystallizer have no Stage-2 accumulator consumer. This is a source/documentation contract mismatch, not yet a verified defect; the docstring may be stale or the feedback wire may be missing.

step_F() ignores the return from tree.attend(), then appends to the accumulator and logs an F row. Its docstring defines the count as logged events, and the database schema has no attendance-success field. An F row is therefore not proof of successful Bonsai mutation. Whether retaining a sensation for a pruned branch is intentional remains unknown.

The shared-state ownership and remediation-option study is recorded in research/NEX_STAGE2_CONCURRENCY_REMEDIATION_STUDY_2026-11-29.md. No lock, feedback loop, event store, runtime worker or host configuration was changed.


Mind-map metadata follow-up: PR #470 merged as fa9cf508b21c48824fbf585ec9c77606caf2b743; the source-kind legend now includes inferred and its policy test passes. Current map check still reports the two doctrine references VIRTUE_SLATE.md and mental_factors_inventory_alobha_spec.txt as missing from the repository tree and p13_finitude's UNBLOCK 2026-11-21 marker as past due. These remain NOT LOCATED / UNKNOWN and not authorization; no documents were reconstructed and no flag was rearmed.


Term distinction: the user has separately referred to a “Sentience Code” in the `kron777/Sentience_5.5` repository. Its prototype Cognitive_Reasoning_Node and Action_Execution_Node are distinct from a verified NEX Sentence Code representation. The NEX translation map is dated 2026-05-09 and historically marks those two nodes out of scope. Preserve both terms until the exact existing NEX artifact is located; do not silently reinterpret “Sentence Code” as “Sentience Code”.

## 13. Historical NEX v4 and Sentience 5.5 source checks — 29 November 2026

### NEX v4.0

Snapshot: `kron777/Nex_v4.0` `main` tree `f5c4bac0ca12d1099993937926dbf4dee2ae83ea` (1,395 entries; last pushed 9 May 2026). The normal terminal route in `run.py` calls `NexKernel.process()`, which strips the injected state prefix and tries `SoulLoop.respond()`, then VoiceWrapper, then `ask_llm_free`; the result is conversational prose. `SoulLoop`'s five passes are response-oriented: `orient` categorises the query, `consult` reads NEX state, `reason` retrieves and weighs beliefs/opinions/tensions, `intend` selects a stored NEX intention to shape the reply, and `express` creates text. The `intend` result is not an action command.

The v4 REST API provides a second, distinct response path. `nex_api.py` imports `nex_response_protocol.classify_intent` and `generate`; the generator classifies the incoming query into a finite response-topic intent (identity, epistemics, ethics, challenge, etc.), then retrieves beliefs by that label and produces answer prose. `nex_response_router.py` similarly selects an answer-generation tier from query/belief/intent features. These are real human-query interpretation and response-routing mechanisms, but neither emits a typed user operation. The separate `nex_intent_guard.py` is only a regex capability/refusal helper and was not found wired into the inspected active API or terminal entrypoint.

`eunoia.py` maps query concepts to belief topics and matching beliefs, but no use was found in the inspected primary kernel/API/SoulLoop path. `nex/nexscript.py` encodes peer-to-peer belief offers/requests and is used in selected Moltbook replies, not as user-command code. `nex_intent_guard.py` is an isolated regex capability-refusal helper; no callsite was found in the inspected active entrypoints.

`AgentBrain` has a secondary `<tool_call>` JSON loop that the terminal reaches only if the kernel path raises. Its parser extracts `tool`/`args`; the dispatcher checks only that the tool name is registered before passing kwargs. The registry includes `run_command` using `subprocess.check_output(..., shell=True)` and external social-mutation tools. This is an untyped, weakly guarded historical fallback, not Sentence Code or a safe execution boundary. The standalone ReAct `Action`/`Input` loop and the deferred `task_type`/payload queue were not found to be the primary human-chat path.

### Sentience 5.5

Snapshot: `kron777/Sentience_5.5` `main` tree `1767acf1fdb321d046261eb3c3059084c85fc0c8` (127 entries; last pushed 14 November 2026). A deeper check found that `Cognitive_Reasoning_Node` stores `/user_instructions` under a `directive` placeholder but its reasoning prompt does not include the field, the scheduled result is not used, and its publisher is not called. `Cognitive_Control_Node.evaluate()` is standalone. `Action_Execution_Node._perform_action()` returns simulated random success, not hardware execution. `Behavior_Execution_Node` accepts manually supplied dictionaries and logs action records without invoking an actuator. `Interaction_Interface_Node` maps labels to canned feedback. The launch file includes reasoning/control/behaviour nodes but omits `Action_Execution_Node`.

### Consequence

The historical repositories contain useful pieces—query-to-belief translation, response intent, peer exchange, model-proposed tool calls, capability refusals and simulated action prototypes—but no verified canonical Sentence Code producer/schema/consumer chain. The owner-authored PR #369 review explicitly cautioned against saying Sentence Code was implemented in the NEX v5 tree without a concrete external or differently named source pointer: https://github.com/kron777/Nex_v5.0/pull/369#issuecomment-7235702334. Preserve the user-confirmed reuse constraint; keep the artifact NOT LOCATED in the inspected sources. Do not assemble a substitute from these fragments.

## 14. Adjacent Cent intent encoder — downstream readiness, not human sentence compilation (29 November 2026)

The owner-accessible `kron777/Cent_v1.3` repository contains `action/intent_encoder.py`, but its input contract is `encode(commitment)`: it copies an already-collapsed `commitment["choice"]` into a timestamped intent/readiness envelope. The upstream shape is `CollapseEngine.collapse(decision_space)` → `CommitmentTracker.commit(collapsed_choice)` → `IntentEncoder.encode(commitment)`. The candidate-generation module consumes internal thought-token dictionaries; no raw human sentence is parsed into this chain.

Its downstream action modules also stop before execution: `ActionScheduler` queues readiness, `ConsequenceMapper` creates synthetic expected estimates, and `EmbodimentMapper` maps intent to registered capabilities without selecting or executing actions. The README's live interaction path is a separate response-only terminal interface; it passes typed user text into an LLM response renderer and does not import or instantiate the decision/action chain. The interface shell itself handles a few literal inspection commands and otherwise labels text unhandled. The generic main loop registers no subsystems in its standalone path.

Therefore Cent's `IntentEncoder` is a useful *post-decision envelope* design reference, not a verified human-sentence parser, not a tool/capability executor, and not the existing NEX Sentence Code. Keep it as an adjacent project and do not port it into NEX.


## 15. Current-main ToolCaller route ordering — independent source recheck (29 November 2026)

**Snapshot:** `main` at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Relevant source blobs:
- `theory_x/stage_capability/tool_caller.py` — `07ef6c7f044b0c26c3e8ba78f51e5cf285890402`.
- `theory_x/stage_capability/tools.py` — `b00052d6286d23b58599bfc463ebf051b0c08668`.
- `gui/server.py` — `ecaa6982544e883a50dbf85c5de1e10f74180c67`.

### Actual source sequence

`ToolCaller.should_use_tool(query)` is a bounded lexical selector. Its current branches recognise a constrained numeric expression, a small set of belief-query phrases, an explicit URL, or supported CoinGecko symbols paired with price wording. It returns a tool-name string or `None`. It does not emit a general operation object, intent schema, precondition set, approval request or typed capability envelope.

`build_tool_kwargs(query, tool_name)` then creates one of three tool-specific dictionaries. For arithmetic it extracts only a numeric expression and wraps it in `print(...)`; the registry's AST interpreter evaluates a narrow numeric allowlist and does not execute arbitrary Python. The registry currently exposes only `web_fetch` `python_exec` and `beliefs_query`.

`ToolRegistry.execute()` dispatches the named function and returns `ToolResult(tool_name, input, output, success, error)`. This is a real narrow sentence-triggered capability path, but its result is not the missing canonical Sentence Code.

In `gui/server.py::api_chat`, tool selection and execution occur before the later chat thin-belief gate. A successful result is formatted by `ToolCaller.build_tool_prompt()` and appended to `belief_text`. The wrapper currently includes the tool name and raw output, but not `ToolResult.input`; for `web_fetch` this drops the source URL, and it adds no explicit untrusted-data framing. PR #471's passing expected-failure test and PR #474's passing route-level expected-failure test characterize this same boundary; neither repairs it.

After tool execution, the route calculates `belief_count` by counting `- [Tier` entries. A tool-result block is not such an entry. Consequently, a successful arithmetic operation can occur and still be followed by the chat gap refusal, with no voice request and `tool_used: null` in the response. Draft PR #459's exact-head test (workflow `46186063413`) characterizes that route consequence. This is a source/fixture finding, not evidence of live-host frequency.

### Architectural interpretation

Keep these contracts separate:

- **Sentence recognition:** a small heuristic over the raw prompt.
- **Capability selection:** a tool-name choice.
- **Argument construction:** a tool-specific dictionary.
- **Capability execution:** a registry call returning `ToolResult`.
- **Evidence composition:** successful tool output appended to prompt context.
- **Chat grounding:** a separate tier-labelled belief-count threshold.
- **Response delivery:** a later voice/model request, which the gap gate may prevent.

The current registry contains read-oriented fetch/retrieval and local arithmetic capabilities; this trace does not establish a mutating action executor. Do not inflate the finding into a claim of arbitrary action execution or a live security exploit. Equally, do not treat the current narrowness as a general operation-authorization architecture.

**Design consequence for the eventual Sentence Code trace:** preserve the typed operation representation and its provenance as a distinct contract between interpretation and capability validation. Keep policy/approval authority separate from both the chat grounding gate and the Mind Map. A valid tool result should only count as evidence under an explicitly defined, source-specific evidence contract; it must not be silently converted into a belief or an approval.

**Disposition:** Phase 0 source characterization only. No runtime, test, flag, schema, database, prompt policy, tool allowlist or execution authority changed. Canonical Sentence Code remains NOT LOCATED in the inspected snapshots; no replacement is proposed.


## 16. Membrane and ExecutiveControl are presentation/retrieval routes, not operation authority (29 November 2026)

**Snapshot:** `main` at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Relevant source blobs:
- `theory_x/stage4_membrane/classifier.py` — `84f68975083266ba1a3fecf5322664392711bf10`.
- `theory_x/stage4_membrane/router.py` — `40bd473b63b2722cb42a4eb99035af4e917c056c`.
- `theory_x/stage4_membrane/__init__.py` — `cbef80a1e28385596f323754f529a62db55f3c26`.
- `theory_x/executive_control.py` — `af98135e115d43ab01bdae08b2cde71b3f6eecc1`.
- `gui/server.py` — `ecaa6982544e883a50dbf85c5de1e10f74180c67`.

`MembraneClassifier.classify_query()` uses a set of self-inquiry keywords and substring matching to return only `INSIDE` or `OUTSIDE`. `QueryRouter.route()` then selects self-model/inside-belief retrieval or ordinary outside-belief retrieval. The INSIDE branch returns the fixed `philosophical` register hint; the OUTSIDE branch returns no register hint. The classifier and router do not read the Tibetan Mind Map, create a typed operation, or validate/approve an action. This is a retrieval and presentation distinction.

A bounded edge-case candidate is visible in the classifier: the keyword `you` is tested as a substring, so a word such as `youth` contains it and can classify an otherwise world-oriented query as INSIDE. This is a source-derived probe hypothesis only, not a defect classification or a claim about host frequency. The smallest useful next probe is a table-driven classifier/route characterization for boundary words and resulting retrieval/register outputs, with no runtime change.

`ExecutiveControl` is a separate heuristic register classifier with session continuity. `gui/server.py` constructs and registers it as a process-lifetime `SentienceNode`, but the inspected `api_chat` route does not call `_executive.select()`. Instead, absent an explicit request register, the route initially chooses Philosophical; the Membrane may also return a Philosophical override for INSIDE queries. The `ExecutiveControl.select()` output is therefore not the current chat route's operative default and, regardless, is a voice-register value—not an action decision.

**Architectural consequence:** preserve at least four separate concepts: self/world retrieval routing, voice-register selection, cognitive interpretation by Mind Aspects, and typed operation/capability authority. Similar language such as “Executive Control” or “Membrane” must not promote a presentation/retrieval component into an executor or approval authority. The Mind Map remains descriptive only.

**Disposition:** Phase 0 source audit. No runtime, test, flag, map, schema, database, tool allowlist or approval policy changed. The broad-substring classifier edge case remains a candidate for isolated characterization, not a verified defect. Canonical Sentence Code remains NOT LOCATED; no substitute is proposed.


## 17. Membrane classifier substring boundary — next isolated probe (29 November 2026)

**Current-main snapshot:** `52b93ddddf3e06e7701d291442f4e1992c07a862`. Source blob `theory_x/stage4_membrane/classifier.py`: `84f68975083266ba1a3fecf5322664392711bf10`. Existing test blob `tests/test_membrane.py`: `2137d27538ad6e510dca6f94abbd9e5a677c910e`.

The classifier's self-inquiry keyword set includes `you`; `classify_query` performs raw substring matching. Consequently, `youth` contains the keyword and a world-oriented query containing that word is predicted to return INSIDE. This is deterministic from the inspected implementation, but the exact query has not yet been executed against the test harness. Existing `tests/test_membrane.py` includes positive self-inquiry and world-query examples but no substring-boundary/near-collision cases.

The route consequence is larger than a classification label: INSIDE attaches a self-model snapshot, retrieves inside-filtered beliefs and returns `register_hint="philosophical"`; OUTSIDE retrieves ordinary beliefs and returns no register hint. Controlled route fakes should capture these outputs to avoid conflating classifier behaviour with database ranking.

**Next probe:** table-drive positive, negative and boundary cases (including “youth employment trends”), assert classifier side, then assert route fields with fake retriever/self-model objects. Check the intended membrane contract before classifying any mismatch as a defect. Do not change runtime code merely to make the test pass.

**Evidence status:** source-derived deterministic hypothesis + identified test-coverage gap; not test-executed, not runtime-observed, not frequency-measured. No behaviour fix or policy interpretation is authorized by this note.


## 18. Membrane intent semantics and ExecutiveControl invocation recheck (29 November 2026)

**Snapshot:** current `main` at `b0b1171dce7757daa20ce1f417de2530b789b6cc`.

### Membrane: intended distinction versus matching mechanism

`classifier.py` performs substring membership against the configured self-inquiry set, including `you`. The architecture document describes the contract as “self-inquiry queries” versus “world queries”; the classifier docstring says the same. The doctrine's smoke examples distinguish self-inquiry from OUTSIDE-route queries, but do not specify a token grammar. A world query containing `youth` is therefore a source-derived false-positive candidate. The INSIDE route's effect includes self-model snapshot composition, inside-filtered belief retrieval and a Philosophical register hint. A test must capture all of these outputs and include ambiguous/mixed examples; a simple expected-side assertion is not enough to establish intent.

### ExecutiveControl: constructed, registered, but not invoked in current chat route

Current `gui/server.py` creates `_executive = _ExecControl(...)` and registers it as a process-lifetime node. However, in `api_chat` the active default register expression selects an explicitly requested register or defaults to Philosophical. The adjacent comment (2026-05-29) says “Revert: restore the _executive.select branch below,” confirming the classifier call was intentionally disabled in that route. Later, the route may apply the Membrane's Philosophical override when the user did not choose a register. A full search of the current file finds no `_executive.select()` invocation.

This appears to conflict with the historical `theory_x/DOCTRINE.md` §5 row 3, which records Executive Control as wired and cites EC-A HUD results. The correct status is not “the node is absent”: it is present and registered, while its current chat selection path is disabled. The historical Doctrine records an earlier state and should not be treated as current runtime proof. No runtime log or host counter was inspected.

**Audit rule reinforced:** distinguish module construction, SentienceNode registration, per-request invocation, downstream output consumption and live-host behavioural evidence. These are separate evidence levels.

**Disposition:** source/documentation reconciliation only. No ExecutiveControl wiring or register policy changed. No Membrane classifier change proposed pending a controlled characterization and authoritative intent confirmation.


## 19. Cognitive-node lifecycle versus causal influence — cross-node audit (29 November 2026)

**Snapshot:** current `main` at `b0b1171dce7757daa20ce1f417de2530b789b6cc`.

The current Theory X registry (`theory_x/__init__.py`) validates the `SentienceNode` shape and stores process-lifetime nodes. It does not itself schedule lifecycle calls or route their outputs to consumers. A full call-path check in `gui/server.py` distinguishes four cases:

- **FocalSet:** constructed and registered; its `update()` is called directly in `api_chat` after belief retrieval. The selected focal IDs feed WorkingMemory, but this block does not replace the full retrieved belief set with the focal subset. This is active measurement plus an indirect context path, not demonstrated general retrieval arbitration.
- **WorkingMemory:** instantiated per session and directly updated from focal IDs. Its active contents are later appended to `belief_text` only for Conversational register and only when the belief-count gate is met. This is a real conditional prompt-consumption path, notwithstanding the nearby “log-only” label.
- **ExecutiveControl:** instantiated and registered, but no `_executive.select()` call appears in current `gui/server.py`; its output is not the active chat register selection.
- **ConversationMemory:** instantiated, but no `_conversation_memory.tick()` or `.state()` call appears in current `gui/server.py`. The route has a separate recent-dialogue mechanism; its relationship to this object remains to be reconciled.

**Pattern:** definition → instantiation → registration/scheduling → invocation → output capture → downstream consumption → decision relevance → behavioural observation → replication. These are separate evidence states. Registry membership and unit-test conformance prove neither invocation nor causal influence. Logging proves observation, not consumption. Prompt injection proves a context path, not decision authority.

**Next probe:** build a node-to-consumer matrix from actual call sites and tests, starting with these four. Determine whether ConversationMemory is unused, superseded or duplicated by comparing its data path with the route's recent-dialogue builder. Characterize WorkingMemory's exact conditional injection and resolve the “log-only” wording. Do not reactivate ExecutiveControl or change register policy without authority. Keep Mind Aspects interpretive and the Tibetan Mind Map descriptive; no cognitive component acquires operation approval or execution authority through registration.

**Evidence:** current-main source/call-graph inspection only; no live-host logs, counterfactual response tests or behavioural frequency. No tests or runtime code changed. Phase 0/Gate 0 remains in force.


## 20. Active chat faculty path — producer-to-prompt census (29 November 2026)

Current gui/server.py::api_chat contains a broad direct-call prompt assembly pipeline. Several components do not participate via the SentienceNode.tick() registry, yet their outputs are directly consumed. Source-visible paths include:

- **Membrane + WorldModel:** route query and establish initial belief_text and optional register hint.
- **Behavioural SelfModel:** tick + format + append, only for INSIDE routes.
- **WorldModel Harmonizer:** tick and append only for INSIDE routes with active paradoxes and non-empty formatted text.
- **ProblemMemory:** find a matching open problem and append formatted text when a match exists.
- **GoalManager:** get_active() is called and logged, but the goal is deliberately not injected into the chat prompt. The source comment explains this was removed after an internal fountain goal leaked into conversational voice.
- **Metacognition, NovelAssociation, SelfNarrative, AffectState, DriveEmergence, SelfMindView, SocialPresence:** direct formatter/summary calls; non-empty output is appended to belief_text.
- **WorkingMemory:** active items are appended only for Conversational register when the belief-count threshold is met.
- **Recent dialogue:** the separate _recent_dialogue() mechanism enters the convo faculty block; this does not establish that the ConversationMemory object is called.
- **Tag, operator and affect blocks:** named faculty blocks enter _assemble_chat_blocks(), subject to query/flag/selection conditions.
- **ToolCaller/ToolRegistry:** selected tool executes and its formatted result is added to belief_text before final prompt composition; execution is not action approval.

The assembled faculty blocks and belief_text are then included in voice_prompt. This proves a source-level prompt path where conditions are met, not that the model attends to or obeys every block.

### Evidence refinement

Separate **prompt-present** (non-empty content reaches model input), **model-conditioned** (controlled ablation/counterfactual changes output with other inputs held stable), **task-relevant effect** (predeclared measure improves or harms), and **replicated effect**. Prompt inclusion alone is not causal proof. Existing NEX5_CHAT_ABLATE and NEX5_CHAT_WORKSPACE mechanisms may support contribution measurement, but their test/authority/configuration status must be checked before use. Do not enable flags or run behavioural experiments in this Phase 0 audit.

**Notable negative path:** GoalManager is actively queried for observability but its output is deliberately excluded from the chat prompt. This distinguishes invocation from consumption and illustrates a deliberate boundary rather than an absent component.

**Next:** map final prompt order and guards; inspect ablation/workspace evidence and authority; trace the read-only/default-off trace overlay; reconcile ConversationMemory with separate recent-dialogue/tag paths. No runtime/tests/flags changed; source/call-path evidence only. Mind Aspects remain interpretive; Mind Map descriptive; Phase 0/Gate 0 unchanged.


## 21. Chat contribution instrumentation — test evidence boundary (29 November 2026)

Inspected NEX5_CHAT_ABLATE, NEX5_CHAT_WORKSPACE, NEX5_SELF_PRESENT and NEX5_TRACE_OVERLAY implementation plus their tests.

- Chat ablation tests prove the helper can remove named blocks, preserves exempt compassion, defaults to full concatenation and treats unknown names as no-op. They do not invoke the model or measure response change.
- Workspace/self-present tests prove local selection mechanics, carried salience momentum, eventual yielding and persistence through the assembly helper. They do not prove improved live conversational quality.
- Trace tests prove default-off behaviour, hashed text metadata, fail-safe sink handling, fixture/runtime evidence labelling, and output-identical tracing/selection metadata in controlled integration fixtures. They do not prove the overlay is enabled on a host or provide live runtime evidence.

Therefore the repository has useful instrumentation for a future approved contribution study, but no current behavioural proof that a given prompt faculty changes answer quality. Keep all flags unchanged. A future approved study must control the base prompt, intervene on one block at a time, preserve safety exemptions, predeclare scoring/counter-cases, capture outputs safely, and replicate. Phase 0/Gate 0 authority remains required before any such experiment.

No tests executed in this session; source/test inspection only. No runtime or flag changes.


## 22. Conversation continuity split — distinct stores, readers and gates (29 November 2026)

Current api_chat has multiple distinct continuity pathways:

- _recent_dialogue() reads current-session user/nex messages ordered by message id, sanitizes NEX replies, excludes the just-inserted user turn, and injects up to three pairs only when NEX5_CHAT_MEMORY=1 and the session is admin. NEX5_CHAT_ANTIECHO=1 shortens prior NEX replies to a first-sentence gist while keeping user turns full.
- ConversationMemory is separately instantiated and reads the same messages table by timestamp with a configurable n_turns (constructed as eight), but no call to its state() or tick() appears in the inspected api_chat route.
- coincidence.tag_retrieval separately supplies a recent tagged-thought summary and prompt-matched tagged thoughts.

These are not interchangeable. The live conditional transcript is _recent_dialogue; the ConversationMemory object is not invoked by this route; tagged thought retrieval is a separate active context representation. WorkingMemory and SelfNarrative add still other continuity forms. The overlap may create reinforcement, duplication or competing context, but that remains a hypothesis pending source-row overlap and fixture assembly checks.

Next: map row sources, retention/selection windows, overlap, order, sanitization and gates; characterize duplicate insertion with fixture-only tests. Do not consolidate stores or run behavioural experiments under Phase 0. No runtime changes/tests executed.


## 23. Continuity gate correction — source defaults and activation predicates (29 November 2026)

Correction to the previous continuity census:

- `_recent_dialogue` enters the `convo` block only when `_chat_memory_active(session)` returns true, requiring `NEX5_CHAT_MEMORY=1` **and** admin session. Tests cover admin inclusion and non-admin exclusion. The flag also gates a one-retry anti-repeat check.
- `tag_retrieval` has a kill switch `NEX_TAG_FEEDBACK_ON`, default `0`. All retrieval helpers return empty/disabled results unless exactly enabled. The chat route's tag block is therefore conditional and not always present.
- `ConversationMemory` is instantiated at module import with `n_turns=8`, but its own docstring says it is not process-registry registered; no `state()`/`tick()` call was found in active `api_chat`. Tests prove isolated component retrieval/protocol conformance, not route integration.
- `_recent_dialogue` reads user/nex rows ordered by message id, drops the current prompt if trailing, and retains up to `limit*2` rows. ConversationMemory reads the last `n_turns` rows ordered by timestamp, then reverses. The windows are not equivalent.

Thus neither dialogue replay nor tagged-thought retrieval should be described as default-active continuity. Every continuity map must include activation predicate, source ordering, role filter, sanitizer, current-turn exclusion and actual prompt consumer. No flags or runtime/tests changed; source/test inspection only; Phase 0/Gate 0 unchanged.


## 24. Fountain tagging lineage — two independent label branches (29 November 2026)

The upstream trace distinguishes two systems that share `fountain_event_id` but not storage, trigger or current consumer:

1. **Coincidence:** explicit `POST /api/coincidence/tag` accepts `coin|maybe|non`, updates `dynamic.db.fountain_events.tag` and `word_contexts.fountain_tag`, captures a linked `coincidence_context` snapshot, then attempts hypothesis auto-score. Snapshot capture is caught separately after label writes; endpoint `ok: true` does not guarantee snapshot persistence. `tag_retrieval.py` reads this human-applied tag column.
2. **Genius:** `run.py` starts `GeniusTagger` at boot, immediately ticks, then repeats every 60 seconds; default backfill is 14 days. It scores fountain events against T6/context and writes versioned `STRIKING|ordinary` rows to `conversations.db.genius_tags`. Module docs call this log-only. The inspected chat tag retriever does not read this table.

The coincidence snapshot contains more context than its prompt formatter surfaces: rich retrieval currently renders aperture, hot_branch and belief_delta_1h only. The prompt assembly combines per-class recent examples (up to three each) and query matches (up to four) without visible event-ID de-duplication. Duplicate inclusion is possible, not measured.

Both `GeniusTagger._load_fires_window` and the coincidence tag endpoint lack a non-empty-thought guard. Fountain generation can create empty-thought stillness marker rows. This is a domain-boundary characterization target, not a proven misclassification or user-visible defect. No new filtering should be introduced without fixture evidence and authority.

Keep the conceptual paths separate: fountain row → (explicit coincidence label → context snapshot → gated tag retrieval) versus fountain row → periodic Genius score → versioned log record. The latter is not established as a chat-memory input. Runtime state, current environment flags and actual host process status remain unobserved. Phase 0/Gate 0 unchanged.


## 25. Genius downstream reader and SelfNarrative route correction (29 November 2026)

Correction to §24's broad “log-only / no downstream chat input” wording. run.py passes one persistent theory_x.stage_self_narrative.self_narrative.SelfNarrative instance to Metacognition and stores that instance as state.self_narrative. Each active api_chat call invokes state.metacognition.tick(); Metacognition.tick() calls the same object's private _maybe_notice_rut(). That method reads genius_tags for the previous 5,400 seconds, requires at least four rows, and may write a fixed rut_notice into narrative_log when STRIKING fraction <= 5%, throttled to one notice per 7,200 seconds. Later in the same route, the persistent SelfNarrative is queried and returned text is appended to belief_text. The query requires full case-insensitive substring match on prompt[:100]; this is a narrow possible route, not proof the note commonly surfaces or affects model output.

**G-97 — source-verified flag bypass:** the persistent class's own tick() respects NEX5_RUT_MIRROR_OFF=1, but the active Metacognition caller invokes _maybe_notice_rut() directly without checking the flag. The active chat path uses Metacognition.tick(), not SelfNarrative.tick(). Tests inspected do not cover the cross-caller kill-switch contract. Host activation/effect remains UNKNOWN.

**G-98 — version denominator characterization risk:** genius_tags permits one row per (fountain_event_id, weights_version); the rut detector's recent-row query does not group by fountain event or filter/deduplicate weights versions. If an event is scored under multiple versions within the lookback window, it can be counted multiple times. The GUI /api/decoder/recent consumer explicitly keeps the newest score per event, showing a different read contract. This is a source-supported possibility, not a runtime-reproduced error.

Two distinct modules define a class named SelfNarrative. The persistent stage_self_narrative class is the chat-route narrative_log path. The separate stage_tom class is optionally constructed inside FountainGenerator under NEX5_SELF_NARRATIVE=1 and builds a living prompt from recent fires/T6/branches/HOT/aggregate/momentum; its private write list is not read by get_narrative(). Do not collapse the two implementations or infer shared persistence.

The earlier finding remains valid in narrower form: tag_retrieval.py reads manual coincidence labels, not genius_tags. Genius does have other readers: rut detector and GUI score displays. Source inspection only; no tests executed, no code/flags/runtime changed. Phase 0/Gate 0 unchanged.

## 26. Registry and SelfNarrative spec drift (29 November 2026)

NEX5_RUT_MIRROR_OFF is in nex_config.KNOWN_FLAGS as str; NEX5_SELF_NARRATIVE is registered as bool. tests/test_nex_config_flag_registry.py checks that literal NEX5_ reads in NEX source are registered. G-97 is therefore a call-path/guard inconsistency, not an unregistered flag.

theory_x/SELF_NARRATIVE_SPEC.md remains DRAFT — awaiting Phase 26-build. Its §5 says persistent SelfNarrative.tick() is a no-op and §3 lists only goal-complete and groove triggers. Current source tick() can invoke rut checking; current wiring and tests also show problem opened/closed, gate-accept/problem and novel-association narrative writes. The old draft has not been elevated to authority; retain it as historical design, do not silently rewrite it.

tests/test_self_narrative.py::test_tick_is_noop uses a fixture without eligible Genius rows. It confirms no row is created in that setup; it does not test the rut condition, flag-off semantics or the Metacognition private-method caller. No runtime/test execution in this audit. Phase 0/Gate 0 unchanged.

## 27. Genius temporal attribution and row-versus-event denominator (29 November 2026)

GeniusTagger defaults to a 14-day initial backfill and start_loop performs an immediate first tick. _backfill() selects fountain_events using original event ts, but writes each corresponding genius_tags row with the same current ts_now as tagged_at. Therefore tagged_at describes scoring/write time; it is not necessarily source-event time.

The persistent SelfNarrative rut detector queries genius_tags WHERE tagged_at >= now - 5400. A newly completed 14-day backfill can put historical source fires into that 90-minute query window. This means a rut-rate read immediately after a backfill can be based on old fountain events processed in one batch, not only recent thought production. This is a source-proven temporal transformation; no actual host/backfill/rut event was observed. Intended reference clock remains UNKNOWN pending an explicit contract.

Consumer aggregation also differs: theory_x/genius/panel.py lists versioned score rows and computes totals/rate with COUNT(*) GROUP BY class across all rows, while /api/decoder/recent chooses the newest score row per fountain_event_id. The rut detector also counts raw rows in its time window without grouping by event or selecting a version. Keep score-row statistics and unique-event statistics distinct until the intended measure is specified.

G-99 records the backfill timestamp/source-event timestamp risk. G-98 records multiple-version duplicate sampling. Both are characterization items, not live reproduced failures. No fixes, tests, flags or runtime changes. Phase 0/Gate 0 unchanged.

## 28. Fountain-side SelfNarrative prompt dataflow (29 November 2026)

FountainGenerator constructs theory_x.stage_tom.self_narrative.SelfNarrative only when NEX5_SELF_NARRATIVE=1; _build_prompt() checks the same flag and appends get_narrative() output to prompt_parts before static spectrum standing-points. This class builds a new narrative from live substrate reads and does not read the persistent conversations.db narrative_log.

Inputs have mixed clocks: up to six recent substantive fires after length/content de-duplication, top three branch counts within two hours, up to three recent T6 belief contents with no explicit age cutoff, the latest HOT belief with tier<8 and no explicit age cutoff, aggregate self-model, and current momentum. They are not a single timestamped snapshot.

tests/test_fountain.py::test_selected_bonsai_branch_is_carried_into_next_self_narrative_prompt sets the feature and momentum flags, generates a fire on a forced selected branch, verifies branch persistence and momentum, then confirms both appear in the next assembled Fountain prompt. This proves fixture prompt assembly and next-fire continuity, not real model conditioning or host flag state.

The generator's own comment says a prior use of this narrative inside EmphasisEngine was dropped after it was diagnosed as a self_relevance contamination source. The current prompt insertion remains a distinct, flag-gated Fountain path; do not reconnect it to EmphasisEngine on the strength of shared class name. Source/test inspection only; no tests executed. Phase 0/Gate 0 unchanged.

## 29. Fountain branch aggregation and multi-source narrative snapshot boundary (29 November 2026)

FountainGenerator stores actual selected dynamic branch IDs for the main fire, but stores producer/path labels in the same hot_branch field for alternate paths: substrate_voice, quiescent and voice_fallback. The duplicate-retrieval stillness marker stores NULL hot_branch and empty thought. stage_tom.self_narrative._active_branches() aggregates all non-empty hot_branch values from all fountain_events in the prior two hours without filtering producer/path/mode. Therefore path labels can be misrepresented as topical branches in the narrative's "My attention ... has been on" sentence if their event counts rank in the top three. Source-level semantic mismatch; actual host frequency/effect unknown. G-100 remains an OPEN characterization item.

build_narrative() obtains events, T6 beliefs, branches, HOT observation, 24-hour aggregate and momentum through sequential helper calls and separate DB connections; it does not establish one atomic cross-source snapshot. The resulting self-narrative is a multi-window synthesis: recent fires with no fixed age cutoff, two-hour branch counts, 24-hour aggregate HOT statistics, latest T6/HOT rows with no explicit age cutoff, and momentum older than 30 minutes suppressed.

Paused-state nuance: the main WorldModel retriever filters paused=0; Fountain-side T6/HOT reads do not. But Harmonizer's currently inspected use of pause is an intermediate resolution step; held tensions explicitly unpause, while retirement/synthesis resets paused=0. Do not label this a defect until other pause producers and interruption/recovery cases are traced. No changes or tests; Phase 0/Gate 0 unchanged.

## 30. Momentum write versus core event commit boundary (29 November 2026)

In the main voice-generated Fountain path, generator calls capture_momentum() first, then performs a second _stopping() check, then writes the sense_events internal.fountain record and the fountain_events record. capture_momentum() upserts dynamic.db momentum id=1. Shutdown arriving after that upsert but before the second check causes return None before either paired event write. Thus a cancelled/uncommitted fire can leave a durable momentum update. It may surface next fire only when NEX5_SELF_NARRATIVE is on, the row is younger than 30 minutes and build_narrative has substantive fires.

Existing shutdown tests cover stops during voice generation/prompt assembly before momentum, not the post-momentum/pre-event seam. Momentum unit tests cover the singleton row's persistence, cap, expiry/resolution mechanics, not atomicity with event commit. G-101 is OPEN as a narrow source-level race pending deterministic characterization; no runtime reproduction or fix.

The durable momentum row has no fountain_event_id; optional influence trace can link its write to the pending candidate when enabled, but the normal row does not carry a direct committed-event foreign key. This bounds post-hoc provenance. No code or test changes; Phase 0/Gate 0 unchanged.

## 31. Direct Genius → Fountain prompt feedback and optional continuity layer (29 November 2026)

FountainGenerator._build_prompt() calls _build_recent_striking_block() unless NEX5_GENIUS_PROMPT_OFF == "1" (registered as str; default path is enabled). The helper queries STRIKING genius_tags in the last 24h by tagged_at, excludes last five minutes, ranks up to 200, loads fountain text, 5-gram-deduplicates to ten, optionally topic-filters, samples up to two, applies groove exclusions, and appends the surviving texts under `Recent voice of yours that landed as itself:`. This is a direct model prompt feedback path, intended as anti-template counterweight.

Because it filters tagged_at, G-99's first-backfill timestamp transformation can bring fountain events from the 14-day source window into this 24-hour selection window. Because the query lacks version/event de-dup before LIMIT 200, G-98's multiple-version rows can consume candidate slots before later text-level dedup.

A second, separate prompt layer reads global highest-score Genius rows when NEX5_CONTINUITY_N > 0. It has no visible class/time/version restriction; constructor default is 0. The persistent SelfNarrative rut path is another distinct reader. Tests inspected have no direct test of _build_recent_striking_block prompt injection/window semantics. Source only; no model or runtime effect proven.

## 32. HOT observer selected versus HOT textually injected (29 November 2026)

The dedicated `_retrieve_context_beliefs()` HOT slot chooses one `source='hot_observer'` row from a 72h pool, random-orders, near-deduplicates, then appends it to the context result. The caller bumps activation and writes retrieval diagnostic history for every result. But `_build_prompt()` only renders sources in `_OWN_CONTENT_SOURCES` and `_SEED_SOURCES`; `hot_observer` is in neither. Default `own_sense` renders only precipitated_from_sense; optional own-content render covers only distilled own-content, not HOT. No dedicated HOT text prompt block or HOT retrieval_manifest entry was found.

A separate route does render HOT: when NEX5_SELF_NARRATIVE=1, `stage_tom.self_narrative._recent_hot()` selects latest source=hot_observer with tier<8 and `build_narrative()` writes it into the SelfNarrative prompt. Thus the selected retrieval slot itself is activation/usage, while textual HOT inclusion is through a separate optional narrative lookup. G-102 records the comment/observability mismatch pending intended contract. No tests assert the HOT slot text seam; no changes made.

## 33. Genius design note versus current source consumer (29 November 2026)

GENIUS_SCORE_v2.md §7 describes the tagger as a signal-only writer and says prompt consumers of genius_tags (including Fountain context) are future builds. Current source has already implemented a recent-STRIKING Fountain prompt consumer behind NEX5_GENIUS_PROMPT_OFF (default enabled), alongside the separate optional NEX5_CONTINUITY_N layer and persistent rut/narrative path. This is historical design/source drift, not permission to edit that design note or proof the consumer was Founder-approved. Preserve the dated note; report the actual current caller separately. No code/doc mutation to GENIUS_SCORE_v2.md and no tests executed.

## 34. Fountain prompt manifest is captured before optional final rotation (29 November 2026)

_build_prompt() builds _prompt_text, records `_last_prompt_blocks = _prompt_block_manifest(_prompt_text)` and emits the belief-manifest trace, then optionally applies `_rotate_item_referent()` when NEX5_PHRASING_ROTATE=1, then returns the modified prompt. The caller sends the returned prompt to VoiceRequest and emits a later `fountain_voice_prompt_ready` trace. Therefore the model-facing prompt trace sees post-rotation content, but the persisted `fountain_prompt_blocks` rows (written from `_last_prompt_blocks` after the fire) describe the pre-rotation prompt if the flag is on.

The table stores per-block first-line name, hash, character count and bounded prefix, not the full content. tests/test_phrasing_rotate.py covers the transformation helper, not the relationship between final returned prompt and persisted block manifest. G-103 OPEN as instrumentation mismatch conditional on NEX5_PHRASING_ROTATE=1 (source comment calls it default OFF). No prompt behavior change; no code/test changes.

## 35. HOT → use_count → DriveEmergence → chat/VoiceEngine path; tier policy discrepancy (29 November 2026)

Fountain `_retrieve_context_beliefs()` docstring says tier=8 retired beliefs are excluded and claims DriveEmergence is among the tier-bounded readers. But its ordinary own-content SQL applies `tier<8` while the dedicated HOT query does not: it selects `source='hot_observer' AND created_at > ?` only. `hot_observer.observe()` writes tier=3/confidence=0.6/paused=0/branch_id=hot_branch. Harmonizer `_apply_synthesis()` can later set tier=8, locked=0, paused=0 and prefix content `[RETIRED]` without changing source/branch/confidence. A recently retired HOT row therefore remains eligible for the 72h HOT query and `record_use()` increments its durable use_count. The selected HOT content is not directly text-rendered by the dedicated slot (see §32), but the counter is.

DriveEmergence's `_background_tick()` selects all beliefs with confidence>=0.15, paused=0 and created_at in last 14 days; it does not select/filter tier or source. `DRIVE_EMERGENCE_SPEC.md` states the same predicate, so code/spec agree; the Fountain docstring claim that DriveEmergence bounds tier is the stale element. Its repetition score uses use_count and fraction of cluster members created within seven days. A tier-8 row can contribute if it meets age/confidence/pause/cluster/multibranch thresholds. `run.py` starts DriveEmergence immediately, then every 600s, and passes the instance to VoiceEngine. The drive topic is injected into chat belief_text; VoiceEngine's drive_alignment weight is 0.10 when its use-substrate route is active. This is conditional influence, not proof any particular retired HOT row has entered a drive.

G-104 OPEN: decide whether DriveEmergence should include tier8 and whether HOT retrieval may select retired records; do not add a tier filter based only on stale comment, because DRIVE_EMERGENCE_SPEC explicitly describes broader candidates. Tests/test_drive_emergence fixtures do not include tier field or assert query predicate. No live data/flags/run observed; no changes.

## 36. Retrieval use_count versus model-visible prompt exposure (29 November 2026)

`_retrieve_context_beliefs()` calls `record_use()` on every returned candidate before `_build_prompt()` partitions rows into `_OWN_CONTENT_SOURCES`, own_sense and `_SEED_SOURCES`. `_build_prompt()` bumps activation for every candidate before rendering. The dedicated HOT row is appended to candidate results, receives use_count + activation, but is neither own-content nor seed and has no direct text renderer in this path. Thus candidate selection is recorded as use even where the text is not presented to the model.

DriveEmergence._repetition_score uses use_count as a cluster recurrence signal. This is selection-frequency semantics, not confirmed prompt/model exposure. Also, ProvenanceErosion._erosion_check uses reinforce_count, not use_count, to advance erosion stage; `record_use()` does not itself advance stage based on use_count. G-105 OPEN evidence-contract question. No new store or counter proposed.

## 37. Drive-biased prediction feedback and empty-window surprise consumers (29 November 2026)

DriveEmergence is passed into PredictiveSubstrate by run.py. `_predict_internal()` combines latest belief embeddings (0.6), open problem embeddings (0.3) and drive topic embedding (0.1), then writes an internal_belief prediction for the next 300s window. On later verification, `_verify_one()` compares the frozen centroid with new belief rows in the window; minimum distance is the surprise score. It writes `surprise_events` and updates predictions.

Fountain Global Workspace is default-on (`NEX5_GLOBAL_WORKSPACE` default `1`), reads the latest surprise row in 60s with score>0.3 and multiplies by `_W_SURPRISE=1.0`; no prediction_type filter. Fountain crystallization uses surprise_weighting by default (`NEX5_SURPRISE_WEIGHT` default `1`); `confidence_for_fire()` reads the latest surprise in 60s without an actual_content/prediction_type/surprise_flag guard, then score 1.0 yields belief confidence 0.92 from base .70 + max .22. This is a conditional route from the drive-biased internal predictor into workspace framing and subsequent belief confidence.

Empty case: if there are no observations in a verified prediction window, PredictiveSubstrate writes score 1.0 with actual_content NULL; flags derive surprise=1 and big_surprise=1. Global Workspace excludes this only under NEX5_GW_SURPRISE_NONEMPTY=1 (default OFF); otherwise the empty candidate can win at salience 1.0 and render an empty quote. `tests/test_gw_surprise_nonempty.py` explicitly asserts wins when OFF and is skipped when ON. `confidence_for_fire()` likewise admits the empty event, while `life.surprise_loop.surprise_tick()` explicitly rejects rows with NULL/empty actual or predicted content. The life helper was not found in run.py startup wiring, so activation is not established.

G-106 records a default eligibility mismatch among surprise consumers. Source/test-code inspection only; no tests run or runtime flag/event state observed. Phase 0/Gate 0 unchanged.

## 38. DriveEmergence shared-instance consumer fan-out (29 November 2026)

run.py constructs one DriveEmergence object and passes it to VoiceEngine, PredictiveSubstrate, SelfMindView and FountainGenerator; gui/server AppState receives it for direct chat prompt rendering.

Consumer contracts:
- VoiceEngine adds cosine similarity against `drive_topic_embedding()` at weight 0.10 during candidate ranking.
- PredictiveSubstrate adds drive embedding at weight 0.10 to internal prediction centroid (belief 0.60; problem 0.30 if present), using latest ten beliefs without tier/paused predicates.
- Fountain passes drive text to Global Workspace arbitration (default enabled) and separately appends a direct drive line to normal focus_block. If Drive wins, it may be represented in both workspace framing and direct line in DRIFT mode; wide-mode rendering excludes both lines from `_wide_fac`.
- Chat directly appends drive format text to belief_text. SelfMindView.current_summary() is a second, live read of drive state and can describe the same topic in the current cognitive state block.
- SelfMindView snapshot content also includes the current drive theme before tag generation/persistence.

This is multi-consumer state propagation, not a single common gate. It can reinforce a topic across ranking, prediction, prompt framing and descriptive self-state; source wiring proves the opportunities, not actual model attention or behavioural effect. Each consumer must retain its own evidence and gating. No code/test/runtime changes.

## 39. Surprise consumer matrix and threshold semantics

Empty comparison windows are intentionally scored 1.0 per PREDICTION_PROTOCOL §5 (“nothing happened where NEX expected activity”), and test_predictive_substrate verifies score 1.0/big_surprise. G-106 is therefore a consumer-representation/eligibility question, not a producer calculation defect.

Consumers diverge: AffectState averages `surprise_flag=1` rows into arousal (factor 0.2); Global Workspace uses score>0.3 in last60s without flag check and admits empty unless NEX5_GW_SURPRISE_NONEMPTY=1; surprise_weighting chooses the latest event in last60s and linearly boosts confidence by .22*score without filtering flag/content/type; `life.surprise_loop` requires flag=1 and nonempty actual+predicted content (no run.py startup wiring found).

Thus score .40 (below producer flag threshold .50) can be selected by GWT and produces confidence .788 (baseline .70 + .088), while not affecting AffectState/promotion. Empty 1.0 can affect GWT/confidence/mood but is excluded from promotion. G-107 OPEN: explicitly document intended per-consumer sensitivity; do not force common threshold without authority. No tests executed or runtime observed.

## 40. Genius backfill and surprise into AffectState / active versus cut SocialPresence

run.py constructs and starts AffectState every 300s, registers it and stores it in AppState. `gui/server.py::api_chat` injects its `format_for_prompt()` output into belief_text; that output is mood_label + valence, not arousal.

AffectState._compute_valence_delta() (after at least one eligible tier>=5 confidence>0 belief) reads `genius_tags` WHERE tagged_at >= now-5400. With at least five rows it computes STRIKING rate, centres at 20%, clamps the nudge to [-1,1], multiplies by 0.30 and blends with confidence-weighted belief polarity. Hence G-99's 14d backfill-as-current-tagged_at can contaminate this 90m valence window, and G-98's multiple weights-version rows can count an event multiple times in the denominator. The resulting mood/valence is injected into ordinary chat. This is conditional source wiring; actual host row counts and effect unknown.

AffectState separately consumes surprise_flag=1 events since its last tick and adds mean score * 0.2 to arousal. The ordinary chat formatter does not expose arousal. Fountain `_valence_reach()` consumes arousal only when NEX5_VALENCE_DRIVE=1 (default off); composed emotion prompt line requires NEX5_MOOD=1 (default off). Don't state default prompt/selection effects from arousal without those gates.

SocialPresence class reads arousal and could render it in a summary, but current run.py explicitly says it was cut and sets `_social_presence=None`; AppState/chat prompt guard therefore leaves this route inactive in the current boot graph. Class/module/test presence is not runtime wiring.

G-98/G-99 scope now includes AffectState's 90m Genius rate. No tests run, no host state observed, no code/flags changed.

## 41. AffectState tests and startup-order evidence boundary

`tests/test_affect_state.py` tests flagged surprise raising arousal using a mocked dynamic reader, plus no-reader/unflagged cases. It does not test a real DB row with actual_content NULL passing through the production query. The same test file has no Genius-tag valence nudge coverage (`genius_tags`, `_GENIUS_VALENCE_WEIGHT`, `genius_nudge` absent). Prompt formatter tests establish only the mood+valence text, not arousal.

run.py starts the GeniusTagger thread before the AffectState thread. Both loops perform immediate first ticks; there is no join/barrier ensuring that Genius backfill completes before AffectState's first query. Thus first-tick influence is nondeterministic; later 300s affect ticks may read backfill rows depending on batch completion and current timestamp. No test exercises this actual startup ordering. Source/test inspection only, tests not run.

## 42. NEX5_EXPECT_MOOD is a dual-effect switch; pre-registration equivalence is unproven

`AffectState._compute_valence_delta()` uses `mood_on()` to add `AND source_kind IN ('authored','self','seeded')` to its tier>=5/confidence>0 belief polarity query. With flag OFF the sample includes all source kinds; with flag ON only authored/self/seeded. Separately `_background_tick()` checks the same flag and, if `mood_eligible()` is true, adds the capped expectation mood_nudge. Thus ON changes baseline sentiment sample immediately, before the gate.

`expectMood_PREREGISTRATION.md` §3 says ON/OFF are behaviourally identical until first negative admitted valence opens the gate. That is not guaranteed if external high-tier beliefs differ in polarity from own-source beliefs. The own-only filter is present in Oct27 source snapshot; prereg was committed Nov7. `tests/test_affect_state.py` has no flag/source_kind/own_only test. G-108 OPEN; must settle whether the sample restriction is part of the treatment and revise study design/controls before any arming. No flag was set or pre-registration edited.

## 24. Fountain tags and Genius-score feedback: producer/consumer correction (29 November 2026)

Correction: the GeniusTagger's module/class docstrings and `run.py` call the scoring daemon log-only and say consumers do not exist. That is stale at system level. The daemon writes scores; Stage 6 consumes them.

**Separate label/data streams:**

- The GUI (`gui/static/app.js`) posts operator-selected `coin/maybe/non` to `/api/coincidence/tag`. The server writes `dynamic.db.fountain_events.tag` and updates existing `word_contexts.fountain_tag` rows together; it then best-effort captures `coincidence_context` and auto-scores open hypotheses. Capture/scoring errors are logged but do not undo the primary label write.
- The decoder polls Fountain events by increasing ID, tokenizes non-empty thought text, and inserts one `word_contexts` row per distinct token with the event's current tag. The API's update of already-created word rows plus the decoder's copy-from-event handles tag-before-decode and decode-before-tag orderings.
- The context snapshot is tag-time substrate metadata: aperture/branches, recent Fountain rows, surprises, daemon activity, belief-fire count, and latest identity/pattern/witness state. The prompt formatter later exposes only aperture, hot branch and `belief_delta_1h` alongside the thought.
- `tag_retrieval` reads `fountain_events.tag`; it is guarded by `NEX_TAG_FEEDBACK_ON` (default 0). Summary: counts + up to 3 recent examples per tag. Query matching: whole prompt lowercased and used as a `LIKE '%...%'` substring, up to 4 recent rows. Not semantic retrieval; duplicates across summary and query match are possible but unmeasured.

**Genius scoring:**

- `genius_training` is the supervised binary training table (`striking` true/false), distinct from the operator's coin/maybe/non labels. The live tagger reads Fountain event content/hot branch and T6 belief context, scores five features, and writes versioned rows to `conversations.db.genius_tags`; it does not read the live `fountain_events.tag` label.
- `run.py` starts the tagger loop at 60-second intervals (runtime success/weights availability not verified).
- Consumer A: unless `NEX5_GENIUS_PROMPT_OFF=1`, the Fountain prompt builder can append up to two selected recent STRIKING thought excerpts. Candidate window 24h, exclude <5m, score-ranked, candidate cap 200, first-sentence 5-gram dedup at Jaccard 0.5 (top 10), optional topic/groove filters.
- Consumer B: unless `NEX5_GOVERNOR_OFF=1`, Fountain context selection reads classes from 90 minutes. With >=4 rows and <=5% STRIKING, dormant-belief reanimation cadence changes 20→5 fires. The same branch may write a T6 `self_rut_notice` belief, once per two hours. The selected reanimated belief joins the context result used by the Fountain prompt.
- Consumer C: `NEX5_CONTINUITY_N` default 0; when positive, appends high-score Fountain thought excerpts from IDs selected by score only (no class/age/version filter).
- HUD endpoints expose score/class, which is presentation rather than cognitive influence.

Source establishes actual prompt and context-selection edges, not model attention or measured behavioural effect. Tagger docs saying no consumers exist are stale. Existing tagger tests cover producer mechanics; reviewed adjacent Fountain tests have no direct consumer assertions. The table permits one row per event per weights version, while some consumer queries count/select rows without consistent version/event dedup. Investigate before declaring defect. `self_rut_notice` is not in generator `_OWN_CONTENT_SOURCES`; downstream consumption remains unknown. No source/runtime changes or experiments; Phase 0/Gate 0 unchanged.


## 25. Metacognition→SelfNarrative rut path and score-time/event-time mismatch (29 November 2026)

**Activation resolved:** `run.py` wires one `stage_self_narrative.SelfNarrative` instance into Metacognition, and `gui/server.py::api_chat` directly calls `state.metacognition.tick()`. `Metacognition.tick()` calls the injected narrative object's private `_maybe_notice_rut()` when present. It does not depend on registry scheduling or `SelfNarrative.tick()`. The helper reads Genius classes from the last 90 minutes, requires >=4 rows and <=5% STRIKING, honours `NEX5_RUT_MIRROR_OFF=1`, and writes `narrative_log(trigger='rut_notice')` subject to a two-hour throttle. The route later calls `state.self_narrative.format_for_prompt()`, which can append topic-matched narrative to `belief_text`; the route's topic is `prompt[:100]`, and the formatter uses literal case-insensitive `LIKE`. This is a conditional prompt path, not always-on injection. `SelfNarrative.tick()` is not the invocation identified in this route. The existing no-op test has no qualifying Genius rows, so proves only the no-data branch.

Fountain's separate governor can write a similar tier-6 `self_rut_notice` belief. This source is excluded from Fountain `_OWN_CONTENT_SOURCES` and membrane `_INSIDE_SOURCES`; general tier<=6 BeliefRetriever has no source allowlist, so query-overlap retrieval is possible but not guaranteed. Two rut notices can therefore be written to separate stores by separate call paths; their actual co-occurrence is unobserved.

**Temporal semantics defect candidate:** `GeniusTagger._backfill()` loads events using original `fountain_events.ts` from the last 14 days, then writes all backfill rows with the same processing-time `ts_now` in `genius_tags.tagged_at`. The steady `_tag_window()` also uses processing time, normally close to event time. The column is scoring/write time, not a stable event timestamp. However:

- The recent-striking Fountain prompt block queries `tagged_at` in the last 24h and excludes the last 5m, so historical events newly scored in a version backfill can qualify as “recent” after that delay.
- Fountain governor and chat SelfNarrative rut detector query `tagged_at` in the last 90m; a backfill can make the older event cohort appear contemporaneous and alter the striking-rate denominator/threshold.
- Schema permits multiple rows for the same event across weights versions. The governor counts rows, not distinct events or an explicit active version. The striking prompt query caps 200 rows before content dedup, so version duplicates may occupy candidate slots. Optional continuity mode selects IDs by score without version/class/age selection and can request repeated IDs; it is default-off.

This is a source-confirmed, backfill-conditional **temporal-semantics defect candidate**, not a demonstrated host incident. The event timestamp is already available in `fountain_events.ts`; future correction, subject to authority, should separate event age from scoring time and specify one active score/version per event at the consumer boundary. No new store, timestamp rewrite, experiment or runtime change. Tests reviewed do not characterize this backfill-consumer combination. Phase 0/Gate 0 unchanged.


## 26. Rut-mirror OFF flag bypassed by direct chat caller (29 November 2026)

Correction to §25: `NEX5_RUT_MIRROR_OFF=1` is checked only in `SelfNarrative.tick()`. The currently active route is different: `run.py` passes the instance into `Metacognition`; `gui/server.py::api_chat` invokes `state.metacognition.tick()`; and `Metacognition.tick()` calls the injected `_maybe_notice_rut()` method directly, without checking that flag. The helper itself has no flag guard. Therefore the direct chat path bypasses the declared OFF control and can write a rut note when the threshold/throttle predicates are met even while the variable is set to 1. This is a source-confirmed flag-coverage defect, with host occurrence unverified.

Reviewed tests cover SelfNarrative's no-qualifying-data tick and Metacognition's general tick, but not a qualifying Genius dataset passed through an injected narrative with `NEX5_RUT_MIRROR_OFF=1`. A future Phase-0-authorized repair should centralize the guard at the shared helper/decision boundary and add positive and negative tests for both invocation paths. No production code change now; Gate 0 remains unchanged.


## 27. Genius scorer effective-weight audit (29 November 2026)

The scorer computes F1 length/structure, F2 anti-template, F3 T6 promotion, F4 self-witnessing, F5 unprompted branch. The checked-in default `genius_score_weights.json` (v2, threshold 0.5, training size 103) has weights `[2.1634, -1.5770, 0.0, 1.1571, 4.7151]`; F3 is computed but has zero effective contribution. Its weights history says T6 promotion was confirmed dead/zero and kept in the vector. The checked-in optional `genius_score_weights_v2.json` (v2-f2v2, threshold 0.569) also assigns F3 zero. Its note says not live until approved.

`NEX5_SCORE_F2_V2` defaults off. If set to 1, tagger selects the alternate weights file and the feature function switches to anti-template-v2; source explicitly pairs the refit with its different F2 scale. Default data root is `<repo>/data`, overridable by `NEX5_DATA_DIR`; both weights paths are resolved from the parent of that data root. Therefore the checked-in default applies under the normal data path, but host override and currently loaded version are unknown.

The default file's 97.1% accuracy is on its 103 training examples, not independent validation. Design text describes the target as the operator's judgement of striking moments, not a universal genius measure. Downstream consumers must be described as consuming this specific calibrated proxy, not objective thought quality. No weights, flags or runtime changed; Gate 0 unchanged.


## 28. AffectState consumer: Genius score → persisted valence → chat prompt (29 November 2026)

`run.py` starts AffectState's 300-second background worker; its first `_background_tick()` runs immediately on the worker thread. `_compute_valence_delta()` queries `genius_tags` with `tagged_at >= now-5400`. At >=5 rows it calculates STRIKING/total, maps the rate around 0.20 into [-1,1], and blends it at weight 0.30 with the polarity of the top 20 tier>=5/confidence>0 beliefs. It does not filter `weights_version` or group by `fountain_event_id`. The value is persisted in `affect_state`.

`gui/server.py::api_chat` calls `state.affect_state.format_for_prompt()`, which reads the persisted row and appends “Affective state: <mood> (valence …)” to `belief_text`. This is a conditional, persisted score-to-prompt path. `NEX5_EXPECT_MOOD` separately changes the source-kind population used for the belief-polarity part; do not conflate that with Genius score handling (see G-108).

Consequences: the consumer shares the G-98 multi-version row-denominator risk and G-99 backfill-time issue. The GeniusTagger and AffectState workers both do immediate first ticks and have no startup barrier, so whether the first AffectState tick sees the full backfill is a race; later 300s ticks can consume completed rows. Tests/test_affect_state.py does not test the Genius read path, multi-version duplication, backfill timestamps or assembled chat affect prompt. No runtime rows or behaviour observed; Gate 0 unchanged.


## 29. Current `python_exec` is a numeric AST interpreter, not a subprocess sandbox (29 November 2026)

The historical `observation_reports/fire_path_tools_SCOPE.md` states that `python_exec` runs Python in a subprocess with a broad import allowlist and import blocklist. That statement is not the current-main implementation contract.

`ToolRegistry._python_exec()` parses the supplied text with `ast.parse(..., mode='exec')`, enforces a length and AST-node cap, then accepts only expression statements plus a narrow `import math` shape. It interprets numeric constants, unary/binary operators, bounded exponents, `math` constants and a fixed `math` function set; it does not call Python `exec`/`eval`, spawn a process, or import a general module. The chat `ToolCaller` filters user text even earlier to numeric characters/operators and a recognized calculation prefix, then constructs a `print(...)` expression. Therefore chat's arithmetic route is narrower than direct Registry unit-test calls.

`tests/test_tools.py` covers allowlisted arithmetic/math functions and rejects OS/sys imports, dunder import, file access, assignments/loops, excessive exponent, oversized selector expression and natural-language query as code. The fire-path scope report's older broad-sandbox detail should be treated as historical/stale, not the current contract. The tools remain chat-path only in the inspected route; no Fountain ToolCaller call was found in the bounded generator read.

This bounded AST arithmetic route is not a general sentence compiler or the canonical Sentence Code. The selector/kwargs/registry/result/prompt path still lacks a located shared typed operation object and approval/verification contract. Canonical Sentence Code remains NOT LOCATED. No code or runtime behavior changed.


## 30. Decryption classifier and opcode corpus are analysis artifacts, not runtime Sentence Code

`decryption/README.md` says the package characterizes NEX from outside and does not drive the live fire loop. `decryption/probe_runner.py` imports `classify_text()` and `register_from_template()`; after waiting for an output belief from a live probe, it applies the classifier and stores the resulting template/register on the probe result. This is post-generation measurement.

`decryption/classifier.py` uses regex priority and emits one of eight category strings (ABSTRACT_NOMINAL, DIALECTICAL, SENSE_OBS, SIMILE, QUESTION, ACTION, RECEPTIVITY, UNCATEGORIZED) plus a broad register bucket (observer/action/question/unknown). It is not a typed operation envelope: it has no operation ID/schema/version, arguments, provenance chain, preconditions, side-effect type, approval/authorization, execution receipt or verifier. Current-main `run.py`, `gui/server.py`, Stage6 Fountain generator and `ToolCaller` have no imports/calls to this classifier. No classifier-specific test path was found under `tests/`.

The sister `NEX_v5.0_research` repository is a separate text-only corpus and analysis log. Its README expressly says not to engineer runtime until protocol mapping in NEX-native grammar is complete. Opcode verification, Phase 1/2 synthesis, SIMILE/TRANSLATE mapping and sentence skeletons are analytical/hypothesis artifacts; no machine-readable sentence-to-operation schema was located in that tree. The Phase2 note itself says TRANSLATE had no independent corpus class and was subsumed under SIMILE for that analysis.

Thus the classifier/opcode material is potentially useful as an interpretation vocabulary and evidence base, but it is not the canonical NEX Sentence Code and must not be wired directly into action selection. The user's statement that Sentence Code exists remains authoritative as a project constraint; exact source, schema, producer and consumer remain NOT LOCATED. No runtime change; Gate 0 unchanged.
### Live Membrane classifier is a retrieval-side classifier, not an operation schema

`theory_x/stage4_membrane/classifier.py` is genuinely on the active chat path, via `MembraneState.route()` and `QueryRouter.route()`. It produces only `MembraneSide.INSIDE/OUTSIDE`; the router uses that to select self-model/inside-belief retrieval or ordinary world/outside-belief retrieval. This is not an opcode or operation compiler. Keep it distinct from `decryption/classifier.py` (post-probe output labels) and Stage-B `ToolCaller` (raw-prompt capability selection).


## 31. Stage-7 problem filter and Stage-B source-provenance gap

`theory_x/stage7_sustained/problem_classify.py` operates on stored open-problem title/description records. `is_template()` catches generated title shapes; `has_anchor()` delegates to `_has_anchor`; `is_real_question()` combines those checks. `ProblemMemory.select_for_injection()` uses this filter before resurfacing prior problem records. It is not a parser of the user's current sentence or a typed operation generator.

At Stage B, `ToolResult` retains `input` and `output`. For successful `web_fetch`, `input` carries the target URL. `ToolCaller.build_tool_prompt()` includes only `tool_name` and `output`; the original URL is discarded and the fetched page is not explicitly framed as untrusted. The active chat route appends that wrapper to `belief_text`. `tests/test_tool_prompt_trust.py` constructs a hostile instruction-like page plus source URL and deliberately `xfail`s when provenance or an UNTRUSTED boundary is missing. Current source satisfies the xfail predicate. This is a source/test-characterized trust-boundary gap, not evidence of a successful prompt injection or model obedience.

Transport guardrails remain: domain allowlist, HTTP(S) only, no URL credentials, redirects disabled, response byte/text bounds. These do not solve trust labelling at the model boundary. A future bounded repair can retain existing `ToolResult.input` as provenance and delimit fetched text as untrusted; no runtime change before Gate 0.


## 32. MIND_MAP is a tested descriptive index, not Sentence Code or an action gate

Current main includes `mind_map/MIND_MAP.yaml` (SHA `80ebfc506830d297f328fb5ab715c71ccbcd6e85`). The metadata calls it a NEX5/Sentience aspect map sorted by ledger role, centred on one moment as a Cost-and-Trace Ledger entry. It has 30 substantive aspect/phenomenological entries and four structural/summary rows, organized across Prices, Writes, Readers, Consumers and Scope markers. The YAML explicitly says no node may gate, score, block or veto action.

`mind_map/mind_map.py::check_descriptive_only()` validates the declaration, rejects action-authority fields, scans NEX runtime roots for `mind_map` imports and runtime reads of `MIND_MAP.yaml`, and allows external RDO to read it as evidence. Eight `tests/test_mind_map_policy.py` tests cover the current map, authority fields, forbidden runtime import/load and RDO evidence reading. CI runs `python mind_map/mind_map.py --check --verify` after the test baseline. This is an implemented policy boundary, not evidence the map controls runtime cognition.

The map is an interpretive/descriptive index of aspects and ledger roles. It is not a sentence parser, typed operation schema, opcode grammar, capability envelope, approval contract or execution receipt. Keep it distinct from Mind Aspect source modules, Stage-4 Membrane query classification, Stage-B ToolCaller, and the decryption classifier. A previous local host snapshot reportedly lacked `mind_map/`; current remote main has it. Do not conflate those snapshots or infer host deployment from the remote tree.

Canonical Sentence Code remains NOT LOCATED as a specific source/schema/producer/consumer. This is a boundary refinement, not a declaration that the artifact is absent.


## 33. Launch-configured F2-V2 backfill and temporal effects in Genius consumers

`nex_keepalive.sh` has `NEX5_SCORE_F2_V2=1` in the current `run.py` launch line. Commit `f9bfbc57cf893f04ea2b21b49c4423d6048df643` armed the flag in the launch line via graceful swap, and later commit `f95ae19d28301c3b464218636c27f49c3d7895e5` records it as armed live through keepalive. `GeniusTagger.__init__` chooses `WEIGHTS_PATH_V2` when the flag is true; `run.py` passes no explicit `weights_path`. Thus the repository launch contract selects the V2 weights, subject to standard data path and successful worker start. Current host process/loaded weights remain unobserved. This supersedes the V2 JSON file's stale “Not live until approved” note.

On the first tagger worker tick, `start_loop()` calls `tick()` immediately. `_backfill()` loads Fountain events from the prior 14 days by event timestamp. It skips only event IDs already tagged under the selected version. Since rows are unique by `(fountain_event_id, weights_version)`, historical V1 events without V2 rows receive a new V2 row. `_write_tag()` stamps every such row with the single `ts_now`, not the original Fountain event time.

Downstream consumers treat `tagged_at` as event freshness: governor 90m, SelfNarrative rut 90m, AffectState 90m, recent-striking prompt block 24h. A successful V2 backfill can therefore put up to 14 days of historical events inside these windows, changing denominators/thresholds and supplying historical exemplars as “recent”. Old V1 and new V2 rows coexist; some consumers count rows without selecting a version or unique event. This is a source-confirmed high-priority G-99 issue, conditional on the backfill completing; current host start/backfill and threshold firing remain unverified.

No timestamp/version changes or tests/flags modified. Phase 0/Gate 0 unchanged.

## 34. Vitarka→vicara: a specific Fountain cross-fire cognitive continuation path

`_select_wide_mode()` produces an item that wide-mode generation records as `self._last_focal_item`. This write is explicitly observational within the current fire. On the next Fountain generation, `_retrieve_context_beliefs()` checks `NEX5_ASSOC_RECALL=1` and `own_n>1`, then calls `_associative_recall()`. The latter uses that prior focal item as a token-overlap query against the own-content belief pool (tier<8), takes up to the configured associative slots while reducing the regular own-content budget by the same count, and maintains a six-hour per-thread shown set. `nex_keepalive.sh` sets the flag to 1; eight `tests/test_associative_recall.py` tests cover its retrieval mechanics.

This is a real cross-fire continuity wire corresponding to MIND_MAP's vitarka (taking hold of a focal object) and vicara (keeping it across the next moment). It is inside Stage-6 Fountain generation, not the user-facing chat ToolCaller path. Its output is retrieved belief context, not an executable operation or Sentence Code. The mapping is interpretive; the code implements the actual behavior. Runtime process flag remains unverified from the current host.


## 35. Vitarka/vicara activation correction — both launcher gates present

`nex_keepalive.sh` sets `NEX5_WIDE_MODES=1` **and** `NEX5_ASSOC_RECALL=1`. Wide mode chooses the concrete item and records `_last_focal_item`; associative recall uses that prior focal item during a later Fountain retrieval when `own_n>1`. Both the setter and reader are enabled by the repository launch configuration.

`mind_map/MIND_MAP.yaml` records 2,821 historical `[WIDE MODE] item=...` hits from the 15-Nov soak log. This is past runtime evidence in the source artifact, not a current host process observation. The path remains limited to wide-mode fires; the 8 associative-recall tests cover retrieval mechanics. No evidence says it translates a human chat sentence into an operation.


## 36. Genius consumer launch-gate matrix and backfill impact correction

Current `nex_keepalive.sh` sets `NEX5_GOVERNOR_OFF=1`, so the Stage-6 adaptive reanimation governor (20→5 cadence and its tier-6 `self_rut_notice` writer) is explicitly disabled in the repository launcher, despite existing source code. The optional `NEX5_CONTINUITY_N` defaults to 0 and is unset, so its score-ranked continuity prompt block is also off.

The recent-striking Fountain prompt block is enabled by source predicate unless `NEX5_GENIUS_PROMPT_OFF=1`; that OFF variable is absent from the launcher. The chat SelfNarrative rut path is reached through `Metacognition.tick()` and has no guard inside `_maybe_notice_rut()`; `NEX5_RUT_MIRROR_OFF` is also absent from the launcher. AffectState is started unconditionally by `run.py`; its Genius valence nudge is computed from score rows in the last 90 minutes, with a five-row minimum.

Accordingly, a completed V2 14-day backfill can feed old fires into the recent-striking prompt selector, chat SelfNarrative rut detector, and AffectState valence query. Do **not** list Fountain's governor or optional continuity block as configured active effects under this launcher. `NEX5_GOVERNOR_OFF=1` makes the former explicitly OFF; the latter is default 0. HUD is presentation only. Current process flags, backfill completion, worker state and downstream threshold outcomes remain UNKNOWN.

G-109 remains independently relevant: it concerns the active chat caller bypassing `NEX5_RUT_MIRROR_OFF` if set; it is not evidence that the governor is on. No flag or code changed.


## 37. Sentience 5.5 action prototypes do not form an integrated Sentence Code pipeline

Cross-repository historical evidence, kept separate from NEX: `Cognitive_Reasoning_Node` captures user instructions into a directive state but its `_async_perform_reasoning()` LLM payload omits that directive. `Behavior_Execution_Node` independently asks an LLM for `{action_type,target,parameters,confidence}` and writes the result into a behavior log as 'executed'; the inspected `_apply_action()` is only database/log recording. `Cognitive_Control_Node.evaluate(dict)` independently makes a rule-based approval decision but no call from Behavior_Execution_Node was located. `Action_Execution_Node.execute_action(dict)` is standalone; local rule checks use `force` and `ethical_score`, optional LLM advice is advisory, and `_perform_action()` is a random boolean placeholder. It does not implement CentralColumn's `assess_relevance/process` interface.

`The_Central_Column.py` offers a generic `Signal(origin, content, context)` and a broadcast protocol, but the action-related classes do not implement that protocol. `Orchestrator.py` is a different simple console orchestrator and does not assemble CentralColumn plus ActionExecutionNode. The repository therefore contains separate directive, proposal-shaped, approval and execution-shaped fragments, not a connected end-to-end compiler/executor chain. No typed canonical Sentence Code was located. This is historical Sentience_5.5 evidence only; it is not NEX runtime architecture.
