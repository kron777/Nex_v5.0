# NEX Sentence Code locator follow-up: ThoughtPacket, chat route and RDO are separate contracts

Date: 30 November 2026
NEX source snapshot: main `b0b1171dce7757daa20ce1f417de2530b789b6cc`
Status: Phase 0 source census and wire crosswalk; no runtime changes.

## Question

Could an existing NEX type or subsystem already be the Sentence Code named in the project objective? This pass tests the likely near matches against their actual producers, consumers, fields and route reachability.

## 1. Exact source census

The current main tree contains 1,090 paths (999 blobs). The tracked documentation/text/YAML/JSON scan covered 252 files. The Theory X Python source scan covered all 273 `theory_x/**/*.py` files.

- No source identifier or schema named `SentenceCode`, `sentence_code`, “Sentence Code”, “sentence compiler” or “operation intent” was located in the 273 Theory X Python modules.
- The source scan did find `ThoughtPacket` references. Their concrete source users are in:
  - `theory_x/stage2_dynamic/crystallization.py`
  - `theory_x/stage2_dynamic/emergent_drives.py`
  - `theory_x/stage3_world_model/synergizer.py`
  - `theory_x/stage4_membrane/behavioural_self_model.py`
  - `theory_x/stage6_fountain/crystallizer.py`
  - `theory_x/stage6_fountain/generator.py` (drive probe)
  - `theory_x/stage_counterfactual/counterfactual_node.py`
  - `theory_x/stage_throw_net/throw_net_engine.py`
  - `theory_x/stage_gate/coherence_gate.py`, `resolver.py`, `transformer.py` and package exports.
- This is a bounded repository-source census, not proof that a user-authored artifact is absent from another archive, branch, external repository or untracked material. Preserve the status **NOT LOCATED**, not “does not exist”.

## 2. What ThoughtPacket actually represents

Current source: `theory_x/stage_gate/coherence_gate.py`, class `ThoughtPacket`.

Its fields are:
- `content: str`
- `source_node: str`
- `confidence: float`
- `branch_id: Optional[str]`
- `metadata: dict[str, Any]`

The class docstring describes a thought about to enter the belief substrate, with provenance metadata. Its consumers and producer examples confirm that role: Synergizer, Stage-2 crystallization, Fountain crystallizer, CounterfactualNode, BSM, EmergentDrives, ThrowNet and a Fountain drive probe create packets for `CoherenceGate.check()`. Holding-zone resolution and the reshape transformer resubmit transformed thoughts.

The CoherenceGate evaluates redundancy, selected anchor contradiction, goal/problem relation and novelty against the existing belief substrate. It records ACCEPT/REJECT/HOLD/RESHAPE decisions and has an explicitly documented fail-open ACCEPT fallback on evaluation exceptions. This is a thought-admission/coherence mechanism, not external-operation approval or execution authority.

`ThoughtPacket` is therefore a real typed NEX structure, but it does not itself define a sentence grammar, speech-act interpretation, operation kind, typed operation arguments, preconditions, capability, approval requirement, execution receipt or external-effect verification. It must not be relabelled as Sentence Code.

### Historical design-document nuance

`theory_x/FACULTY_MODEL.md` §2.2 describes an early universal thought metadata packet with proposed fields `from`, `kind`, `when`, `about` and `confidence`; it leaves storage (belief JSON column vs parallel table) for a later porting decision. The current implemented `ThoughtPacket` dataclass has the actual fields listed above. This is a source/documentation crosswalk, not a newly classified defect and not a reason to change either contract in Phase 0.

## 3. The user chat route is a separate path

In current `gui/server.py`, the chat route stores the user prompt, then calls:
`ToolCaller.should_use_tool(prompt)` → `build_tool_kwargs(prompt, tool_name)` → `ToolRegistry.execute(...)` → `ToolResult` → `build_tool_prompt(...)` → `belief_text` / `voice_prompt`.

