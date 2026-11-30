# Concurrent tool-answer replacement and the next history consumer

**Date:** 30 November 2026  
**Production source:** main `b0b1171dce7757daa20ce1f417de2530b789b6cc`  
**Test revision:** `2bd4ac3c9fdb956cc3f608cfc677caa338316c6b`, following #509 head `a64ca25ac715471d285eb828f4b7dfa43d05b2b1`  
**Scope:** Phase 0 controlled route characterization; no runtime change or live-host observation.

## Question and result

Can a later overlapping reply change the delivered answer to an already successful calculation, and does the changed answer subsequently enter another chat request?

The real `python_exec` operation evaluates `print(15 * 37)` to `555`. A deterministic model first replies `RESULT: 555`. While request A is paused in that model callback, request B completes and commits its answer. When B is in the same session and its answer matches A's first answer, the real post-model anti-repeat reader sees B's committed answer and accepts the fixture's fresh retry `RESULT: 554`. A returns and stores the changed answer with `tool_used="python_exec"`.

A later request C, using the same session, receives the stored `RESULT: 554` through the real conversation-history path. Its actual model payload contains the transcript, but not A's original tool-result receipt block. C does not execute another tool. C's output is fixed to `Acknowledged.` in every case: this experiment proves transport of the stored statement into a later model request, not that a real model adopts it or produces a further incorrect answer.

The history framing calls this an authoritative record of what was said. That is a transcript claim, not a mathematical-validity claim. The finding does not by itself establish that replaying the transcript violates its intended contract.

## Source path

Source links are pinned to the inspected production commit:

