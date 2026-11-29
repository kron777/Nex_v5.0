# NEX Stage-2 cross-stage consumer trace — 29 November 2026

**Repository:** kron777/Nex_v5.0  
**Evidence snapshot:** main at 30cc14221aa9c0acab8bbcc3012d5b72b32b79a6  
**Status:** source-only pathway trace. No runtime change.

## 1. Why this trace exists

The initial concurrency study found shared Bonsai/Membrane mutations and status reads, but the Stage-2 object is consumed beyond its own worker module. The same DynamicState is passed into Stage 3 World Model, Stage 4 Membrane and Stage 6 Fountain. This note distinguishes the Stage-2 Membrane accumulator from the separate Stage-4 self/world Membrane and traces the actual cross-stage consumers.

## 2. Object identity — do not conflate the two Membranes

- **Stage-2 Membrane:** `DynamicState.membrane`, constructed by `theory_x/stage2_dynamic/membrane.py`. Holds the aperture and accumulator. The Stage-2 workers call `add_to_accumulator`, `decay_accumulator`, `flush_accumulator` and `recalc_aperture`.
- **Stage-4 Membrane:** `AppState.membrane` / `MembraneState`, built by `theory_x/stage4_membrane/__init__.py`. Holds a classifier, self-model, query router and optional behavioural self-model. GUI calls its `route()`, `snapshot()` and classification APIs.
- They are different objects, with different responsibilities. The Stage-4 router receives Stage-2 DynamicState as a separate argument; it does not consume the Stage-2 accumulator list.

## 3. Stage-3 World Model consumes F-step events

At build time, `theory_x/stage3_world_model/__init__.py::build_world_model()` calls `PipelineHooks.register(dynamic_state)`. The hook sets `dynamic_state._pipeline_hook = PipelineHooks.on_pipeline_event`.

Stage-2 `run_pipeline()` calls this hook after `step_F()` for each processed event. The Stage-3 hook:
- ignores events below magnitude 0.6;
- tokenizes the original sensation source and branch ID;
- reads up to 50 recent unpaused/unlocked beliefs (and, when the TIER_CLIMB flag is armed, a bounded additional T6 population);
- corroborates a belief when token overlap reaches 0.7.

The hook does not check whether `tree.attend()` returned a node. This clarifies the F-step's present semantics: it is a processed sensory-event record consumed for belief corroboration, not a certificate that Bonsai attendance succeeded. The hook uses the branch ID as a token, not as a live node reference. A prune between E and F can still leave an F event and accumulator entry, but no successful-attendance claim is made by the current hook.

This is a source-traced consumer, not evidence that corroboration improves belief quality. The causal/effectiveness question requires separate controlled tests.

## 4. Stage-4 Membrane consumes DynamicState status

- `run.py` passes the Stage-2 DynamicState to `build_membrane(..., dynamic_state=dynamic)`.
- `MembraneState` passes it into its `SelfModel` and `QueryRouter`.
- `SelfModel.snapshot()` calls `dynamic_state.status()` once for meta-awareness fields (pipeline runs, active branches, consolidation state) and a second time for attention fields (branch list, focus and aggregate texture). The two groups can therefore represent different status moments.
- `QueryRouter._outside_route()` calls `dynamic_state.status()` to build outside-query context.
- `gui/server.py` calls the Stage-4 `state.membrane.route(..., dynamic_state=state.dynamic)` for chat routing.

This adds cross-stage consumers of the composite DynamicState status. Whether the self-model requires a single coherent snapshot across its meta-awareness and attention sections is UNKNOWN.

## 5. Stage-6 Fountain consumes DynamicState status

The Fountain readiness evaluator calls `dynamic_state.status()` to decide whether a generation may proceed. After readiness, `_generate()` obtains another status for prompt framing and branch attribution. The latter status is reused for Global Workspace framing and post-generation attribution. Readiness and prompt framing may therefore observe different moments; no incorrect decision has been demonstrated.

## 6. Stage-2 Membrane flush remains unconsumed

The Stage-2 Membrane module docstring says flush synthesises pattern-sensations and feeds them back through the A–F pipeline. The current `_accumulator_loop()` calls `flush_accumulator()` and uses the returned list only to log its length. The entries then leave scope. The Stage-3 hook above consumes each F event immediately; it does not consume flushed accumulator batches and is not the documented flush-feedback path. Stage-4 Membrane is also not that consumer.

**Disposition:** the module docstring is either aspirational/stale or a feedback wire is missing. The controlling frozen specification/roadmap contract has not been located. Do not implement feedback, remove the claim, create another event store or change the worker until the intended feedback semantics and recursion bound are established.

## 7. What this changes in the investigation

- The E/F ambiguity is narrowed: source shows F means a processed event and the Stage-3 hook consumes it as sensory evidence, not proof of successful Bonsai attendance.
- The remaining concern is whether a stale branch ID should be retained in the Stage-2 accumulator when attendance returns None, especially if flush feedback is ever implemented. Current flushed batches are discarded.
- DynamicState status is consumed by Stage 4 and Stage 6, not just the Stage-2 status endpoint. Stage-4 SelfModel takes two status snapshots in one self-model snapshot; Stage-4 QueryRouter takes another; Fountain readiness and generation take separate snapshots.
- No cross-stage snapshot-consistency failure has been reproduced. The requirement may be best-effort consistency; do not impose transaction semantics without a consumer requirement.

No runtime, database, feature flag, worker topology, map authority or host state changed. Phase 0 only; Gate 0 remains pending.
