# Phase 0 — M1 reflection input provenance collision (1 December 2026)

Exact runtime pin #505 997d8dac1a2272ba2a8219f2a966a1bda84abba8; parent #506 05a1afbbec278f47fd4f2fe9a014fc79b20b9448. Separate offline source-extract lane; no activation, production edits, chat wiring, scheduling, policy or Gate 0 decision. No numbered section reserved. Ledger ownership claim attempted but not confirmed by readback; private isolated fixture only, no other worktree touched. Refreshed PR ownership immediately before publishing additive research.

## A — learn from the older case

The shared continuity ledger's prior internal forecast fixture reports an empty window as score 1.0 with NULL actual content; learning left ID78 confidence at 0.35, while workspace selection and Fountain weighting could still react. Genuine observed score 0.75 had a different effect. Those earlier fixtures were not rerun. The previous M1 retention study used an empty surprise table. Predict that M1 loses the distinction between forecast wording and observed wording when the projected text matches, despite different raw source rows. A different actual string should change the request.

## B — trace

tools/metacog_digest.py blob e94f1eeddf3c82da3f1b74af21200a9f6883edf6, lines 67–153: collector selects surprise score strictly >0.8 in (start,end], regardless of flags. Text is actual_content or predicted_content or ""; truncated at 300 characters. Projection contains kind, ts, text, score, no observed-vs-predicted origin or row ID. Prompt prints minute timestamp and score to two decimals. Original run_once returns None when flag disabled or no peaks, otherwise creates the reflection request and writes one summary. Existing tests/test_metacog_digest.py blob b2a44e719e481410fb7e39d0e9b21e71d5d4b849 covers flag-off, no peaks, threshold/window, included text and repeat writes. It seeds predicted_content='' and does not discriminate matching forecast versus actual; read, not rerun. The module's explicit founder guardrail prohibits GUI METACONTEXT wiring or periodic invocation without separate approval.

## C — observed source-extract controls

Original selected five methods (3646 chars, FNV-1a 6c9d90c0 independently reread; local SHA256 7185cf377aab35d89805127e6590efae2c8419f82cef0ee2d4c66b5267b27738). Exact meta/summary DDL from substrate/schema/conversations.sql blob 73fb543bdeb014c1816eb5838896282759a6cb63; surprise DDL/indexes assembled from original migration strings substrate/init_db.py blob 494d0a86d2fc42053fd3005d6a6b4e19c376d262 lines455–469. Synthetic SQLite adapters and rows; controlled clock T=2000000000, local flag mapping, synthetic request class/register, capture-only fixed response. Not original producer, canonical owners, real VoiceClient, model or host. Ten cases twice, complete receipts 25273 bytes match SHA256 86cd2678044a421a1c598ad68ba86ffce301130db2a67ddf16576bdd17cbe153; Python3.13.5 SQLite3.46.1 UTC. Output refusal exit1, preserves receipt. Raw source rows unchanged.

| Case | Score | Predicted | Actual | Requests/summaries |
|---|---:|---|---|---|
| observed_same_marker | 1 | different prediction | marker | 1/1 |
| missing_actual | 1 | marker | NULL | 1/1 |
| empty_string_actual | 1 | marker | empty | 1/1 |
| observed_other | 1 | marker | different observation | 1/1 |
| both_missing | 1 | NULL | NULL | 1/1 |
| threshold_exact | .8 | marker | NULL | 0/0 |
| flag_off | 1 | marker | NULL | 0/0 |
| empty | — | — | — | 0/0 |
| window_start | 1 | marker | NULL | 0/0 |
| window_inside | 1 | marker | NULL | 1/1 |

First three complete captured request arguments, summary rows and return dicts equal; raw input rows differ. Fourth changes request text. Both missing still produces a request ending in a blank score-1 line. Disabled arm has no reads/writes. Exactly .8 and exactly six hours old excluded; one second inside included. Summary equality partly follows fixed reply, not observed model equality. No host frequency, independent reproduction or policy claim.

## D — revise

Count of peaks means selected stored rows, not verified observations. Same score and displayed text do not imply same evidence provenance. A plausible alternative intended behavior is reflecting on prediction failure/absence itself. Need governing intent and actual producer-to-request join before remedy. Reopen upon changed collector, canonical counterexample, observed origin in real request, or approved intended semantics. No actual reader of persisted summaries established beyond the tool.

## E — follow-through and owner wording

Next distinct check: actual original internal expectation verification to canonical M1 run_once and capture-only VoiceClient request, observed and empty window; reuse prior producer receipts where sufficient, preserve original clocks and identities. No live CLI or model, no scheduling/GUI changes. Canonical checkout/venv unavailable (named paths absent; Flask unavailable). First inspect prior producer fields and summary reader paths rather than commission duplicate fixture. Gate 0 pending.

Docs-owner wording: “At exact #505, manual-only M1 counts stored in-window surprise rows with score >0.8, not observed predictions. NULL/empty actual content falls back to predicted text; matching text produces identical captured request arguments, and both absent fields still contribute a blank peak. Isolated source-extract fixture with fixed reply, not canonical application, model uptake or authorized defect/remedy. M1 remains subject to no-live-wiring/no-timer guardrail.” Five shared docs unchanged pending existing owner patches; integration pending, §202 reservation preserved.

Complete local packet nex-m1-provenance-evidence-20261201.tar.xz (8712 bytes), SHA256 c29821de970a0742e25660ba82cff3b838ec7e220dfad47a7b5b55b7798a9f1b; contains full two receipts, probe, DDL, extract, output refusal and manifest. Delivered separately; not represented as a Git-hosted archive. Replay TZ=UTC python probe.py new.json; never overwrite original receipt. Selected source separately preserved here.

Previous exact head CI46559756866/job142343885413 completed on merge c073aadb8d637d0a74346fdc94dbeda58ded36cf into a5648e35ba71a949259a50a898845f66ec834431: 3079 passed,7 skipped,5 xfailed,86 subtests in261.42s, zero intentional deselections and baseline OK. Completed job log separately read; not evidence of the offline fixture.
