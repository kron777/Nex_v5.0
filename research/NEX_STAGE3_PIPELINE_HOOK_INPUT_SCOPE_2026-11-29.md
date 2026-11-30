# Stage-3 pipeline-hook input scope and corroboration effects — 29 November 2026

**Repository:** `kron777/Nex_v5.0`  
**Source snapshot:** main `b0b1171dce7757daa20ce1f417de2530b789b6cc`  
**Related test:** draft PR #486, candidate head `b6cbb133805578ada8787c757e16b2054c96b39a`; exact-head CI not yet reported.  
**Status:** Phase 0 source/fixture characterization; no policy or runtime change.

## 1. The data available at each boundary

Stage 1's `SenseEvent` carries four separate fields: `stream`, `payload`, `provenance` and `timestamp`. The base Adapter persists all four into `sense_events`.

Stage 2's Step F receives `stream` and `provenance` separately. Its pipeline-event Writer call stores:
- `sensation_source = provenance or stream`;
- `branch_id`, `magnitude`, and `valence`;
- `meta = {"stream": stream}`.

But the optional post-F callback receives a smaller dictionary:
- `sensation_source = provenance or stream`;
- `branch_id`;
- `magnitude`;
- `valence`.

It does **not** receive the original event payload, a separate stream field, the timestamp, or an attendance-success result. The stream is present in the persisted F-row meta, but is omitted from the callback envelope whenever provenance is available.

## 2. Representative provenance is source metadata, not event content

The Stage-1 Adapter contract describes provenance as a source URL or descriptor. For example, the tracked ArxivAI adapter sets provenance to the constant endpoint `https://export.arxiv.org/api/query`; individual article title, link, summary, publication date, authors and tags live in the separate payload. The internal Temporal adapter uses the fixed descriptor `substrate://clock`.

Therefore, on these normal adapter paths, the Stage-3 hook does not receive the article's actual title/summary or the temporal payload. It receives the stable source descriptor and the branch ID.

## 3. What PipelineHooks actually matches

`PipelineHooks.on_pipeline_event()`:
1. rejects magnitude below 0.6;
2. tokenizes `sensation_source` and `branch_id`;
3. reads up to 50 newest candidate beliefs with `tier <= 7`, `paused = 0`, `locked = 0`;
4. when `NEX5_TIER_CLIMB=1`, it also adds up to 500 Tier-6 candidates not already in the first set;
5. tokenizes each belief's content and corroborates when overlap divided by the event-token count is at least 0.7.

The callback path contains no payload text and no explicit stream field for this match. The match is based on provenance/stream fallback and branch metadata, not direct comparison with the event's observed content.

There is no episode-level deduplication or cooldown in this hook. Each qualifying callback can call the promoter again for each matching belief row.

## 4. The downstream effect is not merely a read

The real `BeliefPromoter.corroborate()` performs a Writer transaction. It increments `corroboration_count` and refreshes `last_referenced_at`; when the source-tier threshold is reached, it resets the count and promotes the belief one tier. Existing `tests/test_world_model.py` verifies that three corroborations promote a Tier-7 belief to Tier 6; the source threshold table also specifies five for Tier 6 → 5.

This means that repeated qualifying F callbacks can, conditionally, affect belief lifecycle and promotion even when Bonsai attendance for a particular callback returned `None`. The callback's matching input is metadata rather than the raw payload. The combined production frequency, candidate distribution and intent of that evidence contract remain unmeasured/UNKNOWN.

## 5. Test boundary and interpretation

PR #486's fixture now checks that the callback contains exactly `sensation_source`, `branch_id`, `magnitude` and `valence`, with no payload/stream field, while it runs the real PipelineHooks implementation against a controlled synthetic belief reader and recording promoter. The test uses a payload title with no token overlap with the synthetic belief; the controlled provenance/branch tokens are sufficient for the hook threshold. This isolates the hook's current input contract.