The route source contains the ToolCaller path but no `ThoughtPacket` construction or direct `CoherenceGate.check()` for the user's incoming prompt. `AppState` can hold a CoherenceGate and `build_state()` constructs it for other Theory X builders; that is not evidence that the raw chat turn traverses it.

The chat-faculty blocks are composed separately as prompt/context. The earlier faculty-wire map and artifact locator establish that ToolCaller receives the raw prompt, not those Mind Aspect outputs. Both paths meet in the final voice context, not at a shared typed operation object.

This is the present source-bounded discontinuity:
`human sentence → raw heuristic ToolCaller` is implemented for a few narrow capabilities; the desired reuse path
`human sentence → Mind Aspect interpretation → existing Sentence Code → runtime operation`
has not been pinned to a canonical producer/type/consumer in current source.

## 4. RDO Objective intake and Recursive Extrapolator are development tools

Located files:
- `rdo/schemas/objective.v1.schema.json`
- `rdo/OBJECTIVE_INTAKE.md`
- `rdo_adapters/objective_intake.py`
- `rdo/extrapolator.py`
- `rdo/orchestrator.py`

The objective intake requires a structured `rdo.objective.v1` object. It preserves `original_text` and caller-submitted `intent`, plus scope, constraints, exclusions, assumptions, acceptance criteria, seed obligations, typed relationships and a bounded expansion depth. The intake validates and persists this structure; it does not parse arbitrary free-form human language into an operation. Its payload cannot assert reconciled evidence, approvals, executable commands or deployment instructions.

The RDO Recursive Extrapolator's function is explicit: it takes a list of already structured `Obligation` seeds and expands them by generic engineering rules, bounded by a depth cap, terminal kinds and reviewed reuse. It is part of an advisory development-planning package. The RDO README states that the package is advisory and does not import `theory_x` or `substrate`; it proposes work packages but never changes NEX. It is not a runtime chat compiler or device-operation executor.

## 5. Theory X ReshapeTransformer is not the Recursive Extrapolator

`theory_x/stage_gate/transformer.py` takes a RESHAPE-pending ThoughtPacket, wraps its existing content in a one-sentence restatement prompt, calls VoiceClient, then returns a new ThoughtPacket with incremented `reshape_depth`, source `reshape_transformer`, and decayed confidence. The HoldingZoneResolver resubmits the transformed thought through the CoherenceGate.

This is a bounded cognitive thought-revision path. It does not expand a human objective into an operation graph or generate executable machine code. Keep it distinct from RDO's development-obligation extrapolator.

## 6. Existing wire map and next evidence target

| Path | Current source role | Not established |
|---|---|---|
| Mind Aspect / chat faculty modules | Interpretive/context blocks for composition | A shared typed operation payload to ToolCaller |
| `ThoughtPacket` → CoherenceGate | Generated thought provenance and belief-admission decision | Human sentence compiler or external-action authority |
| ToolCaller → ToolRegistry | Raw sentence heuristic to three bounded capabilities | General operation IR or Mind Aspect consumption |
| RDO objective intake → Recursive Extrapolator | Structured development objective → bounded obligation graph | Runtime user-sentence interpretation or NEX execution |
| ReshapeTransformer | LLM restatement of held thought | Sentence-to-code synthesis |

The next locator step remains the exact canonical Sentence Code artifact the user says already exists: producer, source path, schema/type, version, fields, persistence, consumers and any existing link to the runtime operation path. Search by real source references or the user's exact artifact identity; do not invent a filename/class, reinterpret Sentence Code as Sentience 5.5's code, or replace it with ThoughtPacket/RDO.

## Evidence and governance

No live host process, environment, database, model prompt receipt, or behavioural effect was inspected. No test was added or run in this pass. No code, prompt, schema, flag, threshold, approval authority, frozen specification, roadmap, or verified-defect backlog changed. No PR merged. Phase 0 / Gate 0 remains pending.

Mind Aspects remain cognitive interpretation. The Tibetan mind map remains descriptive only; no aspect or map position may gate, score, block or veto operations.
