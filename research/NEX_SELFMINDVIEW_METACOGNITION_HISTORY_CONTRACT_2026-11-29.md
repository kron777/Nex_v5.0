# SelfMindView continuity projections and the Metacognition attention-history contract

**Source snapshot:** `kron777/Nex_v5.0` main at `b0b1171dce7757daa20ce1f417de2530b789b6cc` (29 November 2026).  
**Paths inspected:** `run.py`, `gui/server.py`, `theory_x/stage_tom/self_mind_view.py`, `theory_x/stage9_metacognition/metacognition.py`, `tests/test_self_mind_view.py`, `tests/test_metacognition.py`.  
**Disposition:** source trace plus test-only characterization proposed in PR #488. No runtime, schema, flag, host or policy change.

## 1. One object, two different continuity paths

`run.py` constructs `SelfMindView` with the existing dynamic, beliefs and conversations readers/writer, plus the optional DriveEmergence object. It starts the object's loop (logged as an autonomous 300-second cycle), then assigns the same object to `metacognition._smv`.

That object serves two different downstream contracts:

| Path | Read method | Data source | Consumer |
|---|---|---|---|
| Current chat context | `current_summary()` | Live reads of beliefs, open problems, drives, review queue and tags | `gui/server.py` appends a templated summary to `belief_text` on the chat route |
| Historical drift detection | `aspect_history(aspect)` | Persisted `self_mind_snapshots` rows | Metacognition's attention-groove and uncertainty-stagnation detectors |

The chat summary is not read from the periodic snapshot table. `current_summary()` calls `current_state()`, which queries the underlying stores live, and formats a short deterministic template. The periodic snapshot is a separate historical record. Treating both as one “SelfMindView prompt wire” hides their different freshness, field and failure contracts.

## 2. “Intentions” is NEX's internal focus, not the user's sentence intent

`_aspect_intentions()` reads the latest open `open_problems` row and the active `drives` row from the conversations database. It does not parse the current user sentence. The returned `intentions_sample` is an internal problem/drive projection.

The model-facing `current_summary()` is intentionally much narrower than the complete state/snapshot: it reports belief counts, whether an open problem exists (by ID, not its title), whether a drive is active and its theme, recent processing themes, and review-queue count. It does not render the full `intentions_sample` or the drive-strength value. This may be an intentional concise summary; it is not a missing user-intent compiler.

Therefore SelfMindView should remain an internal-state representation. It is not the canonical Sentence Code and must not be repurposed as a substitute.

## 3. Confirmed producer-to-reader field mismatch

The snapshot writer persists `current_themes_json` in `self_mind_snapshots`. Metacognition's Phase-40 `_detect_drift()` calls:

```python
rows = self._smv.aspect_history("attention", window_s=_DRIFT_WINDOW_S)
themes = json.loads(r.get("current_themes_json") or "[]")
```

But the real `SelfMindView.aspect_history("attention")` projection selects only:

```text
taken_at, recent_belief_count_5m, recent_gate_count_5m, current_drive_theme
```

It omits `current_themes_json`, even though the snapshot row stores it and the downstream detector reads it.

Because the consumer uses `dict.get(..., "[]")`, this mismatch does not raise an exception. Each returned row becomes an empty theme set. Adjacent-set overlap is consequently zero, so the detector's `avg_overlap >= 0.7` condition cannot be reached through the real reader, even when the stored snapshots contain recurring themes.

The detector requires at least four history rows within its one-hour window. The same SelfMindView object is assigned to Metacognition at boot; `Metacognition.tick()` invokes `_detect_drift()`, and the chat route calls the metacognition tick. If the attention event were produced, it would be persisted as a metacognition event and could be rendered by `format_for_prompt()`. The failure is at the historical projection boundary, before event creation.

The uncertainty path is a useful contrast: `aspect_history("uncertainty")` selects `open_problem_count`, which the uncertainty-stagnation detector reads. This particular field mismatch is isolated to the attention projection.

## 4. Test coverage and characterization

The existing `tests/test_self_mind_view.py::TestAspectHistory` covers beliefs and uncertainty history, but not the attention projection. The inspected `tests/test_metacognition.py` covers existing groove-alert handling and goal drift; it did not directly exercise the Phase-40 attention-groove detector against the real SelfMindView reader.

Draft PR #488 adds a deterministic test-only probe. It seeds four temporary snapshot rows with identical theme JSON, demonstrates that the real attention reader omits that stored field and that the detector does not fire through the real reader, then supplies the expected field through a controlled history provider and verifies the detector's condition is reachable. Latest head `5d545085603f6607a5e2b33bce25803ca683e879`, workflow `46274342458`: **3,080 passed, 7 skipped, 5 xfailed, 86 subtests passed**; sandbox and baseline passed. PR remains draft and test-only.

## 5. Engineering interpretation

This is a producer → persisted record → projection API → consumer contract mismatch. It demonstrates a general NEX development lesson:

> A field being written is not proof that a downstream reader exposes it. A field being exposed is not proof that the consumer uses it. Verify the required field set at the actual consumer boundary.

The smallest future correction is to reconcile the contract in one place: either expose `current_themes_json` in the attention projection, or redesign the detector to use the fields the projection intentionally exposes. The source evidence strongly identifies the mismatch but does not, by itself, authorise a runtime change. Do not add another store, trace layer, scheduler or feature flag to compensate.

The chat summary and history path also show why temporal semantics must be explicit: current chat context is a live database projection; drift detection is based on periodic persisted snapshots. The two paths should be tested separately.

## 6. Boundaries

No runtime code, snapshot schema, writer cadence, metacognition thresholds, feature flags, production database, host process, Mind Map, action authority, frozen S-01–S-25/M1.8, accepted C-1 through C-4, revised U-08, Master Roadmap, Phase 0 or Gate 0 boundary changed. Mind Aspects remain interpretive; the Tibetan Mind Map remains descriptive only. No formal sentience/consciousness claim is implied.


## 7. Adjacent prompt context: ProblemMemory

The GUI route also has a separate `ProblemMemory` block before the ToolCaller path. It calls `find_matching(prompt)` on the raw human sentence and, if any open problem matches, injects the first match's title, description, plan and observations. This can supply a problem title independently of SelfMindView's compact summary, so the summary's ID-only wording is not evidence that the model lacks problem titles globally.

This is still lexical context retrieval (at least two content-word overlaps), not Sentence Code. The current SelfMindView intention projection (latest open problem/drive) and the ProblemMemory match (open problem matching the current prompt) are separate data paths and may refer to different records. ToolCaller does not receive either result; it receives the original prompt.


## 8. ProblemMemory may supply separate matching context

The GUI route has a separate ProblemMemory block: it matches the raw prompt against open problems and injects the first match's title, description, plan and observations. This can supply a title independently of SelfMindView's compact current summary, so the summary's ID-only wording is not evidence that problem titles are absent from the complete prompt. The match is lexical and recency-ordered, not Sentence Code. Other ProblemMemory consumers are mapped in the Sentence Code locator and sentence-to-operation boundary note.
