# G-73 — Canonical reference producer to dormancy reader: next bounded protocol

30 November 2026. **Source-reviewed protocol; NOT EXECUTED.** Phase 0 / Gate 0 pending. No runtime change, new defect number or repair is selected. This is an unnumbered task, separate from Work's G-76 §202 fault/retrieval study and the active G-55 actual lineage study.

## 1. Scope decision and reuse of existing evidence

Documentation checkpoint: `a509f2666c550e1ae995468552cc8e1eea7980a6`. Exact runtime: `997d8dac1a2272ba2a8219f2a966a1bda84abba8` (#505). Reuse the published G-73 oldest-50/freshness source-model results and the later 18-file reference-writer census. Do not repeat their synthetic population-window controls or wake/pop sequence.

The unfinished question is narrower: **with the original timestamp-producing method directly supplied its supported raw canonical Writer, does a successful low-count corroboration freshen the real belief row while the original later scanner/picker retains the previously recorded dormant selection?** Contrast that result with one original low-count `record_use` call on the same target. The three methods and their actual storage operations remain unchanged.

The raw owner is a deliberate execution boundary. Current boot wraps the beliefs Writer in `TaggingBeliefWriter`; the original wrapper has no `transaction` or `__getattr__`, and `build_world_model` passes that same handle to the promoter. This is **already characterized G-77**, not a new discovery or a task to repeat. `research/NEX_G77_WRITER_PROXY_PRODUCTION_FACTORY_TEST_BOUNDARY_2026-11-29.md`, INDEX §125, the handoff and G-77 backlog record the real raw/wrapper/factory tests in PR #496, its later factory coverage and completed exact-head CI. Keep those earlier results and founder-gated repair boundary intact. This protocol neither inserts delegation into the wrapper nor claims the normal wrapped boot path can complete corroboration. It measures a direct original component with its actual supported canonical owner; deployed execution remains UNKNOWN.

## 2. Source map and exact contracts

The accompanying `source-pins-expanded.json` pins 28 complete source files. `sql-contracts.json` stores ten exact SQL strings, original source lines, argument expressions and SHA-256 values. The relevant source relationships are:

| Boundary | Original behavior used or reused |
|---|---|
| `DormancyScanner.scan_incremental` | Reads at most 50 oldest rows from three source categories; returns early below 10 rows; uses `last_referenced_at or created_at`; writes only sufficiently silent rows. |
| `DormancyScanner._average_gap` | Reads only `fountain_insight` and `synergized`; with fewer than two rows returns the original 86,400-second fallback. |
| `ProvenanceErosion.record_use` | Writes `use_count + 1`, then calls the real checker; with reinforcement 0 the checker does not advance the stage or stamp reference time. |
| `BeliefPromoter.corroborate` | Uses a real Writer transaction; below the Tier-6 threshold of 5 it writes count plus integer reference time and returns False. Locked Tier-1 control returns False after its successful transaction read without an update. |
| `DormancyScanner.pick_dormant` | Joins stored dormant rows to beliefs, excludes only non-null reanimation marks, and returns the top five stored scores. It does not re-read current reference freshness. |
| Ordinary retrieval and full Fountain retrieval | Source callers of `record_use`; they are not invoked by this protocol. The active G-76 study retains its own complete-retriever scope. |
| PipelineHooks and WorldConsolidator | Original callers of corroborate, but their event/embedding/background paths are not executed here; G-77 governs their wrapper boundary. |
| Promotion decay and `wake_one` | Alternate readers of reference age or stored dormancy. Their source is inspected; neither is invoked. Existing G-73 source-model wake/pop and §201 full-retrieval evidence remain distinct. |
| DiversityLoop and ClockRunner | Separate scanner owners in normal source wiring. Neither factory nor loop is started. |

The original scanner UPSERT updates `last_active_at`, `dormancy_score` and `flagged_at`, but does not clear `reanimated_at`. The fresh-row branch simply continues; it does not delete or reset a prior dormant row. Those are source predictions until this actual fixture runs.

## 3. Canonical setup and minimum useful cohort

Use a clean isolated exact-runtime checkout and a new temporary data directory. Run original `substrate.init_db.init_all()` with unchanged schemas, migrations and seeds. It creates six stores, applies canonical migrations/check widening and original seed writes, then closes its six Writer workers. Open six original shared Writers and Readers for the disposable fixture; the measured objects all share the **same raw canonical beliefs Writer and Reader**. Construct only original `DormancyScanner`, `ProvenanceErosion` and `BeliefPromoter(..., erosion=the_same_erosion)`. Do not call stage builders, create Flask state, start faculty loops or instantiate a model.

Retain every initialized row and all original clocks. Record all initial schemas/tables and canonical seed identities rather than deleting or retiming seeds. Confirm the three-source scanner pool and the two-source gap pool are initially empty; if unexpected seed eligibility is observed, retain the result and revise the protocol rather than mutating those seeds to force the oracle.

Select one actually initialized locked Tier-1 row by canonical Reader as excluded control L. Retain its complete initial row. This is not a fabricated locked status.

At one recorded real observer setup time S, insert ten explicitly labelled fixture rows through the original shared Writer and confirm every complete committed row through the Reader:

- Target A: Tier 6, confidence 0.70, source `fountain_insight`, branch `systems`, unlocked/unpaused, `created_at = int(S) - 30*86400`, `last_referenced_at = NULL`, zero use/reinforcement/corroboration counts, external erosion stage and supplied empty tags.
- Nine support rows C1…C9: Tier 6, source `behavioural_observation`, distinct recent creation times `int(S)-i`, with the same low counts/unlocked state and NULL reference times. They make the real scanner's minimum of ten without adding a second member to its average-gap pool.

Capture original Writer return values as lastrowids, not row counts. Use actual Reader-confirmed IDs and source-role aliases; never assume A's numeric ID. The existing seeds remain excluded by their original sources. The resulting real average query should succeed with `n=1`, making the original fallback 86,400 seconds and scanner threshold 345,600 seconds. A's 30-day silence exceeds the 20-day saturation point; the nine recent support rows stay inside the four-day threshold. These are deliberate fixture ages derived from a recorded real setup observation, not measured 30-day elapsed execution or a clock patch.

## 4. Sequential observations in one retained canonical state

Use the same scanner, erosion object, promoter, owners and stores throughout. The original methods retain default real time. No failure injection is required.

| Observation | Original calls | Predicted relation to verify |
|---|---|---|
| A — baseline | `scan_incremental()`; `pick_dormant()` | Ten selected rows, successful gap query with n=1, scan result 1; exactly A is recorded/selected, score 1 and `last_active_at = A.created_at`; reanimation remains NULL. |
| B — original use only | `record_use(A)` once; then scan and picker | Successful use update 0→1 and successful original checker read with reinforcement 0; reference stays NULL, count/tier/stage/confidence unchanged. Scanner updates A again and picker returns A. Preserve the new original `flagged_at`; do not require full dormant-row equality with A's first scan. |
| C — actual reference producer | `corroborate(A)` once, below threshold; `corroborate(L)` once as excluded control; then scan and picker | Both methods return False, but A's successful transaction changes count 0→1 and reference time to its actual integer `now`; L's successful transaction reads the real locked Tier-1 row and updates nothing. Later scan result 0; picker still selects A from the unchanged complete dormant row left by observation B. |

For C, retain A's complete transaction read/update/commit and the `None` callback return separately from the public False return. A's confidence/tier/promotion log/reinforcement remain unchanged; no promotion means no corroboration edge or reinforcement follow-up. The L control disambiguates the two False outcomes by actual committed effects, not by return counters alone.

No further reference update, synthetic direct last-reference assignment, wake, pop, reanimation mark, promotion threshold crossing, failure/retry, background tick, retrieval method or model request is part of this protocol. Three scanner calls and three picker calls suffice; one `record_use`, one checker and two corroboration transactions are the intended measured operations. Canonical observer reads and setup/cleanup writes must be counted separately.

## 5. Observation and clocks

Record exact calls, SQL strings/parameters, actual return values and raised exceptions outside the production catches. Reader wrappers must delegate unchanged and return the original objects; Writer transaction observation must call the original method and preserve its callback/return/exception. SQLite trace observations must retain successful BEGIN/SQL/COMMIT evidence without replacing the real connection. A nominal False/None return alone cannot prove a healthy operation.

Use named profiling of original methods and the nested original transaction callback on both the caller and real Writer worker threads. A return-time frame observation can preserve the scanner's actual local `now` even when it writes no rows. Observer failures must be retained and fail validation after the call; they must not disappear into a production catch. Do not replace any clock, fabricate a status or alter a function's result.

Preserve distinct roles: setup S; declared historical seed `created_at`; each original floating scanner `now`; integer `int(time.time())` from each original corroborate; physical observer interval and cleanup timings; seed/migration timestamps. The integer reference must lie between the integer floors of the enclosing observer interval. The final scanner must measure actual target silence below the threshold. Check actual clock relationships rather than asserting an arbitrary strict time gap or sleeping to manufacture one; repeated clock values are allowed when source semantics allow them.

Full raw receipts will differ across runs. Enumerate all differences before comparison. Normalize only exact source-validated path/identity/time roles; preserve computed silence, threshold, score and timestamp aliases so a mismatch cannot be hidden as generic volatility. Whole raw or normalized receipt equality must not be inferred from a narrower semantic projection.

## 6. Containment, cleanup and acceptance

All output destinations must be new, outside runtime/source and prior evidence. Validate this before initialization. Disable bytecode creation for the fixture process, direct `NEX5_DATA_DIR` only to the fresh disposable store, contain the original diagnostic disk sink and restore that exact binding. Do not repurpose HOME or change activation flags. No session/authentication claim follows; Flask/create_app is not used.

Retain complete schema/table snapshots before setup and after each observation, then close every real Writer and verify each worker has ended. Read the retained closed stores through canonical Reader and check that readback leaves database bytes unchanged. Preserve database/sidecar bytes, raw telemetry, canonical API and SQL records, source/import pins, binding identities and runtime/outside-path inventories. Restore original observers, tracing/profile hooks and diagnostic bindings. Initialization may perform caught migration probes; report those separately from healthy central operations rather than demanding a universally empty error channel.

The future instrument must be independently source-reviewed and frozen before its first execution. Root and an independent reviewer then reproduce that same frozen file in their own isolated states. The next checkpoint requires actual results and complete raw comparisons, not this protocol's predictions. Any changed instrument or failed attempt remains preserved separately.

Acceptance is limited to the measured direct-component relation. The historical meaning of "reference", appropriate freshness/eligibility policy, production-wrapper repair, host deployment, scheduler incidence and downstream model effects remain unresolved. G-73 and G-77 retain their existing dispositions; no policy or production remedy follows.
