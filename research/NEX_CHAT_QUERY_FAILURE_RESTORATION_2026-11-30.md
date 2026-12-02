# NEX recent-query failure, restored polling, and error-reader evidence

**Date:** 30 November 2026
**Runtime:** #505, 997d8dac1a2272ba2a8219f2a966a1bda84abba8; tree f5b12c89608784b851fdaff9294eb542c06cf972
**Publication context:** additive Phase 0 evidence following INDEX §189 / manual Supplement 112. No production behavior or authority change.

## Result

A single injected failure at the exact recent-message Reader delegation produces an actual route-specific HTTP 500. The unchanged polling source completes that callback with one fetch, zero JSON calls or consumptions, zero appends, and its original cursor. After the original Reader method is restored, the next explicitly dispatched callback retrieves and appends all three eligible messages from the same canonical database.

The successful control retrieves those messages on its first callback and none on its second. Every case retains all five committed rows. The failure also creates one actual error-channel event, writes it through the real disk sink at a fixture-owned destination, and returns it through the existing diagnostic route. This establishes the route and reader boundary; native GUI display is outside the experiment.

The author, root, and independent reviewer ran the final frozen pair successfully. Their raw receipts retain actual logging timestamps and tracebacks. Every deterministic field agrees; each comparison has exactly eight differing error-evidence leaf fields, all independently checked before normalization.

## Corpus, timing, and measured requests

The fixture reuses initialization model case A from §186. T is 1700000000. Canonical Writer calls commit rows 1–4 with timestamps T−1, T, T+1, and T+60 before the source VM initializes at virtual T+60. The unchanged initialization sets its cursor to T. A real Reader confirms each row.

Only after the VM reports source readiness does the fixture advance its modeled clock to T+74 and commit row 5 at that timestamp. A Reader confirms the new row before the first callback. The registered 15000 ms interval callback is manually invoked at virtual T+75 and T+90. No native timer wait occurs, and no initial source request happens before invocation.

Each case uses one persistent VM and lexical cursor. The fixture measures VM creation by incrementing a counter after creation succeeds. The source-generated URL drives each actual Flask test-client request against real temporary canonical Readers/Writers.

| Observation | Successful control | First query fails, then restored |
|---|---|---|
| Actual recent-route statuses, callbacks 1 / 2 | 200 / 200 | 500 / 200 |
| Source-generated request cursors | T / T+74 | T / T |
| Response message IDs | [5,4,3] / [] | Error payload / [5,4,3] |
| Source JSON calls and consumptions | 1 / 1 | 0 / 1 |
| Cursor after each callback | T+74 / T+74 | T / T+74 |
| New modeled appends per callback | 3 / 0 | 0 / 3 |
| Cumulative modeled appends | 3 / 3 | 0 / 3 |
| Stored message IDs after both callbacks | [1,2,3,4,5] | [1,2,3,4,5] |
| Observer diagnostic events | 0 | 1 |

One complete execution makes **four source-driven recent GETs plus two observer-requested diagnostic GETs: six actual Flask test-client GETs**. The fixture observes zero chat POST, configured model-request callback, and ToolRegistry execution calls. Those scoped counters do not establish network isolation.

The restored second successful body is byte-identical to the successful control's first body: SHA-256 e39605ac9f30a75576b37f5497e6e5e26cf5e8777becdaf1f4cfe608bee08e23. Returned row ages in modeled time increase from 1/15/74 seconds to 16/30/89 seconds. These are virtual row ages, not measured service latency. Rows 1 and 2 stay stored but fall outside the initial strict timestamp predicate.

## What failed, and what was observed

The installed per-instance wrapper matches exactly:

~~~sql
SELECT id, session_id, role, content, register, timestamp
FROM messages WHERE timestamp > ? ORDER BY timestamp DESC LIMIT 50
~~~

It raises one captured RuntimeError before canonical delegation on the first matching query. Other Reader calls delegate normally. After callback one completes, the fixture restores the captured bound method before callback two and directly checks its object, receiver, function, and code identities.

The real route catches the error and returns:

~~~json
{"error":"research fixture: one exact recent-query delegation fails"}
~~~

The actual body includes the route's normal serialization; its retained raw-byte SHA-256 is 98b39ad2598b193a8d77b2d356a159f78facf9c2073a3a4961faf6204e18dc45. This is the route-specific failure body, not the application's generic unhandled-error response.

The original apiFetch function sees the response's false ok property and status 500. Its actual promise rejects with a VM-realm Error whose message is:

~~~text
/api/chat/recent?since=1700000000 → 500
~~~

A pass-through binding adds settlement observers and returns the original promise unchanged. The original function body and polling catch execute unchanged. This binding and its extra observer reactions are part of the disclosed instrument; the polling catch variable is not directly inspected.

