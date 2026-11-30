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

## Boun​ded candidate interaction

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
