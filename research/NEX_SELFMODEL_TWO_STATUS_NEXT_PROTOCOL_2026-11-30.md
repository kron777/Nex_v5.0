# Next bounded protocol: two DynamicState reads in one SelfModel snapshot

**Status:** source-reviewed proposal; no new experiment executed.
**Prepared:** 30 November 2026.
**Runtime source:** #505, `997d8dac1a2272ba2a8219f2a966a1bda84abba8`.
**Documentation reviewed:** #506 at `f90e8f47abe340768998ee6dd563d0133c8410ba`, through §194. Root is preparing completed Interoception evidence for §195. Source, ownership and independent-scope receipts accompany this note under `research/receipts/selfmodel-two-status-next-protocol.*.json`.

## Recommendation and decision value

Retain this candidate as one small core producer-to-consumer characterization. Ask: **can a real Bonsai attendance transition between SelfModel's two real DynamicState reads produce a structured snapshot whose meta-awareness and attention counts refer to different states, and what does the existing formatter retain?**

The proposed experiment would characterize the source-only possibility recorded in INDEX §75 without repeating the completed Interoception sample-age study. It would distinguish the structured self-state contract from the text supplied to an INSIDE route. A mixed structured result would support an explicit best-effort/consistency contract discussion. It would not itself establish a defect, justify locks or a cache change, or show that a model received contradictory text.

## Current source and ownership

| Boundary | Pinned source facts |
|---|---|
| Real producer | `theory_x/stage2_dynamic/bonsai.py::BonsaiTree.init_tree/attend/snapshot` initializes ten seed branches at focus 0. `ai_research` has curiosity weight 1.0; `attend("ai_research", 1.0)` increases its focus to 0.1 and texture to 0.03. `snapshot()` counts focus strictly greater than `_PRUNE_FLOOR = 0.05`. |
| Actual status | `theory_x/stage2_dynamic/__init__.py::DynamicState.status` calls the real tree snapshot and includes its branches and active count, then independently reads aperture and worker fields. This protocol does not test coherence within a status call. |
| Two consumer reads | `theory_x/stage4_membrane/self_model.py::SelfModel.snapshot` first takes `active_branch_count` into `meta_awareness.active_branches`, then calls status again and counts branches with `focus_num > 0.05` into `attention.active_branch_count`. The two thresholds match. Direct snapshot does not read the TTL cache. |
| Production ownership | `run.py` constructs one DynamicState and passes it to `build_membrane`, which supplies that same object to SelfModel. Stage-2 `_sense_poll_loop -> run_pipeline -> step_F` uses `tree.attend`. A directly scheduled attend uses that real mutation primitive, while omitting pipeline selection, logging and the worker's pipeline-run increment. |
| Structured consumers | `MembraneState.snapshot` delegates to SelfModel. `gui/server.py::api_membrane_snapshot` serializes the resulting dictionary. This is source evidence only; HTTP is outside the proposed execution. |
| Text boundary | `format_self_state` renders attention but does **not** render meta-awareness. `QueryRouter._inside_route` calls fresh snapshot, formats it and returns the same object. `gui/static/app.js::refreshMembraneSnapshot` reads only proprioception and temporal fields. No contradiction in a native GUI or model response follows from a mixed dictionary. |

The authenticated #506 ownership marker, refreshed at its reported update `2026-11-30T13:30:35Z`, assigns Interoception and excludes duplication of completed beliefs-query/display work. It does not claim this DynamicState experiment. A scoped open-PR search for `"snapshot" "SelfModel"` returned #506, #476 and #49, all documentation/evidence titles; no separate active implementation was located in that search. Refresh ownership before implementation.

## Existing evidence and the remaining gap

INDEX §75, the Stage-2 cross-stage consumer trace and concurrency-remediation study explicitly leave the consistency requirement unknown. G-93 concerns four reproduced lost updates; those are a different boundary.

