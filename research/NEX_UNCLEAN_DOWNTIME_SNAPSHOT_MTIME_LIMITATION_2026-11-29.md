# NEX unclean-downtime timestamp: Fountain snapshot mtime is not a process heartbeat

**Source baseline:** `kron777/Nex_v5.0` main at `b0b1171dce7757daa20ce1f417de2530b789b6cc` (29 November 2026).  
**Scope:** trace the source and update semantics of the timestamp used by `downtime.record_boot()` when no clean-shutdown marker exists.  
**Disposition:** source study only. No runtime change or host measurement.

## 1. Fallback timestamp source

`theory_x/memory/downtime.py::record_boot()` follows this order:
1. Read the clean-shutdown marker; when present, use its timestamp and reason.
2. When the marker is absent/invalid, call `os.path.getmtime(state_snapshot.json)` and label the source `unclean`.
3. If neither marker nor snapshot file is available, classify as `first_boot`.

Thus the mtime is used as an approximation of the last time NEX was alive during an unclean shutdown. It is not the actual process termination timestamp.

## 2. What updates the JSON file mtime

The JSON is written by `StateSnapshotWriter.write_snapshot()`, which builds a snapshot and uses `_atomic_write()`: write to the sibling `.tmp` path, then replace the target file. The target's modification time therefore reflects the last successful snapshot-file replacement, not every process activity.

The normal caller is the Fountain loop in `theory_x/stage6_fountain/__init__.py`. It waits for the current Fountain interval, then can skip the snapshot call when:
- `dynamic_state is None`;
- `mode_state.current().fountain_enabled` is false (the loop continues before generation);
- shutdown is observed before the write;
- generation or another operation in the loop raises before reaching the snapshot call.

When the loop does reach the call, it invokes `write_snapshot()` after `generator.generate()` and the drive-probe opportunity, whether or not `thought` is truthy. The write call itself returns False on failure and retains the previous target file/mtime; the caller does not treat that False return as a loop exception.

## 3. Consequence for unclean downtime estimation

If NEX remains alive after its last successful Fountain snapshot—for example, because Fountain is mode-disabled, generation is delayed, a loop pass fails before the write, or the snapshot write itself fails—the JSON mtime stops advancing while the process may still be running.

On the next boot without a clean-shutdown marker, `record_boot()` measures the gap from that older mtime. The computed offline duration therefore includes:
- the actual time after the process stopped; plus
- the interval between the last successful snapshot and actual process exit.

The second term is an online-staleness overhang. Its size is not established or bounded by the source alone; the configured interval and generation/loop delays affect it, and a long Fountain-disabled period can leave the file older still.

This is a source-derived limitation of the fallback estimate, not evidence that any particular live downtime record was inaccurate. The clean-shutdown marker path uses a separate timestamp and is not subject to this file-mtime approximation when a valid marker exists.

## 4. Better wording, not a fix

Calling the JSON mtime a universal “last-alive heartbeat” is too strong. The precise description is:

> Last successful restart-state snapshot written by an eligible Fountain loop pass; used as a best-effort proxy for the last-alive time after unclean shutdown.

Do not change the producer cadence, write a separate heartbeat, or adjust downtime beliefs without an approved contract and host evidence. Any stronger liveness guarantee would need an explicit process-owned heartbeat with its own cadence, failure semantics and lifecycle.

## 5. Evidence and next step

| Claim | Evidence | Limit |
|---|---|---|
| Unclean fallback uses JSON file mtime | Source-inspected `downtime.py` | No newly induced host crash |
| JSON file mtime changes only after successful atomic snapshot replace | Source-inspected `snapshot_writer.py` | No real-host mtime trace |
| Snapshot call is Fountain-loop dependent and follows mode/dynamic gates | Source-inspected Fountain loop | Live mode state and cadence UNKNOWN |
| Unclean duration can include online-staleness overhang | Direct consequence of timestamp selection | Magnitude not measured |
| Valid clean marker uses separate exact timestamp | Source-inspected shutdown/boot paths | No current host shutdown drill in this pass |

Next: retain current semantics and label the value as a proxy. A host-observed comparison would require timestamping the last successful state snapshot and the actual SIGTERM/crash boundary in a controlled diagnostic run; do not infer the error bound from the loop's nominal interval alone.

**Boundaries:** source research only; no runtime code, schema, flags, data, host state, frozen specifications, roadmap, Gate 0 or Phase 1 authority changed.