Response availability, source json() invocation, raw body release, source-owned JSON consumption, append effects, and callback completion are separately recorded. The failed callback never requests or consumes JSON. Python retains and inspects its actual error body; Node receives status/hash metadata without the body. Assertions outside the silent source catch distinguish this expected non-OK branch from parser failure, transport rejection, or an unobserved consumer exception.

The injected Python exception is observed through its route body, actual event, and traceback. The pinned route establishes that its caught e is passed to record(exc=e). The fixture does not dynamically inspect that Python argument's object identity. This differs from the direct Reader and JavaScript promise identity checks.

## Existing error reader and contained side effects

Each case makes one additional observer-requested GET to /api/errors/recent after both polling callbacks. These calls are not generated by the polling source and are excluded from all source JSON counters.

The baseline returns an empty events list. The failure case returns exactly its actual ring event, including:

- Source gui.server and level ERROR.
- Message “chat recent read failed: research fixture: one exact recent-query delegation fails”.
- The actual integer wall-clock timestamp.
- The two-frame traceback through api_chat_recent and fail_exact_query_once.

The real errors.record, _to_disk, lazy _disk_sink, and recent functions execute. Fresh same-capacity ring deques and an evidence-owned disk path isolate the run. The named logger configuration, disk cache, original rings, and module globals are restored; only the fixture-created handler is closed. The independent validator checks exact ring/diagnostic membership and log message/trace contents, and recomputes raw body and log hashes.

The default error sink is under the checkout's logs directory, independently of NEX5_DATA_DIR. A clean Git status would not detect ignored log writes. An initial disposable execution also exposed create_app's persistent session-secret helper. The final fixture supplies a declared fixture-only session-secret provider and restores the helper binding afterward; session/authentication initialization is outside scope. Both side effects are addressed before the final executions.

The final fixture compares every runtime file, directory, and symlink before and after, including ignored paths: 1,010 regular files / 1,101 entries in these fresh worktrees. The independent snapshot additionally excludes the worktree pointer and verifies 1,009 regular files / 91 directories. Runtime log paths remain absent, source pins match, resources close successfully, and Git remains clean.

The diagnostic endpoint reads the general recent-event ring. It is not a disk-reader proof or a native GUI error-tab observation. Source inspection did not locate a production caller of that endpoint in the inspected frontend/template path. The separate meta-awareness study follows a different consumer and retains its own scope.

## Reproduction and raw evidence

With the Python environment required by the pinned application, Node, a clean detached #505 checkout, and unused output paths outside that checkout:

~~~bash
PYTHONDONTWRITEBYTECODE=1 python \
  research/experiments/exp_chat_recent_query_failure_2026_11_30.py \
  --code /absolute/path/to/clean-505 \
  --workdir /absolute/path/to/new-query-evidence \
  --output /absolute/path/to/new-query-receipt.json
~~~

Keep the CJS companion adjacent to the Python instrument. The complete characterization exits 0 after both cases and integrity assertions pass. Separate actual command-line controls refuse a new runtime-contained output, an existing output sentinel, and a dangling output symlink with exit 3 before evidence-workdir creation. Targets, scripts, and runtime remain unchanged.

All three complete raw receipts are preserved. Differences are confined to these eight leaf paths under the failed case: diagnostic body/hash; diagnostic event timestamp/traceback; disk raw text/hash; and ring-event timestamp/traceback. The two raw-diff files retain their full values. The independent review verifies the exact serialization and trace structure before replacing volatile values, retains every other key, and recomputes derived fields.

Disk log prefixes use logging.Formatter's default local time. They are not labelled UTC. Event timestamps and their local-time log representations were checked together.

The author's explicitly declared projection has SHA-256 3a632aa6aff21b7df68a12eac95f5e15895aeda46847d24b8ed377d1021f1309 in all three runs. The independently constructed stricter projection, which retains all keys and recomputes normalized serialized fields, has SHA-256 1d5d95566d0ddf7e5586bfd6b46ac15b4b2313c550e4d3bc4fe12430ae4c0981. The reviewer also independently reimplemented the author's projection. Raw receipt byte-identity is not claimed.

The adjacent experiments directory contains the Python/CJS pair, author/independent/root full results, independent review, two raw comparisons, and output-refusal receipt. Exact pins are tabulated below. The unchanged historical validator is also preserved as exp_chat_recent_query_failure_historical_validator_2026_11_30.py. It contains the original run paths, snapshot locations, expected traceback lines, and local-time assumptions; it is an execution record, not a portable rerun command. The separate exp_chat_recent_query_failure_raw_compare_2026_11_30.py takes reference, independent, and --output arguments and enumerates complete raw differences without claiming semantic agreement.

## Preserved parallel result and CI context

The separately published §189 post-cursor display-failure model remains byte-unchanged. Root executed its standalone wrapper against the matching pinned app.js. The wrapper runs all three cases twice; its full output is byte-identical to the published result, SHA-256 ffd4500483f1bbc07d1bd19fad5a78095addcbb3ea37223548839a9ca2e8d9fa. A new exp_chat_post_cursor_display_failure_root_review_2026_11_30.results.json records that execution separately. It remains synthetic fetch, in-memory rows, and minimal elements, with no actual HTTP/SQL/native browser. The unchanged output's source_commit metadata retains 0bed696e; the new replay receipt identifies the matching #505 source checkout actually supplied.