`tests/test_meta_awareness_wire_characterization.py` supplies a static fake status dictionary, including count 3 with an empty branch list, and checks the meta fields. It does not measure two real statuses. `tests/test_self_model.py` uses no DynamicState for protocol/cache tests. `tests/test_membrane.py` covers shape, sensor reads, formatting and endpoint availability. `tests/test_dynamic.py` covers Bonsai/pipeline and downstream selection; the four concurrency tests cover lost mutations. No completed real-attend-between-SelfModel-status-reads experiment was located in these tests or the inspected research/experiment inventory.

The manual's evidence distinctions and research → bounded implementation → rescan → consequence analysis → documentation cycle remain applicable. The remediation study's proposed snapshot regression test follows a future agreed consistency contract. The proposed observation here records current relationships; it must not assert an invented atomicity requirement as a production regression oracle.

The two historical SelfModel design notes describe live per-request snapshots. No explicit cross-field atomicity requirement was located there. `SELF_MODEL_B1_DESIGN.md` also says meta-awareness lines will appear when supplied; the current pinned formatter does not emit those fields, so that historical wording must not become this experiment's oracle.

## Smallest discriminating execution, if assigned

Use one fresh exact-505 checkout and one temporary canonical substrate. Construct real BonsaiTree, Stage-2 Membrane, DynamicState and SelfModel directly. Use the same actual DynamicState throughout and real canonical sense/beliefs Readers. Explicitly leave unused crystallizer/drive-detector dependencies inert; do not start stage builders, schedulers or faculty workers. Canonical initialization Writer workers remain real and must close normally. Do not patch clocks, fabricate status dictionaries, replace tree mutations, invoke HTTP or request a model.

Capture the original bound DynamicState.status method. A fixture-owned pass-through wrapper records each actual return. For the middle observation only, after the first original status call completes and before control reaches SelfModel's second call, invoke the original tree.attend once. Restore the method binding in cleanup. This is a deliberately scheduled between-call transition, not a claim that background threads raced on a host.

| Observation | State/schedule | Prediction, not measured |
|---|---|---|
| Stable before | Initialized tree; no mutation during either status read | meta active 0; attention active 0; no attention line |
| Between-call transition | Same tree; one original attend after first status read | meta active 0; attention active 1; hottest `ai_research` at 0.10 |
| Stable after | Same attended tree; no second mutation | meta active 1; attention active 1; same formatted attention as middle observation |

Preserve all six SelfModel-owned actual status returns, all three complete snapshots and exact formatter strings, branch identity/focus before and after the one attend, object ownership, raw timestamps, diagnostics and cleanup evidence. Check actual status-call and attend counts, threshold-derived counts, the precise return-to-field relationships and stable controls **outside** production exception catches. If an instrumentation error is swallowed, those checks must fail; it is not a result.

The discriminating conclusion requires each captured status to be internally consistent for the tested count projection, while only the middle composite combines the two states. If the expected count crossing, call order, field ownership or stable controls fail, reject that conclusion and retain the raw evidence. If formatting contains both groups contrary to current source, revise the text-scope conclusion.

## Independent review and limits

Request independent source review and reproduction of the frozen implementation when assigned. Review must verify the original status/mutation calls, shared object identity, exact scheduling boundary, canonical data access, raw return-to-field ownership and formatter-only projection. It must not normalize away count/focus differences or count constructor declarations as monitored no-I/O evidence.

Follow the existing exclusive-output preflight, isolated real error sink, full runtime inventory including ignored paths, and relevant outside-path preservation. Record any helper reuse by exact hash. Preserve raw volatile timestamps; compare only a named semantic projection and audit any excluded leaves separately.

No new fixture was run for this note. Coherence policy, runtime occurrence/frequency, other within-status interleavings, other consumers, model uptake, native visibility and actual host state remain unmeasured. No remedy, production change or Phase 0/Gate 0 advancement is selected.
