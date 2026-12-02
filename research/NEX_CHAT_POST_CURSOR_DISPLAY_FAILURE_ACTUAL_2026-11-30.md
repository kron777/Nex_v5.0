# NEX: actual recent-message responses through post-cursor display faults

Date: 30 November 2026. Phase 0 evidence; Gate 0 remains pending.

## Result and scope

The queued canonical-storage/Flask version of INDEX §189 is complete. On exact #505, all three cases receive the same two successful real responses, but their modeled insertions differ. The unchanged source advances its cursor to the newest returned timestamp before attempting display. A deliberately thrown element-operation error then ends that callback through its existing silent catch. The next source-generated request selects the newly committed third row; it does not revisit the older rows in this two-callback observation.

| Case | First actual response IDs | First inserted row associations | Second actual response / new insertion | Final inserted row associations |
|---|---|---|---|---|
| Normal | `[2,1]` | `[2,1]` | `[3]` / `[3]` | `[2,1,3]` |
| Throw before first `appendChild` insertion | `[2,1]` | `[]` | `[3]` / `[3]` | `[3]` |
| Throw at first `scrollTop` assignment, after insertion | `[2,1]` | `[2]` | `[3]` / `[3]` | `[2,3]` |

Each complete execution makes **six actual Flask test-client GETs** driven by the unchanged frontend's generated URLs. All return HTTP 200; each body is consumed once. Each case uses one persistent source VM for both callbacks. The database retains all three complete rows, including after the real `AppState.close` call. The author, root and independent reviewer reproduce the result. Their complete receipts retain real close timings; they are not byte-identical receipts.

The element model, its injected errors, virtual clock, timer dispatch and response-delivery gates remain explicit fixture mechanisms. This is not a native browser fault or live-host incident. Two callbacks do not establish permanent omission, an automatic retry mechanism, complete delivery, pagination, an exactly-once contract or a selected production repair.

## Source identity and the real-corpus adaptation

