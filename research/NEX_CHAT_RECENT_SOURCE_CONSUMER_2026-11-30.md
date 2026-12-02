# Stored messages and the recent-message source consumer

**Date:** 30 November 2026. **Runtime:** unchanged #505 `997d8dac1a2272ba2a8219f2a966a1bda84abba8`. **Matching production-source snapshot:** main `b0b1171dce7757daa20ce1f417de2530b789b6cc`. **Documentation predecessor:** `39cccfd340d2f9c5c00155965a13e985dc2255dc`.

## Finding

The previous storage experiment established a delivered correct reply with an absent assistant row under a deliberately injected write failure, and a different next-turn history block. This continuation follows the actual recent-message GET endpoint and its JavaScript consumer.

Three controls pass. The real GET returns **2, 1 and 1 rows** for an ordinary successful store, an ordinary assistant-write failure, and an explicitly seeded internal message. The unchanged polling/append source, executed in a minimal Node model with those actual response bodies, appends **0, 0 and 1 elements** respectively.

The successful-store control is essential: this polling source excludes ordinary-session rows even when the assistant row exists. The failed INSERT changes the available GET data, but does not uniquely explain why this consumer appends no ordinary reply. No native-browser reload or session-restoration behavior is established.

## Retained artifacts

| Artifact | SHA-256 |
|---|---|
| `experiments/exp_chat_recent_consumer_2026_11_30.py` | `d869c27dde15abf7f0f894953d49f963a982370806343a44c23825f4f884f7e1` |
| `experiments/exp_chat_recent_consumer_source_2026_11_30.cjs` | `78609285040e69dffdf4c87fac5faee264b7829456b9cf684e61938f8e23a36f` |
| `experiments/exp_chat_recent_consumer_2026_11_30.results.json` | `09d8ea790d408d2e61e3563665b072cc469bfc2288f551426859cc1a815812ae` |

Independent execution and root reproduction both produced JSON byte-identical to the retained result. The receipt includes the actual GET bodies and their hashes, stored rows, source-generated fetch URLs, clock/cursor values, appended element properties and all claim boundaries. The original five-case Node observer and completed storage experiment remain byte-identical to `39cccfd`.

## Actual server fixtures

The two ordinary-session cases stop after A. They use the real `/api/chat` route, canonical temporary Readers/Writers, the real bounded arithmetic tool and a deterministic reply of `The result is 555.`. Both POST responses have HTTP 200, `voice_ok=true` and `tool_used=python_exec`. The control delegates the assistant INSERT; the failure case raises at its `Writer.write` entry before real-writer delegation.

The third case seeds one `internal_recent_consumer_control` assistant row through the real writer. It invokes no chat/model/tool path. This is an explicit fixture row, not an observation of a running internal producer.

Each case makes a real Flask-test-client `GET /api/chat/recent` and `GET /`. The complete server fixture therefore executes **2 chat POSTs, 3 recent-message GETs and 3 page GETs**, with **2 real tools and 2 model-stub callbacks**. Each case has separate temporary databases. No next-turn C request is repeated here.

The ordinary message timestamp is the fixture value **T = 1700000000**. The internal row uses **T + 5**. The modeled JavaScript clock is **T + 10**, so the source's one-minute lookback initializes its cursor at **T − 50 = 1699999950**. The actual GET URL and the source-generated fetch URL both use that exact `since` value. This avoids empty results caused merely by comparing an old fixture timestamp with the real current clock.

The real GET payload has the fields `id`, `session_id`, `role`, `content`, `register` and `timestamp`. It omits `tool_used`, assistant-store status and trace recovery fields. The fixture compares payload rows with the real database rows by ID; it does not assert an ordering contract for equal timestamps.

## Unchanged source in an explicit model

The Node companion executes pinned, unchanged excerpts of `apiFetch`, `esc`, `appendChat`, and the cursor/polling/interval-registration block. Its fetch stub supplies the actual Flask GET body unchanged. The Python-recorded body hash must equal the hash of the body consumed by the source's JSON path.

The element model records `createElement`, `className`, `innerHTML` and `appendChild`, and supplies the scroll properties used by the source. It does not parse the resulting HTML, calculate layout, run a native DOM, or execute the complete app. Python separately parses the actual server-produced page HTML and verifies one empty `chat-log` element in each GET response.

Each case registers one 15-second interval and then invokes exactly one recorded polling callback. No immediate poll occurs while those excerpts are initialized. The experiment checks the request URL/method, response consumption, created/appended elements, document lookups, initial/final cursor and unexpected harness operations.

The source catches polling exceptions silently. The internal positive control therefore matters: it exercises the original fetch/JSON, escaping and append paths. Empty ordinary outcomes alone would not demonstrate a working consumer. Cursor movement and explicit violation assertions also prevent an early silent failure from satisfying the ordinary controls.

## Observed controls

