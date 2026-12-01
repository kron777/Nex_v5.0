# Operator probe evidence completeness, freshness and recovery — 1 December 2026

Phase 0, Gate 0 pending. Source pin #505 `997d8dac1a2272ba2a8219f2a966a1bda84abba8`. Research only. No production, hardware, schema, prompts, flags, frozen authority, merge or deployment change. Existing Work G76/G83 and Web G67/G80 ownership preserved; no numbered section reserved.

## A–C: trace, connection, effect

The earlier IdentityLoop partial-persistence experiment (f6be60c9) predicts that a durable primary can coexist with missing secondary evidence, and a later retry need not repair the first event. The earlier §195 sample-age and retained-focus studies predict that a current response may omit source freshness. Three linked disposable checks varied one relevant condition while retaining original producers and receiving code. Full source pins, raw receipts and scope are in the separately attached archive.

### PROBE-CONTEXT-01 — response persistence vs evidence completeness

Original complete theory_x/probes/ProbeRunner and probe_db; original canonical Reader/Writer/error modules and probes DDL; selected original gui/server.py run/list route bodies (4678–4711, excerpt length 1394/FNV 14cb9fc1). Direct calls with request/jsonify/decorator/state substitutes, fixed transport response/context and fixture clock; no HTTP. Two runs, four cohorts, three checkpoints each (24 checkpoints, 16 run invocations, eight copied closed-store readbacks). SQLite triggers precisely refuse fourth context insertion or primary insertion. Transport error is synthetic.

| Condition | First status/probes/context rows | Restored retry status/probes/context rows |
|---|---|---|
| Healthy | 200/1/9 | 200/2/18 |
| Fourth context insertion refused | 500/1/3 | 200/2/12 |
| Primary insertion refused | 500/0/0 | 200/1/9 |
| Transport exception | 200/1/9 | 200/2/18 |

Context refusal leaves the first primary and three rows intact; retry creates a second primary with nine rows, does not repair the first. Full list bodies match healthy at both stages despite different context completeness. Primary refusal happens after transport invocation. Transport exception yields response mode error and error text, not transport success, despite handler 200. One central diagnostic per database refusal; no central diagnostic for caught transport exception. Raw receipt pair retains eight differing leaves (four timestamp leaves and four run-path messages); no unexplained differences in audited projection.

### PROBE-FEED-02 — source observation time through snapshot

Original context_snapshot blob cb0eca30fc744dc642765731b830de701f1f639d, sense.sql 2951385d4b1d5442805cccb8412827b125e78323, original runner, exact probe/sense DDL and canonical owners. Synthetic sense row, other beliefs/dynamic readers healthy-empty substitutes, controlled clock/transport, window 600 seconds (restored). Five first conditions all handler 200. Empty and exactly age 600 yield []; age 599 yields event_count 1 and latest_ts T-599. Targeted feed read refusal yields "[ERROR: fixture feed read refusal]"; restored same Reader at T+0.5 returns the prior event (earlier error context retained). Future +30s also included because query has lower time bound only. This is a stored-row timestamp test, not evidence of physical acquisition, invalid clocks on host, payload correctness, or a freshness requirement.

All nine returned context fields match persisted context per successful request; source rows unchanged; complete first list bodies identical across five conditions; central error ring empty. Two runs of six calls each, 20 copied closed-store readbacks. Complete 42,373-byte receipts identical SHA256 d393c78abb6f4ac5fd100e857fc4be079490723118fd0859d138d3f9470485f6.

### PROBE-UI-03 — actual callback projection

Reuse prior captured run/list bodies; original gui/templates/index.html:400–445 blob c8dfafefaa1cb66946c95bd88001108c56c07298, excerpt 2022 UTF16 units FNV 5563b83a; gui/static/app.js:44–52 escape helper blob d31f136b582b4166c77a66456aedf9b132f7096f, excerpt length474 FNV 7bd742bd. Node VM DOM/fetch model, no native browser/HTTP. Two nine-case replays (18 cases). All five feed conditions yield identical immediate modeled response/history/input/meta/requests. Explicit run failures display error, retain input and skip automatic list GET. Later explicit list refresh makes context-refusal history equal healthy; primary-refusal history empty. Caught transport error response follows success branch, clearing input and fetching history while rendering its error text. Raw UI receipt differences limited to upstream receipt digest; output projections match. Distinguish response rendering from knowledge of evidence quality.

## D–E: remedy and propagation

No behavior remedy approved or applied. Operator diagnostic guidance: response and history count cannot serve as evidence-completeness or sensor-freshness verdict. Full run context carries more information than list/rendering. The benefit demonstrated is research/verification, not a deployed improvement. Need governing intent before adding explicit completeness, age, skew, or recovery policy. Other consumers may have independent evidence readers; do not infer global absence.

Next question begun by source-only inspection: exact #505 tree f5b12c89608784b851fdaff9294eb542c06cf972 nontruncated, 15 paths containing probe. Targeted inspection of theory_x/probes/probe_db.py, probe_runner.py, theory_x/auto_probe/groove_breaker.py, tests/test_probe_snapshot.py, gui/server.py found the INSERT and run/list/library/tag endpoints, no separate by-ID context reader in these inspected paths. This is not exhaustive source absence. Locate existing authorized reader of probe_context by ID (and whether missing keys/latest timestamp are exposed); if found vary one stored key/read outcome with prior fixture receipts as controls. If none located broaden source inspection, do not invent a reader or modify runtime. Reopen on actual alternate consumer, changed source, full app evidence, or governing freshness/completeness contract.

## Three-tool verification status

Native RDO objective and Recursive Extrapolator remain OPEN: checkout/venv not present and network checkout unavailable. Source inspected, local objective draft and criterion predictions preserved, not a native RDO cycle or criterion link. Actual verified original Watcher ConnectionLedger and Evidence modules exercised with disposable ledger; records TEST_PASSED for primary-to-list and feed-to-full-context, TEST_FAILED for claims list proves completeness or operator rendering distinguishes context. These are characterized fixture observations, not new host observations. Initial copied ledger hash mismatch caught before execution; corrected exact blob and failed copy retained. No independent reproduction: repeats are same environment. No actual model, sensors, HTTP, native browser, full application boot, host data or production actuation. All source/test/live distinctions retained.

## Evidence and manual-owner handoff

Separate evidence attachment `nex-probe-operator-evidence-20261201.tar.xz`, 42,796 bytes, SHA256 b6bea8143fd2fd533a085ca02d8623381eb2b8c2cf20135db01ee1c85415916e. Contains original modules, pins, raw receipts, disposable DBs/sidecars/errors, replay scripts, manifest, Watcher ledger and RDO draft. Receipt verifier checked retained comparisons, Watcher states and 28 copied-store canonical projections. Archive not Git-hosted. Manual/INDEX/mirror/backlog/handoff integration pending current docs owner. Suggested wording: "A probe primary can persist with 3/9 context rows despite handler 500; retry creates a distinct probe. At a 600-second window, stored age 600 is excluded, 599 and future+30 included; read refusal explicit in full context but list and modeled response/history do not distinguish these five first conditions. Original selected components with disposable controls; no host, full app, independent, freshness-policy or remedy claim. Native RDO/Extrapolator linkage open."

Prior exact publication f6be60c9 CI 46655115040/job142669518125 completed, actual checkout c6a2e560bccc2140114d8cd2a9887c8011aa8478 into a5648e35ba71a949259a50a898845f66ec834431: 3079 passed, 7 skipped, 5 xfailed, 86 subtests, 207.53 s, zero deselections, sandbox/baseline pass. New publication CI separate and unverified. Gate 0 pending.
