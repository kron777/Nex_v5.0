# Independent review: original Warrant Recorder and Scorer on canonical temporary storage

## Result and execution boundary

**PASS within the approved direct-call fixture.** The author, root and independent executions ran the same frozen instrument once each on isolated, clean exact-#505 checkouts at `997d8dac1a2272ba2a8219f2a966a1bda84abba8`. All three exited 0 with empty stderr. No failed application execution or instrument revision occurred in this study.

The frozen instrument is `exp_warrant_recorder_canonical_2026_11_30.py`, SHA-256 `5a522ded0af94a801e5679e934601fa1fa305ad3eb0842cef1458bb4f453907b`. Both pre-run approvals, exact commands, physical execution intervals, complete raw receipts, stdout/stderr, source pins and cleanup observations are retained. The independent execution lasted 2.964808849 seconds; this is recorded process duration, not background scheduling or host-cadence evidence.

Two original `WarrantRecorder.use_cycle()` calls and three original `compute_all()` calls ran against shared real canonical Writers/Readers and the original `TaggingBeliefWriter`. Raw historical input rows and their later exact removal/restoration were disclosed fixture actions. The target belief was inserted by the canonical fixture Writer; target tag generation was not exercised. The fixture used three exact original Fountain constructor DDL statements to initialize the retrieval table and two indexes; it did not construct or fire Fountain. No global clock was patched.

## Measured producer, state and next-consumer relation

The target is actual belief ID 77. Identity control L is actual locked Tier-1 belief ID 1. Two eligible `own` retrieval rows have actual IDs 1 and 2, two distinct historical day timestamps and real NULL-anchor event parents. The higher-ID raw identity row is 3 and retains `slot='identity_block'`.

| Observation | Actual original result | Retained evidence |
|---|---|---|
| First original Recorder cycle | Returns 2 | Two committed `belief_use_day` rows, summary `days=2`, cursor `use_retrieval_id=2.0`, tie ID 0; real original `updated_at` |
| Second unchanged original Recorder cycle | Returns 0 | Five successful healthy-empty source queries, no Writer call, no commit and complete logical-store equality |
| Scorer with raw rows present | Target `sustain_days=2` | Ten actual successful SELECTs; complete input/output stores equal |
| Scorer after exact fixture removal of raw rows 1/2 | Target `sustain_days=0` | Original Recorder summary still says 2; exact deletion row counts 1/1; identity row 3 remains |
| Scorer after exact fixture restoration of raw rows 1/2 | Target `sustain_days=2` | Exact restoration row counts 1/1; all seven raw fields/IDs restored; complete logical store restored |

The locked identity control has survival 1, sustain days 0 and warrant 0.35 throughout. All 76 initialized beliefs remain unchanged and the one fixture belief remains. The Scorer reads raw source tables in this execution; it does not consume the Recorder's retained summary or a persisted `belief_warrant` table. The study verifies this bounded state/consumer relationship without choosing a retention or recovery policy. Original physical Scorer times cause real survival/total-score differences. The full formula is independently recomputed at each captured original time; total-score restoration is not asserted.

Each run preserves 1,798 canonical API observations, 2,969 SQL trace statements and 1,431 connections. The two Recorder calls contribute 10 successful original source reads; the three Scorer calls contribute 30 actual successful SELECTs. The first Recorder call has nine observed `BEGIN IMMEDIATE`/`COMMIT` pairs, including schema setup, the day-row batch, summary and cursor writes. The second cycle has zero writes/commits. The original wrapper's two `write_many` calls delegate matching statement batches and results to the canonical owner. There are 33 named source pins and 33 actual imported runtime sources, with 17 in their intersection and 49 in their union.

## Complete raw comparison

The complete receipts are unequal and remain unchanged:

| Run | Bytes | Complete raw SHA-256 |
|---|---:|---|
| Author | 8,595,479 | `b62bd3d6d9cf7459906f102adfe51b9eebfe8cadd1d28c9fdb7d304f1dc834af` |
| Root | 8,582,406 | `70bed8bf856b336bbe4bd91c8574c54bd7db9fa6b4e9c0040822227bc6cdd9e9` |
| Independent | 8,595,480 | `729e7fc283990d72dc9b91aeacd609bef1eca2fa538a3a55ea70f2b5767ee35c` |

Every one of the three pairs has **9,810 complete raw differences**, then **3,567 differing leaves after literal runtime/evidence-root mapping only**. Both full arrays are retained for every pair, and their complete contents are recomputed rather than checked by counts alone. Root independently reproduced these arrays in `warrant-root/root-complete-raw-array-review.json` (SHA-256 `9ba1989d407565c05f3859d0d3b38b1dcf219a53f191c5ed7b0e5ef9bac0a8ed`).

Each pair's 3,567 mapped differing leaves is classified individually with both raw paths, both actual values and validated replacement:

| Source-validated class | Differing leaves per pair |
|---|---:|
| Original seed/Recorder/Scorer clocks and explicit fixture-age aliases | 3,112 |
| Exact numeric SQL renderings of those validated clock roles | 415 |
| Target survival and warrant values independently recomputed using original arithmetic at captured physical times | 18 |
| Bounded actual Writer-close durations | 12 |
| Actual corresponding beliefs/dynamic database hashes, separately verified through complete canonical readback | 8 |
| Actual private Git-pointer hashes | 2 |
| Unexplained stable differences | 0 |

