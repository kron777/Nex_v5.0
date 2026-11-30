# Stage-2 E/F prune interleaving and downstream consumer characterization — 29 November 2026

**Repository:** `kron777/Nex_v5.0`  
**Source snapshot:** main `b0b1171dce7757daa20ce1f417de2530b789b6cc`  
**Test candidate:** draft PR #486, latest head `10fc67c7630334c69782996b7be329c6053c5c7e`  
**Status:** Phase 0 characterization. Exact-head CI for the latest test head is pending; no result is claimed here.

## Why this study was opened

The Stage-2 concurrency study already had four deterministic lost-update probes for separate Bonsai/Membrane mutations. It identified a fifth, narrower interleaving: Step E reads a branch, a concurrent consolidation pass may prune it, then Step F calls `attend()` with the stale branch ID. The existing source showed that Step F ignores the return value, but no end-to-end fixture had established what continues downstream.

## Source chain

1. `run_pipeline()` calls Step E and then Step F for a matched event.
2. Step E calls `tree.get(branch_id)` and uses the returned node to calculate valence.
3. The separately started `_consolidation_loop()` calls `consolidation_pass()` every 60 seconds.
4. `consolidation_pass()` reads the latest `internal.temporal` payload. When `seconds_since_last_user_message > 300`, it calls `tree.decay_pass()` followed by `tree.prune_pass()`.
5. Step F later calls `tree.attend(branch_id, magnitude)`. If pruning removed the branch, `attend()` returns `None`.
6. Current Step F does not inspect that return. It still appends the branch ID/provenance/magnitude to the Stage-2 Membrane accumulator, issues a `pipeline_events` F-row INSERT through the Writer, and increments its returned count.
7. If the post-F hook is attached, `run_pipeline()` sends the branch/source/magnitude/valence event to it.
8. Stage-3 `PipelineHooks.on_pipeline_event()` checks magnitude (minimum 0.6), tokenizes source and branch ID, reads its bounded belief candidate set and calls `BeliefPromoter.corroborate()` for rows meeting the overlap threshold (0.7). It does not receive or inspect an attendance-success result.

## Deterministic characterization

Draft PR #486 pauses a real `run_pipeline()` after Step E has returned its valenced branch and before Step F begins. It then calls the real `consolidation_pass()` against a controlled reader returning a synthetic quiet-period value of 301 seconds. The real decay/prune path removes the E-selected branch before the pipeline resumes.

The test verifies:
- `tree.attend()` returns `None`;
- Step F still returns one logged hit;
- the stale branch ID appears in the Membrane accumulator;
- the pipeline sends an F-row INSERT to the recording Writer (the fixture captures the call; it does not commit a real database row);
- the callback receives the event without an attendance-success field;
- the real Stage-3 `PipelineHooks` implementation accepts the synthetic event at a controlled magnitude above 0.6 and invokes a recording promoter for a controlled matching belief ID (the fixture does not exercise a real belief database or the production promoter's write effects).

This establishes the present source-level hand-off and the downstream consumer's current evidence contract under a forced fixture interleaving. It does not establish live-host frequency, model uptake, a production belief change, or the intended policy for retaining stale branch IDs as processed sensory evidence.

## Important distinctions

- F currently means a qualifying event was processed/logged by the pipeline, not that Bonsai attendance succeeded.
- The Stage-3 hook consumes the event as source/branch text evidence; it does not verify the Bonsai transition.
- The Membrane flush result is still separately discarded by the accumulator worker after logging its count. This study does not establish a flush-feedback consumer.
- The synthetic 301-second condition demonstrates the real quiet consolidation path, but the actual frequency and timing of that condition on the host remain UNKNOWN.

## Disposition and next step

This is a semantic/accounting boundary requiring policy clarification, not an automatic defect verdict. A branch ID may intentionally remain as a record of processed sensory input even if the mutable Bonsai branch is concurrently removed. The governing frozen specification/roadmap contract for this exact meaning has not been located.

Keep PR #486 draft until exact-head CI and review. Do not change Step F, add an attendance-success field, add locking, alter accumulator feedback, change schema, create another event store or change worker topology without an explicit reviewed contract. Continue tracing other F-event consumers and establish whether any consumer assumes successful attendance. Phase 0/Gate 0 remains; Phase 1 is not authorized.
