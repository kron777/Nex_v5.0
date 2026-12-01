# Operator-facing sensing: poll success, persistence and readiness — Phase 0, 2026-12-01

## Scope and prediction

Founder robotics/cloud direction supersedes the prior surprise-rate candidate. Pinned #505 runtime 997d8dac1a2272ba2a8219f2a966a1bda84abba8; five pertinent source blobs match draft #506 head 566f1276139ba36f50e65de5294da32a79e28f9c. Prior §194 healthy-empty/caught-read equivalence predicts that a caught failure may become indistinguishable from a genuine empty result to one receiver while another retains diagnostics. §195 distinguishes observation time from assembly time; the earlier M1 second-read refusal provides a counterexample where a failure propagates. Question: does successful polling imply committed observations, and can an operator's status/health reader discriminate?

## A–C: trace, connection, observed effect

Original selected MetaAwareness.poll produces one SenseEvent; original Adapter.submit counts successful individual Writer.write returns, catches per-event failures and records them; original worker _run updates last_poll_at/count and clears last_error on return, even when count is zero. Actual canonical Writer worker and SQLite trigger refusal, Reader and central error channel from 7 complete exact-Git-blob modules. Original scheduler status projection is the receiver. Manual shells, one-cadence stop latch and fixed fixture sensor/scheduler clock T=1700000000; partial declared schema, one internal adapter, synthetic healthy-empty and raising poll controls, synthetic second event for partial batch; no full scheduler boot or natural cadence. Physical error timestamps retained. No sockets, hardware or live model.

Two four-cohort runs, baseline T (one event, one commit), intervention T+10, restore T+20; same worker object per cohort. At intervention:

| Control | Poll input count | Last poll | Last count | Last error | Persisted rows | Recent ring count |
|---|---:|---|---:|---|---:|---:|
| healthy empty (synthetic) | 0 | T+10 | 0 | None | 1 | 0 |
| actual Meta poll; SQLite write refused | 1 | T+10 | 0 | None | 1 | 2 |
| raised poll (synthetic) | 0 | T | 1 | fixture poll unavailable | 1 | 1 |
| partial batch (original event + synthetic second event refused) | 2 | T+10 | 1 | None | 2 | 2 |

Complete scheduler status for empty/refused cohorts equal at all three checkpoints; complete producer inputs, error channel and stored payloads differ. Two failure records are one underlying failed write reported by the Writer and adapter; not two failed observations. Original post-poll MetaAwareness observer emits error_channel_length 0/2/1/2; aggregate ring length is not an attributable unique failure count. All explicit restores return one committed event, last_poll_at T+20, count 1, last_error None; final row totals 2/2/2/3. No autonomous retry or replay of failed events tested. Durable diagnostics and raw stderr kept. No host incidence or policy inferred.

Next discriminating control reused all 12 captured status dictionaries per run in exact original refreshFeedsStatus JS body, offline Node with three simple element records and synthetic apiFetch response, not browser/HTTP. All display feeds: RUNNING, even propagated poll error; only global flag changes display. Synthetic paused flag produces PAUSED; rejected fetch retains PAUSED; restored actual status returns RUNNING. Both 15-call complete receipts byte-identical. Source server GET /api/sense/status returns scheduler.status unchanged when scheduler exists (no route execution). The badge describes global control, not successful sensing.

Further follow-through reused closed-store copy from the refused cohort. Exact selected api_health body invokes original canonical Reader.read_one with SELECT 1; synthetic state with one Reader and identity jsonify (no Flask). A real canonical Writer INSERT refused by a disposable trigger: before/refused/restored/reader-restored route returns 200/200/200/200; actual rows 2/2/3/3. Separate missing-file Reader positive control returns 503/degraded. No actual HTTP or supervisor behavior, all-DB readiness or production policy claim. The health result establishes trivial read reachability only, not write acceptance or event freshness.

## D–E: remedy and propagation

