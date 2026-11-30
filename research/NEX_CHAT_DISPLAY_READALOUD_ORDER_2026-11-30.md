# NEX chat display and read-aloud ordering boundary

Date: 30 November 2026
Repository source snapshot: main at the inspected current tree; docs update branch based on #506.
Status: Phase 0 source investigation; no runtime changes.

## Question

When multiple chat submissions are in flight, does the browser's "latest reply" read-aloud action select the latest completed reply, the last submitted turn, or simply the last reply placeholder in the transcript?

## Source trace

In `gui/static/app.js`:

- `sendChat()` appends the user message and a new empty NEX reply placeholder before issuing `fetch("/api/chat")`.
- There is no in-flight guard around the send action in this function. The send button and Enter handler can invoke another request while an earlier request is pending.
- Each fetch handles its own response and streams the returned `d.text` into the placeholder created by that invocation. A later request therefore receives a later DOM position even if its response completes first.
- `latestNexText()` selects the final element in DOM order matching `#chat-log .chat-msg.nex-msg .text`; it does not check whether that element has completed, nor compare response-completion times.
- The read-aloud button calls `latestNexText()` and posts that exact string to `/api/speech/say`. An empty final placeholder produces the visible "No reply to read yet" path.

In `gui/server.py`:

- Each request stores its user row before composition.
- Each completed request stores its NEX row after reply sanitation. Concurrent response completion can therefore differ from request insertion order.
- The route returns the same sanitized text that it stores; this is separate from the browser's DOM placement policy.

## Bounded candidate interaction

For A submitted first and B submitted second:

1. The DOM order is A-placeholder, then B-placeholder.
2. If A completes while B is still pending, `latestNexText()` reads B's empty placeholder and the read-aloud action reports no reply, although A has completed.
3. If B completes before A, then A completes later, both placeholders receive text but `latestNexText()` still selects B because B is last in DOM order. It does not select the most recently completed response.

This is a source-derived interaction, not a confirmed defect. The intended meaning of "latest reply" is not located: it could mean latest submitted turn/transcript position or latest completed response. Concurrent transcript ordering, persisted message ordering and read-aloud selection are distinct contracts.

## Characterization plan

Use a browser-level deterministic harness with two independently controlled `/api/chat` response promises:

- Case 1: A starts, B starts, A resolves while B remains pending; record DOM order, latestNexText(), read-aloud error state and whether /api/speech/say is called.
- Case 2: A starts, B starts, B resolves, then A resolves; record DOM order, both streamed texts and the exact text posted to /api/speech/say.
- Sequential control: one request completes before the next is submitted.
- Also compare persisted NEX row order with browser transcript order under the same forced completion schedule.

The current tracked repository tree has no obvious Playwright, Selenium, Puppeteer, jsdom or browser-test package/configuration path. This is only a tree search observation; available external/local harnesses and CI capabilities remain to be checked. Do not replace this with a Python test that merely reimplements the JavaScript selector and then claim browser verification.

## Evidence and boundaries

Evidence level: source-inspected candidate only. The server-side concurrent-history characterization in PR #509 does not cover browser DOM ordering or the read-aloud request. No browser E2E reproduction, live-host observation, user impact frequency or intended "latest" contract is established.

No runtime/UI code, test, schema, prompt, flag, threshold, authority, frozen specification or host state changed. No defect classification or verified-defect backlog entry. Phase 0 / Gate 0 only; Gate 0 remains pending.

Mind Aspects remain interpretive cognition; the Tibetan mind map remains descriptive and cannot gate, score, block or veto operations.


## Follow-through — offline Node source observer (30 November 2026)

### What ran

`chat_ui_order_probe_2026_11_30.cjs` runs the **verbatim** `esc()` helper and full chat/read-aloud section from the inspected `gui/static/app.js` in Node's VM. The original `sendChat`, `streamIntoDiv`, `latestNexText`, `initSpeakButton`, click/Enter handlers, and speech-request callback execute unchanged. The fixture extracts the chat-pane and membrane markup from the inspected template.

The runtime provides a deliberately small DOM model, a deterministic timer queue and controlled fetch promises. It does not reimplement the production functions. Every fetch call from the executed source uses the harness's mocked transport; there is no live NEX host, Flask server, database, model or audio output. The observer does not monitor operating-system network activity, and its report declares `transport: "mocked_fetch"` and `network_monitoring: false` rather than claiming a measured zero-network count.

**This is source control-flow characterization under an explicit DOM model. It is not browser verification, complete application execution, rendering QA, live-host evidence or an approved concurrency contract.**

### Reproduction

Requires Node only; no installed package is imported.