The fixture still uses test doubles for the pipeline-event Writer, belief Reader and promoter. It does not establish a real database row, corroboration count increment, tier promotion, live-host event frequency or model uptake. Existing World Model tests independently verify the real promoter's threshold behavior.

**Disposition:** an important evidence-provenance and consumer-contract question, not yet a defect verdict. A feed descriptor and branch label may intentionally represent source-level corroboration, but the frozen specification/roadmap contract for that choice has not been located. Do not silently add payload text, pass a new stream field, deduplicate events, change thresholds or alter promotion behavior. First establish what kind of corroborating evidence the contract intends and whether source-level repetition is supposed to count independently.

**Next bounded study:** trace the active producers and their provenance values as a set, then determine whether the same fixed provenance/branch token combination can repeatedly match the same belief population under the current source-tier policy. Use controlled fixtures only; no live database/host mutation. Phase 0/Gate 0 remains; Phase 1 is not authorized.

## 6. Event-granularity fan-out — one source row may corroborate the same belief repeatedly

Source review of `run_pipeline()` shows that after Step F returns, the hook is called once for every valenced branch whose magnitude is at least 0.001. Each callback carries only the same source/provenance descriptor plus one branch ID; no source-event ID is included. PipelineHooks independently applies its 0.6 threshold and can call `corroborate()` for the same belief again on another branch callback. It has no per-source-row or per-belief/per-event deduplication.

The latest draft PR #486 adds a second deterministic test: one synthetic source row is matched through the real A-F pipeline with controlled aperture and content tokens; at least three branch hits exceed the Stage-3 threshold. The same controlled belief ID matches the provenance/branch tokens for three distinct branch callbacks, and a recording promoter receives three corroboration calls from that single source row. The fixture's writer, belief reader and promoter are test doubles. Exact-head CI for candidate head `b6cbb133805578ada8787c757e16b2054c96b39a` is pending; no pass is claimed.

Existing World Model tests establish that three real promoter calls can promote a Tier-7 belief to Tier 6. Combined with the fan-out fixture, this creates a conditional source/test-level implication: a single multi-branch sense row could provide enough hook-level corroboration calls to cross a Tier-7 threshold if the same real candidate belief qualifies on all three callbacks. No production belief promotion or live occurrence is reproduced.

**Disposition:** event-granularity ambiguity, not yet a defect verdict. Different branch matches may intentionally count as distinct aspects of one incoming event, or the intended policy may require at most one corroboration per belief per source event. No event ID or deduplication contract is located. Do not change callback shape, thresholds, deduplication or promoter policy before locating the governing contract.

## 7. Second corroboration producer is launcher-armed, not merely a dormant default

The source-level default in `_world_consolidation_loop()` is OFF when `NEX5_WORLD_CONSOLIDATE` is absent. However, the tracked `nex_keepalive.sh` `launch_nex()` command explicitly sets `NEX5_WORLD_CONSOLIDATE=1` in the environment used to start `run.py`. Therefore the tracked normal keepalive launch requests the armed mode; it is incorrect to describe WorldConsolidator as simply dormant on that launch path.

At worker startup, `_world_consolidation_loop()` checks whether the environment variable is non-empty, constructs `WorldConsolidator`, then waits 1,800 seconds before its first tick. `WorldConsolidator._mode()` treats `1/on/true/yes` as armed and `dry/report/test` as report-only. With the tracked launch value `1`, the worker's source-defined mode is armed. Live process state and whether the worker has reached/completed a tick are still UNKNOWN until read-only host verification.

When armed, the worker selects a recent Tier-7 window, filters world-content candidates, clusters them by semantic similarity, and calls the shared `BeliefPromoter.corroborate()` for eligible members. The code's `_MAX_PROMOTE_PER_RUN=3` stops after three successful promotions; it is not a hard cap of three corroborate() calls, because the local counter increments only when corroborate() returns True. A pass can therefore make additional non-promoting corroboration calls before the three-promotion cap is reached or the candidate set is exhausted.

