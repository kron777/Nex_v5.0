# Stage-2 concurrency remediation study — 29 November 2026

**Repository:** `kron777/Nex_v5.0`  
**Evidence snapshot:** main at `52b93ddddf3e06e7701d291442f4e1992c07a862`  
**Status:** Phase 0 source/contract study only. No remediation selected or implemented.

## 1. Why this study was triggered

Four deterministic expected-failure tests now reproduce lost updates across the shared BonsaiTree and Membrane objects. The workers are independent threads, and the same mutable state is read or changed by more than one owner. This crosses the “Study Gate” threshold: a local lock patch would be premature until the state-transition and consistency contracts are understood.

## 2. Current shared-state ownership map

| Worker / path | BonsaiTree access | Membrane access | Cadence / role |
|---|---|---|---|
| `_sense_poll_loop → run_pipeline → step_F` | `attend()` | `add_to_accumulator()`, reads `aperture` earlier in D | polls every 2.5s; processes external sense events |
| `_accumulator_loop` | `refresh_cadence()`, `decay_pass()` | `decay_accumulator()`, `flush_accumulator()` | every 30s |
| `_consolidation_loop → consolidation_pass` | `decay_pass()`, `prune_pass()` | none directly | every 60s |
| `_aperture_loop` | `all_nodes()` then aggregate texture | `recalc_aperture()` | every 5s |
| `_snapshot_loop` | `snapshot()` | reads `aperture` | every 60s |
| `DynamicState.status()` | `snapshot()` | reads `aperture` | on status requests / Fountain calls |

The Fountain path obtains status for readiness and then obtains another status for prompt framing and branch attribution. The latter consumers share the second dictionary; readiness may have observed an earlier moment.

## 3. Invariants already supported by evidence

These are testable safety properties, not an implementation prescription:

1. **Attendance survives prune:** if `attend()` successfully returns a node and resets its prune counter, a stale prune decision must not subsequently delete that node without re-evaluating the current state.
2. **Attendance survives decay:** a concurrent successful attendance increment must not be overwritten by a decay result computed from an older focus value.
3. **Accumulator conservation:** an accepted append must either be present in the batch returned by flush or remain pending in the accumulator. It must not disappear between those states.
4. **Snapshot contract — UNKNOWN:** determine whether a Bonsai snapshot must be internally coherent across all node fields and whether a combined DynamicState status must be coherent across Bonsai, Membrane and worker counters.
5. **F-step semantics — UNKNOWN:** `step_F()` logs and counts F-stage events even when `tree.attend()` returns `None`. The function's own docstring says the return is the count logged; the database row has no success field. Establish whether this is intentional attempted-input retention or a successful-attendance claim.
6. **Flush feedback contract — UNKNOWN:** the Membrane module docstring claims pattern-sensation feedback, but the current worker only logs the number flushed and discards the returned entries. Establish whether this is stale prose or a missing feedback path.

## 4. Remediation options — comparison only

### A. Per-object re-entrant locks

- One Bonsai lock protects the node dictionary, node-field read/modify/write operations, pruning decisions, snapshots and any aggregate read that uses live node references.
- One Membrane lock protects aperture, accumulator list and total weight as one state unit.
- Keep database I/O outside critical sections.
- This is the smallest structural change if the objects remain independently owned.
- It does **not** make the cross-object `step_F` transition atomic. The contract must say whether tree attendance and accumulator insertion are one transaction or two related records.
- A fixed lock order is mandatory if a caller must hold both locks. Avoid hidden nested acquisition.

### B. Single-owner state actor / command queue

- One Stage-2 owner serializes attendance, decay, pruning, aperture recalculation and accumulator operations.
- Other workers submit commands and consume immutable snapshots.
- This makes ordering explicit and can eliminate most shared mutable access.
- It changes worker topology, queue latency, backpressure, shutdown/drain semantics and event ordering. It is a larger change and requires lifecycle tests.

### C. Versioned optimistic updates

- A writer captures a version, computes outside the critical section and commits only if the version is unchanged; otherwise it retries or abandons the stale result.
- This can reduce lock hold time but complicates retry policy, starvation and atomicity across related fields.
- No evidence currently requires this complexity.

### D. Immutable reader snapshots

- Readers receive detached copies or versioned immutable snapshots rather than live node references.
- This improves read consistency but does not, by itself, prevent lost writes between concurrent mutators.
- Pair it with an explicit writer-ownership or synchronization strategy.

**No option is selected.** A per-object lock is a plausible smallest candidate, not an approved fix. A single-owner actor may be cleaner if cross-object atomicity is required. The contract determines the choice.

## 5. Questions that must be answered before implementation

1. Are Bonsai attendance and Membrane accumulation independent records, or one logical event that must commit atomically?
2. Does an F-step record mean “attempted/processed input” or “successful tree attendance”?
3. What should a Membrane flush do? If it feeds back, should it create a new row through the existing `sense_events` substrate, and what prevents recursive amplification? Do not create a second event store.
4. Does Fountain readiness need to use the exact same snapshot later used for prompt framing, or is a fresh best-effort snapshot acceptable?
5. Should `all_nodes()` return detached copies, or is the caller expected to hold a read lock?
6. Can cadence refresh and other database reads stay outside state locks?
7. If cross-object locking is required, what single lock order prevents deadlock?

## 6. Validation path if a fix is later authorized

- Keep all four deterministic xfail probes active until a fix is selected.
- After the fix, convert the four xfails into ordinary passing assertions; do not hide them with deselections.
- Add a snapshot test only after the required consistency contract is written.
- Add flush-to-pipeline tests only after the feedback semantics and recursion bound are authorized.
- Run the full isolated baseline, sandbox probe, map check and exact-head CI.
- Re-scan every reader and writer after the change; a local lock that leaves one path outside the ownership boundary is not a fix.

## 7. Governance boundary

This note is a comparison of options, not a design approval. No lock, queue, version counter, schema, feature flag, worker topology, runtime behavior or host setting changed. Frozen S-01–S-25/M1.8, accepted C-1 through C-4, revised U-08, Master Roadmap, Phase 0/Gate 0 and the cognition/operation/approval/execution/verification separation remain unchanged. Phase 1 remains unauthorized.