No remedy selected. The producer returns a write count, the scheduler records latest completed poll/submit return, the feed badge reports global control, the health probe checks read reachability. Distinct measurements; calling them defective requires governing intent and approval. Product risk: do not equate RUNNING/200 or fresh poll timestamp with new valid sensor evidence. Previous §194 is a confirming case; raised-poll and missing-reader controls disprove universal concealment. Reopen on native/canonical full-app counterexample, changed source, or approved operator readiness/freshness contract. No new phase, defect ID, policy, production/hardware/flag/merge/deploy change.

## Evidence and manual-owner integration

Five source pins (identical at #505 and publication parent):
- theory_x/stage1_sense/base.py: 87f2935d88e534b8c015aaeb5fa53598638a8506, submit lines146–170, now175–176, pack179–181.
- theory_x/stage1_sense/scheduler.py: 621ab9b543cb23f9a3c4a44043056e92cc32dfc2, _should_run78–81, _feed_weight83–90, _run92–127, worker status154–165, scheduler status257–261.
- theory_x/stage1_sense/internal/meta_awareness.py: add9c20a53beb92cee928dffff32b8b4bd2e10c5, poll42–87.
- gui/static/app.js: d31f136b582b4166c77a66456aedf9b132f7096f, refreshFeedsStatus419–437.
- gui/server.py: ecaa6982544e883a50dbf85c5de1e10f74180c67, sense status2796–2800, health1314–1328, separate error ring route1304–1311.

7 whole-module Git blob checks (alpha.py, errors.py, substrate/__init__.py, db.py, paths.py, reader.py, writer.py) and 9 exact Python method spans (length/FNV against remote, source excerpts retained), original JS and health spans checked separately. Two Python scheduler runs 12 observations each; 12 raw differing leaves only validated diagnostic clocks and exact path mapping. Two 15-call JS runs exact equality. Two health runs 5 outcomes each; 6 raw differing leaves diagnostic clocks/path only. Separate same-environment audit: ten closed database copies, 26 original DB/sidecar files unchanged, selected-table readbacks agree. One output refusal preserves prior receipt. No independent execution. Complete receipts, code, excerpts, DBs, logs, raw differences, audit retained in archive.

Scheduler receipts SHA-256 523bb651ffde32e700a0e595cbad4777c857724cd2b74bba82d7bd4593530647 and 479e5186727afcf8a826f176f6d63bb3399e96e038fb79e070882d39f2d9088c. Operator receipts both 1f5ef4e046f0fcbc72134d71886008f3ab5075da4faa10315ecdbd73e79a7abb. Health receipts 163a83412260af71bac4c89e9a4a3729d584864aa08079628b4c38679f79a7c5 and 86a397f72f045a2e431401e1a0a0c216be990df52dd1dc0794cc1bd28a2b80f2. Audit f3942c5ce08adef9d4b0e64da07f5026be1ea5f679c1f1c2f92c40b1d1815091. Full local archive nex-sensing-status-evidence-20261201.tar.xz, 26204 bytes, SHA256 ff2ee0db06ce8fe523374ed72c84695fccf1f28ec04dba930f2e8fe9199ead8c, attached separately to scheduled report, not Git-hosted.

Manual owner wording: under E-04 / sensing freshness, record last_poll_at as completed poll/submit return, not persisted sample time; last_event_count counts successful writes, not offered events; caught per-event refusal clears scheduler last_error on return but retains separate diagnostics. Feed badge reports global flag, health reports trivial reader reachability. Keep prior §195 actual prompt age evidence separate. Do not declare readiness, delivery or freshness contract. Add unnumbered report link to INDEX/byte-identical mirror/manual/handoff/backlog only through owner reconciliation; §202 remains reserved. Next bounded candidate: compare an existing non-market adapter's healthy empty vs caught upstream fetch failure and actual dedup/retry state, then follow to scheduler/readback; first check claims/prior coverage. No native browser or network access.

Prior exact CI head 566f1276: run 46623943374 / job 142560766599 completed success; actual merge 1e1baebceaf3908f99f52881a1d2c0c11a7c13d5 into a5648e35ba71a949259a50a898845f66ec834431: 3079 passed, 7 skipped, 5 xfailed, 86 subtests in 279.13s; sandbox/baseline pass, zero intentional deselections. This suite is separate from standalone research.