| Control | Stored/GET rows | Modeled appended elements | Final cursor |
|---|---|---:|---:|
| Ordinary successful store | User question and committed assistant answer | 0 | 1700000000 |
| Ordinary assistant-write failure | User question only | 0 | 1700000000 |
| Seeded internal positive row | One internal assistant message | 1 | 1700000005 |

The internal element has class `chat-msg nex-msg` and the expected content/metadata assignments, including `(unprompted: Analytical)`. Ordinary rows advance the cursor even though the source does not append them. All fresh server GET page responses contain an empty chat log; the Flask client's ordinary session ID remains the same across those GETs.

The source's admission condition is `session_id.startsWith("internal_")`. Its comments describe the ordinary rows as already rendered through the direct `sendChat` response. Source inspection found no ordinary-history replay in the inspected initialization/polling path. That is a bounded statement about the inspected application code and this source model; browser back/forward caches and native session restoration remain untested.

## Source identity and historical intent

| Production file | SHA-256 |
|---|---|
| `gui/server.py` | `9d899c531bc0e9860fce8dba1465fa0b4aed67d3702f591a41a0bc4141d8f735` |
| `gui/static/app.js` | `8a48962842b85d3d4cac4d0c133bd00059436c3925257d489f8300d4cab21768` |
| `gui/templates/index.html` | `d5860e0fc9f6d05ef8244f34de37bb1468e210acec8fac7436c525f3bd9bf8d3` |

The fixture checks these pins before and after, verifies that the same bytes occur at the named main snapshot, and requires the exact clean #505 checkout. Neither runtime source nor prior observers are edited.

The actual diff and message of [origin commit `b1e588fc45a4cf9253148590ecc8adb4974de7a1`](https://github.com/kron777/Nex_v5.0/commit/b1e588fc45a4cf9253148590ecc8adb4974de7a1), dated 16 May 2026, were read. It introduced this polling path to surface NEX-initiated messages. The strict timestamp query, newest-50 limit, one-minute initial cursor, all-row cursor advancement and internal-session filter were introduced together. This supports the feature's autonomous-message purpose; it does not establish an approved ordinary-history restore, complete-delivery, same-timestamp or pagination contract.

## Validation and exact predecessor CI

Independent review found no blocker and reran all three controls. The independent and root receipts are byte-identical. Runtime source hashes and checkout cleanliness remain unchanged. No native browser, real HTTP network transport, complete frontend app or audio runs. Python's guarded connection methods observed zero attempts during server fixtures. Node transport is mocked, with `network_monitoring=false`; no system-wide network audit is claimed.

The receipt explicitly preserves `browser_verified=false` and `full_app_executed=false`. Its Node-specific no-native-DOM/no-HTML-parser statement does not negate the separate Python parsing of server HTML. The failure fixture remains pre-delegation; it is not a SQLite/disk/ambiguous-commit reproduction.

Predecessor `39cccfd` passed workflow [46376697662](https://github.com/kron777/Nex_v5.0/actions/runs/46376697662), job `141705789232`: **3,079 passed, 7 skipped, 5 xfailed, 86 subtests** in **199.54 seconds**, with zero intentional deselections. Actual checkout was synthetic merge `4d9d7ea700dd20e48a3bfecaa68485907184443d` into documentation base `a5648e35ba71a949259a50a898845f66ec834431`. Sandbox, baseline and mind-map checks passed; the existing missing-doctrine/P13 warnings remain. That is the predecessor's CI receipt. This standalone Python/Node mode is not collected by ordinary Python CI.

## Reproduction and next bounded task

Keep the Python and Node files adjacent. Use the project's test Python environment, Node on PATH, a clean #505 worktree and a new evidence directory. The Git object store must also contain the named main snapshot for the source-equality check.

```bash
git worktree add --detach /tmp/nex-recent-505 997d8dac1a2272ba2a8219f2a966a1bda84abba8
python research/experiments/exp_chat_recent_consumer_2026_11_30.py \
  --code /tmp/nex-recent-505 --workdir /tmp/nex-recent-evidence \
  --output /tmp/nex-recent-consumer.results.json
```

The next task is a separate **two-poll late-arrival control**, currently a source-supported hypothesis. Poll an ordinary row at T, preserve the actual resulting source cursor, then commit an internal row after that poll at T. Compare a paired internal row at T + 1. Check the real database, actual next GET result and unchanged source consumer. The strict `timestamp > since` comparison predicts different retrieval despite both rows remaining stored. This prediction is not a measured result of the present one-poll experiment.

Equal-timestamp rows already present in a returned batch remain eligible for append; the question concerns a row absent from that batch. A separate newest-50 case can later use distinct timestamps to avoid relying on unspecified tie ordering. No cursor, pagination, persistence or recovery remedy is selected here. Phase 0 / Gate 0 and the recorded native-browser access limit remain unchanged.