Runtime: `997d8dac1a2272ba2a8219f2a966a1bda84abba8` (#505), tree `f5b12c89608784b851fdaff9294eb542c06cf972`. Full source pins before/after are in every receipt. Principal SHA-256 pins are:

| Source | SHA-256 |
|---|---|
| `gui/server.py` | `9d899c531bc0e9860fce8dba1465fa0b4aed67d3702f591a41a0bc4141d8f735` |
| `gui/static/app.js` | `8a48962842b85d3d4cac4d0c133bd00059436c3925257d489f8300d4cab21768` |
| `substrate/schema/conversations.sql` | `e7a36f7e4b357586d2c8347b4949458eeff79d69d58193a86b87156beec9cd1b` |
| `errors.py` | `86818f2b3eb395150a1b824332cc674ce5f6c0f681326735e1d6a5f5cf02fabf` |

The original §189 source model uses `role='assistant'`. The actual schema accepts only `user`, `nex` and `system`. A development setup using the original role failed at the real Writer's CHECK constraint, before VM initialization or any GET, and emitted no final result receipt. It is an authoring finding, not an additional passed case or refusal control.

This experiment uses valid **`role='nex'`**. It retains `internal_focus_loop`, unique `row-N` contents, an empty register, IDs and stored timestamps, and the intended callback sequence. The adaptation is recorded explicitly in the instrument and receipts. Both roles take `appendChat`'s same non-user class/label branch by source inspection; paired runtime rendering equivalence was not separately measured. Therefore this is the actual-storage counterpart with a disclosed role adaptation, not a literal identical-corpus reproduction. The old model, schema and source remain unchanged.

## Commit, request and effect order

Let `T=1700000000`. Before source initialization, the canonical Writer commits rows 1 and 2 with stored timestamps `T+1` and `T+2`; a real Reader confirms both. Initialization occurs at explicit virtual `T+60`, so the source initializes `lastChatTs=T`. The actual registered interval is 15,000 ms, but callbacks are manually dispatched; no wall-clock timing claim follows.

At acknowledged virtual `T+75`, callback one generates `/api/chat/recent?since=1700000000`. Its real Flask response contains `[2,1]`. The bridge retains the actual response body/hash and hands that owned body to the source JSON consumer. The source cursor becomes `T+2` before either planned failure. The original `apiFetch` promise fulfills in every case. An observer rebinds its callable name but returns that original promise; its source body and the polling catch remain unchanged.

Only after callback one has completed does the real Writer insert row 3 and the Reader confirm it. Its **stored timestamp is `T+3`**, while the explicit virtual clock remains **`T+75`** at that commit checkpoint. Stored event time and commit scheduling are separate observations.

At acknowledged virtual `T+90`, callback two in the same VM generates `since=1700000002`. The actual endpoint selects `[3]`, which is consumed and inserted in all cases. The final cursor is `T+3`. Earlier rows remain in storage; this observed request does not select them because its strict timestamp boundary has advanced.

All three cases share the same corresponding actual response bodies:

| Response | SHA-256 |
|---|---|
| First, IDs `[2,1]` | `dc61324b8c20db9b39886e6e280fc9463344a00861f9d632247449dc4fcf5a98` |
| Second, ID `[3]` | `07d70c041f7e1aa7b910056777cd5dfd4c066714b3e33cb7d23e8ac9ba296242` |

## Fault-site evidence and identities

The modeled host operations throw exactly once at the named site. They are not exceptions from a real browser. Assertions outside the source's silent catch verify body ownership, operation order, exact attempted/completed effects, fault count, cursor, callback completion and absence of unexpected model/API violations.

| Direct fault checkpoint | Cursor | Bodies consumed | Elements allocated | Elements inserted | Scroll attempts | Completed scroll updates |
|---|---:|---:|---:|---:|---:|---:|
| Before first insertion | `T+2` | 1 | 1 | 0 | 0 | 0 |
| After first insertion, at scroll assignment | `T+2` | 1 | 1 | 1 | 1 | 0 |

In the normal first callback, rows 2 and 1 each complete insertion and scrolling. In either fault case row 1 is not attempted. Callback two inserts and scrolls row 3 without a fault.

The source does not pass a production message trace ID to `appendChat`. The instrument associates unique rendered `row-N` contents with fixture database rows. Separately assigned element-allocation labels record allocation identity. Final inserted allocation labels are `[1,2,3]`, `[2]`, and `[1,2]` for the three cases, respectively. In the before-insertion case, allocation 1 exists but is never inserted; the later row-3 element is allocation 2. Neither label scheme is presented as a production trace facility.

## Error observations, containment and integrity

Each case has ten actual error-ring checkpoints, including after cleanup, with empty recorded event lists. The isolated real error channel produces no sink file or handler in these observations. Empty ring/disk states are not a count of calls to `record` or proof of universal/native invisibility. The frontend exception is confined to the modeled Node element operation and is caught by the unchanged frontend source; it is not a Python route failure like §190.

The separate source audit locates the silent polling catch and finds no error/rejection listener in its enumerated app/template registration sites, and no frontend caller of `/api/errors/recent`. It retains exact paths, matches, scope and hashes in `experiments/exp_chat_display_error_source_audit_2026_11_30.results.json`. General observability/degradation intent in `SPECIFICATION.md` does not supply a located complete-delivery or recovery contract. Source absence in this bounded audit does not prove every deployment's visibility.

The fixture isolates real error rings and sink configuration and restores the original globals and named logger settings. It substitutes a fixture session-secret provider for persistent `_ensure_secret`, restores the original binding, and excludes normal session-secret initialization from its claims. The JSONL bridge closes successfully. Real close reports have success, no deadline exceedance and no surviving producer/writer threads or reported producer/scheduler/writer errors. All three rows are read back after close.

All **1,101 runtime filesystem entries, including 1,010 regular files and ignored paths, are unchanged**; the checkout is clean. Scoped chat POST, model request-function and tool-execution observations are zero. These checks do not claim universal thread/I/O monitoring or external network isolation.

## Reproduction and retained artifacts

The new driver requires its CJS companion and the **already published, unchanged adjacent** `exp_chat_recent_query_failure_2026_11_30.py` (SHA-256 `1716370ab08fb91e899c34b5ae10dbe9875a7f6fd436017be92a56603954e1b7`). It verifies that helper before importing it with bytecode disabled. Reused components are the JSONL bridge, error containment, source checks and complete filesystem snapshot helpers; the earlier CJS is not imported. Keep the three files adjacent as published under `research/experiments/`.

With a clean checkout at the exact runtime pin, the installed Python/Flask dependencies and Node available, run from the evidence checkout using new destinations outside the runtime:

```bash
python research/experiments/exp_chat_display_failure_2026_11_30.py \
  --code /absolute/path/to/clean-505 \
  --workdir /absolute/path/to/new-display-evidence \
  --output /absolute/path/to/new-display.results.json
```

Observed versions are Python 3.12.14, pytest 9.2.0 and Node v24.22.3. Three independent output-refusal controls cover runtime-contained, existing and dangling-symlink destinations. They exit 3 before fixture execution and preserve their targets. The ordinary research CLI is not collected by the repository's pytest CI.

| Artifact under `research/experiments/` | SHA-256 |
|---|---|
| `exp_chat_display_failure_2026_11_30.py` | `133007d03d755ae5d26434ca46ef5f3ce6562a90d4f5ce373d67973ce71381e5` |
| `exp_chat_display_failure_source_2026_11_30.cjs` | `5e459c8028dc62da0bdf8f697898c0f3edff253b56186c93dccd2216f33ea47f` |
| `exp_chat_display_failure_2026_11_30.results.json` | `cb05d97924e6129292da3b7855f6ed64c669b574d2b9cbb97b41e03de8ca7799` |
| `exp_chat_display_failure_root_2026_11_30.results.json` | `c7aa9b28cb83087b097b3922bf10bb21ccba84f1a4f4679160d2ef605d709619` |
| `exp_chat_display_failure_independent_2026_11_30.results.json` | `77e561e20a817026ba494003dc598c84a725db066bdb06266b97058567a9c33e` |
| `exp_chat_display_failure_review_2026_11_30.results.json` | `9488db8164dede591fba65fd3db4d572eb24f7219aa387a43c3a085c905b6fac` |
| `exp_chat_display_failure_raw_diff_2026_11_30.results.json` | `3d5f6e8faa0accbc2dde074c81816e4eef8dfd2d445ba5e83ebbc46d7d1bfbda` |
| `exp_chat_display_failure_root_raw_diff_2026_11_30.results.json` | `47c9734bc4c2ed3359b548531e53987bfe7d6bb2796c4b7695c58b360bb21648` |
| `exp_chat_display_failure_output_guards_2026_11_30.results.json` | `c9f3008e4b416b8e58061f9fd6161d8332731caf6b2b1e37257064b6f6109342` |
| `exp_chat_display_failure_historical_validator_2026_11_30.py` | `1e5996fac9662f69c853373a7764f792b54f48936ccc1839015887d3d232337a` |

The independent complete receipt and review retain the exact full raw comparisons and output refusals. The declared semantic digest is `6935c0b14004c2f918309a5eb2e28986bccd925d2b4931522984ed6107a32d75`. Each comparison has exactly twelve differing leaves: four real close timing fields in each of three cases (`started_monotonic`, `deadline_monotonic`, `elapsed_s`, `remaining_s`). Review validates the 12-second budget, finite nonnegative times and elapsed/remaining relationship before normalization. Every other raw field must agree. No source body, request, clock, cursor, fault, operation, stored row or cleanup outcome is erased to obtain agreement.

The saved historical validator retains the review's original workspace paths and snapshot dependencies. It is evidence of that audit, not a general portable command; the new experiment driver above is the portable reproduction entry point.

## Independent follow-through on §192

The intervening captured-body second-insertion study remains unchanged. A separate reviewer now executed its published portable Node CLI against the pinned source and then its unchanged receipt checker. Both exit 0 with empty stderr; the complete replay output is byte-identical to the original (SHA-256 `eb2a74f699ae6bf1eb20f42201c141ab38682355d21b5f26f6e08e944a5c5eaf`). The wrapper runs three modes twice, twelve callbacks total. The independent run did not separately rerun the original author's seven altered-receipt controls. Save this later evidence separately as `exp_chat_captured_body_second_insertion_independent_2026_11_30.results.json`; do not rewrite the original report's historical execution boundary.

That replay uses historical response bodies and makes no new HTTP or database observations. It is distinct from this report's six new actual GETs. Its input files and all runtime entries remain unchanged.

## Publication-parent CI and next question

Parent `f7dc1eda565968c8be0dc7f7b60c7e80170ffd3f` passed [workflow 46414282360](https://github.com/kron777/Nex_v5.0/actions/runs/46414282360), job `141832897534`. Root and independent completed-log reviews confirm actual tested merge `de91431f7fed1b272e6589ba9425264b22fa93de` into documentation base `a5648e35ba71a949259a50a898845f66ec834431`: **3,079 passed, 7 skipped, 5 xfailed, 86 subtests**, 169.71 seconds, zero intentional deselections. Sandbox, baseline and mind-map verification pass; the map reports 30 nodes / 0 unverified / 12 dark / 2 blocked, retaining missing-doctrine and overdue-P13 warnings. The parent CI/preservation receipts are under `research/receipts/`. This is the parent's CI, not execution of the new standalone fixture or a receipt for a later head.

The actual display-failure question is now characterized. The next useful core question is the distinction between a healthy empty belief lookup and a failed auxiliary belief read in the sentence-to-tool path. That separate controlled study must retain shared Reader ownership, ordinary retrieval side effects, exact tool/model/trace attribution and restoration on the same data. Repeating similar GUI fault variants is not required to proceed. No production behavior, frozen specification, activation, merge, deployment or Gate status changes are made by this evidence.
