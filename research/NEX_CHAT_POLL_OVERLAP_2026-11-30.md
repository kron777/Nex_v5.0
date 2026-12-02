# One stored message across overlapping recent-message callbacks

**Date:** 30 November 2026. **Runtime:** unchanged #505 `997d8dac1a2272ba2a8219f2a966a1bda84abba8`; server/frontend pins also match main `b0b1171dce7757daa20ce1f417de2530b789b6cc`. **Documentation predecessor:** `8ac1fd3f888be14baf9d9607ad22abee2f12a2a4`. **Scope:** Phase 0 characterization, Gate 0 pending.

## Finding

Two overlapping executions of the unchanged polling callback can append the same stored internal message twice in the source consumer model. Both requests are generated with the old cursor before either response reaches the model. Each actual Flask GET returns the same single row. Completing either callback first advances the cursor and appends once; the other callback still appends the row already present in its response.

The serialized control appends once. Its second callback starts after the first completes, generates a request with the advanced cursor and receives no rows. Both controlled overlap completion orders produce two distinct modeled elements, while the database retains exactly one message row. This is duplicate modeled display, not a duplicate database write.

| Schedule | Source request cursors, request 1 / 2 | Real returned row IDs, request 1 / 2 | Callback completion order | Cumulative appends after first / second completion | New appends at each completion |
|---|---|---|---|---:|---:|
| Serialized | T / T+1 | [1] / [] | 1 then 2 | 1 / 1 | 1 / 0 |
| Overlap, release in request order | T / T | [1] / [1] | 1 then 2 | 1 / 2 | 1 / 1 |
| Overlap, reverse release order | T / T | [1] / [1] | 2 then 1 | 1 / 2 | 1 / 1 |

T is 1700000000. Final cursor is T+1 in every schedule. Request columns follow invocation order; append columns follow completion order. Callback labels and modeled element identities are instrument labels, not production trace IDs. The backend row ID comes from the real Writer/Reader and GET payload. In reverse release, modeled element 1 belongs to callback 2 and element 2 to callback 1, and both originate from the same row within that fixture.

## Source mechanism and discriminating control

`refreshChatRecent` builds its URL from the lexical `lastChatTs`. The registered callback is async, and the inspected source has no in-flight guard. Its loop updates the cursor when a row has a greater timestamp, then separately appends every returned `internal_` message. It does not condition append on having advanced the cursor, nor deduplicate returned row IDs. A response already carrying the row therefore remains append-eligible after another callback advances `lastChatTs`.

The fixture uses one row, not a full page, and commits it before either request. It does not exercise the 50-row cap, late commits or initialization cutoff exclusion. The serialized schedule supplies the control: the same source and stored row produce an empty second response when the second URL is generated after the cursor update. The two overlap schedules differ only in the controlled release/completion order.

The source registers a 15000 ms interval; the instrument manually invokes that actual registered callback. It does not wait 15 seconds, run a native timer, induce real latency or estimate how often requests overlap on a host. The result concerns the explicitly controlled outstanding-callback schedules.

## What actually executes

Each of the three cases creates its own temporary canonical databases, one committed internal row at T+1, a real Flask app/test client and one persistent Node VM. The modeled clock T+60 initializes the unchanged cursor to T. Canonical Writer return and a separate Reader verify the complete row before requests; Reader snapshots verify it after each GET, each completed callback and at the end.

There are **six actual Flask-test-client GETs**, **zero chat POSTs**, **zero model-request callbacks** and **zero tool executions**. The server handler and canonical storage implementations execute unchanged. Python sends the exact source-generated URL to the client and retains the actual status, UTF-8 body bytes, body hash, JSON and returned row identity. All six statuses are 200.

The overlap is between frontend callback/fetch lifetimes. **The Flask GET calls themselves execute sequentially and their actual responses are buffered in Python.** Both source fetches remain unresolved before any buffered response is released to Node. This is not server-side request concurrency or an external HTTP transport measurement.

## Request, body and callback checkpoints

The instrument separates events that would otherwise be easy to conflate:

1. The registered callback starts and the unchanged source creates a GET request. Its fetch promise remains pending.
2. Python services that exact URL through the real route and retains the response. In an overlap case, the second callback also starts and issues its request before either response is released to Node.
3. A held checkpoint requires both callbacks and both fetches to be outstanding, the initial cursor unchanged, zero response/body releases, zero JSON invocations/consumptions and zero appends.
4. Releasing one response resolves its fetch promise with the real status and response hash. The executing `apiFetch` then invokes that request's `json()`; a separate body gate remains pending. Cursor and appends still have their previous values.
5. Python releases the exact raw body to the corresponding pending body promise. Its `json()` continuation parses the decoded UTF-8 body string, verifies the hash and records consumed row IDs. The release event is distinct from consumption.
6. The unchanged callback resumes, updates the cursor, appends where applicable and completes. A checkpoint outside the polling function's silent catch verifies the exact request/consumption ownership, element properties, cursor and completion-specific append increment.

For each overlapping case, the first completed callback is observed before the other response/body is released. The reverse case releases callback 2 first. Final checks require exactly two starts, two fetches, two JSON invocations, two consumed bodies, two completed callbacks, no pending work and no unexpected model operations. Each event sequence is retained, and both request events must precede either response-availability event.

