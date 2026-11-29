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

However, this source pass has not yet pinned its canonical path, schema/type, version, producer or consumer. The recursive Git tree for the evidence snapshot contains 1,086 entries, including 311 files under `theory_x/`; none of the inspected paths is named `sentence_code`, `SentenceCode` or a sentence compiler. GitHub code-search requests for the exact phrase and likely identifiers returned zero with `incomplete_results=true`; that is not proof of absence. The correct status is **not yet located**, not **does not exist**.

The next search must identify the artifact by its actual source references, schema and consumers, not by inventing a plausible new class or filename. Search the current source and prior authority documents for its producer, representation fields, versioning, persistence (if any), and the code that consumes it.

## 3. Similar names that are not the Sentence Code

| Artifact | Verified role | Why it is not a substitute |
|---|---|---|
| `SENTIENCE_PROGRAM.md` | Phased, dark-by-default functional-analogue engineering programme; explicitly avoids consciousness/sentience claims | Does not define a typed sentence-to-operation representation |
| `SENTIENCE_SYNTHESIS.md` | Draft conceptual memo; explicitly no code change; proposes a Cost-and-Trace Ledger | Proposal, not a shipped representation or executor |
| `theory_x/SENTIENCE_TRANSLATION_MAP.md` | Historical Sentience 5.5 node-to-NEX port crosswalk; last updated 9 May 2026; its method describes 100 Sentience source files and 74 classes | A cognitive-function port map, not a current sentence compiler or authority over frozen specifications |
| `research/NEX_CHAT_FACULTY_WIRE_MAP_2026-11-28.md` | Current source trace of thirteen chat faculties and prompt composition | Maps interpretation and prompt effects, not the Sentence Code itself |
| `ProblemMemory` / `theory_x/stage7_sustained/problem_memory.py` | Persistent open-problem ledger; chat-facing `find_matching()` uses lexical overlap; other consumers use TimeFetch and Fountain injection/writeback | A retrieval/context and internal problem-continuity service, not a typed user-command representation |
| RDO `rdo.objective.v1` / Recursive Extrapolator | Structured development-objective intake, decomposition, reconciliation and work packages | External development-work path; not runtime user-sentence execution |
| Stage B `ToolCaller` / `ToolRegistry` | Raw sentence heuristic selects bounded arithmetic, belief retrieval or allowlisted web retrieval | Narrow capability bridge; does not consume the Mind Aspect outputs or a verified Sentence Code |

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


## 4A. ProblemMemory is a shared open-problem ledger, not a command representation

`run.py` constructs ProblemMemory with the conversations Writer/Reader and SelfNarrative, then passes it to multiple consumers. The methods and consumer paths must be distinguished:

- **GUI chat:** `gui/server.py` calls `find_matching(prompt)` on the raw user sentence, then injects the first match via `format_for_prompt()` (title, description, plan and observations). `list_open()` orders by `last_touched_at DESC`; `find_matching()` preserves that order, and the route does not rank matches by overlap score.
- **Throw-Net:** `TimeFetch.fetch_from_problems()` calls `ProblemMemory.find_matching(constraint)` and emits `source="gap"` candidates. `ThrowNetEngine` calls `TimeFetch.run(topic)`, then RefinementEngine and CoherenceGate. Its `ThoughtPacket` carries candidate belief content, source node, confidence, branch and provenance/score metadata. This is an internal belief-admission packet, not a user command or external operation.
- **VoiceEngine:** constructs its own TimeFetch with the shared ProblemMemory and calls `TimeFetch.run(query)`; ProblemMemory is one candidate source in that retrieval pool.
- **CounterfactualNode:** receives a TimeFetch instance, but the inspected `_process_one()` calls only `fetch_from_beliefs()`. Do not infer that its current processing path consumes the ProblemMemory candidate branch merely because the dependency is injected.
- **Fountain:** receives ProblemMemory directly. Its no-salient-stream path can call `select_for_injection()`, place a self-posed question into the Fountain prompt, and later write an observation with `observe(..., source="problem_injection")` when the generated thought was not emitted by another fallback. This is an internal problem-continuity path, not parsing of the current user's sentence.

The chat-facing matcher is a small lexical retrieval heuristic (at least two shared content words), not a semantic operation compiler. The broader ProblemMemory component is a shared problem ledger with distinct consumers and lifecycle methods. The typed `ThoughtPacket` used by Throw-Net/CounterfactualNode is for candidate-belief admission through CoherenceGate; it has no tool/action operation, approval or execution contract. None of these is a substitute for the existing Sentence Code.
