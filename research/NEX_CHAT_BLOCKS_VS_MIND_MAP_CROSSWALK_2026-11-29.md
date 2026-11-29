# NEX chat-block roster versus descriptive Mind Map — a source-bounded crosswalk
29 November 2026

**Source snapshot:** NEX main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`.
**Sources inspected:** `research/NEX_CHAT_FACULTY_WIRE_MAP_2026-11-28.md`, `gui/server.py`, `theory_x/stage_tom/global_workspace.py`, `mind_map/MIND_MAP.yaml`, `mind_map/mind_map.py`, `tests/test_mind_map_policy.py`.
**Disposition:** source-only. No runtime, mind-map data, feature flag, action policy or host state changed.

## 1. The counting trap

The active chat assembler has thirteen named prompt-block slots:
`operator`, `operator_anchor`, `compassion`, `compass`, `equanimity`, `apramada`, `virya`, `sraddha`, `prasrabdhi`, `affect_carry`, `convo`, `spectrum`, `tag`.

These are **13 prompt composition slots**, not 13 Mind Map nodes and not a complete inventory of NEX cognitive faculties. They divide by purpose:

### Faculty / affect stance slots (8)

- `compassion` — care/non-harm stance from current-person distress.
- `compass` — composite, held-open moral-weight cue; not a single named Tibetan factor/node.
- `equanimity` — current-pull steadying cue with a distress guard.
- `apramada` — vigilance cue for a held commitment at risk of being dropped.
- `virya` — effort cue for drift from a hard thread.
- `sraddha` — warranted-confidence cue based on belief support.
- `prasrabdhi` — release cue for aimless circling away from focus.
- `affect_carry` — cross-turn tone continuity; do not collapse this into an identical map node without a field-level schema comparison.

### Context / identity / memory / grounding slots (5)

- `operator` — admin/operator-specific stance context.
- `operator_anchor` — addressee identity and second-person framing.
- `convo` — recent dialogue context, subject to its own admin/flag gate.
- `spectrum` — selected standing-point belief content.
- `tag` — tagged-thought retrieval, subject to its retrieval flag.

The category names are descriptive of their role in this composition path; they do not grant any slot action authority.

## 2. Relationship to the descriptive Mind Map

The YAML node IDs include direct-name correspondences for `karuna`, `upeksa`, `apramada`, `virya`, `prasrabdhi` and `sraddha`. This establishes a name/source alignment for those factors; it does not mean every map node is a prompt block or that a prompt slot is identical to the full map factor.

`compass` is a composite reader: its source reads care/distress, amoha clarity, affliction cluster and semantic moral-weight dimensions. There is no single `compass` factor entry in the Mind Map roster. `affect_carry` is a per-session stateful tone mechanism; the map contains `vedana` (feeling-tone), but that shared theme is not sufficient evidence of a one-to-one schema or implementation identity.

Conversely, the map includes many factors/roles that are not separate chat blocks—for example `amoha`, `alobha`, `vedana`, `mana`, `drsti`, `smrti`, `vitarka`, `vicara`, higher-order/property nodes and scope markers. One factor-level label is intentionally not repeated here because the map verifier treats any textual occurrence of a declared-absent label as evidence that the absence assertion should be rechecked. Some may be read indirectly by other mechanisms; they should not be counted as standalone prompt slots without a corresponding route call and output.

The five prompt support blocks (`operator`, `operator_anchor`, `convo`, `spectrum`, `tag`) are not Tibetan mind factors. They contribute interlocutor context, dialogue history or retrieved grounding.

## 3. The selector is a prompt-space mechanism, not the map

`gui/server.py::_assemble_chat_blocks()` accepts an ordered list of `(kind, text)` pairs. When `NEX5_CHAT_WORKSPACE` is off, it concatenates non-dropped available block text in authored order. When on, it obtains salience by looking up the kind in `_CHAT_BLOCK_SALIENCE`, optionally carries the per-kind vector via `self_present.update()`, and calls `select_within_budget()` with `(salience, text, exempt)` tuples and a character budget.

`select_within_budget()` in `theory_x/stage_tom/global_workspace.py` keeps exempt text first, admits other text by descending salience until the budget is exhausted, then returns kept text in original order. It does not consult Mind Map nodes or factor positions. Compassion and Compass are exempt from this prompt-space eviction rule; this is not an execution permission or an action gate.

The Fountain-side global workspace is a different candidate set with different semantics (surprise, stakes, momentum, Bonsai and drive). The shared module name does not make the chat block selector and Fountain arbitration the same mechanism.

## 4. Runtime prohibition is explicit and tested

`MIND_MAP.yaml` declares itself “Descriptive only” and states no node may gate, score, block or veto an action. `mind_map/mind_map.py::check_descriptive_only()` checks the constraint and scans runtime Python roots for imports of `mind_map` or non-docstring references to `MIND_MAP.yaml`. `tests/test_mind_map_policy.py` contains tests for descriptive-only constraint, forbidden authority keys, runtime imports and runtime YAML loading.

Thus the map is an inspectable descriptive ledger, while runtime prompt assembly uses authored code-level slot names and fields. No runtime bridge from the Mind Map into chat selection is permitted by this source policy.

## 5. Implications for the synthesis goal

The 13 prompt slots are not the canonical Sentence Code and do not form a typed operation representation. They are a mixture of stance cues, continuity, interlocutor anchoring and retrieval context. If a future operation-representation layer is found, it should preserve the type and provenance of these contributions rather than flattening them into one score or ranking them by map placement.

The Mind Map remains descriptive. Mind Aspects remain interpretive. Neither prompt-block salience nor prompt inclusion is capability validation, approval authority, execution permission or verification.

## 6. Next bounded research action

Keep the crosswalk at the level of source fields and consumers:
- identify any faculty source modules that consume a map-aligned factor indirectly;
- keep one-to-one mapping claims only where source fields/contracts actually match;
- separately trace the operation-representation path when the existing Sentence Code is located.

No ablation, workspace flag change, model experiment or behaviour modification was run or authorised. Preserve Phase 0 / Gate 0.


## 7. Other prompt-context producers sit outside the thirteen named slots

The thirteen entries above are the named faculty/context slots passed to `_assemble_chat_blocks()`; they are not the complete set of prompt-context producers on the chat route. The inspected route separately appends ProblemMemory's matching open-problem context, Metacognition's event summary, SelfMindView's live current-state summary, and other conditional context such as harmonizer/disturbance material. Tool results are another separate path. These additional producers do not become extra Tibetan Mind Map nodes or members of the thirteen-slot roster merely because their text is appended to `belief_text`.

ProblemMemory's chat-facing matcher is lexical retrieval; SelfMindView is an internal-state projection; Metacognition is a historical event/observation path. Keep their producer, temporal source, output and consumer contracts distinct from the faculty blocks. None grants action authority.
