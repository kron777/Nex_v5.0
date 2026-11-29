# NEX Sentence Code artifact locator — 29 November 2026

**Repository:** `kron777/Nex_v5.0`  
**Evidence snapshot:** `main` at `b0b1171dce7757daa20ce1f417de2530b789b6cc`  
**Purpose:** locate and distinguish the user's existing Sentence Code and Mind Aspect artifacts without recreating or re-specifying them.  
**Scope:** source tree, selected architecture documents, current chat-faculty wire map and the bounded chat-to-tool path. No runtime, host, database, flag or policy change.

## 1. What is already present

- `mind_map/MIND_MAP.yaml` is the source of truth for the Tibetan mind map. It explicitly says the map is descriptive only: no node may gate, score, block or veto an action. The generated diagram is not runtime authority.
- The map contains 30 actual nodes (plus four structural void/arm placeholders). Source kinds: 18 composite, 7 direct-file, 3 explicitly absent and 2 inferred. Evidence classes: 14 implemented, 5 measured, 9 static, 1 unknown and 1 inferred. Twelve are marked `dark` (code exists and is tested but nothing in the live loop invokes it); two are marked `blocked` (absent by principled refusal). Thus the map is a descriptive inventory with mixed implementation/live status, not evidence that all 30 aspects are operational.
- `research/NEX_CHAT_FACULTY_WIRE_MAP_2026-11-28.md` traces thirteen chat-faculty blocks (operator, operator anchor, compassion, compass, equanimity, apramada, virya, sraddha, prasrabdhi, affect carry, conversation memory, spectrum and tag) into prompt assembly, with explicit source dependencies and per-faculty authority boundaries.
- The faculties' source modules contribute interpretation, stance, context and retrieval. They are not one generic emotion/morality score and do not form an action-approval service.

### Map metadata discrepancy

The map's `meta.policy.source` text lists only `file | absent | composite`, while `mind_map/mind_map.py` defines `SOURCE_KINDS = (\"file\", \"absent\", \"composite\", \"inferred\")` and the current map uses `inferred` for `p7_valence` and `p12_selfreport`. The validator accepts those values; the prose legend was stale. G-94 was corrected by PR #470 at `fa9cf508b21c48824fbf585ec9c77606caf2b743`; the legend now lists `inferred`, and a policy test keeps it aligned. Exact-head workflow `46230924363` passed 3,079 tests, 7 skipped, 4 xfailed and 86 subtests.

## 2. The Sentence Code locator gap

The user has explicitly said the Sentence Code representation already exists and must be wired rather than recreated. This trace therefore treats its existence as a user-supplied project constraint.

However, this source pass has not yet pinned its canonical path, schema/type, version, producer or consumer. The recursive Git tree for the evidence snapshot contains 1,086 entries, including 311 files under `theory_x/`; none of the inspected paths is named `sentence_code`, `SentenceCode` or a sentence compiler. The GitHub repository listing reports `is_code_search_indexed=false` for `kron777/Nex_v5.0`, so zero code-search results are not evidence either way. The correct status remains **not yet located**, not **does not exist**.

The next search must identify the artifact by its actual source references, schema and consumers, not by inventing a plausible new class or filename. Search the current source and prior authority documents for its producer, representation fields, versioning, persistence (if any), and the code that consumes it.

## 2A. Earlier continuity-branch cross-check

The remote `claude/nex-continuity-wire` branch was checked at `aaa11df02d744c51c1521efc13eee24008d9bbed` (782 tree entries) and compared with main at `b0b1171dce7757daa20ce1f417de2530b789b6cc` (1,090 entries). The branch-only Phase 0 artefacts include `CONTINUITY_WIRE.md`, Chat composition/route audits, a producer-consumer trace tranche, self-continuity semantics, open-problem/goal lifecycle, speech-queue producer/consumer census, dynamic-loop/boot wiring, Membrane provenance, prediction/surprise cross-faculty, and Stage 9/10 cognitive trace audits.

