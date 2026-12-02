# An internal message at the edge of the newest-50 query

**Date:** 30 November 2026. **Runtime:** unchanged #505 `997d8dac1a2272ba2a8219f2a966a1bda84abba8`. Relevant server/frontend bytes also match main `b0b1171dce7757daa20ce1f417de2530b789b6cc`. **Documentation predecessor:** `458dac99a669645bd4845a1299d078b1b4ba1e85`. **Scope:** Phase 0 characterization; Gate 0 pending.

## Question and measured result

A committed internal message is included with 49 newer ordinary rows and omitted with 50 newer ordinary rows. In the latter control, the first actual GET selects the newer ordinary rows, the unchanged source advances its cursor beyond the stored internal row, and the second source-generated GET returns no rows. Changing only that query's limit to 51 includes the internal row in the first response and produces one modeled append. Restoring the original limit on the same database reproduces the omission.

This is an observed selection/cursor boundary across two callbacks, with complete database retention. It does not establish permanent loss, an approved delivery guarantee or a required remedy.

This question is separate from the previous late-arrival experiment. Every row in this fixture is committed before the first request; all timestamps are distinct. The internal row cannot be omitted because it arrived after a cursor checkpoint or because a tie order selected another row. The discriminating difference is the number of newer ordinary rows in the global query window.

| Observation | Stored rows | GET rows, polls 1 / 2 | Internal row returned, polls 1 / 2 | Cumulative appends | New appends | Final cursor |
|---|---:|---:|---|---:|---:|---:|
| Original LIMIT 50; 49 newer ordinary rows | 50 | 50 / 0 | yes / no | 1 / 1 | 1 / 0 | T+50 |
| Original LIMIT 50; 50 newer ordinary rows | 51 | 50 / 0 | no / no | 0 / 0 | 0 / 0 | T+51 |
| Temporary LIMIT 51; 49 newer ordinary rows | 50 | 50 / 0 | yes / no | 1 / 1 | 1 / 0 | T+50 |
| Temporary LIMIT 51; 50 newer ordinary rows | 51 | 51 / 0 | yes / no | 1 / 1 | 1 / 0 | T+51 |
| Restored LIMIT 50; same overflow database | 51 | 50 / 0 | no / no | 0 / 0 | 0 / 0 | T+51 |

The table distinguishes cumulative appended elements from additions during each callback. Row retention is a separate assertion: selection or display omission does not mean database deletion or established permanent loss.

## Actual route, canonical storage and source consumer

The real `create_app(state).test_client()` serves the unchanged `GET /api/chat/recent` route. Temporary databases use the canonical Writer and Reader. The internal row is at T+1; ordinary rows occupy T+2 through T+50 or T+51, where T is 1700000000. Writer completion and a separate Reader establish each complete seeded row before either callback. Expected row properties include ID, session, role, content, register and timestamp.

The modeled JavaScript clock is T+60, so unchanged source initializes `lastChatTs` to T. Each observation uses one persistent Node VM for two callbacks. The source creates each request URL; the bridge sends that exact URL to the Flask test client and returns its actual status and body. Body hashes connect the produced and consumed JSON. The second URL comes from the executing lexical cursor, not from a separately calculated prediction.

The endpoint applies `timestamp > int(since)`, sorts descending and limits the global result to 50. The frontend advances its cursor from every returned message but appends only sessions starting with `internal_`. An ordinary row can therefore consume query capacity and advance the cursor without creating a chat element. Conversely, an internal row included later in the same returned array remains eligible for append even after a newer ordinary row advanced the cursor.

There are five two-callback observations across four seeded database fixtures. The restored overflow observation reuses the falsifier-overflow database and Reader after the original bound read method is restored; it starts a fresh source VM at the same initial cursor. This checks restoration against the same committed rows. It is not a fifth independent database setup.

The completed instrument performs **ten real Flask-test-client GETs**, with **zero chat POSTs, model-request callbacks or tool executions**. Request and JSON-consumption counts are checked for each callback; explicit model/tool sentinels reject unexpected calls. The fixture issues no explicit message writes after seeding, and exact row snapshots remain unchanged; the receipt labels that write schedule as a source-level statement rather than an instrumented Writer-call counter.

## Narrow query falsifier and assessment order

The temporary in-memory wrapper intercepts only the complete exact recent-message SQL and changes its final `LIMIT 50` to `LIMIT 51`. It delegates to the original bound canonical Reader method. All other reads and writes retain their original path. Runtime files are never edited. Matching calls, parameters and original/replacement query text are retained in the receipt.

Both actual responses, both completed source callbacks, final cursor and append state, and database snapshots are collected before the original 50-limit expectations are assessed. A dedicated expectation mismatch is kept distinct from an execution exception. The fit control must retain its original observations under the wrapper, while overflow must specifically disagree about inclusion of the internal row and its append. An unexpected route, bridge, JSON, setup or teardown error cannot count as this falsifier's success.

Both falsifier fixtures intercepted exactly their two recent-message queries; unrelated reads retained their supplied SQL. The 49-row control is semantically identical to its unmodified baseline. The overflow falsifier returns IDs 51 through 1 instead of 51 through 2, and cumulative appends change from 0/0 to 1/1 with the same T+51 cursor. Its dedicated assessment raises an actual `AssertionError` naming those precise differences. Four other original-limit assessments pass. The overall characterization succeeds with exit 0; the expected assertion is retained as the falsifier result, not suppressed as an incidental execution error.

Restoration checks the original bound Reader identity, repeats the overflow observation, verifies complete row retention and checks unchanged source/instrument hashes and checkout cleanliness. The wrapper is an experimental discriminator; increasing a query limit is not selected as a repair or complete-delivery design.

