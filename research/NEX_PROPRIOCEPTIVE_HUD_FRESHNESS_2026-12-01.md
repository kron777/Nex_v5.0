# Phase 0 — proprioceptive sample age and operator HUD retention (2026-12-01)

Follow-through to operator sensing readiness 8e38d618 and upstream input validity 64499db2; distinct from §195 Interoception prompt investigation. No policy proposal or hardware/browser test. Original #505 complete Proprioception module verified Git blob b8516d0cc6d7335844f45df9beea8a504e2598db. Actual selected Adapter constructor, _fetch, submit, pack, now; original canonical Reader/Writer/errors (same seven pinned modules as preceding reports); original SelfModel._last_payload and snapshot from c3646242ee244d7434228fcabf0550ebd0d37947; exact refreshMembraneSnapshot JS from d31f136b582b4166c77a66456aedf9b132f7096f. Span length/FNV verified: last_payload 537/8a545c8e; snapshot 4657/53c7f7d8; HUD 592/60acd70d. Route delegates to membrane.snapshot -> SelfModel.snapshot by source inspection only. No HTTP execution. Fixture psutil module, fixed sample/assembly time, disposable partial sense schema, original selected methods in shells, inside-beliefs stub and no dynamic model; exact JS body offline Node synthetic fetch/document elements. No real hardware calls or network, full-app or independent reproduction.

Two same-environment runs, six checkpoints each (T=1700000000). Real original producer invoked at T, T+10, T+40. All rows read back through canonical Reader. Precise pre-delegation read fault affects only exact proprioception query at T+20; other reads delegate. No new event between T and T+40.

| checkpoint | stored rows | snapshot CPU/mem | HUD CPU/mem | cumulative ring records |
|---|---:|---|---|---:|
| initial empty T-10 |0|null/null|—/—|0|
| fresh T |1|31/42|31/42|0|
| acquisition failure T+10 |1|31/42|31/42|1|
| targeted row read failure T+20 |1|null/null|31/42|2|
| read restored T+30 (no acquisition) |1|31/42|31/42|2|
| acquisition restored T+40 |2|73/84|73/84|2|

Every snapshot assembly timestamp equals the current fixture clock. Original persisted sample T unchanged through T+30. At T+10 original poll catches sensor error, returns [], submit returns 0; latest payload continues to be returned without original sample timestamp. At T+20 read exception caught and returns None; snapshot CPU/memory null, exact JS leaves previous values untouched. At T+30 read restored but no new poll; still old values. Positive control at T+40 updates row, snapshot and display. A subsequent synthetic fetch rejection leaves 73/84 in HUD. This demonstrates two distinct retention boundaries, not an actual outage or browser display incident. No approved freshness/alarm contract established; no defect verdict or remedy. Thermal, time, other feeds and prompt behavior not tested beyond captured fields.

Evidence: seven raw differences classified as actual diagnostic timestamp leaves only; two exact HUD receipts byte-identical SHA256 fbfcf8fdea6cc5c1f5f8ac099121f8a0a80fa6ca59ccd9d5e2ba281c2447f2dd; Python receipts ddf3d910be1f4a23bd746b7a6e1763f8bf331c575592a13bc6f66b7d18260bf5 and c05f33516c5ea1f66439ce9522a9c4a976d6262e60e6dbe42753e4d7060ae576. Two canonical copied DB readbacks; six original DB/sidecar files unchanged; output refusal preserves existing evidence. Local archive nex-proprio-hud-freshness-evidence-20261201.tar.xz, 24196 bytes SHA256 dca63e75290c62e6139a44f912f234ec191b72deb799e151d7529e4d3946fccb, attached separately rather than Git-hosted. No production changes, merges or Gate0 advancement.

**Owner integration wording:** a fresh snapshot timestamp can coexist with an old sample; the latest payload projection omits event timestamp; null CPU/memory and fetch rejection leave already rendered numbers unchanged. Preserve distinction between acquisition, ingestion, snapshot assembly, consumer update and explicit stale/unknown indicators. Contract decision belongs to founder. Add unnumbered research citation after owner reconciliation; do not modify numbered sections or concurrent scopes.

**Next discriminating question:** trace existing task completion/recovery output (no real actuation) through canonical store and operator report; compare durable completed record with producer-return success and failure, as analogous evidence. First reread ledger and PR ownership and choose nonduplicative exact path. Reopen sample age on full-app counterexample or approved readiness/freshness policy.
