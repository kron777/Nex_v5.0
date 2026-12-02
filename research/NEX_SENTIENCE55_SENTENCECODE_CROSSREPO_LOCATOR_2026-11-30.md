# Cross-repository locator: Sentience_5.5 human-aspect mapping versus Sentence Code

Date: 30 November 2026
Repository examined: `kron777/Sentience_5.5`
Observed main head: `1767acf1fdb321d046261eb3c3059084c85fc0c8`
Status: read-only cross-repository research for NEX Phase 0; Sentience_5.5 was not modified.

## Why this repository was checked

NEX's target includes preserving human-language meaning while developing a bounded machine-operation pathway. The separate public `Sentience_5.5` repository is the natural cross-repository reference because it contains the earlier node/aspect architecture. It is a separate codebase with distinct history, doctrine and defects. No NEX source or governance authority should be inferred from shared terminology.

## Located conceptual mapping

`NEX_REVIEW.md` is an AI code-review artifact committed on 9 November 2026 and explicitly scoped to `Sentience_5.5` at historical commit `61adb34`. Its §7 is titled “Human aspects expressed as machine code” and maps:

- Attention → bounded-window salience scoring and ignore-list.
- Memory → append-only event log plus SQLite retrieval.
- Judgement → explicit policy evaluation with recorded rationale.
- Uncertainty → first-class abstention state.
- Restraint → event-triggered idle state and measurable quiescence.
- Corrigibility → revocable capabilities and no self-granted credentials.

This is a useful conceptual map and a documented thesis in the repo. It is not a user-authored Sentence Code grammar, a formal semantic schema, a parser specification, a machine-readable operation IR, or Founder Sign-Off/Frozen V2.1 authority. The review itself names its target revision; the current repository main is later, so its review findings must not be represented as a fresh full audit of current main.

## Existing interfaces inspected

1. `The_Central_Column.py` (blob `982a22da8a139060c08cd79b5d31b0ed14e7e3fd`) defines a generic `Signal` with `origin: str`, `content: Any`, `context: Dict[str, Any]` and timestamp. `CentralColumn.broadcast()` asks registered nodes for numerical relevance, selects nodes over an activation threshold, fires them, then keeps the primary response content and combines context. This is an event/signal and node-workspace abstraction, not a sentence-to-operation compiler. Its relevance threshold and node selection are specific to that repo and should not be imported into NEX as a Mind Aspect or mind-map gate.

2. `Cognitive_Reasoning_Node.py` has a structured external directive shape: `directive_type`, `target_node`, `command_payload` and `reason`. The callback parses the command payload as JSON and records a reasoning event. Its reasoning method returns a tuple of decision_type, action, rationale, confidence and contributing factors; the review's later Check 1 reports that this is not the richer auditable structured record it proposed. This is a JSON directive consumer, not a grammar that turns arbitrary human sentences into that directive.

3. `Behavior_Execution_Node.py` sends upstream state dictionaries to an LLM endpoint and reads JSON fields `action_type`, `target`, `parameters` and `confidence`, then records an action. This is a structured LLM output contract downstream of upstream state; it is not evidence of a validated human-sentence parser or general code generator.

4. `Action_Execution_Node.py` accepts an `action: Dict[str, Any]`, checks a few fields such as `force` and `ethical_score`, and records an execution result. Its `_perform_action()` is explicitly a random placeholder, not real device execution. Its LLM call is documented as advisory safety opinion only. Do not treat it as a proven real action executor.

5. `Conversational_Intelligence_Node.py` has keyword-prefix special cases for crawl/search/research, evolve/learn/study, teaching and status queries, then sends other text to a language model. Those branches are command conveniences, not a shared semantic representation.

6. `Interaction_Interface_Node.py` receives JSON over HTTP, reads a string action and maps a small set of known values to canned response frames. It is an interface protocol, not natural-language understanding.

`Doctrine.txt` emphasizes a local, event-driven, inspectable and modular system, with nodes using explicit interfaces and a preference for abstention over invention. It does not define a sentence grammar or a typed operation language.

## Locator result

The current 127-path main tree contains no path clearly named Sentence Code, sentence grammar, semantic parser, or operation-intent specification. The focused source files above expose generic signal, JSON directive, action dictionary and command-prefix patterns, but none establishes a reusable owner-authored Sentence Code contract.

Therefore preserve the split:

- **Located:** a conceptual human-aspect → machine-code mapping in `NEX_REVIEW.md` §7, plus several partial structured interfaces in the separate repository.
- **Not located:** a canonical owner-authored Sentence Code grammar/schema that maps arbitrary human sentences to validated typed operations.
- **Not established:** that any Sentience_5.5 code is approved for migration into NEX or that its activation/relevance gating matches NEX's governance.

## Implications for NEX

Use the earlier mapping as a research reference for what kinds of human faculty may need computational expression, not as implementation authority. NEX's current ToolCaller/ToolRegistry bridge remains a narrow capability selector and bounded arithmetic interpreter. A future NEX semantic layer must be independently grounded in the NEX governance hierarchy, and preserve distinct stages for interpretation, typed operation proposal, capability validation, approval, execution, effect verification and reporting.

Mind Aspects remain interpretive cognition. The Tibetan mind map remains descriptive only; no aspect may gate, score, block or veto operations based on map position. Do not create a second event store or import Sentience_5.5's node relevance threshold as action authority.

## Evidence boundary

This was a remote source inspection of selected tracked files and the complete current tree path list, not a full build/test/security audit of Sentience_5.5. The current main tree and each inspected blob SHA are recorded above. No Sentience_5.5 file, branch, issue or pull request was modified. No NEX code, schema, prompt, flag, threshold, authority, host state, frozen specification or roadmap changed.
