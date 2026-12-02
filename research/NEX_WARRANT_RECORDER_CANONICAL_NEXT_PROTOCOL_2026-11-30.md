# Actual WarrantRecorder use summaries → original Scorer: next bounded protocol

30 November 2026. **Source-reviewed proposal; actual study NOT EXECUTED.** Phase 0 / Gate 0 remains pending. Documentation checkpoint `6165b8a362db868db69c697ac9e925ffbbbeba47`; exact runtime `997d8dac1a2272ba2a8219f2a966a1bda84abba8` (#505). Root owns the freshly reserved `work-warrant-recorder-canonical-25c5ad78-20261130` lane. This is separate from G-55/G-73 and the active G-76 work; their individual execution, review and publication checkpoints remain distinct.

## 1. Precise entry point and scope

**`WarrantRecorder` has no `run_once` method in this exact source.** Its direct producers are `use_cycle` and `survival_cycle`. `run_once` belongs to the separate `WarrantPass` class and calls `compute_all` followed by `persist`. The proposed instrument must call the original `WarrantRecorder.use_cycle()` and must not invent a method or claim that `WarrantPass` ran.

The unfinished question is: **after the real original Recorder has persisted use-day rows, summary and cursor from real canonical raw-event rows, what does the original Scorer compute when only those explicitly supplied raw rows are removed and restored?** The records under study are produced by the actual Recorder, rather than directly inserted summaries.

Existing `NEX_WARRANT_RECORDER_SCORER_INPUT_BOUNDARY_2026-11-30.md` already executes six extracted-source cases with synthetic Reader/SQLite schemas, synthetic summary/survival/persisted-score rows and fixed time. Existing `NEX_WARRANT_SELECTION_PERSISTENCE_SQL_2026-11-30.md` already executes selection/UPSERT membership controls with synthetic scores. Reuse their source map and boundaries. Do not replay their six-case matrix, add paradox/failed-survival/pause/retired scenarios or claim new evidence about retention policy.

This proposal contains **two original use-cycle calls and three original compute calls** on one retained temporary canonical state. The second use-cycle is one unchanged-source health/cursor control, not a reopening of closed cursor-boundary work. The first call's real Recorder side tables remain intact through an explicitly fixture-only raw-input removal/restoration. `survival_cycle`, `shadow_conflict_check`, `persist`, `WarrantPass`, validator execution, normal Fountain generation and background loops remain unexecuted.

## 2. Source map, alternate paths and next consumers

`source-pins.json` pins 33 complete files at #505 and verifies byte equality to checkpoint `6165b8a...`. `sql-contracts.json` records exact original SQL/source sites. The companion method correction and bounded search receipts preserve how this scope was selected.

| Boundary | Source behavior relevant to this protocol |
|---|---|
| Original raw retrieval producer | Fountain writes retrieval-manifest rows through its dynamic Writer after a completed event. This full fire/model path is not called; raw rows are explicitly fixture inputs. |
| Recorder `use_cycle` | Reads five raw input classes: eligible retrieval rows, non-null Fountain anchors, synergizer parents, lineage parents, arc members. Unique `(belief, day)` pairs become `belief_use_day`; summaries are recomputed from those day rows and cursor updates follow completed chunks. |
| Recorder `_ensure` | Original lazy creation of six schema/index statements for survival, day, summary and cursor storage. This must execute naturally on the first `use_cycle`, rather than pre-populating those output tables. |
| Shared beliefs Writer | Normal boot supplies `TaggingBeliefWriter`. The current wrapper **does have `write_many`**, delegating to the raw canonical Writer; Recorder's older helper docstring claiming otherwise is stale. Use the original wrapper and preserve the actual batch route. |
| Original `compute_all` | Ten actual canonical SELECTs consume belief metadata, edges and raw lineage/use/mark records. It does not read `belief_use_day`, `belief_use_days`, `belief_survival` or `belief_warrant` in this source. |
| Scorer-only alternate use | `substrate_snapshots.walk_anchor_id` is read by `compute_all` but is not one of the five Recorder input sources. Keep the snapshot table empty; no new walk-anchor experiment. |
| `persist` and WarrantPass | `persist` UPSERTs current score results; WarrantPass's `run_once` invokes compute then persist. These methods are inspected but not executed here. |
| Validator | `tools/warrant_validate.py` recomputes into an in-memory `W` map and reads current metadata. It does not establish a required consumer of previously persisted `belief_warrant`. The validator is not run. |
| Recorder diagnostic reader | `tools/synth_sibling_watch.py` reads survival/use-summary row counts and last timestamps. This is a located diagnostic consumer of Recorder outputs, not the Scorer reading those summaries or a requirement to consume them. |
| Boot and effective activation | `run.py` constructs/starts WarrantRecorder only behind `NEX5_WARRANT_RECORD=1`. Normal inspected boot does not construct WarrantPass. No loop/start method or activation flag is changed in this fixture; host-effective operation remains UNKNOWN. |

The bounded runtime-directory search did not locate a downstream read of persisted `belief_warrant` beyond its creation/UPSERT and descriptive references. That is a **NOT LOCATED** result in the named search, not proof of repository-wide or external-client absence. No score-consumer mandate or repair follows.

Existing Recorder tests cover idempotence, day uniqueness, identity exclusion, cursor migration/composite ordering, shutdown and survival using a hand-built schema and a minimal direct-SQL writer. Existing Scorer tests cover formulas and identity-block exclusion. Their stated scope is preserved. In particular, a test comment saying the cursor “moved past” identity rows is not the execution oracle: source applies the identity filter before constructing the input to `take`, so the cursor uses the last eligible selected retrieval ID.

## 3. Canonical setup and explicit input roles

Use one clean isolated #505 runtime, a new data directory, safe new output paths and unchanged inherited activation/configuration environment. Set only the temporary `NEX5_DATA_DIR`; do not clear or set unrelated NEX flags. Run original `init_all()` with all six schemas, migrations, seeds and real Writer workers. Keep all initialized rows and their actual timestamps. Then create six original shared Writers/Readers incrementally so a partial construction can be closed. Wrap the raw beliefs Writer in original `TaggingBeliefWriter`; supply that wrapper plus original beliefs/dynamic Readers to one original WarrantRecorder. No stage builder, Flask state, model or background faculty runs.

Read and retain all initial schemas/tables. Confirm initial raw-use pools and Recorder output tables are absent/empty as appropriate; if unexpected eligible inputs exist, preserve the discrepancy and revisit the oracle rather than deleting or retiming seeds.

At one recorded actual setup time S, Writer-commit one explicit unlocked/unpaused Tier-6 target A, confidence 0.70, branch `systems`, source `warrant_fixture`, empty promotion log, empty supplied tags and `created_at = int(S) - 8*86400`. All 76 initialized seed rows remain. Select one actual locked Tier-1 seed L as the identity/excluded control, retaining its complete row. Do not assume numeric IDs.

Choose two declared input times `d1 = int(S) - 2*86400` and `d2 = int(S) - 86400`. They are distinct historical fixture days derived from a real observation; no two-day elapsed run or clock patch is implied. Verify their integer day numbers differ.

Fresh canonical initialization does not create `fountain_retrieval_log`. Bootstrap only its exact three original CREATE table/index SQL literals from `FountainGenerator.__init__`, through the real temporary dynamic Writer. The previous G-55 study independently pinned these same literals. Preserve their exact source/SQL hashes. Do not run the constructor, its DROP/migration branch or alter a schema file. This is a disclosed fresh-store prerequisite.

Create two clearly labelled fixture `fountain_events` rows through the dynamic Writer, one at each declared time, with valid required thought/readiness fields and **NULL `anchor_belief_id`**. Their presence is required by the real retrieval-log foreign key. They are synthetic input records, not executed Fountain fires. Canonical Reader confirmation must establish the exact stored event rows and NULL anchors.

Then commit these three retrieval rows, obtaining actual lastrowids and complete canonical readbacks:

| Role | Actual belief | Slot | Time | Event relationship |
|---|---|---|---|---|
| R1 | A | `own` | d1 | FK to first fixture event |
| R2 | A | `own` | d2 | FK to second fixture event |
| RI | L | `identity_block` | d2 | FK to second fixture event |

Insert the identity control last and verify `RI.id > R2.id > R1.id`. Retain rank/boost and every default field by value. Original scalar retrieval cursor should end at R2, not RI. This three-row ordering is an explicit eligibility control, not a pagination/population test. No lineage, arc, synergizer, walk snapshot, non-null event anchor or harmonizer mark is added. Verify all alternate source tables/pools are healthy and empty, including the non-null-anchor query despite the two stored events.

## 4. Exact sequence on one retained Recorder and stores

All calls keep their original default `now=None`; observe source-local times without replacing bindings. Use actual role IDs from readback.

| Step | Actual method/fixture action | Source prediction to verify |
|---|---|---|
| A — produce retained summaries | Call original `recorder.use_cycle()` once | Two eligible raw rows yield two unique day pairs. Original `_ensure` creates outputs; original batch path commits two day rows, one summary A.days=2 with first/last days, and retrieval cursor `(R2.id, tie_id=0)`. L has no day/summary row. Other cursors remain absent. |
| A health control | On the unchanged same object/stores, call original `use_cycle()` once more | Eligible query is empty after R2; RI remains stored but excluded. Return 0, no new pairs, no summary/cursor mutation; complete logical store equals its state after the first call. Original fresh sampled time is retained even though no update uses it. |
| A score | Call original `compute_all()` once | A has `sustain_days=2`; `sustain=log1p(1)/log1p(6)`. L has sustain-days 0 and locked-keystone survival 1. Preserve complete result and per-call physical survival. |
| B — remove only fixture eligible inputs | Through original dynamic Writer counted batch, delete exactly R1 and R2 by their captured IDs and full identity constraints; canonical readback confirms both removed, RI and both NULL-anchor events unchanged | Both deletion rowcounts are exactly 1. The actual Recorder day/summary/cursor rows remain byte-for-value unchanged. No retention routine or Recorder cycle is run here. |
| B score | Call original `compute_all()` once | A now has `sustain_days=0` and sustain 0 despite the retained actual summary A.days=2. Complete original queries and source-local time are retained; no total-score equality prediction. |
| C — restore exact fixture rows | Insert the two complete original R1/R2 rows with their original primary keys and all captured fields through original counted Writer batch; canonical readback confirms exact restoration | Both insert rowcounts are 1; complete logical stores equal step A's post-cycle stores. Recorder cursor is not reset or advanced and Recorder is not called again. Physical database bytes need not restore. |
| C score | Call original `compute_all()` once | A's raw-source sustain-days return to 2 and sustain component to its original formula; L stays at its own control result. Real-time survival/total Warrant remain separately calculated from this call's original now. |

Do not supply or modify any Recorder output directly. The only post-production data changes are exact temporary fixture retrieval-row removal/restoration. Preserve all day/summary/cursor contents after every step, including original `updated_at`. Do not delete fixture event rows, because they remain FK parents and their NULL anchors intentionally provide no alternate use signal.

`use_cycle` returns the number of unique `(belief, day)` pairs collected from its source reads, not a general count of newly inserted rows. In this clean two-day fixture, separate confirmed insert effects support the two new day rows; counters alone do not. Original Writer returns lastrowid, while counted batches return `(lastrowid, rowcount)`—keep these meanings distinct.

This is exactly two use cycles and three score calculations. No survival checks, failed-source injection, batch-size patch, cursor reset, wrap/VACUUM case, cohort selection mutation, persistence pass, lifecycle restart or natural retention process is added.

## 5. Required original success witnesses and formula checks

Observe original Reader and Writer API calls and their real result/exception values outside the production code. Delegating wrappers must return original objects and invoke original methods. Trace original canonical connections without replacing them. Profile source functions on both caller and Writer worker threads and preserve actual successful BEGIN/SQL/COMMIT activity. A recorded call count or empty result alone cannot establish a healthy query or commit.

The first actual `use_cycle` should execute its `_ensure` PRAGMA and all five input classes, with scalar/typed cursor reads. The second should execute the same source reads with existing cursor state, without recreating/rewriting the output tables. Keep complete original query results, actual cursor parameters and returned pair/cursor structures by value. Observe real wrapper `write_many` delegation to raw Writer batches; do not replace that method with the historical sequential fallback.

Direct `use_cycle` itself does not contain the background loop's broad exception handling. Its errors propagate; the unexecuted `_loop` records `last_error`. Record every raised API exception and diagnostic event rather than relying on `state()['last_error']` being None. Any observer failure is saved and fails validation after the source call, outside production catches. Zero error-channel profile counts, empty rings and an absent sink are distinct observations with explicit profiling scope.

Each actual `compute_all` owns fresh canonical Readers and uses `Reader.connection().execute`, not the supplied-reader `.read` API. Record all ten successful original SELECTs for each of the three calls, and verify that no Recorder-output or persisted-score table is among those reads. Confirm complete before/after logical stores are equal around each read-only scorer call.

Capture the original local `now` from each compute return frame. Recalculate the complete result using each call's actual rows and source formulas: locked Tier-1 seeds have survival 1, A's empty-history Tier-6 survival is `1-exp(-max(0, now-created_at)/86400/7)`, and raw use days give sustain 2/0/2. Independence and cross-synthesis stay zero in this empty-graph cohort. Preserve exact original built-in `sum` order in the weighted combination—G-55's independently corrected chained-addition oracle is a warning against treating float-algebra rewrites as exact. No tolerance, clock freezing, arbitrary float exclusion or manufactured byte identity is appropriate.

Retain distinct timestamp roles: setup S, declared input d1/d2, original Recorder `now`/summary `updated_at`, each actual compute time, seed/migration clocks, observer/profile clocks and close durations. The retained summary's timestamp is allowed to differ from later compute times. No actual score-expiry or retention policy follows.

## 6. Containment, source freeze and review

Before execution, the additive instrument must be source-reviewed by root and the independent reviewer, then frozen with exact digest. Preserve any earlier candidate/failed run separately. Required destinations are new and outside source/runtime/prior artifacts, checked before initialization. Disable bytecode output. Preserve inherited flags; no activation/environment reset beyond contained data location. The default error sink is outside NEX5_DATA_DIR, so redirect only its disposable destination/rings reversibly while retaining original functions and actual diagnostics. No create_app or authentication/session path is needed.

Retain complete initial/phase/final schemas and all logical rows in all six stores. Keep real Writer initialization and worker closure. After closing every owner, audit the retained stores using original canonical Reader and verify six main database file hashes before/after audit. Record the full temporary directory inventory as well: canonical read-only audits may create real WAL/SHM sidecars, which must be preserved and must not be hidden by a broad equality claim. Runtime including ignored paths and known outside-path inventories must remain unchanged.

Verify every imported runtime file against exact Git object bytes. Record named source pins, imported-source union and source code paths for profiled methods. Restore exact observer/profile/network/diagnostic bindings and check late-imported aliases. Do not claim universal restoration from an incomplete list. The existing SHA-pinned §190 helper may be reused with its dependency retained and its historical generic “execution” label qualified by actual function-call evidence.

Author, root and peer then execute the unchanged frozen instrument in separate clean exact checkouts/temporary data. Preserve complete raw receipts; enumerate all pairwise differences before role-specific validation or normalization. Validate actual day/timestamp/SQL/row aliases and score formulas rather than stripping every float. A narrower stable projection is useful but is not full-receipt equality. Full-suite publication CI remains a separate exact-head/merge/base record.

## 7. Completion and next boundary

Acceptance resolves only the canonical **actual Recorder-produced summary versus actual Scorer raw input** relation and its explicit input restoration control. Original survival recording, persisted-score membership/consumption, real retention behavior, normal background activation, host state, external clients and any requirement to reconcile the two representations remain unexecuted or unresolved as separately recorded. G-54/G-74/G-75 retain their existing policy/authority boundaries. No runtime behavior, prompt, schema file, activation flag, frozen specification, merge/deployment or Gate 0 status changes.
