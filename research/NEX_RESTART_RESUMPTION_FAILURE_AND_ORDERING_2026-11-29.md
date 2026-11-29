# NEX restart resumption: boot ordering, partial replay and accounting boundaries

**Source baseline:** `kron777/Nex_v5.0` main at `b0b1171dce7757daa20ce1f417de2530b789b6cc` (29 November 2026).  
**Scope:** source-to-consumer trace across `run.py`, `theory_x/memory/downtime.py`, `theory_x/memory/resumption.py`, and `substrate/writer.py`.  
**Disposition:** Phase 0 characterization. No runtime remediation selected.

## 1. One JSON file has two boot-time readers, in a required order

The tracked boot sequence in `run.py` is:

1. Call `downtime.record_boot(..., snapshot_path=state_snapshot.json)`.
2. Call `ResumptionSeeder.run()` with the same JSON path.
3. Construct `StateSnapshotWriter` for the next runtime session and pass it into the Fountain builder.

The downtime recorder first reads the clean-shutdown marker. If no marker exists, it uses the snapshot file's modification time as a best-effort unclean-shutdown fallback. It then consumes the marker. The resumption seeder subsequently reads and moves the JSON state snapshot to `.consumed`.

The source comment explicitly says this order is required: if the seeder runs first, it moves the JSON file before `record_boot()` can use its mtime, making the unclean fallback fall through to `first_boot`. The comment records a live R1 drill on 31 October 2026 confirming the order matters. Preserve this as a causal boot-order invariant; do not reorder the two readers as a local refactor.

This means `state_snapshot.json` is not merely a resumption payload. It also serves as the last available file-time witness used for unclean-downtime estimation. The clean-shutdown marker takes precedence when available. The file mtime is an approximation, not an exact process-exit timestamp.

## 2. Resumption is atomic per database, not across both databases

For a recent snapshot (< 3 days), `ResumptionSeeder.run()` takes up to five `recent_belief_ids` and up to three pending probe records.

- Belief promotion uses `beliefs_writer.write_many_with_counts()` in the beliefs database. The Writer executes the batch inside one `BEGIN IMMEDIATE` / `COMMIT` transaction and returns rowcounts.
- Probe reissue uses `probes_writer.write_many()` in the probes database. That batch is also atomic within its own Writer transaction.
- The two Writers are distinct database owners. Their commits are not a global transaction spanning beliefs and probes.

The replay is therefore a two-store workflow with a possible partial-commit boundary.

## 3. A store failure can be swallowed before the snapshot is consumed

Both helper methods catch exceptions locally:

- `_promote_beliefs()` logs a failure and returns 0.
- `_reissue_probes()` logs a failure and returns 0.

After these calls return, `run()` unconditionally calls `_consume_snapshot()` and sets `executed=True`. Because the helper exception was contained, the top-level `error` field remains `None`.

Consequently, if one store write fails and the other succeeds, the file can still be moved to `.consumed` and the boot result can still report execution without an error. The failed store's replay opportunity is then not available from the original JSON on the next boot. This is a deterministic source-path possibility; the new fixture test in PR #479 injects a beliefs-writer failure while allowing the probes write to succeed.

This is not yet assigned a defect verdict. The method is documented as best-effort and non-raising, and the governing retry/at-most-once contract has not been located. The consequential distinction is that the current path is not an all-or-nothing replay across both stores.

A second containment boundary exists in `_consume_snapshot()`: it logs a move/rename failure but does not propagate it into `run()`'s result. If the source file remains after a failed move, a later boot may process it again. Probe reissue appends a note suffix, so repeated replay may not be idempotent. This remains source-derived conditional risk; move failure was not injected in the present characterization.

## 4. Probe count is the number of UPDATE statements, not rows reissued

`_reissue_probes()` builds one UPDATE statement for each snapshot probe ID, with a `WHERE response_received_at IS NULL` condition. It calls `write_many()`, then returns `len(statements)`.

A probe already answered since the snapshot contributes a statement but zero updated rows. The current return value and boot log therefore count attempted statements as “probes reissued”, not rows actually changed.

The existing happy-path fixture includes one pending and one already-answered probe while asserting `probes_reissued == 2`; it verifies the answered row is unchanged. PR #479 adds an explicit characterization assertion that the reported count can be 2 while only one row has the reissue suffix. This may be an acceptable attempts count, but the field and log wording currently imply successful reissues. Intent is UNKNOWN.

## 5. Evidence status

| Claim | Evidence | Limit |
|---|---|---|
| Downtime recorder must run before seeder | Current `run.py` order and source comment citing live R1 drill (31 Oct 2026) | No new boot-order integration test added in this pass |
| Belief batch is atomic within beliefs DB | `Writer.write_many_with_counts` implementation | Does not span probes DB |
| Probe batch is atomic within probes DB | `Writer.write_many` implementation | Does not span beliefs DB |
| One store failure may be swallowed and snapshot consumed | Source call path; PR #479 deterministic injected-failure fixture | Exact-head CI pending |
| Probe metric can count unmatched UPDATE statements | Source implementation and existing happy-path fixture; explicit PR #479 test | Exact-head CI pending |
| Snapshot move failure may leave source for replay | Source exception handling | No injected move-failure fixture yet |

## 6. Next bounded work

1. Verify exact-head CI for PR #479.
2. Preserve the `record_boot()`-before-`ResumptionSeeder.run()` ordering and add a focused boot-order test only if it can be done without refactoring runtime code.
3. Establish the intended replay contract: best-effort/at-most-once, or retryable. This decision affects whether consuming the snapshot after a partial write is correct.
4. If retryability is required, design a crash-safe progress/idempotency protocol across the two independent stores before implementation; do not pretend two SQLite Writers form one transaction.
5. Clarify whether `probes_reissued` means attempted IDs or rows actually updated. Do not alter the metric until its meaning is agreed.
6. Characterize `shutil.move` failure only if the chosen replay policy needs it.

**Boundaries:** source study and test-only characterization. No runtime code, schema, flags, database, host state, frozen S-01–S-25/M1.8, Master Roadmap, Gate 0, Phase 1 or action authority changed.


## Exact-head fixture result — PR #479 (29 November 2026)

Workflow `46260664203` passed at head `a3fe2781f4172e008e0ab9d39b58a95820831b3d`: 3,081 passed, 7 skipped, 5 xfailed, 86 subtests. Baseline gate and disposable sandbox probe passed. The test evidence characterizes the injected partial-replay path and statement-count semantics; it does not choose a retry policy.