## Upstream and alternate paths

The retained producer map identifies `internal_focus_loop` and `internal_daily_life`, whose integer-second timestamps are calculated before canonical Writer delegation. The current fixture deliberately seeds rows and does not run either producer or estimate its live traffic. Ordinary messages share the same global newest-50 query.

Source inspection found one production caller of this endpoint, `refreshChatRecent`. Its state contains no explicit replay queue, acknowledgement or message-ID deduplication. The direct `sendChat` path fills the placeholder for its own POST response; it does not retrieve an omitted internal transcript row. When enabled by the admin/chat-memory gate, next-turn `_recent_dialogue` reads the current Flask `chat_session_id`; daemon sessions are separate. The page template starts with an empty chat log, and the read-aloud helper reads already-present DOM text.

Other consumers can still read stored internal content. Session-consistency diagnostics read NEX messages; conversation-memory code can query a named session; the behavioural self-model and other metrics inspect bounded message sets. These are not evidence that an omitted row was replayed into the chat log. Focus-loop cooldown reads stored timestamps rather than a browser append acknowledgement. No alternate automatic chat-log recovery path was located in the inspected source, and no approved complete-delivery, pagination, recovery or exactly-once display contract was located in the inspected feature/tests/documentation evidence. External clients and actual host activity remain unknown.

## Instrument integrity, reproduction and limits

| Artifact under `research/experiments/` | SHA-256 |
|---|---|
| `exp_chat_recent_limit50_2026_11_30.py` | `ffcb685553ae763a4ef5ba4619ae9f34c1368439497242a4836204c43d0a8323` |
| `exp_chat_recent_limit50_source_2026_11_30.cjs` | `e0b842a3f1a7868023f09c576c47e11909dbb22a7b4f7b1d67873e53e8cc02f4` |
| `exp_chat_recent_limit50_2026_11_30.results.json` | `4d76857c533f7cb31be0344fad794eb41f7d1c6e47699346f312dca6447600c5` |
| `exp_chat_recent_limit50_output_guards_2026_11_30.results.json` | `f592e863530f2cc196fd0e1013cb598dd122e39007d75f0af9fc378c474c9e98` |

Author, independent reviewer and root executions pass and produce byte-identical complete JSON: `4d76857c533f7cb31be0344fad794eb41f7d1c6e47699346f312dca6447600c5`. The companion Node instrument is byte-identical to the prior published two-poll observer. Source/instrument pins match before and after, all AppStates close successfully and all runtime checkouts remain clean. The exact original expectation is assessed only after every observation and cleanup completes.

Independent command-line controls refuse a new runtime-contained output, an existing sentinel output and a dangling output symlink before evidence-directory creation. Existing bytes, the symlink and its missing target are preserved. Final receipt creation uses exclusive mode. The current-instrument hash check covers this Python/Node pair; publication separately checks that all predecessor research artifacts remain byte-identical.

The Node instrument executes pinned excerpts of `apiFetch`, `esc`, `appendChat` and the polling/interval-registration block. Its element-property model is not a native DOM, layout engine or full frontend. Python's Flask test client is not an external HTTP transport. No native browser, browser timer timing, live producer rate, real-model effect or network-isolation result is claimed. The ten controlled GETs characterize this source/fixture arrangement, not an operational delivery frequency.

Keep the Python and Node scripts adjacent and use the project test environment plus Node. Choose a clean isolated exact-505 checkout and new evidence/output paths:

```bash
python research/experiments/exp_chat_recent_limit50_2026_11_30.py \
  --code /tmp/nex-limit50-505 --workdir /tmp/nex-limit50-evidence \
  --output /tmp/nex-limit50.results.json
```

## Concurrent work and continuation

The parallel `458dac99` publication is preserved. It studies the initial 60-second cutoff with extracted SQL, Node SQLite and a virtual clock, explicitly without Flask/canonical storage. Root independently reran it on Node v24.22.3 / SQLite 3.54.1: all source/model/case values agree with the retained Node v22.16.0 / SQLite 3.49.1 receipt; only the two runtime-version fields differ. Its new independent receipt is retained as `research/experiments/chat_initial_window_2026_11_30/independent_root.results.json` (SHA-256 `e61589f3540411169f60e4eb7d205514162882bcef59a54a7e170cd2a4731ec7`). The original remains byte-identical. Agreement does not upgrade that model to an actual application or browser execution.

The separate overlap study is in progress: one stored internal row, a serialized two-callback control, and controlled release orders after two overlapping source-generated requests. It asks whether two valid payloads containing the same row can create two elements. It does not repeat the cap or initialization questions; its execution and independent review are recorded separately.

Publication parent `458dac99` passed workflow [46396739108](https://github.com/kron777/Nex_v5.0/actions/runs/46396739108), job `141772560217`, on actual synthetic merge `3804dee1899616d5fccf89cb8e39d0d6659a2c0d` into documentation base `a5648e35ba71a949259a50a898845f66ec834431`: 3,079 passed, 7 skipped, 5 xfailed, 86 subtests in 204.40 seconds; zero intentional deselections. Sandbox, baseline and mind-map checks passed; map counts 30/0/12/2 and existing doctrine/P13 warnings remain. This is the parent's receipt; it does not cover this unpublished continuation or execute these standalone CLI fixtures.

No production behavior, prompt, schema, activation, frozen authority, merge or deployment changes follow. NEX remains incomplete; Gate 0 is pending. Standalone research executions remain separate from full-suite CI, whose exact publication-head receipt is recorded on the draft PR after completion.