The seed-clock classes distinguish original integer keystone time, original float koan and blacklist times, and the original SQLite `julianday('now')` undo-metadata time. Declared historical integer fixture times and stored REAL aliases are recorded separately. SQL normalization matches only these validated numeric roles outside quoted strings. Original source set iteration order, all other values and real raw telemetry remain intact.

The complete qualified normalized digest is `0c7e6c09e55ab7b92a4ac86979b531548c0eb0a21683aea0ebcbbdd9b2664052` for each run. This digest applies only after the explicitly recorded source-validated transformations; it is not a raw-receipt digest or a claim that real clocks or database bytes were equal. The separate, narrower measured-relation projection is `147271d1c5ca166c11bdffa993d8210b3f3836ed82da29d183666ee723a6c7e5`.

The authoritative offline review receipt is `independent-complete-review.json`, SHA-256 `91354829ea537b8f600418dee30abc12fc5030eb0f2c5bb6c9b33685eb0cabec`. It binds the executed checker `review_complete_warrant_v4.py` (SHA-256 `6311b14858d6807fa62f9a384c2f9810403711a8559837b0bcbacba662bf1c82`), the exact raw-difference dependency, three complete per-run source validations and all three classified pair receipts.

## Canonical closure, containment and output controls

All 12 actual Writer workers close per run. All 15 observed bindings restore by identity; the post-cleanup runtime-module connection-alias census is empty. The original `time.time` binding is preserved. This names the checked binding and does not claim an exhaustive proof about every possible clock. Environment and installed profiling bindings restore.

All 1,101 runtime entries and 15 named outside paths are unchanged. The bounded original-code profile records zero calls to the error recorder/disk functions; the observed error rings are empty and contained sinks absent. The older helper's execution-labelled field is explicitly qualified as binding preservation and is not used to invent an error-function execution. No HTTP, model, GUI/session/authentication or native-browser claim follows.

The instrument's first closed-store audit leaves all six main database hashes unchanged but creates **12 actual WAL/SHM sidecars**. The complete temporary-directory equality is therefore **false**, exactly as the raw receipts record. These files remain in the original evidence. The subsequent independent audit copies all 18 existing files per run and opens the copies only through exact original `substrate.Reader`; it does not open or mutate the original stores. All 18 copied databases, 121 tables per run and 381 complete SELECT results across the three runs agree with the full saved closed-store snapshots. All 54 original files and all existing copy main/sidecar bytes remain unchanged during that later audit. That later equality does not replace the earlier observed directory difference.

The canonical readback summary is `canonical-copy-readback-summary.json`, SHA-256 `9f6229311ee39915c5e2e8de3e87cd256293c68da7ca5e78445d551beb19a68a`. Complete store/schema/result receipts and both audit source versions are retained.

Root performed three output refusals once: existing receipt, new path inside runtime and existing runner source. All exited 3 with the exact expected JSON and empty stderr before deliberately missing containment-helper loading; no work directory or runtime destination was created. Independent source and complete saved-receipt review verified all commands, current protected hashes and the full 1,101-entry inventories without rerunning any refusal process. Its receipt is `independent-output-refusal-review.json`, SHA-256 `52e7d193945887ddf070e0b961431830d98d1e1aab8ecb6b991724dd32bb190e`.

## Preserved reviewer corrections

These are offline observer/source-review corrections, separate from the three successful unchanged application executions:

1. The first independent canonical-copy audit expected a `bytes` field in the established inventory helper. That helper records kind/hash; the assertion stopped before any database query. The original source and correction are retained, and v2 checks original fields while retaining its own byte-length inventory.
2. Offline full-review v1/v2 assumed the same stderr receipt shape for author and root. Their actual command receipts store hashed stderr files using different fields. The corrected checker validates the actual empty files and recorded hashes. Original sources and correction notes remain.
3. Full-review v3 passed every complete per-run source/formula/canonical validation, then exposed four SQL token spelling gaps per pair: the independently validated integer and REAL time aliases compare numerically equal, while exact raw-row deletion/restoration uses REAL `.0` SQL rendering. V4 includes every already-validated typed alias and additionally checks complete raw-row parameter lists. All 12 original differing SQL entries remain in the correction receipt. No general float tolerance or clock stripping was added.
4. The first read-only refusal source checker selected the argument-registration `for` loop rather than the later output guard. The second version locates the exact `path.is_relative_to(code)` predicate. The original source and correction are retained; no application or refusal process was repeated.

## Remaining authority and evidence boundaries

This is actual canonical application-component execution with explicit fixture inputs, not the earlier extracted six-case model or G-74 SQL-only model. `WarrantRecorder` has no `run_once`; the similarly named `WarrantPass.run_once`, `survival_cycle`, persistence passes and background loops were not executed. The original wrapper's working `write_many` method is the execution oracle rather than a historical docstring suggesting fallback.

No normal-retention event, mandatory use of recorded summaries, expiry requirement, repair, activation decision or Gate-0 outcome is selected. Host state, external clients, background frequency, real-model uptake and native-browser behavior remain unmeasured. Completed CI belongs to the exact separately published head and must be reported separately from these standalone research executions. The direct Recorder/Scorer question is resolved within this protocol; further work requires its own bounded scope and ownership refresh.