Publication parent 7661926d34e31f176d36058580619305905284aa passed [workflow 46405762643](https://github.com/kron777/Nex_v5.0/actions/runs/46405762643), job 141803561107. Root read the completed log and actual synthetic merge 4d866976530cc516b6a78285471c860d383e8b70 into documentation base a5648e35ba71a949259a50a898845f66ec834431: **3,079 passed, 7 skipped, 5 xfailed, 86 subtests in 221.61 seconds, zero intentional deselections**. Sandbox/baseline/mind-map checks passed; map 30 nodes / 0 unverified / 12 dark / 2 blocked, with the existing missing-doctrine/P13 warnings. New-publication CI and standalone research execution remain separate.

## Consequence and remaining question

This closes the assigned first-query-failure/restoration characterization. A completed callback can represent a caught error with no message delivery. Observation requirements must follow the actual source branch: a non-OK response appropriately has zero JSON consumptions, while a successful response has one.

The experiment establishes restoration in this controlled two-callback schedule. It does not establish a live SQLite outage, native browser behavior, real transport, full application operation, automatic retry policy, complete delivery, permanent loss, or current GUI error visibility. No repair or delivery policy is selected.

The next distinct application-level question is the §189 display failure after cursor advancement, using actual canonical storage and Flask responses. Its current source model is preserved, and its actual-route version remains open. The separate meta-awareness payload-to-preview check can characterize which payload changes reach that helper without claiming scheduler or GUI execution. NEX remains incomplete; Phase 0 / Gate 0 is pending.


## Published artifact pins

| Artifact in research/experiments | SHA-256 |
|---|---|
| [exp_chat_recent_query_failure_2026_11_30.py](experiments/exp_chat_recent_query_failure_2026_11_30.py) | 1716370ab08fb91e899c34b5ae10dbe9875a7f6fd436017be92a56603954e1b7 |
| [exp_chat_recent_query_failure_2026_11_30.results.json](experiments/exp_chat_recent_query_failure_2026_11_30.results.json) | fb8a34a2faff4e70783b10cb2cef4cb9b0078d3fd7ffb02c1d6a982311dc1ba7 |
| [exp_chat_recent_query_failure_historical_validator_2026_11_30.py](experiments/exp_chat_recent_query_failure_historical_validator_2026_11_30.py) | 018ce19567bd0538b2da682d3a7f8d6a302746632fdc76d250060cc7a9792b48 |
| [exp_chat_recent_query_failure_independent_2026_11_30.results.json](experiments/exp_chat_recent_query_failure_independent_2026_11_30.results.json) | d38fe9bb7df40c794bab54f9104e3a08469b3645cb7a19f1766b6d3a0ae5b54f |
| [exp_chat_recent_query_failure_output_guards_2026_11_30.results.json](experiments/exp_chat_recent_query_failure_output_guards_2026_11_30.results.json) | c40512e08db4e6d46aa3f28428364c0d4dfac4d1e580be9fed27592f795c883e |
| [exp_chat_recent_query_failure_raw_compare_2026_11_30.py](experiments/exp_chat_recent_query_failure_raw_compare_2026_11_30.py) | cba757d05dc298e7d01e5e538148cd9b3d945914802df60f02cf4ddb96c12916 |
| [exp_chat_recent_query_failure_raw_diff_2026_11_30.results.json](experiments/exp_chat_recent_query_failure_raw_diff_2026_11_30.results.json) | b2d1706f8c1a5e2a3b08b9839488336020baf6b00d79c4a0adbc9517c35c2b68 |
| [exp_chat_recent_query_failure_review_2026_11_30.results.json](experiments/exp_chat_recent_query_failure_review_2026_11_30.results.json) | 36f7dcd301be1ec54114c7b8388155ee8809b580216fce2e2f0fdbc248bd2b3a |
| [exp_chat_recent_query_failure_root_2026_11_30.results.json](experiments/exp_chat_recent_query_failure_root_2026_11_30.results.json) | dbf6ae87f46f6dc13971a6859da7f2ad7f46b5e31fef808ea2875aba351e18b8 |
| [exp_chat_recent_query_failure_root_raw_diff_2026_11_30.results.json](experiments/exp_chat_recent_query_failure_root_raw_diff_2026_11_30.results.json) | 0699817e6ebef3191351699554b1b1fbfc62d050c7280eedc9c8638c3047f083 |
| [exp_chat_recent_query_failure_source_2026_11_30.cjs](experiments/exp_chat_recent_query_failure_source_2026_11_30.cjs) | 81a9b01d092dbba34e733af415fdc64c8f20ad93ff4b0a3ac259482e7468b13d |
