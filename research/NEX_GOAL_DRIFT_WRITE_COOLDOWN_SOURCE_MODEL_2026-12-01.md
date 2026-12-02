# G-60 adjacent metacognition event-write refusal / cooldown boundary — 1 December 2026

## Scope and provenance

This is a new **extracted-source fixture**, not canonical application execution, distinct from the prior G-60 goal transition and retained event studies. Exact source #505 `997d8dac1a2272ba2a8219f2a966a1bda84abba8`, [Metacognition source](https://github.com/kron777/Nex_v5.0/blob/997d8dac1a2272ba2a8219f2a966a1bda84abba8/theory_x/stage9_metacognition/metacognition.py), original module blob `de853bd93a11dcfe39ee8afa30a84e5c7b1f8b08`. Selected original methods from the previous source-pinned archive (meta.extract.txt SHA-256 36c22ab21dc0faef46e3e16b3f2086d205a2c5b2bad35a5e314c83da6eb0fafc), plus original tick lines 242–306 (2706 UTF-8 bytes; remote/local FNV-1a 63f360e0; local SHA-256 b480fda02a486b57b84c3c9df0787c3f328f6f07934166079832a24d1b454848). The initial transcription of a comment on line 48 was corrected before execution after the FNV check; no behavioral difference or failed measured run. This is not a cryptographic independent full-source verification of the new extract.

Existing active owners were refreshed at #506 9d0a6c91; separate Work §202/G83 and Web G67/G80/G95 scopes preserved. No numbered section reserved. The shared continuity ledger recorded this bounded lane before execution. The named canonical checkouts/venv and Flask are unavailable locally; direct Git DNS fails. No alternate native-browser access.

## Method

The original tick, goal detector, event writer, state, recent-cache read and formatter methods run in Python from the saved extracts. A partial in-memory SQLite schema, synchronous instrumented Reader/Writer, synthetic clock and deterministic embeddings isolate the goal-drift pathway. Manually constructed Meta instances initialize cooldown/cache fields to the source constructor defaults. Four other detector methods are replaced by explicit empty-return stubs (all calls captured); narrative is None, so no stillness or narrative path is reached. Salience is off in the fixture environment, not a live flag change. One seeded open goal and two deliberately orthogonal responses remain unchanged throughout every cohort. A one-shot adapter refusal raises before the exact goal-drift INSERT delegates; the adapter restores itself. This is a pre-SQL refusal, not a SQLite transaction failure, partial commit or live outage.

Each cohort invokes the original tick body at fixture T=2000000000 and offsets 1, 599, 600 seconds. Three cohorts: no refusal, one refusal with same Meta instance, one refusal with a freshly constructed fixture Meta at +1 sharing the same stores/Reader/Writer. Full receipts retain statements, arguments, returns, diagnostic capture, deterministic embeddings, state, event rows, seed rows, stub calls, clock and cache state. No implicit retry or process restart is invoked.

## Observed results

| Cohort | Event counts at T / +1 / +599 / +600 | Detector embedding path executed | Formatter nonempty |
| --- | --- | --- | --- |
| Healthy | 1 / 1 / 1 / 2 | 1 / 0 / 0 / 1 | 1 / 1 / 1 / 1 |
| Refused, same instance | 0 / 0 / 0 / 1 | 1 / 0 / 0 / 1 | 0 / 0 / 0 / 1 |
| Refused, fresh instance at +1 | 0 / 1 / 1 / 1 | 1 / 1 / 0 / 0 | 0 / 1 / 1 / 1 |

The original detector sets _last_drift_at before returning the event. The original writer catches the refusal and records one error; it does not roll back the in-memory cooldown. The tick still returns state and refreshes the empty recent cache. The +1 and +599 same-instance ticks do not execute goal-drift embedding/goal reads, although the adapter is restored. At +600 the original detector re-enters, commits through the adapter and the formatter becomes nonempty in the same tick. The fresh fixture instance has initial cooldown 0, so it can re-enter at +1; its next 600-second interval starts then. This is controlled manual invocation, not actual recovery timing, service restart or a delivery guarantee. The healthy control demonstrates normal event persistence and the same cooldown. Counts do not imply separate independent observations by a model.

## Reproduction and preservation

[Complete archive](experiments/goal_drift_write_cooldown_source_model_2026_12_01.tar.xz), Git blob `7ef878fbfef6da3fa91b06c02b0dcf86147dc63d`. Two local executions, 12 observations each, full 65,455-byte JSON receipts byte-identical SHA-256 `f6caf4eb499ff348224cb5f4c60be8db8d8afb89ce3611cab4ca45022f6d8bc6`. Existing-output refusal exits 1 and the first receipt hash stays unchanged; refusal stderr is preserved. Extract into a fresh directory and run `python probe.py new.json` (NumPy required); no existing output path is accepted. Both original source extracts, full script, both complete receipts, refusal receipts and hashes are archived. Same-environment reproduction, not an independent reviewer or canonical execution. No host data accessed.

Prior publication 9d0a6c91 CI run 46524143893/job 142220542943 is complete/success; decoded log checkout `3eb9b3f26862a7ddb2dab109df318c24dcb322ce` merges that head into `a5648e35ba71a949259a50a898845f66ec834431`. 3,079 passed / 7 skipped / 5 xfailed / 86 subtests, 199.95 s, map 30/0/12/2. This is previous-head CI, not the new report's CI or this standalone fixture.

## Interpretation and next bounded canonical study

The result separates detector opportunity, persistence outcome and subsequent visibility. It does not establish whether cooldown is intended to rate-limit detections or successful event commits, whether actual Writer errors arise, or whether model input should report the failure. Keep G58/G60 and recovery policy OPEN. Next distinct actual cohort: canonical temporary owners on exact #505, normal GoalManager.open, original Meta construction and full tick, an observed precise pre-delegation event-write exception, same-instance ticks on bounded test clock and fresh-instance control, real diagnostics and actual chat model-input capture if available. Preserve all unrelated detector outputs, distinguish fixture embeddings from dependency-backed execution and log any real failure; no live restart, production edits, flags, prompt or frozen policy change. Gate 0 pending.