The selected branch documents were checked for Sentence Code / Sentience Code / opcode / machine-operation references. They describe important existing continuity and runtime wiring, but do not identify the canonical Sentence Code source path, representation type/schema, producer or consumer. The producer-consumer tranche explicitly says its inventory remains partial, does not complete the full `theory_x` inventory and cannot adjudicate unresolved Frozen V2.1/Founder approval questions.

**Limit:** this was a bounded review of the branch tree and its relevant Phase 0 documents, not exhaustive content inspection of every historical branch blob. It adds search coverage only; the correct status remains NOT LOCATED, not absent.

## 3. Similar names that are not the Sentence Code

| Artifact | Verified role | Why it is not a substitute |
|---|---|---|
| `SENTIENCE_PROGRAM.md` | Phased, dark-by-default functional-analogue engineering programme; explicitly avoids consciousness/sentience claims | Does not define a typed sentence-to-operation representation |
| `SENTIENCE_SYNTHESIS.md` | Draft conceptual memo; explicitly no code change; proposes a Cost-and-Trace Ledger | Proposal, not a shipped representation or executor |
| `theory_x/SENTIENCE_TRANSLATION_MAP.md` | Historical Sentience 5.5 node-to-NEX port crosswalk; last updated 9 May 2026; its method describes 100 Sentience source files and 74 classes | A cognitive-function port map, not a current sentence compiler or authority over frozen specifications |
| `research/NEX_CHAT_FACULTY_WIRE_MAP_2026-11-28.md` | Current source trace of thirteen chat faculties and prompt composition | Maps interpretation and prompt effects, not the Sentence Code itself |
| RDO `rdo.objective.v1` / Recursive Extrapolator | Versioned, external/advisory development-objective intake preserving `original_text` and submitted `intent`; typed obligation expansion, reconciliation and work packages | Excludes executable commands, deployment instructions and approvals; work-package eligibility is advisory; resume does not continue execution or grant approval |
| Stage B `ToolCaller` / `ToolRegistry` | Raw sentence heuristic selects bounded arithmetic, belief retrieval or allowlisted web retrieval | Narrow capability bridge; does not consume the Mind Aspect outputs or a verified Sentence Code |
| `theory_x.stage_world.commitments` | Regex parser records NEX-authored time-bound `I will...` statements as commitments/intentions for later evidence reconciliation | Reads NEX Fountain/chat output, not incoming human action requests; no command schema or executor; no live caller confirmed in `run.py` / `api_chat` |
| `decryption/classifier.py` and `decryption/probe_runner.py` | Classify generated `fountain_insight` output into eight language-template/register buckets; the probe runner waits for the next generated belief and records its class; the atlas aggregates output-template frequencies by experimental conditions | This is an observation/analysis harness for NEX-generated output. Its `ACTION` category is a first-person text-template label, not a typed operation, parsed human request, capability call or executable instruction |


### Fountain-output classifier — the `ACTION` label is not an action instruction

The `decryption/README.md` describes this directory as a probe/analysis subsystem that characterises NEX cognition from outside the live fire loop. `classifier.py` is explicitly a “Template and register classifier for fountain output”; its `classify_text()` returns one of eight textual categories, including `ACTION`, and `register_from_template()` maps that label to the `action` register bucket. The `ACTION` regex looks for first-person verbs in NEX-generated prose (for example “I track” or “I build”). It does not parse an incoming human sentence into an operation.

The source caller confirms the direction: `decryption/probe_runner.py` imports the classifier, waits for a new `fountain_insight` belief produced by NEX, classifies that output and records it in the probe database. `decryption/atlas_builder.py` aggregates the resulting output-template distributions by experimental condition. The probe runner can configure test conditions and seed synthetic prior-context beliefs, but the observed classification target is still generated Fountain text. This is evidence about NEX's output patterns, not a Sentence Code producer or consumer. Do not promote `ACTION`/opcode terminology from this research harness into machine-operation semantics.`

### Commitment parser — related language analysis, not operation code

