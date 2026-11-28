# NEX sentence-to-tool wire trace — 2026-11-28

**Scope:** Stage B ToolCaller → ToolRegistry → arithmetic operation → response-context injection.  
**Repository:** `kron777/Nex_v5.0`  
**Method:** source trace plus isolated tests; no live service or database access.

**Historical implementation status at main snapshot `5ba30077` (before PR #369 merge):** the bounded correction below was still a candidate at that snapshot; the legacy query-to-code fallback, regex import blacklist and subprocess execution were then present. This paragraph is historical, not the current-main status. PR #369 subsequently merged on 28 November 2026; see §9 for exact post-merge evidence.

## 0. Governing objective and architectural boundary

The target pathway remains: human sentence intake → cognitive interpretation through the existing Mind Aspects → the existing Sentence Code representation → Recursive Extrapolator → executable interfaces → verified result.

The Mind Aspects contribute cognitive interpretation. The Tibetan mind map is a model of those aspects, not an action-control authority: an aspect must not gate, score, block or veto an action merely because of its place in that map.

This increment does not recreate, replace or claim to wire the Sentence Code or Mind Aspects. It hardens one legacy arithmetic tool interface downstream of sentence intake. It is supporting work on an existing execution edge, not evidence that the complete governing pathway is operational.

## 1. Existing wire

The inspected path in `gui/server.py` is:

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

This is an actual language-triggered capability route. It is not a general sentence compiler and does not synthesize arbitrary machine instructions. The current ToolCaller uses keyword patterns to select among web fetch, arithmetic and belief retrieval.

The original note's empty-belief-list concern is withdrawn: current main's ToolCaller.should_use_tool() accepts only the raw query, and gui/server.py calls it with one argument. The ToolCaller selects from the user's sentence; retrieved belief_text is assembled separately and later injected into the response context. No belief-list parameter or no-beliefs fallback exists in the current API. Whether tool selection should use retrieved context is a design question, not an established defect.

## 2. Defect found at the execution boundary

Before this increment:

- `ToolCaller` selected `python_exec` for calculation-like wording.
- `build_tool_kwargs()` passed the original sentence as `query` and an empty `code`.
- `ToolRegistry._python_exec()` replaced empty code with the query and passed it to `python3 -c`.
- The import blacklist was regex-based and therefore not a reliable execution sandbox; Python expressions such as dynamic imports are not stopped by a blacklist that only searches for import statements.

The sentence was therefore being treated as source code rather than being translated into a bounded operation.

## 3. Bounded correction implemented by PR #369 (merged 28 November 2026)

PR #369 implemented the following bounded correction:

1. Selects the tool only when a recognised sentence prefix contains a numeric expression.
2. Extracts the expression using a strict character allowlist and syntax parse.
3. Passes an explicit arithmetic expression, never the natural-language sentence, to the registry.
4. Interprets a small AST allowlist in-process; it does not call `exec`, `eval`, `compile`, or a subprocess.
5. Allows numeric constants, bounded arithmetic, unary signs, a small allowlist of `math` constants/functions at the registry boundary, and `print(expression)`.
6. Rejects imports other than `math`, attribute traversal, file access, dynamic imports, assignments, loops, oversized expressions and excessive exponents.
7. Rejects query-only invocation instead of silently treating the query as code.
8. The sentence-level extractor is deliberately narrower than the registry: it accepts numeric operators only, not `math.*` function/constant names. Its input is capped at 990 characters and 61 AST nodes before the registry's 1,000-character/64-node limits are reached.

The output still follows the existing ToolResult → response-context path. No new node or execution authority was introduced.

## 4. Tests added and merged in PR #369

- Safe arithmetic returns the expected numeric result.
- `math.pi` and bounded `math.sqrt` work.
- OS/sys imports, dynamic imports, file access, assignments, loops and excessive exponents are rejected.
- Query-only input is rejected by the registry.
- A natural-language calculation sentence is traced through ToolCaller, ToolRegistry and response-context formatting, then through the Flask `/api/chat` route into the actual voice request prompt.
- A sentence containing a dynamic-import payload is not selected as a calculation operation.
- Oversized expressions are rejected before AST parsing, parser recursion failures become non-selection, and the sentence-level AST node budget is enforced.

Exact-head workflow `46119302748` passed on `f9bd490eebab6c82f1a3704f7527291ff5489869`: 2,930 passed, 7 skipped, 62 subtests; baseline and disposable sandbox checks passed; mind-map check reported 30 nodes, 0 unverified, 14 dark and 2 blocked. Main snapshot `18c8f06171e1de35c3210831a49b63d0e2487af0` subsequently passed workflow `46153028417` (`pytest`) at 14:13 UTC.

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

This is a narrow safety and dataflow correction, not completion of the human-sentence-to-machine-code objective. It covers simple arithmetic only. The next step is to design and test a typed intermediate operation representation for broader capabilities, with explicit schemas, provenance, preconditions, approval policy and post-execution verification. It must reuse the existing capability and governance boundaries rather than introducing a second execution framework.

## 7. Sentience 5.5 comparison — useful sketch, not a working execution bridge

The inspected Sentience 5.5 source provides three relevant but separate pieces:

- Voice_Interaction_Node.submit_command() queues a raw string; _generate_response() places it in a simple LLM prompt. No structured Sentence Code or machine-operation representation is produced in this path.
- Action_Execution_Node.execute_action() accepts a pre-structured dictionary and performs simple rule checks plus optional LLM advice. Its _perform_action() is explicitly a placeholder that returns a random simulated success value. When its local LLM is unavailable, the advisory fallback reports is_safe=True; that fallback must not be copied into a real execution authority.
- Interaction_Interface_Node receives a control dictionary and maps a few action labels to canned response strings such as task_execution_started. It emits a versioned interaction frame, but does not itself perform the requested task.

These are valuable architectural sketches of voice intake, structured action envelopes, safety review and interaction feedback. They are not an integrated human-sentence-to-machine-execution pipeline. The present NEX arithmetic route is more concrete at its narrow terminal sink, but is not a general operation compiler. Neither source justifies claiming the full target is already operational.

## 8. Governance

No cognitive node, prompt policy, salience threshold, database schema, feature flag, frozen S-01–S-25 register, M1.8 content, or M0/M1 gate order was changed. The change narrows the existing arithmetic tool boundary and adds isolated tests only.


## 9. Post-merge status and correction — 28 November 2026

PR #369 merged at 07:21:56 UTC (merge commit 194c75c313e695b60f61d1f02b16f99434e2847d). Its exact head passed workflow 46119302748 before merge: 2,930 passed, 7 skipped, 62 subtests; baseline and disposable sandbox checks passed. The later main snapshot 18c8f06171e1de35c3210831a49b63d0e2487af0 passed pytest workflow 46153028417 at 14:13 UTC.

Current main now contains the bounded in-process arithmetic AST interpreter described in §3. The legacy query-to-code fallback, regex import blacklist and subprocess execution described in §2 are historical pre-merge behavior, not current behavior.

Correction to §1: the current ToolCaller API takes one query argument; the GUI calls should_use_tool(prompt), not should_use_tool(prompt, []). The previous empty-belief-list/no-beliefs-fallback claim was inaccurate for current main and is withdrawn. Tool selection is based on the raw user sentence; belief context is assembled separately for response composition.

The autonomous Fountain/fire-path tool caller remains unbuilt. Current theory_x/stage6_fountain/generator.py contains no ToolCaller, ToolRegistry, python_exec, web_fetch or beliefs_query references. The separate observation_reports/fire_path_tools_SCOPE.md remains a read-only scope note; it is not approval to arm tools from autonomous fires.


## 10. Post-characterization: successful capability result followed by chat gap refusal (28 November 2026)

NEX main source snapshot: 18c8f06171e1de35c3210831a49b63d0e2487af0.

The GUI route executes the ToolCaller/ToolRegistry selection at gui/server.py:1912-1948, then appends a successful ToolResult prompt block into belief_text. Later, the normal chat grounding gate counts only tier-labelled entries using belief_text.count("- [Tier") at line 2048. The tool block itself is not tier-labelled. A non-probe, non-social Technical turn with insufficient tier entries returns the graph-gap refusal before voice prompt assembly at line 2514 and voice invocation around line 2567.

Draft PR #459 adds the missing non-probe Technical-register characterization. On exact head db4a22d0078844992829613dbb9a4a90eb4a51e9, workflow 46186063413 passed **3,078 passed, 7 skipped, 86 subtests**. The disposable test sandbox probe passed and the baseline script reported OK. The test observes one successful arithmetic execution (17 × 23 = 391), followed by the configured gap refusal, tool_used: null, and no voice request.

This is a response-grounding / execution-order distinction, not proof of an unsafe state-changing action. The present arithmetic operation is pure. The other Stage-B capability, allowlisted HTTP GET, does make an external network read. The gate is not an execution approval boundary. The source's tool_prompt_injected trace event is emitted when the result is staged in local belief_text, not when the model has consumed it; the early refusal bypasses chat_prompt_ready and the voice call.

No fix is proposed. Whether a valid ToolResult should count as grounding evidence remains undecided. Do not increment the belief count with tool text or treat arbitrary tool output as a belief. A future approved design should encode capability evidence explicitly with provenance and a trust class, separate from beliefs. No defect ID is assigned without a decision on intended behavior. Host occurrence remains UNKNOWN.

## 11. Cognitive interpretation versus the executable-capability selector (28 November 2026)

On current NEX main, the inspected chat capability call is ToolCaller.should_use_tool(prompt). The selector receives the raw human sentence, uses bounded language patterns and returns a capability name. It does not receive a typed Sentence Code object or a Mind Aspect result on this call chain. Existing faculty outputs are independently assembled into Chat's response context; the inspected source does not show them feeding the capability selector.

The mind map is intentionally non-runtime. mind_map/MIND_MAP.yaml declares descriptive-only status, and mind_map/mind_map.py::check_descriptive_only() rejects runtime imports/reads and action-authority fields. tests/test_mind_map_policy.py locks these boundaries. The development DAG and RDO tooling are external engineering instruments, not NEX cognitive action authorities.

The inspected NEX call chain therefore establishes three distinct surfaces:
- faculty interpretation/context, assembled for natural-language composition;
- a narrow heuristic sentence-to-capability selector for three existing Stage-B tools;
- a ToolResult response-context block.

The trace does not establish an end-to-end typed Sentence Code → Recursive Extrapolator → validated capability → approved execution → verified outcome path. The existing Sentence Code representation may have a disconnected producer or consumer elsewhere; this focused trace has not located that connection, so global absence remains UNKNOWN.

A comparison with Sentience 5.5 at 1767acf1fdb321d046261eb3c3059084c85fc0c8 shows raw-string voice intake in Voice_Interaction_Node.py:152-162, a separate dictionary-based Action_Execution_Node.execute_action() at line 113, and placeholder simulated execution in _perform_action() at line 157. The inspected Integration_Node is a latest-value aggregator and does not itself connect those paths into a verified sentence-to-action pipeline. These are sketches, not a validated substitute.

Next research target: locate the existing Sentence Code owner/schema and trace one ordinary sentence through its existing Mind Aspect interpretation, typed representation, Recursive Extrapolator and the first real capability boundary. Preserve separate validation, approval, execution and verification transitions. Start with a read-only or pure fixture; no new autonomous caller, operation store or authority change is warranted in Phase 0.


## 12. Typed thought packets versus machine-operation representations (28 November 2026)

On current main, `ThoughtPacket` is the input contract for belief-substrate ingestion. It carries content, source node, confidence, optional branch and metadata. Fountain, Stage 2, Synergizer, CounterfactualNode, ThrowNet and the reshape resolver construct/re-submit these packets. `CoherenceGate` checks candidate thought content and routes it through ACCEPT / REJECT / HOLD / RESHAPE handling. Its documented exception fallback is ACCEPT, so it must not be described as an execution-approval boundary.

This is distinct from Stage-B:
- ToolCaller selects a bounded existing capability from the raw chat sentence.
- ToolRegistry runs that selected capability.
- ToolResult describes output after execution.

It is also distinct from RDO: `objective.v1` is an advisory engineering objective. The schema description explicitly says input obligations are proposals; the intake validator rejects payload fields for reconciliation outcomes, evidence claims, approval flags and arbitrary execution instructions. The Recursive Extrapolator expands these engineering obligations, not the user's NEX runtime sentence into a machine action.

No general typed Sentence Code object, owner/schema or complete producer-consumer path was established by this selected-path trace. Global absence remains UNKNOWN.

## 13. Existing chat faculty network and duplicate evidence-count experiment (28 November 2026)

The current-day `NEX_CHAT_FACULTY_WIRE_MAP_2026-11-28.md` records thirteen ordered faculty/context blocks and source-level cross-faculty interactions. The relevant source was rechecked against the current main descendant. These are real bounded reads, dependencies, prompt-context contributions and optional salience carry. They are not an unrestricted recursive network and do not possess machine-action authority. Default-off flags are not proof of current host activation; that remains UNKNOWN.

PR #460 studies another reader-to-reader interaction. The membrane's normal OUTSIDE RAG and Stage-B `beliefs_query` use the same retriever with no side filter. Their independent reads can select the same belief ID, then both format it as a `- [Tier` line. The route gap gate counts tier lines, not distinct IDs. The component-level fixture demonstrates shared IDs and duplicate formatting. A full route fixture is intended to show the potential effect against the Technical minimum of two, using one unique seed in an isolated substrate. Exact-head workflow 46187314674 completed successfully on 6b016802831350ff1cf1cf1c19c99fb49e3964b2: 3,079 passed, 7 skipped, 86 subtests; disposable sandbox probe and baseline check OK. The full-route fixture confirms a single unique belief can be represented twice, produce two tier markers and reach the mocked voice request. This is fixture-level evidence only; live host occurrence and impact remain UNKNOWN. No runtime change or defect declaration.

The next evidence step is the exact-head result. If it passes, document the narrow fixture behaviour, then decide whether this is an intended evidence-count contract, a test-only artefact, or a candidate defect requiring source-specific provenance and distinct-evidence counting. Do not silently alter counts or combine arbitrary tool output with belief evidence.


## 14. Expanded Sentience 5.5 action-surface comparison (28 November 2026)

Current separate-repository source snapshot: `kron777/Sentience_5.5` main `1767acf1fdb321d046261eb3c3059084c85fc0c8`. Do not conflate it with `kron777/Nex_v5.0`; its own `NEX_REVIEW.md` carries an explicit one-repository-only warning and its reviewed historical snapshot is `61adb34`.

A second pass corrected the scope of §7: the repository also contains Cognitive_Reasoning_Node, Cognitive_Control_Node, Behavior_Execution_Node, Control_Node, Hardware_Interface_Node and Interaction_Interface_Node, beyond the three initially inspected modules.

The inspected surfaces are distinct:
- VoiceInteractionNode queues a raw string and places it into an LLM response prompt.
- CognitiveReasoningNode assembles LLM input from state dictionaries and extracts action-shaped fields from JSON output; its `perform_reasoning()` schedules a coroutine and does not retain, await or publish the returned tuple in that wrapper.
- CognitiveControlNode accepts a pre-structured directive dictionary and returns an approval boolean; no call from the inspected BehaviorExecutionNode path is shown.
- BehaviorExecutionNode accepts generic state dictionaries, asks an LLM for action fields, and records them with an `executed` note in SQLite; its inspected apply path does not call a hardware interface.
- HardwareInterfaceNode accepts JSON commands and its execution method performs only a simulated sleep before emitting `status=executed`; no physical driver call appears in the method.
- ControlNode emits a `/control_output` JSON message; InteractionInterfaceNode emits canned acknowledgements, including `task_execution_started`, not a verified task result.
- ActionExecutionNode is a separate dictionary-based path whose action method randomly simulates success. The generic CentralColumn Signal notebook is not shown connected to voice intake or a verified executor.

The current repository's seven tests cover focused judgement, idle, bind exposure, abstention, crawler code execution, doctrine correspondence and credential harvesting. They do not establish one full voice-sentence → typed operation → capability validation → approval → real actuator → verified physical outcome path. The ROS launch file declares nodes/endpoints but is not runtime wiring evidence. No ROS graph, robot, external endpoint or hardware was exercised.

**Interpretation:** more action-shaped scaffolding exists than the first comparison showed, but an integrated verified sentence-to-actuator path remains unproven. Treat this as comparative research only, not a remediation plan for Sentience 5.5 and not a substitute for the existing NEX Sentence Code. NEX's owner/schema for that representation remains UNKNOWN. Maintain the interpretive Mind Aspect / descriptive-only Mind Map boundary; validation, approval, execution and verification remain separate.

Next: resume source-first discovery in NEX v5.0, locate the existing Sentence Code producer/schema/consumers, and trace one sentence to a pure/read-only capability with a verifiable result. Do not create a replacement representation or autonomous caller in Phase 0.


## 15. ExecutiveControl intent/register path: implemented classifier, deliberately bypassed chat caller (28 November 2026)

A follow-up to §11 was triggered by the older `SPECIFICATION.md` §5 statement that the Soul loop's `intend` stage classifies query intent. Current main has a concrete `theory_x.executive_control.ExecutiveControl` class that scores lexical/pattern signals for Analytical, Technical and Philosophical registers and applies a session continuity bias. It returns a `voice.registers.Register`, not an operation object, action schema or capability request.

The base `voice.registers.classify()` remains a stub returning Conversational. `gui/server.py` imports and constructs ExecutiveControl and registers it as a process-lifetime Theory X SentienceNode. However, the active `/api/chat` route chooses a caller-supplied register or hardcodes Philosophical; it does not call `_executive.select()` or `classify()`. The source comment identifies this as a deliberate 29 May 2026 Philosophical-default experiment. Commit `b4883ed7d85d38d31b9c5df562209ead0c5170f0` records the Philosophical default as a deliberate win and says restoring the ExecutiveControl branch is a reversion.

`tests/test_executive_control.py` covers the standalone classifier and `tests/test_gui.py` covers the Philosophical default plus explicit register override. The former does not prove the latter calls it. This is not a defect verdict and no register change is proposed.

The classifier is for voice presentation, not the user's typed machine operation. Keep it distinct from Mind Aspect interpretation and from Stage-B ToolCaller. The Mind Aspects remain interpretive/context contributors; the Tibetan Mind Map remains descriptive only. The existing general Sentence Code owner/schema and its consumer path remain UNKNOWN.

Method refinement: a class definition, import, process registration and standalone passing tests are separate evidence levels. Confirm the route call, actual arguments, returned value, downstream consumer and resulting effect. Recover commit history before changing a deliberate bypass that an older architecture note still describes as planned.


## 16. Full /api/chat intent-like classifier order and the missing typed operation wire (28 November 2026)

Current NEX main snapshot: `18c8f06171e1de35c3210831a49b63d0e2487af0`.

The route contains several distinct sentence readers; their outputs are not interchangeable:
- Stage-4 QueryRouter classifies INSIDE/OUTSIDE and selects a retrieval path; INSIDE may return a Philosophical register hint.
- ExecutiveControl is a lexical/pattern voice-register classifier, but the current route bypasses it in favour of the documented Philosophical default (see §15).
- `_is_instruction_query()` is a boolean bypass for the VoiceEngine substrate path on selected mechanical/factual queries; it is not a tool parser.
- Stage-B ToolCaller reads the raw prompt, returns one of three bounded capability names, derives tool-specific keyword arguments, and ToolRegistry executes. It does not receive faculty outputs, the membrane's retrieved belief text or ExecutiveControl's result.

Order from source: initial register → membrane retrieval route → Stage-B ToolCaller execution/result staging → register hint → Technical thin-belief response gate → optional VoiceEngine substrate branch (where `_is_instruction_query` may skip it) → later ordered faculty-block composition → VoiceClient prompt/reply. The normal prompt faculty set contains thirteen blocks; these are downstream interpretation/context contributions, not upstream ToolCaller inputs or action-control gates.

The route-order evidence explains the already-passing fixture characterizations:
- PR #459: successful pure arithmetic can occur before the Technical response-grounding gate returns a refusal.
- PR #460: the same distinct belief can be formatted twice by normal OUTSIDE retrieval and `beliefs_query`, clearing the two tier-marker threshold in an isolated fixture.

No change to either behavior is proposed. The distinction is response grounding versus operation execution, not approval. A future typed operation representation must remain separate from query route, register, substrate retrieval bypass, ThoughtPacket, ToolResult and RDO objective/obligations. The actual Sentence Code owner/schema remains UNKNOWN.

No Mind Aspect is added as a gate, score, veto, permission or approval authority. No runtime source, flag, schema, prompt policy or database changed.


## 17. Recovered opcode/sentence-skeleton work is an output grammar, not a user-operation IR (28 November 2026)

Sister research repository snapshot: `kron777/Nex_v5.0_research` main `b9ca75d8076d09b9facd338fb7801932d986b3d3`. Its README defines the corpus as NEX5 decipherment work, with structural classification, distributional analysis, source/target mapping, falsifiable predictions and verification; it says decrypt before modifying and do not engineer NEX runtime until the protocol is mapped in NEX-native grammar.

The key artifacts are directional:
- `A5_sentence_skeletons.txt` explicitly extracts function-word skeletons from `fountain_insight` generated text (238 structures). These are observed output forms.
- `nex5_opcode_verification.txt` checks the relation between five generated Fountain template types and preceding sense/Fountain conditions. It does not test incoming user-sentence compilation.
- NEX `decryption/classifier.py` explicitly labels itself a template/register classifier for Fountain output. `classify_text()` returns a generated-text category; `probe_runner.py` waits for a new `fountain_insight` belief, classifies it and stores the probe result. The `decryption/` README states this tooling characterizes behavior rather than driving the live fire loop.
- `Phase1_ACTION_decryption.txt` scans NEX's own 205 historical chat responses; 69 contain first-person action markers, 93% reactive to direct user questions. Most are declarations/negations, not enacted operations. Eight historical Fountain ACTION labels were false positives against the current output classifier.
- `Phase2_UNRESOLVE_subopcodes.txt` uses ACTION_PROPOSAL for a four-fire phase inside an autonomous generated question episode; its report says the 2.5-hour episode had no user messages. This is an internal language-arc label, not an operation request or execution record.
- `Phase2_TRANSLATE_note.txt` identifies TRANSLATE with SIMILE source/target metaphor mapping, not user-language-to-machine-code.

This research is valuable as a native grammar for NEX's own generated language and the conditions that shape it. It does not define an incoming-sentence AST/IR or prove a connection to Mind Aspect interpretation, RDO Recursive Extrapolator, capability validation, approval, execution or outcome verification. The existing user-facing Sentence Code owner/schema remains UNKNOWN. Do not repurpose output opcodes or sentence skeletons as a user-operation contract.

The next study remains NEX input-side producer/consumer discovery, with directionality as the first test: generated language classification versus encoding a user's requested task. No NEX runtime change or authority change is proposed.


## 18. Opcode “operation types” are temporal classes of generated output, not machine execution types (28 November 2026)

Follow-up to §§14 and 17 after reading the full Phase 2 taxonomy and UNRESOLVE/ACTION sections.

`Phase2_SYNTHESIS.txt` defines five “operation types”: REGISTER, INTERRUPT, REACTIVE, REG-SATURATING and EPISODIC-ARC. These classify the cadence/trigger/sequence behavior of generated Fountain/chat output. They do not represent machine operations with typed arguments, preconditions, side-effect classes or permission semantics.

The Phase 1 ACTION row is explicit: in the historical corpus it is user-triggered self-description (identity claims, capability limitations, behavioral commitments), with no outward action on external objects. “Reactive-single” means one textual response per user probe. The lone COMMITMENT_SINGULAR sample answers an explicit “only DO it!” user instruction with “I will adhere”; the evidence records a linguistic commitment, not that any task ran.

ACTION_PROPOSAL is a four-fire phase inside the UNRESOLVE generated question episode (“Why don't I catch/check the dip?”). Its report says the 2.5-hour episode occurred without user messages. It is a grounded, forward-facing question within an internal narrative arc, not a ToolCaller request or execution record. The taxonomy's final EPISODIC-ARC type is therefore also not interchangeable with RDO development work packages or runtime action execution.

This narrows the previous conclusion: the old research contains output-form and self-generated proposal/commitment patterns, but it does not demonstrate the incoming user sentence becoming a typed machine operation. Keep that research as prior art; do not relabel or transplant it as an execution IR.

No NEX runtime code, feature flags, schemas, tests, prompt policies, databases or authority changed.


## 19. RDO objective.v1 is typed development intake, not runtime Sentence Code (28 November 2026)

Current NEX main: `18c8f06171e1de35c3210831a49b63d0e2487af0`.

RDO provides the closest structured human-request representation found so far. Its `rdo.objective.v1` schema preserves `original_text` and a separate caller-supplied `intent`, plus source/owner, scope, constraints, exclusions, assumptions, acceptance criteria, 1–200 typed seed obligations, typed relationships, bounded reconciliation signatures and max_depth 0–4. The adapter validates these fields and stores revisions append-only. It does not derive seed obligations by parsing `original_text`; the structured seeds and relationships are required input.

The deterministic RDO then converts the supplied seeds to `Obligation` objects and runs its engineering decomposition/reconciliation/prioritisation pipeline. The Recursive Extrapolator expands a development graph and emits candidate work packages; it does not execute them and is not a runtime sentence-to-actuator compiler. The GUI chat path does not call objective intake.

The authority boundary is explicit: objective payloads exclude reconciliation outcomes, evidence claims, approval flags and arbitrary execution instructions. Context items start unmapped/review-required; execution readiness is blocked while context remains unmapped. Work-package eligibility is advisory and Stage-7 human review is separate. Reviewed-seed lineage can preserve proposal-selection approval provenance, but that is not runtime action approval.

Thus RDO is a valuable typed engineering-intake precedent (especially for preserving wording, intent, provenance, constraints, acceptance criteria and bounded decomposition), but it cannot be silently reused as the runtime Sentence Code. Keep engineering obligations and operating-environment operations semantically distinct. No runtime change or authority change.


## 20. Current-main capability test coverage is narrow; route fixture uses probe bypass (28 November 2026)

NEX main snapshot: `18c8f06171e1de35c3210831a49b63d0e2487af0`.

`tests/test_tools.py` has 40 test methods and confirms exactly three ToolRegistry capabilities: allowlisted HTTP GET, bounded arithmetic AST interpretation and read-only beliefs retrieval. It covers selection, tool arguments, target restrictions, AST safety, URL allowlisting/redirects and ToolResult formatting. Its `test_calculation_sentence_traces_through_registry` directly calls ToolCaller and ToolRegistry; it is a component trace, not a Flask route test.

`tests/test_gui.py` has 11 test methods. Its only current-main Stage-B route fixture, `test_chat_calculation_uses_safe_tool_wire`, posts `calculate 15 * 37` to `/api/chat`, confirms `tool_used=python_exec` and checks the mocked voice prompt contains `Result: 555`. It explicitly sets `is_probe=True`, so it does not cover the ordinary Technical thin-belief refusal path. Draft PR #459 adds that separate non-probe route characterization (workflow 46186063413 passed: 3,078 passed, 7 skipped, 86 subtests). Draft PR #460 adds duplicate retrieval characterization (workflow 46187314674 passed: 3,079 passed, 7 skipped, 86 subtests).

This test inventory supports the narrow three-capability implementation, not a general operation compiler. No tests in these inspected files cover Mind Aspect inputs to operation selection, a general typed operation IR, action approval, an actuator/state-changing tool, or independent external/physical outcome verification. Do not infer these from passing unit or probe-route fixtures.

No runtime/test code or authority changed. Continue locating the existing Sentence Code producer/schema and callers; preserve the separation from output grammar, RDO engineering work and response-grounding gates.


## 21. Stage-B registry/caller are wired in the tracked normal run.py boot path (28 November 2026)

On NEX main 18c8f06171e1de35c3210831a49b63d0e2487af0, run.py reaches its “Tool use” boot stage, constructs ToolRegistry(readers["beliefs"]) and ToolCaller(registry), attaches both to AppState, then calls create_app(state, ...). The alternate build_state factory also defaults with_tools=True. GET /api/tools/available exposes the registry inventory.

This confirms source-level normal boot wiring—not merely a test fixture or optional manually attached instance. The three registered capabilities remain allowlisted HTTP GET, bounded arithmetic AST and read-only belief retrieval. /api/chat calls ToolRegistry.execute() directly following raw-sentence heuristic selection; no separate human-approval step is visible on this path. The actual capability set is limited: no shell, filesystem-write, arbitrary Python or robot actuator tool is registered. HTTP GET is an external network read; arithmetic is pure and belief retrieval is read-only.

Do not overstate this as live host observation. No user machine process/environment/request was inspected. This pass establishes the tracked startup implementation only. It also does not alter §177's test boundary: current-main GUI tool test uses is_probe=True; PR #459 is the separate normal Technical gap-gate fixture.

No runtime behavior or authority changed. The remaining unknown is not “are the current three capabilities wired in the repo?”—yes, by source. It is “where is the typed user-operation representation upstream of capability selection, and how would a broader side-effecting capability be validated, approved, executed and verified?” Continue with that direction; no new tool or autonomous caller.


## 22. Chat ingress to Stage-B consumes the same trimmed prompt string, with no typed request object (28 November 2026)

Current NEX main: 18c8f06171e1de35c3210831a49b63d0e2487af0. The exact POST /api/chat ingress in gui/server.py reads request JSON, takes the prompt field, defaults missing/falsy input to an empty string, strips surrounding whitespace and rejects empty text with HTTP 400.

That same trimmed string is then persisted as the user message, supplied to the Stage-4 membrane QueryRouter, and passed to Stage-B ToolCaller.should_use_tool(prompt). Separate register and is_probe fields affect presentation/test routing; neither is an operation schema. No typed sentence AST/IR, operation identity, typed argument envelope, precondition, side-effect class or approval requirement is constructed before Stage-B selection on this route.

The source order is HTTP JSON → trimmed prompt → session persistence/membrane retrieval → raw-prompt ToolCaller selection → tool-specific kwargs → ToolRegistry execution → ToolResult staged in belief_text → later Technical response-grounding gate → downstream voice/faculty composition. Mind Aspect context is added later and is not an input to ToolCaller. Membrane classification and Stage-B selection therefore read the same string for distinct purposes.

This establishes a narrow, real text-to-capability bridge but not the general Sentence Code. The only representation established at ingress is the string itself. A separate Sentence Code may exist elsewhere; global absence remains UNKNOWN.

No runtime change, defect ID or new parser proposed. Preserve Mind Aspect interpretation / typed operation / capability validation / approval / execution / verification separation.


## 23. Tracked speech path is outbound Kokoro TTS, not demonstrated inbound transcription (28 November 2026)

Current NEX main snapshot: 18c8f06171e1de35c3210831a49b63d0e2487af0.

SPEECH.md describes NEX speaking her own crystallized observations via Kokoro TTS. The tracked speech package contains synthesis, playback, voice state/configuration, a queue consumer and an on-demand text-to-speech interface. The GUI exposes /api/speech/speak and /api/speech/stop. tests/test_speech.py covers quiet hours, queueing, deduplication, flush/pause and shutdown around synthesis/playback using stubs.

The inspected speech/ and voice/ inventories do not show an inbound ASR/STT module or microphone-to-transcript route. /api/chat accepts a text prompt; /api/speech/speak accepts text for playback. This is a scoped source finding only: it does not establish what the user's browser/OS or an external application may do before submitting text, nor exclude experiments in other repositories/untracked files.

For the current sentence-to-operation trace, NEX's verified ingress is text. If spoken commands are later in scope, trace audio capture → transcription → transcript provenance/correction → text request hand-off independently. Outbound TTS does not imply inbound speech understanding. No new audio integration or runtime change.


## 24. Consolidated source-evidence map and next milestone (28 November 2026)

Current NEX main baseline: 18c8f06171e1de35c3210831a49b63d0e2487af0. See INDEX §181 for the full stage matrix.

Condensed result:
- Verified text intake is POST /api/chat's trimmed prompt string.
- Mind Aspect/faculty interpretation is later prompt context, not a Stage-B selector input; the Tibetan Mind Map is descriptive only.
- Membrane classification and ExecutiveControl/register logic are separate route/presentation readers; neither is an operation IR.
- Existing Sentence Code owner/schema/producer/consumer remains UNKNOWN.
- RDO objective.v1 is structured engineering intake and its Extrapolator produces development obligations/work packages, not runtime operations.
- Sister-repo opcodes/sentence skeletons classify NEX's generated output, not user commands.
- Stage-B is normal-boot wired and has exactly three bounded capabilities: allowlisted HTTP GET, bounded arithmetic AST, read-only belief retrieval. The ToolCaller reads raw prompt text and selects via patterns.
- No separate approval step is visible for these bounded current tools, but this must not be generalized to state-changing/embodied operations.
- ToolResult is a post-execution result envelope; no general pre-execution operation IR or postcondition verifier is established.
- Current-main GUI tool test uses is_probe=True; draft PR #459 separately covers non-probe Technical gap refusal. The exact test evidence and current documentation CI status remain separately qualified.

The next milestone is location and proof of the existing Sentence Code producer/schema/consumer, not tool expansion. If it cannot be found in authoritative material/source, keep UNKNOWN and report the exact surfaces examined. No new framework, autonomous caller, actuator or authority change belongs in Phase 0.