This is different from PipelineHooks' per-branch callback path: WorldConsolidator operates on distinct existing Tier-7 belief records grouped into semantic clusters, while PipelineHooks matches event provenance/branch metadata against a bounded belief pool. Both share the same promoter counter. This means counter increments can come from more than one evidence pathway with different granularities. Whether the shared scalar count should combine these pathways, and how "across many cases" should be defined, remains UNKNOWN.

Do not call the mechanism live-active solely from the launcher source, but do record the launcher setting as affirmative boot-configuration evidence. The exact effective process environment and completed work remain runtime-observation questions.

## 8. Scheduled WorldConsolidator reuses an unchanged Tier-7 candidate pool

The armed pass's candidate query selects recent Tier-7 records by `ORDER BY created_at DESC LIMIT 120`, then keeps up to 60 world-content beliefs. It has no created-at lower bound, source-event cursor, per-pass watermark, last-corroborated timestamp or query predicate on corroboration progress. Every 30-minute pass can therefore select the same Tier-7 candidates again while they remain Tier 7 and within the recent window.

For each run, the pass rebuilds similarity clusters from those existing records and calls `corroborate()` for each eligible cluster member. The `_MAX_PROMOTE_PER_RUN=3` counter increments only when a call returns True, so it does not cap non-promoting calls. A pass may call the promoter on multiple members; a later pass can call it again on the unchanged members.

Draft PR #486's latest fixture uses five fixed Tier-7 world-content rows, deterministic embeddings/cosine, the real `WorldConsolidator`, and the real `BeliefPromoter` operating against an isolated in-memory SQLite database. Reader/Writer wrappers are confined to that test database; no production file or host DB is accessed. Three consecutive armed passes over the unchanged candidate pool yield:
- pass 1: five corroboration calls; all five counters become 1;
- pass 2: the same five IDs are selected and called again; all five counters become 2;
- pass 3: the same five IDs are selected again; three reach the Tier-7 threshold of 3 and promote to Tier 6, then the loop stops after three successful promotions. The other two remain Tier 7 with count 2.

The test observes 13 real `BeliefPromoter.corroborate()` calls across the three passes (5 + 5 + 3). It confirms the candidate SQL is identical and has no last-corroborated/new-case watermark. The deterministic embedding seam forces one similarity cluster; it proves the source-controlled behavior for a stable candidate set, not that a stable cluster of this shape exists on the production host.

This is stronger than merely demonstrating repeat method calls: the real tier transition occurs in the isolated fixture without inserting a new sense event or changing the candidate set between passes. Whether the semantic cluster itself is intended to represent renewed convergence on every scheduled run, or whether genuinely new independent cases are required, remains UNKNOWN.

This is a source/isolated-fixture result. The tracked launcher requests armed mode, and the loop's first wait is 30 minutes, but actual live process state and how often stable clusters persist on the user's host remain unknown. Do not add a watermark, cursor, deduplication or reset rule without the governing evidence contract.

## 9. Historical specification/runtime divergence was present at the initial Stage-4 implementation

The exact historical source snapshot from 23 April 2026 is available:
- `SPECIFICATION.md` at the Phase-4 implementation commit `aa0e4d5680c4ffa44a8793aad6c416d367b91d16`, blob `c48de3f0975e08e6607056ac20ad9dfe56654805`;
- the same commit's initial `theory_x/stage3_world_model/promotion.py`, blob `30defc952517b6ffc81a067a7d05a97a13fb8de3`;
- commit message: "Phase 4: world model — belief injection, tier promotion/demotion, harmonizer", explicitly reporting corroboration thresholds 3/5/8/12/20.

At that same historical revision, the root SPECIFICATION says promotion is "phenomenon-triggered, not threshold-counter-based" and describes repeated corroboration as a belief continuing to match reality "across many cases"; the implementation already stores `corroboration_count` and uses the 3/5/8/12/20 tier thresholds. This is a contemporaneous design/runtime divergence, not something introduced only by the recent Stage-3 work.