`theory_x.stage_world.commitments.parse()` recognises NEX's own first-person statements (`I will`, `I'll`, `I am going to`, `I commit to`, `I promise to`) and turns them into a structured obligation record only when an explicit deadline is present; hedged/no-deadline statements become intentions. A record carries statement, obligation, optional named counterparty, deadline, and a narrow discharge classifier (`think`, `speak` or `uncheckable`). `scan()` reads `fountain_events.thought` and NEX-role chat messages; it does not parse user-role messages into proposed actions. A user/admin utterance may release an already-open obligation, which is a separate operation.

The expectation reconciler later evaluates whether NEX discharged the record using later Fountain thoughts or NEX replies in operator sessions. That is a semantic self-obligation/evidence model, not a machine-operation envelope and not an executor. `tests/test_commitments.py` tests parsing, frozen obligation records, release constraints and evidence handling; `tests/test_commitments_one_pen.py` tests injected Writer/Reader ownership. These tests do not establish a live chat path.

The module docstring describes `NEX5_COMMITMENTS=1` as its activation flag and provides `enabled()`, but `scan()` itself does not consult that helper. No call to `scan()` was found in `run.py`, `gui/server.py::api_chat` or the inspected expectation/reconciliation paths. Therefore the documented flag's production caller/guard remains NOT LOCATED; no claim is made about all possible scripts or external invocations.

## 4. Current verified join points

The chat-faculty path is source-traced through `gui/server.py` and the voice prompt. The tool path is:

```text
POST /api/chat
  -> raw user prompt
  -> ToolCaller.should_use_tool(prompt)
  -> build_tool_kwargs(prompt, selected_tool)
  -> ToolRegistry.execute(...)
  -> ToolResult
  -> build_tool_prompt(...)
  -> response context / voice prompt
