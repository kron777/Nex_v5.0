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