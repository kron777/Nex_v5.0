# Captured-body replay: second-insertion failure after a completed first insertion

30 November 2026. Phase 0 / Gate 0 pending. Parent documentation head `586abfa7c78e91c6f071cbef327e16825c893785`. Exact source from #505 `997d8dac1a2272ba2a8219f2a966a1bda84abba8`, app.js blob `d31f136b582b4166c77a66456aedf9b132f7096f`. Distinct narrower task; the queued actual canonical-storage/Flask display-failure upgrade remains open.

## Observed offline replay

The supplied workspace clone and venv locators are absent here; local Python cannot import Flask and a fresh Git clone/ref lookup cannot resolve github.com. GitHub connector reads/writes work. Rather than repeat §189 or invent new HTTP evidence, replay the two exact previously captured successful baseline HTTP 200 bodies from §190 (historical receipt blob `9f41483884a68bc723ce49dc5baced68237bf580`) through the four unchanged frontend excerpts. This asks whether an already completed first element survives a fault on the **second** element, and whether the third returned row is reached. A separate lexical fixture per case preserves the source cursor across two callbacks. It uses virtual T+60 initialization and T+75/T+90 manual dispatch. No source is changed; only the fetch and element adapters and virtual clock are modeled.

| Mode | First consumed IDs | First new modeled elements | Second consumed/new | Final modeled elements |
|---|---|---|---|---|
| Normal | 5,4,3 | 5,4,3 | none / none | 5,4,3 |
| One throw before second insertion | 5,4,3 | 5 | none / none | 5 |
| One throw on scrollTop after second insertion | 5,4,3 | 5,4 | none / none | 5,4 |

All cases generate the recorded URLs since=T and since=T+74, consume one captured body per callback, finish both callbacks and end at cursor T+74. Every first-callback insertion attempt sees T+74. In both fault cases row 5 has completed insertion and scroll before the declared row-4 fault; row 3 is not attempted. The second body is the actual historical empty response, not a fresh request or a synthesized later row. All five historical rows are retained in the input receipt; their current storage is not independently queried in this replay. No new GET, Writer/Reader operation, native browser, network transport or live host observation occurs.

## Source and input integrity

The source ranges 38–42, 44–52, 531–547 and 650–659 were checked verbatim against connector-fetched app.js, with exact source and historical receipt blob IDs checked. The pinned source includes strict cursor advancement before append, the internal-session predicate and silent outer catch. The §184/§189/§190 source maps identify focus_loop/daily_life producers, the shared global recent-reader query, separate history queries and the direct-send/visible-log speech consumer; this replay changes none of those paths. Captured body SHA-256 values were independently recalculated in local Python on literal copies of the connector-returned bodies (including trailing newlines): first e39605ac9f30a75576b37f5497e6e5e26cf5e8777becdaf1f4cfe608bee08e23; second 967f89089aeadc7e90a8ecac9d3c9aca28ee83f59003525afa418983f5afd4b3. The exact bodies, source URLs, recorded clocks and all historical rows are in the complete replay receipt.

Two complete executions of the lexical JavaScript fixture (six cases, twelve callbacks) in the available JS execution environment agree by exact JSON equality. Response availability, source JSON invocation, body consumption, cursor at insertion attempt, insertion, scroll and callback completion are recorded separately. Unexpected adapter failures are recorded and rejected outside the source catch. A separate same-assistant receipt checker passes the full receipt and refuses seven deliberately changed receipts (wrong captured body, unexpected failure, cursor rewind, extra append, missing consumption, wrong fault, false new-HTTP claim). This is a distinct checker, not a separate independent reviewer or independent runtime reproduction. The portable Node CLI with local source/receipt Git-blob and body SHA-256 checks is authored but not run against full pinned files in this environment. Both scripts read only supplied input files and emit to stdout; direct output to a new safe location outside source/evidence if storing. No time volatility was synthesized or suppressed: virtual clocks are replay inputs.

## Artifacts

- `research/experiments/exp_chat_captured_body_second_insertion_2026_11_30.cjs`: portable replay wrapper.
- `research/experiments/exp_chat_captured_body_second_insertion_2026_11_30.results.json`: full executed replay receipt.
- `research/experiments/exp_chat_captured_body_second_insertion_2026_11_30.review.json`: separate checker and negative-control receipt.
- `research/experiments/exp_chat_captured_body_second_insertion_2026_11_30.check.cjs`: portable receipt checker.

Parent CI independently re-read from run 46410814975, job 141820932995: actual tested synthetic merge 88f913561cd8df5b521f81abc69f9cb33f49d8bc into a5648e35ba71a949259a50a898845f66ec834431; 3,079 passed, 7 skipped, 5 xfailed, 86 subtests in 209.37 seconds; map 30/0/12/2. This is not CI for the new publication or execution of the standalone replay.

The actual three-control display-failure fixture (two initial rows and a new third row after completed callback one) is still queued, not replaced by this replay. Actual host/external clients UNKNOWN; complete-delivery/recovery/pagination/exactly-once contract remains NOT LOCATED in inspected evidence. No permanent-loss inference, production remedy, authority, policy, activation, merge or Gate 0 change.
