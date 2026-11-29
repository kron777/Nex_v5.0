# Sentence Code cross-repository locator supplement
Date: 29 November 2026
Status: Phase 0 evidence only; no runtime or specification change

## Purpose

Continue the existing `research/NEX_SENTENCE_CODE_ARTIFACT_LOCATOR_2026-11-29.md` without reconstructing the user's asserted existing Sentence Code. The question is whether an already-authored canonical representation, its producer, or its consumer can be located in the accessible NEX/Sentience sources.

The user's statement that the artifact exists is retained. “Not located” is not “does not exist”.

## Snapshot and search scope

- NEX v5.0 main snapshot: `b0b1171dce7757daa20ce1f417de2530b789b6cc`.
- NEX v5.0 history search in the second-pass locator: 533 branches, 6,710 commits, 0 tags. Exact-name/path/symbol searches for `Sentence Code`, `SentenceCode`, and `sentence_code` did not locate a canonical artifact. The one `classify_opcode` symbol hit is a classifier helper, not a sentence-to-operation representation.
- The current NEX tree contains adjacent chat, capability, commitment and causal-trace components, but no source path that can be identified as the user's canonical Sentence Code.
- The expanded locator and second-pass report are in PRs [#473](https://github.com/kron777/Nex_v5.0/pull/473) and [#491](https://github.com/kron777/Nex_v5.0/pull/491). PR #473 exact-head workflow `46251616355` on `775a9f31e67f45973c97e58f6ef5e2643d96711f` passed: 3,082 passed, 7 skipped, 8 xfailed, 86 subtests; sandbox and baseline passed.

## Repository-by-repository result

### NEX v5.0

The current source contains multiple near-matches, none equivalent to a canonical sentence-code compiler:

- `gui/server.py` / `ToolCaller`: a narrow raw-prompt-to-capability selector. It recognizes a small set of patterns and emits tool-specific keyword arguments. It does not create a general typed operation object or consume Mind Aspect interpretations.
- `theory_x/stage_world/commitments.py`: a narrow parser for NEX-authored `role == "nex"` statements into obligation/intent records. It is source-reachable through `SelfPredictionLoop.tick()` and armed by the tracked launcher, but it is not a user sentence interpreter or the user's Sentence Code. Admin user messages can release existing commitments; they are not compiled into new operations.
- The chat membrane and Mind Aspect/faculty outputs shape interpretation and prompt context. No shared typed operation representation connecting those outputs to capability execution was located.
- The Tibetan mind map remains descriptive; no Mind Aspect may gate, score, block or veto actions merely because of map position.

### Sentience_5.5

The inspected current repository tree contains 127 entries and one `main` branch. Relevant prototypes are not connected into a canonical sentence-to-operation path:

- `Voice_Interaction_Node.py` accepts raw command text and passes it to an LLM prompt.
- `Cognitive_Reasoning_Node.py` handles structured JSON/dictionary directives, but no natural-language sentence producer for those directives was located.
- `Action_Execution_Node.py` accepts dictionary-like actions and applies local checks; the inspected action implementation is a prototype/simulation, not an end-to-end verified executor.
- `Behavior_Execution_Node.py` asks an LLM for action-shaped JSON, but the inspected path does not establish a validated shared operation IR.
- `The_Central_Column.py` contains a generic signal/arbitration concept, but is not a demonstrated sentence-code producer/consumer.
- `node_shaper.py` transforms code into node/function representations; it is not human sentence to operation compilation.

The historical `NEX_REVIEW.md` is scoped to its stated earlier commit and must not be generalized to the current tree. The current source cross-check still does not locate the asserted canonical Sentence Code.

### NEX v4 and research archive

- NEX v4 contains conversation-purpose classification and a narrow tool-call JSON fallback, plus a query-translation prototype. No connected producer → typed operation → capability validation → approval → execution → verification chain was established.
- The `Nex_v5.0_research` archive contains 147 text-oriented research artifacts. Its sentence skeletons and opcode taxonomy are descriptions/mappings, not an executable parser/compiler with a verified producer and consumer.
- `Cent_v1.3`'s intent encoder consumes an existing commitment-shaped object; it does not demonstrate parsing a human sentence into that object.
- RDO's `rdo.objective.v1` is a development-obligation intake contract, not a NEX runtime sentence-code representation.
- `Lex_v1.0` is private/inaccessible in the current inspection context; it remains UNKNOWN, not disproven.

## Conclusion

**Canonical existing Sentence Code: NOT LOCATED.** This is the result of the accessible-source search, not a claim that the user's artifact does not exist.

Do not invent, reconstruct, rename, or substitute any of the near-matches above. Do not treat a generic JSON directive, capability-specific kwargs, an obligation record, a prompt block, an opcode taxonomy, or an LLM-produced action dictionary as the canonical Sentence Code without owner confirmation.

The single missing owner pointer is: the repository and path (or archive name) where the user-authored Sentence Code lives. Ideally include one example human sentence and its corresponding code. Once that pointer is supplied, inspect the exact artifact, version, producer, consumer, validation and authority boundaries before proposing any wire.

## Progress accounting

The Sentence-to-machine milestone bar remains **20% (1 of 5)**. The supporting source and integration experiments do not complete milestone 2 (locate the canonical artifact), milestone 3 (join it to a typed operation and capability validation), milestone 4 (one approval/execution/independent-verification chain), or milestone 5 (end-to-end sentence-to-machine test).

No runtime changes, no schema changes, no new cognition, no capability, no action authority, and no change to Phase 0 / Gate 0.