Authority qualification is essential: current `INDEX.md` explicitly says not to substitute the older root `SPECIFICATION.md` for the current user-approved Master Roadmap or frozen S-01–S-25 register. The separate user-authored Development Proposal V2.1 and its approval record remain NOT LOCATED in the reviewed repository/library materials. Do not use this April document to reinterpret or amend the later frozen register, and do not reconstruct the missing proposal. The historic mismatch is preserved as provenance and a future governance-review question only.

The current counter thresholds are therefore source truth about runtime, not proof of current approved intent. The correct disposition is UNKNOWN/authority dependency, not defect verdict and not a licence to replace counters with an event-flag model.

## 10. Persisted corroboration history does not retain the contributing pathway or case identity

The beliefs schema stores one integer `corroboration_count`, one `last_referenced_at` timestamp and a `promotion_log` JSON array. On a non-promoting corroboration call, `BeliefPromoter.corroborate()` updates only the counter and last-referenced timestamp. It does not append an event, store the caller/pathway, branch, source, sense-event ID, WorldConsolidator run ID or case identity.

When a threshold is crossed, the promotion_log append contains only `event='corroboration'`, `from`, `to` and `ts`; it does not identify which calls or pathways accumulated the threshold. The corroboration edge is a relationship between peer beliefs, not an audit of each corroboration call. The Stage-2 pipeline event log can separately record B/D/E/F rows, but the promotion counter update has no foreign key/reference back to those rows, and WorldConsolidator calls do not originate in a sense-event row.

The latest PR #486 in-memory SQLite fixture now asserts that three real Tier-7 promotions produce only the generic four-field promotion entry, with no source, branch, pathway, event ID or case key. This is source/schema and test-fixture evidence; no production history was read or changed.

**Consequence:** after a promotion, the persisted belief state cannot explain whether its threshold was reached through distinct sensory events, multiple branches from one event, repeated scheduled processing of a stable cluster, or a mixture of both pathways. A live database census or logs may provide partial surrounding context, but the belief record itself does not preserve that attribution. This is an observability/provenance limitation, not yet a defect verdict: the approved contract may intentionally want a scalar accumulated corroboration signal.

Do not add a provenance table, source fields, event IDs or schema changes without authority. The immediate Phase 0 task is to determine whether a current approved specification defines the intended unit of corroboration. If not located, record UNKNOWN and leave runtime behavior unchanged.

## 11. The tracked launcher arms Tier-6 climb alongside WorldConsolidator

The same `nex_keepalive.sh` launch command sets both `NEX5_WORLD_CONSOLIDATE=1` and `NEX5_TIER_CLIMB=1`. This matters because the second flag changes two parts of the shared Stage-3 promotion system:

1. In `PipelineHooks.on_pipeline_event()`, the ordinary 50-newest belief query is supplemented with up to 500 Tier-6 beliefs (`paused=0`, `locked=0`) so they can receive corroboration calls rather than aging out of the recent window.
2. In `BeliefPromoter.decay_pass()`, Tier-6 beliefs receive a 720-hour (30-day) idle cutoff, while Tier-5 and Tier-7 retain the ordinary 48-hour cutoff. The promotion thresholds (T7=3, T6=5, etc.) are unchanged.

WorldConsolidator itself selects Tier-7 candidates only; PipelineHooks is the path that can supply corroboration to the extra Tier-6 pool. Since the keepalive launch requests both flags, the tracked configuration combines (a) sensory metadata-based corroboration, (b) scheduled semantic-cluster corroboration for Tier 7, and (c) a longer Tier-6 opportunity window. All of these still feed the same `corroboration_count`/BeliefPromoter rules.

