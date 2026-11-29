# NEX Bonsai-to-Fountain and Global Workspace trace

**Date:** 29 November 2026  
**Base:** `kron777/Nex_v5.0` main at `30cc14221aa9c0acab8bbcc3012d5b72b32b79a6` (post-PR #466 and fourth Stage-2 race probe)  
**Status:** fixture-level Bonsai-to-Fountain/Global Workspace wiring trace, extended with Stage-2 accumulator flush and F-step semantics. No runtime changes.

## 1. Source path

The Stage-2 A–F pipeline maps external sense events to a branch, computes magnitude, applies the membrane aperture, derives valence and calls `BonsaiTree.attend()`. Bonsai's branch focus/texture is the shared state read by downstream consumers.

### Fountain branch choice

`FountainGenerator.fire → status["branches"] → sort by focus_num → _weighted_branch_pick(sorted_branches, top_pick)`

- With `NEX5_BRANCH_TEMP` unset, zero, invalid or non-positive, the true top-focus branch is returned unchanged.
- With a positive temperature, the function applies softmax weights to all non-empty branch IDs and performs a roulette draw. This can surface a lower-focus branch; the temperature is an explicit feature flag and defaults OFF.
- Errors fall back to the hottest branch.

### Global Workspace framing

`GlobalWorkspace.arbitrate → _bonsai_candidate(status) → (focus_num × _W_BONSAI, framing_text) → arbitrate_candidates(candidates)`

The hottest branch is admitted only when focus exceeds 0.1. Its salience is focus multiplied by the Bonsai weight. The pure arbitration helper chooses the highest-salience candidate and prepends its framing text; it does not remove other faculty blocks.

These are two independent consumers of the same Bonsai state: Fountain selects a branch for credit/carry, while Global Workspace chooses the leading frame for the thought.

## 2. Test added

`tests/test_dynamic.py::TestPipeline.test_bonsai_focus_propagates_to_fountain_branch_pick_and_workspace_frame`:

1. Sends 40 external `ai_research.arxiv` events through the real A–F pipeline using isolated temporary substrate writers.
2. Asserts the resulting Bonsai focus exceeds the Global Workspace threshold.
3. Asserts default Fountain selection returns the highest-focus branch.
4. Patches the random draw deterministically and verifies that positive temperature can select a lower-focus branch.
5. Passes the same branch snapshot to the Global Workspace Bonsai candidate and pure arbiter, verifying that the branch frames over a lower-salience momentum candidate.

The prior Stage-2 test remains the negative control for internal telemetry: `internal.proprioception` matches `systems` but its magnitude is zero, so it produces no Bonsai focus change, no F-step event and no Global Workspace Bonsai candidate from the unchanged snapshot.

## 3. Limits

This is a deterministic fixture characterization, not a live Fountain fire or runtime observation. It demonstrates that the code wires the same attention state into two downstream decisions. It does not establish that either decision improves reasoning, relevance or output quality.

The next experiment should measure winner-kind shifts and downstream output under one-variable perturbations: branch focus, workspace candidate salience and competing-drive weights separately. Do not activate production flags or modify salience weights for this characterization.


## 4. Stage-2 Membrane accumulator flush and F-step semantics

The `Membrane` module docstring claims the accumulator “on flush” synthesises pattern-sensations and feeds them back through the pipeline. The current production path does not implement that feedback: `_accumulator_loop()` calls `decay_accumulator()`, calls `flush_accumulator()`, and uses the returned entries only to log their count. The list is then discarded. The inspected Stage-2 worker has no call to `run_pipeline()` with flushed entries; the inspected GUI, Fountain generator and crystallizer contain no Stage-2 accumulator consumer. The Stage-2 README describes patterns of engagement but does not specify a feedback mechanism.

`step_F()` calls `tree.attend()` but ignores the return value; it then adds the branch/provenance/magnitude to the accumulator, logs an F event and increments its count. The function docstring says it returns the count logged, and the `pipeline_events` table has no attendance-success field. An F row therefore records F-stage pipeline logging, not verified successful Bonsai mutation. A prune between E and F can leave an accumulator entry for a branch that no longer exists. Whether this is intentional retention of incoming sensory material or an orphaned reference remains unknown.

**Disposition:** a source/documentation contract mismatch, not a verified behavioural defect. The module docstring may be aspirational/stale, or the feedback wire may be missing. The controlling frozen specification/roadmap authority has not been located in this pass. Do not implement feedback, remove the claim, add a second event store or change F-step semantics until the intended contract and all consumers are traced.


## 5. Cross-stage consumers of DynamicState and F events

Stage 3 World Model registers PipelineHooks.on_pipeline_event on DynamicState. run_pipeline invokes it after step_F; the hook uses sensation_source and branch_id tokens to corroborate matching beliefs when magnitude >= 0.6 and overlap >= 0.7. It does not require a successful tree.attend return. This confirms F as a processed sensory event, not an attendance-success record.

Stage 4 Membrane is a separate MembraneState object from DynamicState.membrane. It receives DynamicState as a separate dependency. Its SelfModel.snapshot() calls dynamic_state.status() twice for meta-awareness and attention; its QueryRouter._outside_route() calls status again for outside-query context. Stage 6 Fountain obtains status once for readiness and again for generation/prompt framing. These are cross-stage readers of the composite status; snapshot coherence requirements remain unknown.

The Stage-2 Membrane accumulator flush remains unconsumed: _accumulator_loop() logs the returned count and discards the entries. Neither the Stage 3 hook nor Stage 4 Membrane consumes flushed batches. The module docstring's feedback claim remains a contract gap, not an implemented path.


The status snapshot used for Fountain generation is also supplied to Global Workspace salience arbitration; this is an indirect consumer of the same snapshot, not a separate DynamicState.status() call. See `research/NEX_STAGE2_CROSS_STAGE_CONSUMER_TRACE_2026-11-29.md` for the full Stage-3/4/6 source map.