| Boundary | Source | Observation |
|---|---|---|
| Human request to tool | [ToolCaller](https://github.com/kron777/Nex_v5.0/blob/b0b1171dce7757daa20ce1f417de2530b789b6cc/theory_x/stage_capability/tool_caller.py), [ToolRegistry](https://github.com/kron777/Nex_v5.0/blob/b0b1171dce7757daa20ce1f417de2530b789b6cc/theory_x/stage_capability/tools.py) | The calculation sentence selects the bounded interpreter; the test spies through the real execution rather than replacing the result. |
| Late anti-repeat read | [gui/server.py](https://github.com/kron777/Nex_v5.0/blob/b0b1171dce7757daa20ce1f417de2530b789b6cc/gui/server.py), `api_chat` | After the initial model reply, the route reads the last three NEX `content` values for the session, ordered by message ID. It does not apply the current user row as a cutoff. |
| Retry and persistence | Same route | A fresh retry can replace the initial answer. The final sanitized text is written to `messages`; successful `ToolResult` determines `tool_used`, independently of numeric agreement. |
| Subsequent history read | Same file, `_recent_dialogue` | Selects only `role, content`; renders recent rows as `Jon:` and `You:` text. It does not select `id` or `tool_used`. |
| Actual next model request | Same file, `_convo_block` and `chat_prompt_ready`; [voice/llm.py](https://github.com/kron777/Nex_v5.0/blob/b0b1171dce7757daa20ce1f417de2530b789b6cc/voice/llm.py) | History is an ordinary faculty-text block within the user-role prompt. The captured payload contains system/user messages, with no separate tool-role receipt. |
| Trace boundary | [influence_trace.py](https://github.com/kron777/Nex_v5.0/blob/b0b1171dce7757daa20ce1f417de2530b789b6cc/influence_trace.py) and the route | Each request has its own trace, input/output hashes and committed message IDs. Aggregate prompt tracing exists; the inspected retry/history paths do not supply the influencing previous request as a parent. |

## Four discriminating cases

The retained test is `tests/test_chat_concurrent_tool_fidelity_characterization.py` on the test revision above. A and B use separate Flask test clients, real temporary SQLite Readers/Writers, a real ToolCaller/ToolRegistry and a controlled VoiceClient transport. Explicit events and committed-row assertions establish ordering; no scheduling sleep is used.

| Case | B while A is paused | A returned/stored answer | C memory | C's captured history |
|---|---|---|---|---|
| `same_session_matching` | Same session, `RESULT: 555` | `RESULT: 554` | On | A question, B question, B's `555`, then A's `554` |
| `different_session_matching` | Different session, `RESULT: 555` | `RESULT: 555` | On | A question and A's `555`; no B question |
| `same_session_nonmatching` | Same session, unrelated river answer | `RESULT: 555` | On | A question, B question/answer, then A's `555` |
| `followup_memory_disabled` | Same session, `RESULT: 555` | `RESULT: 554` | Off only before C | No conversation-history block; the incorrect A row still exists |

The positive case legitimately contains both `555` and `554` in C's transcript because B said `555`. The test does not use absence of the numeral `555` as a provenance check. It specifically checks absence of `Tool used: python_exec\nResult: 555` from every C model message, alongside the captured real tool execution, unchanged stored A row and exact transcript order.

The controlled operation runs exactly once across A/B/C. History containing A's earlier calculation sentence does not itself trigger a tool in C in this fixture; ToolCaller receives C's current prompt separately.

## What the trace proves

The A/B portion checks distinct request trace IDs, persisted JSONL equality, actual input/output digests, committed user and assistant row IDs, and valid local parent order. The accepted retry is A's sanitizer parent when replacement occurs; the original reply is that parent in the different-session and nonmatching controls.

The current retry metadata contains exactly `reply` and `selected_as_final`. The test now checks that shape, so adding B's actual committed row ID to this record is detected. This is a characterization of the current missing field, not a requirement forbidding future attribution. A's trace has no B event-parent edge.

C's prompt digest and UTF-8 length match its actual captured model prompt. C's output records its actual committed assistant row, and its JSONL records append after the completed A/B records. No A/B event is a parent in C's inspected trace. These are specific parent/metadata observations, not a claim that every conceivable representation of provenance has been exhaustively excluded.

The faculty-selection trace can name `convo` even when its text is empty. A selected faculty label alone therefore cannot establish that history was transported. The model payload and memory-off control supply that evidence.

## Validation and falsifiers

The standalone four-case module passed. A focused run of the four concurrency modules plus the existing chat-memory suite passed **16 tests**:

```sh
PYTHONPATH=. python -m pytest -q \
  tests/test_affect_state_concurrency_characterization.py \
  tests/test_chat_memory_concurrent_turn_characterization.py \
  tests/test_chat_antirepeat_concurrency_characterization.py \
  tests/test_chat_concurrent_tool_fidelity_characterization.py \
  tests/test_chat_memory.py
```

The extended test file SHA-256 is `f68e0be7878d75993b438a54199ed354b15fc3224122c1416677256d485823a5`. Independent source/test review found no blocking issue and reproduced all four cases. Three temporary in-memory mutations then discriminated the new boundaries:

| Mutation | Expected and observed result |
|---|---|
| Suppress `_recent_dialogue` only for C | 3 failed, 1 passed; each memory-enabled case fails exact history equality, while the memory-disabled control passes. |
| Add B's actual committed assistant ID to A's retry metadata | 2 failed, 2 passed; only cases with an accepted retry fail the metadata-shape assertion. |
| Force chat memory active only for C | 1 failed, 3 passed; only the memory-disabled control fails history equality. |

The metadata mutation previously survived the original two-case module because it inspected only parent IDs. Tightening the claim and assertion closes that evidence gap. The independent mutation run recorded zero attempted IPv4/IPv6 socket connections across its baseline plus three mutations, and no live-data guard failures. Test, route and trace source hashes were unchanged by the temporary mutations. This is narrower than a general claim of network isolation for every process on the machine.

The reviewed local commit `0c1ac4267f01699ce2c066291c81702e7a74ab3b` and published commit `2bd4ac3c9fdb956cc3f608cfc677caa338316c6b` have the identical Git tree `8df31f4fa907887b39709620e0a8e2db90c2d173`. Publication used the authenticated GitHub connector; only commit metadata differs. Workflow [46360586092](https://github.com/kron777/Nex_v5.0/actions/runs/46360586092), job `141654611733`, passed **3,091 tests, 7 skipped, 5 xfailed, 86 subtests**. The actual checkout was synthetic merge `cbb21fa35cb76bbab7a2023ee53831fc07e4c159` of `2bd4ac3c9fdb956cc3f608cfc677caa338316c6b` into main `b0b1171dce7757daa20ce1f417de2530b789b6cc`; sandbox, baseline and mind-map checks passed with zero intentional deselections and the existing doctrine/P13 warnings. Earlier workflow receipts below remain tied to their exact tested revisions.

## Historical intent and unresolved contract

The [chat-memory origin commit `e464978de49f49ca6f995ac10710932e46d1a3b2`](https://github.com/kron777/Nex_v5.0/commit/e464978de49f49ca6f995ac10710932e46d1a3b2) describes continuity across recent turns and one anti-repeat retry after composition. Its original code already excluded the current question by newest-row/text matching and queried recent assistant replies after generation. This explains the current design's sequential assumptions; it does not establish an approved concurrent-arrival snapshot, turn-pairing or completion-order policy.

The [tool integration origin commit `a91372f476c2ea3114709486d74e19a8d36fa82f`](https://github.com/kron777/Nex_v5.0/commit/a91372f476c2ea3114709486d74e19a8d36fa82f), current `ARCHITECTURE.md`, and `gui/static/app.js` describe the badge as a record that a tool was used. The source assigns it on successful ToolResult. This is evidence for execution/use attribution, not a promise that the final answer was verified. Commit messages and architecture prose are historical/source evidence, not Founder Sign-Off or Frozen V2.1 authority.

Still unresolved: the intended concurrent-turn boundary; what to do when a user-message ID is unavailable; whether and how tool results should accompany historical replies; and the approved contract for answer fidelity. No ordering cutoff, lock, verifier, schema, badge change or new trace field is selected here. A separate A-finishes-before-B scheduling control has not been added. No frequency, deployed occurrence, real-model adoption, external effect, or Gate 0 acceptance is established.

## Exact CI receipts

- #509 predecessor `0d7640f7aff7dceeddd98f2ab30c22afb29f7ddf`: [workflow 46357074801](https://github.com/kron777/Nex_v5.0/actions/runs/46357074801), job `141643548702`, **3,087 passed, 7 skipped, 5 xfailed, 86 subtests**. Actual checkout: synthetic merge `96c50c05ca07d4369e32297b5b0e67c10a18b627` against main `b0b1171d`.
- Original composed head `a64ca25ac715471d285eb828f4b7dfa43d05b2b1`: [workflow 46359379696](https://github.com/kron777/Nex_v5.0/actions/runs/46359379696), job `141650843726`, **3,089 passed, 7 skipped, 5 xfailed, 86 subtests**. Actual checkout: synthetic merge `98d425d123e05494af14b0306985be02c4197422` against main `b0b1171d`. This covers the original two-case composed module, not the subsequent four-case extension.
- #506 documentation/retained-observer head `84c67fec14645f218aae832045aee5302c13b6e8`: [workflow 46358234775](https://github.com/kron777/Nex_v5.0/actions/runs/46358234775), job `141647236478`, **3,079 passed, 7 skipped, 5 xfailed, 86 subtests**. Actual checkout: synthetic merge `e343cfc9f343da091e1ba986ecb5e6ed2c619762` against documentation base `a5648e35ba71a949259a50a898845f66ec834431`. This supersedes the earlier pending documentation-CI note; the suite did not run the manually invoked Fountain observer modes.

The completed jobs above passed the disposable sandbox probe and baseline with zero intentional deselections. The passing mind-map check retained the existing missing-doctrine/P13 warnings. All inspected PRs remain draft/unmerged. The Fountain telemetry finding remains separate from this active reply/history path.

## Documentation integration checkpoint

#506 head `04940bca41b309cb765a75781e97f2e0e7bfc75c` separately passed workflow [46359858414](https://github.com/kron777/Nex_v5.0/actions/runs/46359858414), job `141652345647`: **3,079 passed, 7 skipped, 5 xfailed, 86 subtests**. Actual checkout: synthetic merge `aacf7d57ba19458e41f66163c0c9bd8970c2d750` against documentation base `a5648e35ba71a949259a50a898845f66ec834431`. This additive continuation is based on that head, preserving its restored files and the separate §174/Supplement 97 communication-verification work. No files are deleted. Its manually invoked probe/mutation modes remain distinct from full-suite CI.

## Development lesson and continuation

Follow a value across generation, candidate replacement, final storage and the next reader. At each boundary, distinguish the text being carried from the receipt or identity proving where it came from. Check actual model messages rather than inferring transport from a faculty label, successful tool badge or passing helper test.

The subsequent consumer study covers the unchanged `sendChat()` response-placeholder and tool-badge code plus `latestNexText()`/read-aloud selection under controlled completion order in the explicitly limited source model below. Preserve the distinction between use attribution, transcript history and verified operation outcomes. Any proposed behavioral remedy still requires the applicable authority and Gate 0 boundary. The canonical inbound Sentence Code contract remains a separate locator task; these tests do not create it or change its progress status.


A bounded frontend source observer subsequently completed three schedules; see `research/NEX_CHAT_DISPLAY_READALOUD_ORDER_2026-11-30.md`. It executes the unchanged selected chat/read-aloud code in a minimal Node DOM/timer model. Its supplied response bodies are not integrated with this Python route fixture. Native-browser verification and audio delivery remain open.

## Follow-through — both requests overlap, then completion order is reversed (30 November 2026)

This supersedes the earlier statement that an A-finishes-before-B scheduling control had not been added. The four-case results and CI receipts above remain historical evidence for their named revisions; they do not validate the new revision retroactively.

**Test revision:** `dc5a08251acd6d8ed33f6e29a6552f1c00b4bcbd`

**Test file SHA-256:** `7eb81e79e40a431ad4d78a7b32f0bf4e7c5933af3d9710ac72c63df7e2bfafee`

**CI receipt:** Workflow [46366306775](https://github.com/kron777/Nex_v5.0/actions/runs/46366306775), job `141672705374`, passed **3,092 tests, 7 skipped, 5 xfailed, 86 subtests** (256.62 seconds). Actual checkout: synthetic merge `4ee8eaf2e3c884b5c48afcc852b92d3c3f308ddc` of `dc5a08251acd6d8ed33f6e29a6552f1c00b4bcbd` into main `b0b1171dce7757daa20ce1f417de2530b789b6cc`; sandbox, baseline and mind-map passed with zero intentional deselections and unchanged doctrine/P13 warnings.

The extended module passes **five local cases**. It retains the four earlier cases and adds `a_finishes_before_b`. Every case now starts A and B on separate request threads and holds both initial model calls behind explicit entry/release events. Before either request is released, the test asserts that both user rows are committed and neither assistant row exists. It then releases only the chosen first request, joins that request, asserts its committed answer, and verifies that the second request remains in flight. This changes completion order while preserving overlapping requests and already-assembled initial prompts; it is not a sequential-submission substitute.

| Same-session matching schedule | A's returned/stored answer | Later anti-repeat decision | C's captured history |
|---|---|---|---|
| B finishes before A | `RESULT: 554`, with `tool_used="python_exec"` | B finishes before A has an assistant row; A later sees B's `555` and accepts its own `554` retry. | A question, B question, then B's `555` and A's `554`. |
| A finishes before B | `RESULT: 555`, with `tool_used="python_exec"` | B sees A's committed `555`, requests a retry, receives the fixture's repeated `555` again, and rejects that retry. | A question, B question, then two `You: RESULT: 555` lines. The committed row identities establish A's row before B's row; the identical rendered reply strings do not themselves encode that association. |

The reverse-completion control also asserts that B's initial model prompt did not contain `RESULT: 555`. A's answer therefore reaches B's repeat decision through the later database read, not through B's already-assembled initial model prompt. B's trace marks its retry `selected_as_final=False` and keeps the sanitizer parent on B's original candidate. The original and rejected retry have the same reply text in this fixture, so the event-identity assertion distinguishes candidate selection even when their text hashes are equal.

Independent validation reproduced **five isolated cases** and **17 focused tests** across the concurrency/history modules and existing chat-memory suite. A temporary in-memory mutation assigned B's sanitizer to its rejected retry while leaving the response text and `selected_as_final=False` unchanged. The mutation produced **one failure and four passes**, with only `a_finishes_before_b` failing its original-candidate parent assertion. This directly checks the new lineage distinction; equal response text alone would not detect it. The socket-connect guard recorded zero attempted IPv4/IPv6 connections across the five-case baseline and five mutation executions, and the production/test source hashes were unchanged by the mutation. This is bounded test-process instrumentation, not a system-wide network-isolation claim. These local receipts do not substitute for the new revision's own full CI.

The narrow causal result is that the tested post-model reader can affect whichever overlapping request completes second: changing the completion schedule changes which committed reply is available to that reader. In this fixture, A's retry supplies fresh but inconsistent numeric text and is accepted; B's retry supplies the same repetitive text and is rejected. This does not establish that reversing completion always preserves correctness, that a real model would emit either retry, or that the current ordering is the intended product contract. The different-session, nonmatching-answer and C-memory-disabled controls remain separately asserted.

The real arithmetic tool still runs exactly once and returns `555`. C's response remains fixed to `Acknowledged.`; its captured prompt establishes historical-text transport, not further model adoption or verification. The test continues to check committed message identities, output digests, JSONL records and request-local parent chains. The inspected traces have no cross-request parent edge for the later repeat/history reads. No production source, schema, prompt, flag, retry rule, trace field, approval authority or Gate 0 state changes.

### Native-browser continuation remains blocked

A subsequent cloud-browser attempt to reach a local test URL returned `ERR_CONNECTION_REFUSED`. Inspection of the resulting error page was then denied by the browser policy gate. Browser work stopped at that boundary: no alternate surface, relay, native-browser or CDP workaround was attempted. No native fixture was created or executed. At that access attempt, the retained Node observer still had three schedules and the preceding hashes. The later five-case extension is recorded in the display/read-aloud note; it remains source-model evidence with `browser_verified=false`, not validation of actual browser rendering, read-aloud dispatch or audio delivery. See the corresponding follow-through in `research/NEX_CHAT_DISPLAY_READALOUD_ORDER_2026-11-30.md`.