This makes the distinction between source pathways even more consequential: the same shared count is subject to two producers, and the launcher also changes how long T6 can accumulate those calls. It does not prove the live process inherited the tracked environment or that specific beliefs were promoted; those remain host/runtime questions. Do not change flags, thresholds, candidate pools or decay windows without the approved contract.

## 12. Sense-poll cursor has replay-before-checkpoint and skip-after-caught-failure paths

`_sense_poll_loop()` loads `last_sense_id` from `dynamic.db`, reads sense rows in batches of up to 100, processes them sequentially through `run_pipeline()`, and saves the cursor after every 50 rows. On orderly shutdown it saves the latest in-memory cursor. The pipeline-event writes and cursor write are separate Writer requests; the cursor is not transactionally coupled to each row's pipeline processing.

The latest draft PR #486 adds two deterministic probes using the real A-F pipeline:

1. **Crash before the 50-row checkpoint:** process 49 rows with the real A-F pipeline and hook, then raise `SystemExit` from the worker's wait seam to model abrupt process loss before the shutdown save. The persisted cursor remains at 0. Restarting the same worker against the same sense rows processes IDs 1–49 again, writes a second set of F events, and calls the hook again. The fixture observes 49 F events/callbacks on the first run and 98 after replay, then the orderly second run saves cursor 49. The event/cursor Writer and sense Reader are test doubles; tree, Membrane and `run_pipeline()` are real.

2. **Caught Step-F Writer failure after partial mutation:** allow the real pipeline's B, D and E event writes to succeed, then inject a Writer failure specifically into the F event write. By the time F logs, `tree.attend()` has already changed Bonsai focus and `membrane.add_to_accumulator()` has already appended the event. The F write raises, so `run_pipeline()` catches the exception and returns 0; the post-F hook is never called. The sense-poll loop does not inspect that return value; it still advances `last_id` and on orderly exit saves cursor 1. A new worker queries `id > 1`, does not retry the row, and does not re-apply those partial effects. The fixture asserts B/D/E writes succeeded, one F write failed, the Bonsai focus and Membrane accumulator changed, and no hook callback occurred. Writer/Reader/cursor are test doubles; the real pipeline, tree and Membrane are used.

These paths establish a mixed delivery behavior:
- abrupt exit before a successful cursor checkpoint can replay already-processed rows (normally up to 49 since the last successful checkpoint);
- a caught Step-F Writer failure can leave a partial durable/in-memory prefix, then be acknowledged by cursor advancement and skipped: B/D/E event writes have committed, Bonsai attendance and Membrane accumulation have happened, F event write fails, and the post-F hook is not called.

The real `substrate.Writer.write()` is synchronous. Each single-statement request is executed in its own `BEGIN IMMEDIATE` / `COMMIT` transaction; a failure rolls back that one statement, not the earlier B/D/E requests. The subsequent cursor write is another separate request/transaction. Thus this is not one atomic pipeline transaction. The PR #486 fixture asserts the exact committed prefix B/D/E, the failing F statement, the prior Bonsai/Membrane mutations, and absent hook.

A failed cursor write is separately swallowed by `_save_cursor()`; its caller still resets `reads_since_save` to zero, so the source does not guarantee the 49-row bound when checkpoint writes themselves fail repeatedly. Actual host rates and failure frequency remain UNKNOWN.

The dynamic `pipeline_events` table does not store the originating `sense_events.id`, and the post-F hook envelope also lacks a source-event ID. Thus replayed F rows/callbacks are not linked back to an originating sense row through those records. This compounds the corroboration-count attribution gap (§10): one source row may be counted multiple times after replay, while a caught failure may never be retried.

**Disposition:** Phase 0 delivery/idempotency characterization, not a defect verdict. The intended guarantee may be at-least-once, best-effort or another policy; no current approved contract has been located. Do not add per-row acknowledgements, deduplication, transactional outbox, event IDs or change cursor cadence without authority.

## 13. Repeated cursor-write failures defeat the nominal 49-row replay window

