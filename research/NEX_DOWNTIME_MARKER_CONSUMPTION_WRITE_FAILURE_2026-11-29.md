# NEX clean-shutdown marker consumption before downtime-belief persistence

**Source baseline:** `kron777/Nex_v5.0` main at `b0b1171dce7757daa20ce1f417de2530b789b6cc` (29 November 2026).  
**Scope:** trace the clean shutdown marker across filesystem consumption and the following belief Writer operation.  
**Disposition:** Phase 0 source study plus test-only characterization in draft PR #484. No runtime change.

## 1. Marker production is durable

`downtime.mark_clean_shutdown()` removes a stale marker first, writes the new `last_shutdown.json` through a temporary file, fsyncs the file, atomically replaces the target, then fsyncs the directory entry. The marker contains a timestamp and reason. If persistence fails, the function removes any readable target and returns False.

The normal `run.py` graceful standby path calls this after request drain, producer quiescence and Writer close; if marker creation fails, the process exits unsuccessfully rather than claiming a clean shutdown.

## 2. Boot consumes the marker before inserting the witnessed belief

`downtime.record_boot()` does the following:
1. Increment the boot counter.
2. Read the clean marker, or fall back to the `state_snapshot.json` mtime if none exists.
3. Call `_consume_marker()`, which unlinks the clean marker and fsyncs the directory.
4. Calculate the gap and, if at least five seconds, build the `self_downtime` content.
5. Attempt the belief INSERT through the supplied Writer.
6. Catch any exception and return `recorded=False`; it does not restore the marker.

The marker is therefore consumed and durably removed before the belief INSERT succeeds.

## 3. Writer failure downgrades the next boot to the snapshot-mtime fallback

If the belief Writer fails:
- the current `record_boot()` returns `recorded=False` with the clean marker's original reason and exact timestamp in its returned values;
- no durable `self_downtime` belief exists;
- the clean marker is already gone;
- if `state_snapshot.json` remains, a later boot without a new clean marker uses its mtime and labels the gap `unclean`.

The fallback file timestamp may be older than the exact clean marker timestamp. The later record can therefore overestimate the offline interval by including online time between the last successful snapshot and the clean shutdown. §90 explains the mtime overhang.

This is a two-resource workflow: one filesystem marker is consumed, then a separate SQLite Writer persists the corresponding belief. There is no atomic transaction spanning those resources. The code deliberately catches the Writer failure to keep optional self-observation from aborting boot. The policy trade-off between one-shot marker consumption and retrying exact timestamp persistence remains UNKNOWN.

## 4. Characterization in PR #484

Draft PR #484 adds a temporary-directory/in-memory SQLite fixture:
- create a clean marker with a controlled timestamp;
- create a distinct older snapshot mtime;
- inject a failing beliefs Writer into the first recorder call;
- verify the marker is consumed, no belief row exists and the result reports clean_standby / recorded false;
- call again with a working Writer and verify the marker is absent, so the remaining snapshot mtime produces an unclean fallback record.

Latest test head: `4c0e1f826657db0783b8fc110f655bde4c72e65e`; exact-head CI is pending.

## 5. Disposition

This is a deterministic failure-path property, not a claim of an observed production failure. The current function's fail-safe goal is to keep boot alive even when the optional belief write fails. Whether exact timestamp preservation should be retried, journaled or intentionally dropped requires a persistence contract; do not move marker consumption or add a second journal during Phase 0.

**Next:** verify PR #484 exact-head CI; if the test passes, document the fallback boundary. No runtime remediation is selected.

**Boundaries:** source study and test-only characterization; no runtime, schema, flags, data, host state, frozen specification, Master Roadmap, Gate 0 or Phase 1 authority changed.


## Exact-head fixture result — PR #484 (29 November 2026)

Workflow `46263365709` passed at head `4c0e1f826657db0783b8fc110f655bde4c72e65e`: 3,080 passed, 7 skipped, 5 xfailed, 86 subtests. Baseline gate passed. Mind Map check: 30 nodes, 0 unverified, 12 dark, 2 blocked. The result validates the injected Writer-failure/marker-consumption fixture only; it does not establish that a live host has encountered this failure.
