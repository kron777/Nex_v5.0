# NEX MetaAwareness payload and Sense-preview boundary

**Date:** 30 November 2026
**Runtime:** #505, 997d8dac1a2272ba2a8219f2a966a1bda84abba8
**Scope:** two actual adapter polls, one explicitly recorded fixture error, and three calls to the exact extracted preview helper. Phase 0 evidence; no production change.

## Result

The actual MetaAwareness producer changes its error_channel_length field from 0 to 1 after one error is recorded. The unchanged parsePreview helper returns **beliefs:? pipeline:?** for both payloads. A separately labelled synthetic positive control, made by adding beliefs=23 and pipeline_runs=17 to the second payload, returns **beliefs:23 pipeline:17**.

| Input to the exact preview helper | error_channel_length | beliefs / pipeline_runs fields | Returned preview |
|---|---:|---|---|
| First actual poll payload | 0 | Both absent | beliefs:? pipeline:? |
| Second actual poll payload after one recorded ERROR | 1 | Both absent | beliefs:? pipeline:? |
| Synthetic copy of second payload with consumed fields supplied | 1 | 23 / 17 | beliefs:23 pipeline:17 |

Author, root, and independent executions reproduce these results. The positive control establishes that the helper and observation path respond to the fields they actually consume. It is not an additional producer output or evidence of an actual belief/pipeline count.

## Actual producer and disclosed fixture state

The real constructor receives writer=None, an empty writers map, and scheduler=None. The constructor stores the unused writer; this branch does not call it or inspect queue depths. The original poll, pack, and now functions execute. This deliberately small fixture does not construct canonical Writers, submit Sense events, start a scheduler, or persist the output.

Each actual payload has six fields:

~~~json
{
  "writer_queue_depths": {},
  "error_channel_length": 0,
  "sense_global_running": false,
  "sense_adapter_count": 0,
  "sense_internal_count": 0,
  "sense_active_external_count": 0
}
~~~

The second payload differs only in error_channel_length, which is 1. Both actual SenseEvents retain stream internal.meta_awareness, provenance substrate://self, and their real wall-clock event timestamps. Their complete raw payload strings and hashes are saved.

Between polls, the fixture explicitly raises and records a controlled RuntimeError through the original error channel. It is a newly generated fixture event, separate from the route failure in §190; this does not observe a live component fault or compose the two experiments into one application run.

The real record, _to_disk, and lazy _disk_sink execute with fresh same-capacity rings and an evidence-owned log destination. The original globals/rings and the named logger's handler-list identity, level, and propagation setting are restored; one newly created handler is closed. The full receipt retains the event, traceback, actual local-time log text, and raw hashes.

error_channel_length is the length of the all-level recent-event result requested with limit=500. It is not a total historical failure count. In this isolated fixture, the only inserted event is one ERROR; the zero-to-one observation has that explicit scope.

## Exact consumer and what remains source-only

The Node companion verifies the complete app.js SHA-256 and extracts only parsePreview, bounded by its definition and the following refreshSense definition. The retained exact excerpt spans source lines 113–129 and has SHA-256 b90f2f4eb71cfdc77a72903172c8b5f474fb1af925bd30fcaae2f9cae914fc00. The VM executes that definition and three direct calls; it does not initialize the app, DOM, fetch, or timers.

The internal.meta_awareness branch reads p.beliefs and p.pipeline_runs and substitutes question marks for missing values. The normal producer emits neither field. This explains the measured preview result without inferring broader application state.

Independent source inspection locates the surrounding consumer:

| Pinned source | Source-supported observation |
|---|---|
| theory_x/stage1_sense/internal/meta_awareness.py | poll reads recent events and packs their length with queue/scheduler fields. |
| gui/static/app.js, parsePreview and refreshSense | refreshSense passes ev.payload to the helper and constructs a row from timestamp, badge, stream, and escaped preview; it separately increments the Sense event count. |
| gui/templates/index.html, Sense panel | The panel supplies a heading, count, START button, and sense-feed container. |
| gui/static/style.css, Sense styles | Layout, hover background, and preview ellipsis do not add a raw-payload detail control. |
| gui/server.py, /api/sense/recent | The route's source returns the full stored payload in its event JSON. |

The inspected Sense-row path has no title attribute, expandable detail, or separate error-count field carrying this payload. The complete gui tree search found no other error_channel_length consumer or additional ev.payload use. These are source-inspection findings, not native GUI observations.

The full payload remains available at the Sense API's source-defined boundary when an event is stored. This experiment does not persist its events or call that route, so it does not measure their arrival there. It establishes the preview string's behavior and preserves the distinction between payload production, storage, transport, preview generation, and actual display.

The existing Stage-1-to-Stage-4 MetaAwareness wire characterization addresses a different, currently unused edge and explicitly does not define a desired cognitive contract. The specification's general error-visibility intent does not establish the current Sense-row display. No new delivery or display policy is chosen here.

## Observation counts and integrity

A main-thread Python call profile covers adapter construction and both poll/record observations after imports. Its retained 11-entry source-call inventory records:

- Two MetaAwareness.poll calls, two Adapter.pack calls, and two Adapter.now calls.
- One errors.record call.
- Zero calls to the named Writer construction/write/submission, Adapter.submit/HTTP-helper, scheduler construction, voice request, and tool execution entry points.

The Node observer measures three parsePreview calls. Counts come from the actual inventory and invocations; they are not expected values copied into the result. This bounded profiling is not universal network, I/O, or thread monitoring.