The sense-poll loop sets `reads_since_save=0` immediately after calling `_save_cursor()`, regardless of whether the helper succeeded. `_save_cursor()` catches/logs Writer exceptions and returns no success signal. Thus a failed 50-row checkpoint is treated by the caller as if the checkpoint interval were satisfied, while the durable cursor remains unchanged. If the same failure repeats, the in-memory `last_id` continues advancing across subsequent batches without durable progress.

Draft PR #486 adds a deterministic loop-level fixture with 100 sense rows and a fake successful pipeline. The cursor Writer fails both save attempts at IDs 50 and 100; `_sense_poll_loop()` swallows both failures, resets its local counter each time, and then an abrupt-exit seam prevents the final shutdown save. The durable cursor remains 0 despite all 100 rows being processed. A reliable restart then reads and processes IDs 1–100 again before saving cursor 100. This fixture uses test Readers/Writers and a minimal patched pipeline; it isolates the cursor loop's checkpoint bookkeeping rather than re-testing A-F semantics.

This demonstrates that the "up to 49 rows replay" estimate is conditional on successful checkpoint writes. With repeated failed cursor writes and continued worker operation, the divergence between in-memory progress and the durable cursor can grow across polling batches; no fixed bound is enforced by the current code. The exact live occurrence/rate is UNKNOWN.

**Disposition:** checkpoint durability weakness in the existing best-effort cursor contract, not a repair authorization. A retry/backoff, acknowledgement or transactional coupling change could alter throughput, shutdown behavior or replay guarantees; do not implement without current authority. Record intended delivery semantics as UNKNOWN until located.

## 14. Repeated Stage-1 feed polls can create duplicate sense rows before Stage-2 cursoring

The Stage-1 schema defines `sense_events.id` as an auto-increment primary key and has only ordinary stream/timestamp indexes; it has no unique constraint over feed item ID, URL, content hash or (stream, payload, provenance, timestamp). `SenseEvent` itself carries stream, payload, provenance and timestamp, but no separate stable item-identity field.

The shared RSS/Atom `parse_rss()` helper emits an event for each selected entry. It records title, link, summary, published time, authors and tags; it does not retain the Atom/RSS entry GUID as a separate key. `Adapter.submit()` inserts every event with an ordinary `INSERT`; it has no duplicate check or upsert. The Stage-1 scheduler calls `poll()`, submits the returned events and then sleeps for the adapter's interval. The normal `ArxivAI` adapter is configured for a 3,600-second interval, requests the newest 20 submitted items and sorts by submittedDate descending. The same article can remain inside that result window on subsequent polls.

Draft PR #486 adds a deterministic Stage-1 fixture using the real `ArxivAI.poll()`, `parse_rss()` and `Adapter.submit()` paths. An injected request function returns the same Atom feed response twice, while the parser clock advances by 3,600 seconds between polls to model the adapter's configured hourly cadence. The two SenseEvents therefore have the same stream, article payload and provenance but distinct ingestion timestamps. Submitting each poll result to an isolated in-memory schema creates two rows with distinct auto-increment IDs and the same stream/payload/provenance, despite the later timestamp.

The same fixture then feeds both rows through the real A-F pipeline and real `PipelineHooks` using a controlled matching belief in the isolated in-memory SQLite database. It now uses the real `BeliefPromoter` against that same test database, with a recording subclass that observes calls. Each repeated poll row produces a high-magnitude `ai_research` callback; because the callback has no source-row ID, the same belief is sent to the real promoter twice for the same article item. The in-memory belief finishes at Tier 7 with `corroboration_count=2`, demonstrating two actual counter updates from two hourly poll results. The reader/writer/database are test-local and no production NEX DB, host or live belief is accessed; this is not a production tier promotion. No external arXiv request occurs.

