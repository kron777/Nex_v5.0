# SP58 — Snapshot pin acknowledgement and durable witness

Cycle 8 DEV1. Runtime pin `997d8dac1a2272ba2a8219f2a966a1bda84abba8`; prior card ledger sequence 613. Operator benefit: distinguish acknowledged SQL operation from an actually retained witness. Prior SW55 witness identity and signal retention return semantics motivated the test. No production or policy change.

## A–C: Trace, connection, effect

Source inspection located actual `tools/snapshots.py` (blob `223c5dd5c01f7892f40ee712abe978bd9c25e1e0`), `_get_rw`, `cmd_pin`, `cmd_show`, and `main`; actual `theory_x/snapshots/snapshots.py` (blob `c0f3fe7178e637e77b5d5dcdb231f9ff98d8e574`) capture and pin methods. `substrate/schema/dynamic.sql` blob `1d56e7e98ea882d6ae3a73bdef6108d310973a73`; exact table declarations. Pin returns true after nonthrowing UPDATE without checking affected rows. `cmd_pin` prints OK for truthy result; actual show joins event and snapshot. `main` does not assign cmd_pin return to rc (source only; no subprocess main/exit-status test). Read `scripts/snapshot.py`: distinct operator reporting script, not pin consumer. Fresh PR ownership read: no overlapping named pin investigation.

Two same-environment runs each created synthetic fire IDs 1 and 2 using canonical Writer; actual capture created one witness for ID1, pinned 0 initially. Actual selected factory, capture, pin, `cmd_pin`, `_fmt_ts` and `cmd_show` bodies executed with archived original substrate and Watcher. Writer subclass only records real return values and tracks objects for explicit closure; no writer behavior replacement. Vary only target snapshot existence; both fire rows exist. No external process/host data or full application; partial two-table schema, synthetic fire payload and actual clock for witness capture.

| Fire target | Pin output | cmd_pin return | Show return | Stored snapshot effect |
|---|---|---|---|---|
| 1 (witness exists) | pin #1: OK | None | 0 | pinned 0→1 |
| 2 (witness absent) | pin #2: OK | None | 1 | no snapshot; entire store unchanged from prior pin |

Actual show for 2 prints `No snapshot for fountain_event_id=2`. Both UPDATE returns 0 (Writer lastrowid, not affected rows); compare actual canonical readbacks rather than interpret it as rowcount. Two captures, four pin calls/four shows, 10 real writer lifecycles closed, two closed-store integrity/readback checks passed. All original fire records preserved. No ring events. Eight extract checks and eight archived source blob checks before/after; two printed projections identical. Six raw varying leaves retained (five repetitions of the actual capture timestamp and one rendered timestamp); no full raw-byte equality claim. Native Watcher SP58-C1 test passed; native RDO and Extrapolator blocked (known checkout absent, Git DNS failed). No independent reproduction, complete caller scan, canonical docs-owner integration or live evidence.

## D–E: Interpretation and next

Pin acknowledgement alone does not establish a preserved witness, but existing show is an effective discriminating reader for this fixture. No approved semantics requiring an absent-target failure was located. Manual-owner wording: `pin` acknowledges a nonthrowing UPDATE; independently `show` distinguishes presence/pinned state. Do not infer retention protection from an acknowledgement without the target record. No repair authorized. Ask whether reported prune counts represent actual deletions and whether current pin protection is rechecked at delete; select only a distinct authorized decision with actual consumer and prior-coverage control. Gate0 pending.

Evidence archive: nex-cycle8-dev1-58.tar.gz SHA256 6af9fbb37fd57e5092e164e23122fa77d5d594902334dfb528c100a917e036a0; 35 manifest entries checked. Includes source extracts, actual receipts, raw differences, Watcher journals, closed stores and replay probe. Archive is attached to the continuation result, not added to this branch.