`AsyncLocalStorage` supplies instrument-only callback ownership across promises. Element creation and append must belong to the corresponding active callback. The model forbids appending the same element object twice; the observed duplicate display creates two different element objects containing the same stored message content. This distinguishes duplicate appends from a mistaken element counter or reused-object artifact.

## Reproduction, integrity and saved evidence

| Artifact under `research/experiments/` | SHA-256 |
|---|---|
| `exp_chat_poll_overlap_2026_11_30.py` | `1c3a9d15f8f6e64f6f6b88d5383b86086960753f7c5b0833dc039154a88f4f15` |
| `exp_chat_poll_overlap_source_2026_11_30.cjs` | `3ebcb1fe0fda20fc709ff141b5c927198ebc876fbf6c19e124e89de02efca7be` |
| `exp_chat_poll_overlap_2026_11_30.results.json` | `887151dcf00357173815e6d4212e717731d73a31e440d15c8ba38a460df080d7` |
| `exp_chat_poll_overlap_independent_review_2026_11_30.results.json` | `882e9a8e05c9b3849688785f055aa58a1d44e53767fbd84b8203459bf1d86516` |

Author, independent reviewer and root complete receipts match byte-for-byte: `887151dcf00357173815e6d4212e717731d73a31e440d15c8ba38a460df080d7`. Each run exits 0. Source review and independent execution cover the serialized control and both overlap release orders. Source/instrument hashes match before and after; all AppStates and Node processes/pipes close successfully and disposable runtime checkouts remain clean.

Independent command-line controls each return exit 3 before fixture setup for a new runtime-contained output, an existing sentinel output and a dangling output symlink. They create no evidence workdir and preserve the forbidden target's absence, existing bytes and symlink/missing-target state. The instrument also requires a new evidence directory outside the runtime; final output uses exclusive creation. The separate review receipt includes the actual commands, refusal outputs and integrity checks. All earlier artifacts remain unchanged.

The Node script hashes and extracts unchanged `apiFetch`, `esc`, `appendChat` and polling/interval-registration source. It executes those excerpts rather than a reimplementation of their decisions. Source pins also cover the canonical Reader, Writer, initialization, paths and conversations schema. Its minimal element-property model does not execute native HTML parsing, layout, the full frontend or a browser. It does not observe system-wide network isolation or actual host activation.

Keep the Python and CJS files adjacent, use the project's test environment and Node, and choose a clean exact-505 runtime checkout plus new evidence/output paths:

```bash
python research/experiments/exp_chat_poll_overlap_2026_11_30.py \
  --code /tmp/nex-overlap-505 --workdir /tmp/nex-overlap-evidence \
  --output /tmp/nex-overlap.results.json
```

## Relationship to prior work and next question

The newest-50 report at §187 is preserved unchanged. It measures a stored row omitted from a query page; this study instead follows one included row through two concurrently outstanding source callbacks. The earlier direct-send response-order study concerns separate POST replies/placeholders. Neither is substituted for this polling schedule. The initialization source model remains preserved, including its independent replay with different Node/SQLite versions.

No approved exactly-once display, complete-delivery or recovery contract was located in the inspected evidence. No deduplication, cursor, acknowledgement or scheduling remedy is selected here. The measured duplicate in the stated source model is not a native-browser incident, live-frequency estimate, production defect classification or Gate 0 decision.

The next bounded question reuses case A of the retained initialization model and adds actual route failure/retry evidence. Initialize at T+60 with cursor T; keep internal rows at T-1, T, T+1, T+60 and T+74 and manually dispatch at virtual T+75 and T+90. Compare successful polling with one exact-recent-query exception followed by restoration. The prediction is a first HTTP 500 with unchanged cursor T, then a second source-generated request still using T that returns IDs 5,4,3; a success control should return those rows first and none second. The non-OK `apiFetch` rejects before `json()`, so a valid failed callback must have one fetch and zero JSON consumptions. This proposal is not executed by the overlap fixture; it is a distinct follow-up rather than another initialization corpus, cap or overlap test.

Publication parent `8ac1fd3f888be14baf9d9607ad22abee2f12a2a4` passed workflow [46399441985](https://github.com/kron777/Nex_v5.0/actions/runs/46399441985), job `141781772172`. Root and independent completed-log review confirm actual tested merge `cdf0188a5e8a8b016b50c3119a2b51b9b5ea7fa7` into documentation base `a5648e35ba71a949259a50a898845f66ec834431`: **3,079 passed, 7 skipped, 5 xfailed, 86 subtests**, **206.48 seconds**, zero intentional deselections. Sandbox/baseline/mind-map checks passed; map 30 nodes / 0 unverified / 12 dark / 2 blocked, with existing missing-doctrine/P13 warnings. This is the parent's CI, not the new publication's CI or execution of standalone research CLI modes.

Standalone executions remain separate from full-suite CI. The exact completed publication-head CI receipt is recorded on the draft PR. NEX remains incomplete; Phase 0 / Gate 0, frozen authority and the native-browser restriction remain unchanged. No runtime behavior, prompt, schema, activation, merge or deployment change is made.