Stage 2 selects rows by `id > last_sense_id`, not by feed item URL/content. Therefore the duplicate upstream rows are both processed as separate sense events even though their payloads represent the same feed item. The event's source/article GUID is in the payload (as a link), but the A-F processing and Stage-3 callback do not receive/use a dedupe identity; pipeline_events has no origin sense-row ID. The same article reappearing in the top-20 feed window can consequently repeat the same source/branch corroboration path on an ordinary later poll, without a crash, checkpoint replay or WorldConsolidator pass.

**Interpretation:** an additional source of repeat corroboration, preceding and independent of the cursor replay cases in §§12–13. The deterministic fixture establishes that identical poll responses are inserted twice by current source; it does not measure how frequently arXiv or other providers repeat entries during live polling, or establish that current behavior is unintended. Do not add URL/content dedupe, entry GUID plumbing, schema constraints or a watermark without the current approved contract. First determine whether repeated observations of the same item are supposed to count as distinct observations or one persistent case.

## 15. Distinct evidence-repeat classes converge on one scalar corroboration counter

The preceding traces establish several non-equivalent repeat mechanisms:

1. **Provider repeat:** the same RSS/Atom item is returned by a later scheduled feed poll. Stage-1 creates a new `sense_events.id` for the same stream/payload/provenance, with a newer ingestion timestamp (§14).
2. **Cursor replay:** the same persisted `sense_events.id` is processed again after an interruption before a durable cursor checkpoint (§12).
3. **Checkpoint-failure replay expansion:** when cursor saves fail repeatedly, the in-memory cursor can advance across multiple 50-row intervals while durable cursor state stays unchanged (§13).
4. **Branch fan-out:** one A-F pipeline call can issue several Stage-3 hook callbacks for distinct qualifying branch IDs from one input row (§6 and PR #486's multi-branch test).
5. **Scheduled cluster repeat:** WorldConsolidator can reselect the same Tier-7 belief records in later 30-minute passes and invoke the promoter again without a new sense row entering the cluster (§8 and the real-promoter isolated fixture).

These repeat classes have different identities and evidentiary meanings. A provider repeat is the same external item observed again; cursor replay is the same stored row retried after process loss; branch fan-out is multiple interpretations/branch routes for one row; scheduled re-clustering is repeated processing of existing beliefs; repeated failed checkpoints can replay a broader uncheckpointed range. None should be silently equated with a new independent external case.

Yet PipelineHooks and WorldConsolidator both call the same `BeliefPromoter.corroborate(belief_id)` API. The method receives only the belief ID. The beliefs schema records a scalar `corroboration_count`, `last_referenced_at` and a generic promotion event with from/to/timestamp; it does not preserve which of these pathways or repeat classes supplied the increments (§10). The callback omits the source-row ID, event payload and source event timestamp; pipeline_events has no foreign key to `sense_events.id`.

**Synthesis:** the runtime counter is a count of accepted corroboration updates, not demonstrably a count of independent external cases. The implementation can aggregate repeated observations, replay, branch fan-out and semantic reprocessing into one number. This is the strongest current source-level explanation of the gap between the old root SPECIFICATION language ("across many cases") and runtime counter mechanics; it does not settle current approved intent.

**Disposition:** cross-layer evidence identity / provenance contract unresolved. Do not assume all repeats are invalid: a repeated observation over time may intentionally be new evidence, and distinct branches may intentionally add distinct aspects. Conversely, process replay and repeated stable-cluster evaluation may or may not qualify as new cases. The separate current authority documents must define that distinction; if absent, preserve UNKNOWN. No dedupe, event-ID plumbing, counter redesign, reset, new table, schema or threshold change is authorized by this finding.


## 16. Active Stage-1 provenance census — source descriptors are shared across feed items

**Source snapshot:** main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Paths inspected: `theory_x/stage1_sense/__init__.py`, `scheduler.py`, `base.py`, `feeds/_helpers.py`, and every module under `theory_x/stage1_sense/feeds/`. No host process or database was inspected.

### Boot-wired adapter inventory

`build_scheduler()` constructs 28 adapters: four internal sensors, 15 primary external feeds, seven diversification feeds and two AGI/consciousness feeds. The 24 external adapters are imported and placed in the scheduler's adapter list. The feed directory contains 28 external adapter modules; four remain present but are deliberately not imported into the boot list: Reuters, AP News, PhilPapers and PapersWithCode. The source comments record their known DNS/Cloudflare/retired-site reasons. This is why counting files in the directory would overstate the active external adapter set.

The `SenseScheduler` constructor starts its worker threads and calls `start_all()`, enabling external feeds on the normal construction path. This is source-level boot wiring, not proof that any particular host process is currently running or that every poll succeeds.

### Provenance is adapter-level, not item-level

All 24 boot-wired external adapter classes declare class-level `provenance` configuration. For single-source adapters, `poll()` passes `self.provenance` into the shared parser or constructs each `SenseEvent` with that descriptor. Six multi-source adapters—LabBlogs, MLConferences, TechNews, CryptoNews, ArxivMath and ExchangePrices—iterate configured endpoints and pass the current endpoint URL into `parse_rss()` or directly into `SenseEvent`; their class-level `provenance` attribute is a semicolon-joined aggregate, but each emitted event stores the individual endpoint URL. Thus emitted provenance remains source-endpoint metadata, not item-specific identity. The shared `parse_rss()` and `parse_json()` helpers copy the argument they receive. Individual RSS/Atom item link, title, summary, publication time, authors and tags remain in `payload`. `Adapter.submit()` persists stream, payload, provenance and ingestion timestamp.

### Consequence for Stage-3 matching

The A-F pipeline's callback sets `sensation_source = provenance or stream`. `PipelineHooks` tokenizes only that source descriptor and the branch ID. It does not receive the payload, item link/GUID, title, publication timestamp or a separate stream field when provenance is present. Therefore, for a fixed source endpoint and branch, the hook's query-token set is identical across different items emitted by that endpoint. For a multi-source adapter, a different configured endpoint can produce a different token set; items from that same endpoint still share it. It is source/branch metadata matching, not direct article-content matching.

A concrete deterministic example from the active ArxivAI adapter:
- provenance: `https://export.arxiv.org/api/query`;
- branch: `ai_research`;
- after the current tokenizer's minimum three-letter rule, the combined token set is `https, export, arxiv, org, api, query, research` (seven tokens; `ai` is too short);
- belief text `arxiv export api query research` supplies five of those seven tokens, giving overlap `5/7 ≈ 0.714`, above the current 0.7 threshold.

This is a source-derived calculation consistent with the controlled matching belief used by PR #486's feed fixture. The existing fixture repeats the same Atom item; it does not yet compare two *different* item payloads from the same adapter. The code path nevertheless establishes that such items present the same source/branch tokens to the hook. Whether that metadata-only matching is intended is UNKNOWN.

### Next falsifying probe

Add a separate test-only fixture after the current PR #486 exact-head run completes: submit two different Atom items (different GUID/link/title/summary) through the same active adapter, route both through real A-F and PipelineHooks, and use an isolated belief store. Include (a) a belief matching only the fixed provenance/branch tokens and (b) a negative-control belief matching only article-specific payload terms. Observe whether the first receives two real test-local promoter increments and the second receives none. Keep all Writers/Readers/SQLite state test-local. This would prove the content-independence of the match with two distinct items, not just infer it from the callback signature.

**Disposition:** a provenance granularity / consumer-contract finding, not a defect verdict. Source-level boot wiring does not establish current host activity; a fixed token set does not establish that every belief will match; no live frequency or production promotion is claimed. Do not pass payload, change provenance, add item IDs, deduplicate, alter thresholds or change promoter policy without the current approved evidence contract. Phase 0 / Gate 0 remains; no runtime, schema, flags or host state changed.