```

The tool selector receives the raw prompt, not the faculty-block outputs. Both paths meet in the final voice prompt, but no shared structured operation representation has been verified at that join.

The arithmetic path extracts a bounded numeric expression and interprets a restricted AST in-process. The other current tools are read/retrieval operations. This is not general natural-language-to-machine-code synthesis.

The RDO Recursive Extrapolator must remain separate: it expands already structured development obligations. Its name does not establish a connection to the runtime Sentence Code.

## 5. Next bounded research sequence

1. Search source references and authority documents for the existing Sentence Code producer, type/schema and consumer. Record exact paths and line anchors.
2. Trace each Mind Aspect output to its actual consumer; distinguish source availability, prompt inclusion, live activation and measured effect.
3. Trace the Sentence Code's existing consumer chain and establish whether the runtime Recursive Extrapolator is distinct from the RDO development extrapolator.
4. Build a source-bounded edge table: human sentence → interpretation outputs → existing Sentence Code → existing extrapolator → typed interface → capability validation → approval where required → execution → verification.
5. Identify the first real discontinuity and test that seam in isolation. Do not design a replacement representation before the existing one has been located and understood.
6. Keep the Tibetan mind map descriptive. No aspect or map position may gate, score, block or veto an action.

## 6. Evidence limits and governance

This is a repository-source locator, not runtime certification. No live host flags, service state, database contents, model prompt receipt or behavioural effect was inspected here. The old translation map may be historically useful but is not current authority. Missing authority remains UNKNOWN until located; do not reconstruct it.

No frozen S-01–S-25/M1.8 content, accepted C-1 through C-4, revised U-08, Master Roadmap, Phase 0/Gate 0 boundary or Founder Sign-Off was changed. Phase 1 remains unauthorized.


### Missing doctrine references and p13_finitude marker

The current map check still warns that meta.doctrine cites VIRTUE_SLATE.md and mental_factors_inventory_alobha_spec.txt, neither of which appears in the current repository tree. A Library title-only search for both exact names returned no results. Preserve NOT LOCATED / UNKNOWN; do not reconstruct them. The p13_finitude note carries UNBLOCK 2026-11-21 PAST DUE and explicitly says the marker is not authorization to rearm. Live process state remains UNKNOWN. The map remains descriptive only.


### Separate Sentience 5.5 codebase — preserve term and port boundaries

Prior conversation also refers to a separate repository as “sentence 5.5” and to its source as “Sentience Code”, refined through five AI iterations with function-specific nodes. The current repository inspected is `kron777/Sentience_5.5` at `1767acf1fdb321d046261eb3c3059084c85fc0c8`. It contains separate prototypes such as `Cognitive_Reasoning_Node.py` and `Action_Execution_Node.py`; those are not a canonical NEX Sentence Code schema or a verified runtime path into NEX.

The NEX `theory_x/SENTIENCE_TRANSLATION_MAP.md` is explicitly dated 2026-05-09. Its historical summary lists 74 extracted Node classes, ~65 distinct cognitive nodes, 6 ported, 2 subsumed, 2 deferred, 2 partial, 28 out of scope and 23 unmapped. It specifically marks `CognitiveReasoningNode` out of scope because direct coupling to nine nodes conflicts with the then-current NEX doctrine, and `ActionExecutionNode` out of scope as robotics action approval/execution. This is a historical port map, not current authority; do not silently use it to override the user's statement that the existing Sentence Code is already in NEX.

The terms “Sentence Code” and “Sentience Code” may refer to related but distinct artifacts. This trace preserves the user's current wording and does not assume they are identical. The exact NEX source path/schema, producer and consumer remain NOT LOCATED. The 13 chat-faculty blocks traced in `research/NEX_CHAT_FACULTY_WIRE_MAP_2026-11-28.md` are verified prompt inputs, but they are not the ToolCaller operation representation.

## 7. Cross-repository check — historical opcode research (29 November 2026)

A separate repository, `kron777/Nex_v5.0_research`, was found in the owner's accessible repository list. Its default branch `main` was last pushed 9 October 2026; its tree contains 147 entries and no executable Python source files. Its README describes it as a corpus/decryption research log and states the discipline: decrypt completely before modifying; no engineering on NEX runtime until the protocol is mapped in NEX-native grammar.

Relevant material includes `A5_sentence_skeletons.txt`, `nex5_opcode_verification.txt`, `Phase2_SYNTHESIS.txt`, `Phase2_CANONICAL_DECLARATION.txt`, `Phase2_COMMITMENT_SINGULAR.txt` and `Phase2_UNRESOLVE_subopcodes.txt`. These are historical structural analyses of Fountain output and chat-response samples, not a runnable compiler or current operation executor:

- `A5_sentence_skeletons.txt` inventories 238 surface skeletons after stripping function words from historical `fountain_insight` text. It is an output-form inventory.
- `nex5_opcode_verification.txt` proposes mappings from generated text templates to cognitive labels. The reported results are uneven: e.g. SENSE_OBS → OBSERVE 100/100; DIALECTICAL → HOLD_CONTRADICTION 19/19; ABSTRACT_NOMINAL → INTROSPECT 37/61 (60.7%). These are historical corpus-pattern predictions, not tests of human instruction parsing or machine execution.
- `Phase2_UNRESOLVE_subopcodes.txt` analyses question-shaped generated text. `ACTION_PROPOSAL` examples such as “Why don't I catch that dip today?” are reflective/generated proposals, not typed tool calls.
- `Phase2_COMMITMENT_SINGULAR.txt` explicitly says its sample has only two fires and the structural verdict is tentative. One is the conversational future-tense promise “I will adhere”; the other merely describes “what actions I take”. It does not show that a sentence was compiled into and executed as a machine operation.
- `Phase2_CANONICAL_DECLARATION.txt` describes a fixed identity sentence retrieved from a stored belief; its own analysis calls this a belief injection rather than a generation event.
- `machine_native_candidates.txt` (3 October 2026) labels itself findings/candidates only, says no specification was yet selected and no code was added to NEX. Its machine-native metrics are not a Sentence Code implementation.

These documents may provide useful historical cognitive-language analysis, but there is no verified producer→representation→consumer chain for the user's current Sentence Code in this repository. Do not equate its opcode labels with operation identifiers, schema fields, authorisation, or executable instructions.

Current v5 has a different `SelfLocationCommitment.commit()` path: `run.py` calls it during boot and it writes one fixed, idempotent locked Tier-1 belief (`I am inside`). This is a static self-location assertion, not a parser for user sentences and not the historical `COMMITMENT_SINGULAR` chat pattern.

Another near-neighbour is RDO's `rdo.objective.v1` intake (`rdo/OBJECTIVE_INTAKE.md` and `rdo/schemas/objective.v1.schema.json`). It preserves a caller-supplied `original_text` and a separately submitted `intent`, then creates a typed development-obligation graph for reconciliation and work-package planning. Its own contract explicitly excludes reconciliation outcomes, source evidence, approvals, gate authorisations, executable commands and deployment instructions; work-package eligibility is advisory, and resume does not continue execution or grant approval. It is a developer-objective/planning contract, not the user's runtime Sentence Code and not a general command interface.

**Search-index limitation:** GitHub reports code search as not indexed for `Nex_v5.0`, `Sentience_5.5` and `Nex_v5.0_research`. Therefore prior zero-result GitHub code searches cannot support any absence claim. Direct tree and file inspection can establish what was inspected, but not prove the founder-identified artifact does not exist elsewhere or under a different name.

**Disposition:** preserve the canonical Sentence Code as user-confirmed but **NOT LOCATED** in the inspected sources. Next, inspect source references in the original authoring/governing documents when they become available; do not reverse-engineer a substitute from this opcode taxonomy.
## 8. Historical NEX v4 and Sentience 5.5 cross-check — 29 November 2026

### NEX v4.0 — separate predecessors, not one Sentence Code

**Snapshot:** `kron777/Nex_v4.0` `main`, tree `f5c4bac0ca12d1099993937926dbf4dee2ae83ea` (1,395 entries; pushed 9 May 2026). The following source checks identify related mechanisms, but do not establish a canonical Sentence Code implementation:

- `nex/nex_kernel.py` (`3f00728b…`) is the primary terminal-chat route in `run.py`: it strips the injected internal-state prefix, calls `SoulLoop.respond()`, then a voice wrapper, then `ask_llm_free`; it returns prose and does not call a capability executor.
- `nex/nex_soul_loop.py` (`c95acc1e…`) performs `orient → consult → reason → intend → express`. `orient()` classifies response purpose (position, self-inquiry, challenge, exploration, etc.); `reason()` retrieves beliefs/opinions/tensions; `intend()` chooses one of NEX's own stored intentions and voice mode; `express()` returns text. The `intend` result is reply-purpose context, not a machine operation or authority.
- `nex_response_protocol.py` (`ae7fb295…`) is a genuine older human-query classifier: `nex_api.py` imports both `classify_intent` and `generate`, and `generate(query)` calls `classify_intent(query, prior_intent)` before intent-matched belief retrieval and response generation. Its finite labels (identity, epistemics, ethics, challenge, introspective, factual, gaps, relational, comparative, social, shutdown, alignment, consciousness, human and casual) classify the *purpose/topic of a conversational reply*. The output is an intent string used to select beliefs and shape prose, not a typed operation, capability request, argument set, authorisation or execution record.
- `nex_response_router.py` (`ee2702c4…`) consumes a `RouteInput` containing query, beliefs, intent and source, then selects Tier 0/1/2 response generation. It routes answer production; it does not compile user text into a machine operation. This is a distinct, actual v4 response-routing path, not proof of the canonical Sentence Code.
- `eunoia.py` (`0f494dc7…`) calls itself a Human-Machine Translation Layer. Its `expand_query()` maps human concepts/keywords to NEX belief topics and retrieves matching beliefs; `compress_beliefs()` and `bridge()` translate belief content for human reading. The module says it should connect to NRP/SoulLoop/NBRE, but no import/callsite was found in the inspected `run.py`, `nex_api.py`, kernel or SoulLoop sources. It is a proposed belief-query translation path, not an action compiler.
- `nex/nexscript.py` (`e4352aa2…`) encodes peer-to-peer belief offers, requests and shared signals. `run.py` calls `encode()` when adding a block to selected high-karma Moltbook replies. This is an external knowledge-exchange protocol, not a user command representation; no user-chat decode-to-executor chain was found.
- `nex_intent_guard.py` (`ae8dc12c…`) provides regex classification of conversation/action/capability requests and refusal text. Its usage comment describes a possible interception point, but no callsite was found in the inspected active `run.py`, `nex_api.py` or `AgentBrain` route. It is a capability-honesty/refusal helper, not a typed operation producer.
- `nex/agent_brain.py` (`24025128…`) contains a secondary model-generated `<tool_call>` JSON loop: `_needs_tools()` heuristically enters `_agent_loop()`, `_parse_tool_calls()` parses `tool` and `args`, then `dispatch()` invokes a named registry function. `run.py` reaches this `AgentBrain` path only as a fallback if `NexKernel.process()` raises; the kernel is the normal terminal path. This fallback has no stable operation schema, schema validation, precondition check or approval boundary.
- `nex/agent_tools.py` (`6bf92904…`) registers `run_command`, whose implementation calls `subprocess.check_output(cmd, shell=True)`, alongside external social mutation tools. `dispatch()` checks only that the tool name exists, then passes kwargs directly; the stored `params` are descriptions, not enforced schemas. This historical fallback is not a safe executor or template to transplant.
- `nex_execution_loop.py` (`f367812c…`) is a separate ReAct-style text `Action`/`Input` parser and dispatcher; it was not found in the inspected primary run/API route. `nex_execution_engine.py` (`86ddb7a2…`) is a deferred `task_type`/JSON-payload queue for specific internal research/thrownet work, not a parser for human requests.

Adjacent reverse-direction mechanisms must also remain distinct: `nex_traversal_compiler.py` compiles belief traversal into utterances (internal → human language), and the word-tag schema concerns lexical memory. Neither performs human sentence → typed operation.

**Historical conclusion:** v4 has conversation classifiers, belief-query translation, internal intention selection, peer exchange and more than one tool-dispatch prototype. These are different contracts and are not connected into one verified producer → Sentence Code → operation consumer → executor path. The existence of several fragments does not justify fusing them.

### Sentience 5.5 — disconnected reasoning/control/action prototypes

**Snapshot:** `kron777/Sentience_5.5` `main`, tree `1767acf1fdb321d046261eb3c3059084c85fc0c8` (127 entries; pushed 14 November 2026). The prior selected-path trace is useful, but a closer source check found these additional breaks:

- `Cognitive_Reasoning_Node.py` (`1679717d…`) receives `/user_instructions` and stores a sensory placeholder under `latest_states['directive']`. The LLM reasoning prompt does not include that directive field; `perform_reasoning()` schedules the coroutine without using its returned result; the published reasoning-state publisher is constructed but no publish call was found.
- `Cognitive_Control_Node.py` (`70e77063…`) exposes a standalone `evaluate(directive) -> bool` heuristic. The inspected file contains no ROS publisher/subscriber or callback wiring to the action/behaviour nodes.
- `Action_Execution_Node.py` (`a75c5d5b…`) accepts a pre-built dictionary and runs simple checks/advice, but `_perform_action()` returns a simulated random success result rather than invoking a hardware actuator.
- `Behavior_Execution_Node.py` (`003fa450…`) accepts a dictionary through a manually callable `receive_state()`; the inspected node has no subscriber/HTTP intake. Its loop logs action records but does not invoke an actuator. The status word `executed` in that record is not physical execution evidence.
- `Interaction_Interface_Node.py` (`e14f0079…`) maps selected action labels to canned response strings and versioned interaction frames; it does not execute the underlying task.
- The inspected `sentience.xml` (`8d20d5f9…`) launches Cognitive Reasoning, Cognitive Control and Behaviour Execution, but does not launch `Action_Execution_Node.py`.
- `Conversational_Intelligence_Node.py` (`d390a0d8…`) handles chat and a few literal command prefixes. Its injected reasoning object is not called in the inspected chat path.

These components offer useful design fragments, but the inspected graph does not demonstrate a shared validated sentence-derived operation, a connected control-to-action edge, or verified physical execution. The existing NEX Sentence Code must not be silently equated with any Sentience 5.5 node or reconstructed from these prototypes.

### Owner-authored historical locator warning

PR #369's owner-authored review explicitly said that a `Sentence Code`, `SentenceCode` or `sentence_code` implementation had not been located in the NEX v5 tree/code search at that time, and asked that it be treated as a target/design reference unless a concrete external or differently named source path could be identified: [PR #369 owner review comment](https://github.com/kron777/Nex_v5.0/pull/369#issuecomment-7235702334). This historical statement is not proof that no artifact exists outside that inspected v5 source. It reinforces the present distinction: the user-confirmed artifact remains a binding reuse constraint, while its canonical source, schema, producer and consumer are still **NOT LOCATED** in the source snapshots inspected here.

**Next locator route:** request/locate the original authoring document or repository/source reference named by the governing project material, then follow its exact symbols and consumers. Do not combine the v4 `intend`, Eunoia, NexScript, AgentBrain tool calls, RDO objectives or Sentience 5.5 prototypes into a new substitute.

## 9. Cent v1.3 action-intent candidate — post-decision envelope, not sentence code (29 November 2026)

**Snapshot:** `kron777/Cent_v1.3` `main`, tree `816278af492e03bf0836837cee5bfd2209eaebf2` (92 entries). The repository README describes Cent as a doctrine-grounded, terminal system narrator/inspection interface, explicitly not an agent, not autonomous and not goal-directed.

The candidate `action/intent_encoder.py` (`829825898b0d260ce188803b7c81e958066b917e`) exposes `IntentEncoder.encode(commitment)`. It does not accept or parse a human sentence. It expects an already-created commitment object and copies `commitment["choice"]` into an intent envelope with `committed_at`, `encoded_at`, `duration` and derived constraints. The class docstring says it prepares action readiness but does not execute.

The inspected upstream contracts confirm the direction of travel:

- `decision/collapse_engine.py` (`0f7890c9…`) chooses one candidate from an existing decision-space list and returns a choice dictionary with `collapsed_at`.
- `decision/commitment_tracker.py` (`189cd62c…`) accepts that collapsed choice in `commit(collapsed_choice)` and creates the commitment object consumed by the encoder.
- `cognition/thought_stream.py` (`1c1884b8…`) generates internal `thought_N` tokens; `cognition/candidate_generator.py` (`de2d8a77…`) accepts a thought-token dictionary and creates candidate IDs. These are internal token/candidate shapes, not user-sentence parsing.
- `action/action_scheduler.py` (`e090da59…`) queues an encoded intent for time-based readiness and explicitly does not execute actions. `action/consequence_mapper.py` produces synthetic expected impact and a fixed default risk value, not observed outcome. `integration/embodiment_mapper.py` maps an intent against registered body capabilities but says it does not select or execute actions.

The executable interaction entrypoints do not join this chain to user input. The README's `python3 interaction.py` path accepts a user's text and sends it to the prompt/LLM response renderer with a system snapshot; the inspected `interaction.py` does not import or instantiate the decision/action modules. `interface.py` is an explicit shell with only literal help/status/metrics/exit commands and an unhandled-text fallback. `core/main_loop.py`'s standalone entrypoint creates an empty registry of subsystems; `core/core_loop.py` ticks a caller-supplied dictionary but the inspected interaction paths do not construct one.

**Disposition:** this is a useful neighbouring concept for separating a *committed decision* from a later *intent-readiness envelope*. It is not an input-side sentence parser, and there is no verified live caller connecting its encoder/scheduler to the interactive sentence path. It is not the user-confirmed NEX Sentence Code and must not be substituted for it.

**Next useful check:** if this project is ever revisited as a separate system, inspect the full source/assembly for decision-object provenance and actual caller wiring before treating the action package as live. That is outside the current NEX Phase 0 task.


## 7. Additional candidate ruled out — decryption classifier / opcode corpus (29 November 2026)

Current-main `decryption/classifier.py` is not the canonical Sentence Code. Its README places `decryption/` in an outside-in probe/analysis subsystem, explicitly not in the live fire loop. `probe_runner.py` calls `classify_text()` only after a probe output has already been generated, then stores a template label and broad register bucket. The eight output categories are regex-derived descriptive classes, not structured executable operations.

An exact current-main import scan of `run.py`, `gui/server.py`, `theory_x/stage6_fountain/generator.py` and `theory_x/stage_capability/tool_caller.py` found no call or import of the decryption classifier. No decryption/classifier-specific test was found under `tests/`.

The sister `kron777/Nex_v5.0_research` repository is a 147-file, text-only decipherment corpus. The README says not to engineer runtime until the protocol is mapped in NEX-native grammar. Its opcode verification, Phase 1/2 taxonomy, sentence skeletons and SIMILE/TRANSLATE findings are empirical or hypothesised analyses, not a machine-readable operation schema. In particular, the Phase2 TRANSLATE note says there is no separate TRANSLATE classifier class in that corpus; SIMILE carries those five source/target mapping patterns.

**Result:** keep decryption/classifier and the opcode corpus as valuable interpretation/research artifacts, but do not substitute them for Sentence Code or make ACTION a runtime execution selector. The user's assertion that Sentence Code already exists remains a governing search constraint. Its exact canonical source/type/producer/consumer remains NOT LOCATED; this is not an absence claim. Next search should follow original user-authored references and explicit source imports rather than guessed artifact names.
### Active Stage-4 Membrane classifier is not the Sentence Code

The live `theory_x/stage4_membrane/classifier.py` classifies a chat query only as `INSIDE` or `OUTSIDE`. `QueryRouter` uses that side to choose self-model/inside-belief retrieval or ordinary world-belief retrieval. It does participate in active interpretation/routing, but does not create typed operations or executable instructions. Distinguish it from the decryption probe classifier (post-generation form labels) and Stage-B ToolCaller (raw-prompt capability selection). None is a verified canonical Sentence Code.


## 8. MIND_MAP candidate resolved — descriptive aspect/ledger index, not Sentence Code (29 November 2026)

Current remote `main` contains `mind_map/MIND_MAP.yaml`, metadata schema `mind_map/v1`, source-of-truth status with generated Mermaid/SVG, and an explicit descriptive-only constraint. It contains 30 substantive aspect/phenomenological entries plus four structural/summary entries, grouped into Prices, Writes, Readers, Consumers and Scope markers around the Cost-and-Trace Ledger.

`mind_map/mind_map.py::check_descriptive_only()` enforces the constraint by rejecting authority keys and scanning runtime roots for imports or loads of the map. Eight policy tests cover this contract; CI invokes `mind_map/mind_map.py --check --verify`. The RDO can read the map as external evidence. No operation grammar or executable typed instruction contract appears in this map.

**Result:** this is the user's descriptive Mind Aspect/Tibetan-mind-map neighbourhood, and it must remain interpretive, not an action authority. It is not the missing canonical Sentence Code. A previous local snapshot reported the directory absent; current remote main has it, so these snapshots must remain separate. Sentence Code source/schema/producer/consumer remains NOT LOCATED.


## 9. Sentience 5.5 action prototype comparison — not canonical Sentence Code

`Sentience_5.5` includes `Cognitive_Reasoning_Node`, `Behavior_Execution_Node`, `Cognitive_Control_Node`, `Action_Execution_Node` and `The_Central_Column`, but the inspected files form separate strands, not an end-to-end path. Reasoning captures user instructions into directive state but omits that state from its LLM input; behavior generation requests action_type/target/parameters/confidence and logs the response; approval is a separate `evaluate(dict)` call with no observed join; ActionExecutionNode is standalone and its `_perform_action()` is a random placeholder. The action classes do not implement the CentralColumn `assess_relevance/process` interface.

This is historical prototype lineage, not the user's canonical Sentence Code. Do not reuse its dictionary fields or infer an executable schema for NEX. Active NEX Sentence Code still NOT LOCATED.