```sh
node /path/to/docs-checkout/tests/experiments/chat_ui_order_probe_2026_11_30.cjs /path/to/Nex_v5.0 > observer_result.json
```

The checkout must contain the pinned files below. The observer rejects changed bytes before executing any excerpt. It reads but does not modify the checkout. Output goes to stdout.

| Source | SHA-256 |
|---|---|
| `gui/static/app.js` | `8a48962842b85d3d4cac4d0c133bd00059436c3925257d489f8300d4cab21768` |
| `gui/templates/index.html` | `d5860e0fc9f6d05ef8244f34de37bb1468e210acec8fac7436c525f3bd9bf8d3` |

Inspected repository snapshot: `b0b1171dce7757daa20ce1f417de2530b789b6cc`. A different checkout with identical source files is accepted; the script checks these source bytes, not the checkout HEAD.

The executed excerpts are `app.js` lines 44–53 (helper) and 557–725 (chat subsystem), with SHA-256 values `6ea74c9324860ac2ef76c79e9b0664c1a48498dd3969cc621359de6f9fbe9f3e` and `ce9df43041803312fc84a973e6abbf3e2a591d023547dc19b536ce02c0320f5f` respectively. The fixture markup digest is `83944e37b1ad682a8e0cefd12bf2d9e83daf3f2562aab8e9700768ad4627d9a7`.

### Results

Three controlled schedules passed under Node `v24.22.3`:

| Schedule | Observed source behavior in the fixture |
|---|---|
| Submit A then B; resolve B then A | The transcript stays A-user, A-reply, B-user, B-reply. A's `RESULT: 554` receives `[python_exec]`; B's `RESULT: 555` receives no tool badge. After both finish, `latestNexText()` and the speech POST select B, although A finished later. |
| Submit A then B; resolve A while B remains empty | A's completed answer and badge are present. The final B placeholder is empty, `latestNexText()` returns an empty string, the read-aloud handler sends no speech POST and sets `No reply to read yet`. After B completes, the speech POST contains B. |
| Complete A before submitting B | The read-aloud POST first contains A and later B. Each answer retains the badge from its own controlled response. |

The supplied response bodies are fixtures. This observer does not independently reproduce tool arithmetic, server reply replacement, persistence order or request lineage. Those are separate server-side tests. A badge on `554` demonstrates frontend field rendering only; it does not define the badge as an accuracy promise.

The timer model runs the original 14 ms streaming callbacks to completion; it does not replace `streamIntoDiv`. Speech status and response bodies are controlled. DOM selectors, markup parsing, text content, listener dispatch and class changes are implemented by the fixture, so the result cannot certify native DOM, event ordering, accessibility or layout semantics. The DOM model supports only the subset exercised here and rejects unsupported selectors.

### Why browser verification remains open

No repository Playwright/Selenium/Puppeteer/jsdom configuration or browser test files were found by the bounded filename search. Runtime Playwright `1.62.1` is installed, but all three advertised bundled browser executables are missing. `/usr/bin/chromium` exists only as a launcher and fails because `/usr/lib/chromium/chromium` is absent. No alternative executable browser engine was found under `/opt`, `/usr/lib`, `/usr/local/lib` or the runtime cache. `jsdom` and `happy-dom` were unavailable. No package/browser was downloaded, no remote browser was opened and no signed-in session was used.

The next stronger evidence is the same schedules executed in a real isolated browser using the unchanged app script, actual DOM and blocked external traffic. Until then retain `browser_verified: false` and `full_app_executed: false`. No production source or interpretation of “latest” is changed by this artifact.

### Retained evidence and verification scope

The observer is retained at `tests/experiments/chat_ui_order_probe_2026_11_30.cjs`, SHA-256 `debacb588c0792ada32652b217a2625f91465b9a0f79684cd162bb8814c34578`. Its recorded JSON is `tests/experiments/chat_ui_order_probe_2026_11_30.results.json`, SHA-256 `b6b86ad335985fce64f462ee993f738d5a0a5c19c328589866d1235a0b9555c5`. Independent review reproduced all three schedules and verified that the two inspected source-file bytes equal main `b0b1171d` as well as the hardcoded hashes. A follow-up metadata correction replaced a hardcoded network-call count with explicit mocked-transport/no-monitoring fields; all three schedules passed again.

This standalone Node observer is not collected by the Python suite and is not a new runtime dependency. CI success for the containing documentation branch does not mean CI executed this observer. See INDEX §175 and manual Supplement 98. The server route/calculation/history proof remains separately recorded in `research/NEX_CONCURRENT_TOOL_REPLY_HISTORY_TRACE_2026-11-30.md`.
