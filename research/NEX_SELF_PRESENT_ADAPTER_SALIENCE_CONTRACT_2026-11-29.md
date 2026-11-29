# NEX self-present live adapter — static versus dynamic salience contract
29 November 2026

**Source snapshot:** NEX main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`.
**Paths inspected:** `gui/server.py` chat block constants and `_assemble_chat_blocks()`; `theory_x/stage_tom/self_present.py`; `theory_x/stage_tom/global_workspace.py::select_within_budget()`; `tests/test_self_present.py`.
**Disposition:** source-derived adapter/contract gap; no runtime or test changes; no flags or host state inspected/changed.

## 1. Declared intent and tested primitive

`self_present.py` describes carrying the candidate salience vector across turns so that a block that led on the previous turn can retain momentum. `evolve(prev, raw, keep=0.7)` implements a bounded blend:
`0.7 * previous + 0.3 * current raw`.
The unit tests exercise this correctly using changing synthetic raw vectors—for example, `convo=0.9, tag=0.5`, followed by `convo=0.3, tag=0.9`, then sustained later tag dominance.

The integration test `test_assemble_persists_self_present_when_enabled` enables the two flags, calls `_assemble_chat_blocks()` once with three non-empty fixture blocks, and checks that a row was persisted with `turn_count=1`. It does not test whether the live route supplies changing, per-turn salience values or whether the carried vector changes a real route selection.

## 2. The actual chat adapter input

In `gui/server.py`, `_CHAT_BLOCK_SALIENCE` is a fixed mapping from block kind to constants (for example, `compassion=0.90`, `convo=0.90`, `compass=0.85`, `operator=0.75`, and lower fixed values for the remaining blocks).

Every chat turn passes the same thirteen `(kind, text)` entries to `_assemble_chat_blocks()` in the same authored order, even where individual faculty functions returned an empty string because a flag was off, the route was non-admin, or no stance fired.

The assembly adapter constructs:
`sal = {kind: _CHAT_BLOCK_SALIENCE.get(kind, 0.4) for kind, _ in ordered}`
This is a static per-kind vector. When `NEX5_SELF_PRESENT=1`, that same fixed vector is passed to `self_present.update()`. The actual faculty output's magnitude, strength, semantic content, reason for silence, and current-turn evidence are not used to generate salience.

`select_within_budget()` later ignores empty text candidates and ranks the remaining non-empty blocks by the supplied salience. Because the supplied salience is a fixed mapping, the actual workspace choice is static priority plus text availability and character budget, not a per-turn measurement of faculty activation.

## 3. Consequence for the carried state

With the normal fixed set of all thirteen kinds and unchanged weights, the first successful update stores the same raw vector that every later turn supplies. The next blend of a vector with itself is unchanged. The `winner_kind` stored by `self_present.update()` is also fixed by the static weights and iteration order (the 0.90 tie between `compassion` and `convo` resolves to the earlier `compassion` entry in the active ordered list). That stored winner is not read by the chat assembler on the next turn; the caller uses the returned salience mapping.

If a previous row contains older/different values, it will mean-revert toward the fixed mapping. Once aligned, the carried vector has no changing per-turn signal to preserve. This is a source-level adapter fact, not a claim about live runtime activation or user-visible model behaviour.

## 4. Precise classification

- The pure `evolve()` algorithm is implemented and unit-tested against changing input vectors.
- The direct assembly integration is tested only for persistence after one call.
- The current chat adapter supplies fixed per-kind constants, not dynamic per-turn candidate salience.
- Both `NEX5_CHAT_WORKSPACE` and `NEX5_SELF_PRESENT` are described in source as default-off. Live host flag values are UNKNOWN.
- No evidence here demonstrates that the feature is activated on the host, changes a generated response, or improves continuity.

This is best labelled **adapter/input-contract mismatch or incomplete integration**, not a confirmed live behavioural defect. The design may intend fixed per-kind priority; if so, the feature documentation should not describe it as carrying which block led last turn. If it intends adaptive continuity, the adapter currently supplies no signal with which to achieve that.

## 5. Next decision-free evidence work

1. Locate the reviewed design/decision record for W3 and determine whether `raw_salience` was intended to be static per-kind priority or a per-turn measurement of the actual faculty candidates.
2. If static priority is intended, document the persisted vector as a fixed baseline/priority cache and clarify that the “present” does not track faculty activation.
3. If dynamic continuity is intended, first specify a source of raw signal (for example, an already-existing measured faculty strength or another validated per-turn value). Do not invent a new scoring scheme or infer strength from text length.
4. Add a route-adapter characterization with two different real-like per-turn signals only after the input contract is established; verify that the selected output changes as expected while preserving exempt blocks and ordering.
5. Do not arm flags, perform an ablation, change salience weights, or alter the prompt selector under this source-only review.

**Boundary:** no runtime, DB, test, flag, prompt, map or action-authority change. Phase 0 / Gate 0 remains in force.