Each run compares every runtime entry, including ignored files, before and after. All 1,101 entries / 1,010 regular files are unchanged; source/instrument pins match and Git remains clean. Independent review checks the real disk contents, payload/log hashes, original function identities, logger/module restoration, and complete stable fields excluded from the author's semantic digest.

Three independent output controls refuse a runtime-contained destination, existing output, and dangling output symlink before evidence creation, each with exit 3. Four separate author controls refuse a runtime-contained workdir, existing workdir, dangling workdir symlink, and an output parent symlink resolving into the runtime. Sentinels, links, targets, instruments, and runtime contents are preserved.

## Raw receipts and comparison scope

All three complete raw receipts are saved. Each author-versus-independent/root comparison has ten differing leaf fields: runtime and evidence paths; two SenseEvent timestamps; the copied ErrorEvent timestamp in each ring; raw disk text/hash; and the before/after runtime snapshot hashes. The independent review validates the actual snapshots and original hashes before normalization. Traceback content and source-call inventory match in these runs.

The author's semantic projection is explicitly limited to complete decoded payloads, preview strings, labels, named source-call counts, and source pins. Its SHA-256 is abaaf10f25c6e80dab3b23ad0fd465843070de03f1cc4f1b8d79297738453ccb in all three runs. That digest is not a hash of the complete receipt.

Independent review separately verifies the stable fields outside that projection: frozen artifact hashes, full source-call inventory and scope, error isolation, raw Node inputs/hashes/excerpt/version, Python version, construction, and limits. After narrowly validated volatile normalization, complete receipts agree. Raw byte identity is not claimed, and actual timestamps/logs are not changed to manufacture it.

## Reproduction and retained artifacts

Use a clean detached exact-505 checkout, the application's Python environment, Node, and new paths outside the runtime:

~~~bash
PYTHONDONTWRITEBYTECODE=1 python \
  research/experiments/exp_meta_awareness_preview_2026_11_30.py \
  --code /absolute/path/to/clean-505 \
  --workdir /absolute/path/to/new-meta-evidence \
  --output /absolute/path/to/new-meta-receipt.json
~~~

Keep the CJS companion adjacent to the Python file. The command exits 0 after actual payload, preview, positive-control, count, source, and restoration assertions pass. The independent review JSON retains its three output refusals; the separate author guard receipt retains the additional four.

The historical independent validator is preserved with its recorded execution paths. The receipts retain the runtime snapshot digests; the validator references the original review workspace and is not offered as a portable comparison command.

## Consequence and next boundary

A change in a real producer payload can leave a particular consumer string unchanged because the consumer reads different fields. Checking the payload alone would not establish preview behavior. The positive control and explicit source extraction identify this narrow boundary without claiming scheduler, database, HTTP, DOM, native GUI, or end-to-end delivery execution.

The companion §190 report establishes actual query failure/restoration and error-reader transport in its own fixture. The preserved §189 model establishes post-cursor display-fault behavior in a narrower synthetic environment. The next queued task is to give that post-cursor model real canonical storage and actual Flask responses while preserving its before-insertion and after-insertion controls.

No production behavior, approved specification, cognition, activation, merge, deployment, or Gate 0 state changes. NEX remains incomplete.


## Published artifact pins

| Artifact in research/experiments | SHA-256 |
|---|---|
| [exp_meta_awareness_preview_2026_11_30.py](experiments/exp_meta_awareness_preview_2026_11_30.py) | a351c66956fd2810e546cbba9d36a881c5810a3e39bb32c8da8f3593965de84b |
| [exp_meta_awareness_preview_2026_11_30.results.json](experiments/exp_meta_awareness_preview_2026_11_30.results.json) | e81953c20912107935713d0592f842c03984bc11ae91af8327685dedb92e8591 |
| [exp_meta_awareness_preview_historical_validator_2026_11_30.py](experiments/exp_meta_awareness_preview_historical_validator_2026_11_30.py) | dd3b3721ed6c90b0682839e869b625d37c720e076dd1bd13db68df2d6849f469 |
| [exp_meta_awareness_preview_independent_2026_11_30.results.json](experiments/exp_meta_awareness_preview_independent_2026_11_30.results.json) | 052fe294a97d105803662c037a3d83e263193151c20c0e8a687f9ce9fe5391be |
| [exp_meta_awareness_preview_output_guards_2026_11_30.results.json](experiments/exp_meta_awareness_preview_output_guards_2026_11_30.results.json) | 30bfc2b0f023219c4d3c0327bad27666075aa4b6de40843aec2eda5483ec037f |
| [exp_meta_awareness_preview_review_2026_11_30.results.json](experiments/exp_meta_awareness_preview_review_2026_11_30.results.json) | eb0fffda95fda653b582dbb6c5c31039814be79248dfa5d6bb9d547eca4f9533 |
| [exp_meta_awareness_preview_root_2026_11_30.results.json](experiments/exp_meta_awareness_preview_root_2026_11_30.results.json) | 8f07eb99d39fd68d255d32f807304111ebf0ef7c373ed49734a27572a164a0ab |
| [exp_meta_awareness_preview_source_2026_11_30.cjs](experiments/exp_meta_awareness_preview_source_2026_11_30.cjs) | ca2a9a0f07aa170e3856a86df22db95477e93beb2e4ae2947695e3549fd4ea95 |
