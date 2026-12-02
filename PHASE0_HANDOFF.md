# NEX v5.0 — Phase 0 Mainline Handoff

**Date:** 30 November 2026  
**Repository:** https://github.com/kron777/Nex_v5.0  
**Evidence snapshot:** `main` at `b0b1171dce7757daa20ce1f417de2530b789b6cc`  
**Gate 0:** **PENDING — founder review required**

**Current PR evidence:** INDEX §201 / manual Supplement 124 remains the latest numbered checkpoint; Work's separate G-76 §202 / Supplement 125 is reserved. Parallel actual G55 and G73 are complete. The separate actual Warrant Recorder/Scorer study is now complete with three original runs, full independent review, recovery revalidation and sealed evidence: summary days stay 2 while raw-input-dependent sustain days change 2 → 0 → 2. G83's first preparation encountered canonical uniqueness before any detector/tick/guard; a distinct-sentence v2 fixture is now in separate execution/review, and healthy model-backed execution remains open. G95's extracted F-write/flush boundary is preserved and its canonical follow-through remains unexecuted. Parent 60725f7f CI failed the G73 research SQL-prefix assertion; the accompanying bounded research-only repair is separately verified. NEX remains incomplete; Phase 0 / Gate 0 pending. Parallel G60 exact-source cache/hook replay and distinct retained goal-drift observation follow-through are complete; canonical, scheduling and retention/wording questions remain open. Parent 704bb6cd exact CI passed 3079/7/5/86. The separate G60 goal-drift event-write refusal/cooldown source model is now complete; canonical full-tick and actual model-input evidence remain open. Parent 9d0a6c91 exact CI passed 3079/7/5/86 in 199.95s.

## Read these together

- `NEX_REPOSITORY_REALITY_REPORT.md` — mainline source/CI reality and host/runtime unknowns.
- `NEX_ARCHITECTURE_CROSSWALK_v2.md` — source boot graph, key producer/consumer paths and partial faculty crosswalk.
- `NEX_PHASE0_VERIFIED_DEFECT_BACKLOG_2026-11-27.md` — verified discrepancies and unresolved evidence gaps.
- `docs/nex manual.txt` — portable NEX development method for AI/human contributors; orientation only, not governing authority.
- `ADR-001.md` — M0.5 trace mechanism and rollback.


## Historical continuation record — snapshot c80d9dbb878ac15a39d6707a9c89ab2a51f8518c (27 November 2026)

**Evidence snapshot:** `main` at `c80d9dbb878ac15a39d6707a9c89ab2a51f8518c`. The exact-head full baseline passed: **2,590 passed, 7 skipped, 45 subtests** (run `46014884835`).

### Integrated persistence and cursor corrections

- **PR #243 — shared `daemon_kv` schema/migration:** merged. Fresh databases receive the canonical `key/value/updated_at` table; legacy databases gain `updated_at` additively without losing existing checkpoint rows.
- **PR #248 — WorldPredictionLoop AppState handles:** merged. The gated loop now uses AppState-owned conversations Writer/Reader and beliefs Reader through prediction, calibration, persistence, resolution and scorecard paths. `NEX5_WORLD_PRED` remains OFF; no loop was started.
- **PR #253 — Warrant use-day cursors:** merged. Lineage and arc membership now page by event time plus declared composite-key tie-breakers, avoiding hidden-rowid remapping and late additions to older arc/child keys. The Warrant gate remains OFF. Query-plan/performance on live table sizes is not yet measured.

### Current open work

- **PR #256 — RDO experiment-registry fail-closed tests:** tests-only current-main replay; exact-head full-suite CI pending. No production eligibility or experiment state changes.
- **PR #257 — SurpriseLoop loss-safe event delivery:** current-main replay; exact-head CI pending and **Gate 0 HOLD**. The event-ID cursor/retry correction can allow previously skipped events into the belief corpus. The legacy migration replays rows at/after the cutoff but does not recover rows strictly older than the old timestamp cursor. Founder approval is required before merge/deployment.
- **PR #258 — living manual/backlog/handoff reconciliation:** documentation-only current-main update; exact-head CI pending.

### Defect/evidence status updates

- G-53 (timestamp-only Warrant cursor ties) and G-71 (hidden-rowid cursor stability) are **closed by PR #253**; this does not close Warrant eligibility or use-source questions.
- G-69 (SurpriseLoop event loss) remains **Gate 0 held** pending explicit founder approval.
- G-70 speech trace: PR #261 proposes a bounded process-local correlation bridge and parent-linked consumer events; exact-head full-suite run `46018844996` is in progress after the disposable image build. It is draft/unmerged and does not establish acoustic confirmation or live L4 capture.
- G-73 dormancy coverage/ownership is recorded in the current defect backlog. PR #102/#145 remain older-base work: scanner rotation, eligibility filters, ClockRunner persistence and the duplicate DiversityLoop/ClockRunner ownership question require current-main revalidation and policy review. The PR #102 final Fountain injection query also needs a retired-marker recheck.

The consolidated S-01–S-25 register, roadmap, phase gates and cognitive policy remain untouched. Gate 0 remains pending; Phase 1 is not authorised. No live host activation, database contents, service state, acoustic output or behavioural benefit is claimed.

## Post-snapshot current-main follow-up (27 November 2026)

The source report above remains pinned to `ae406fa8`. Main has since advanced to `99ae476` through merged PRs #168, #174, #175, #180, #183 and #184. A focused current-main read found:

- PR #168 migrated `expectations.record_canaries()` to the shared conversations Writer; `daily_life.py` passes that Writer.
- `daily_life.py` calls `learning_guards.run()`; the launcher does not set `NEX5_LEARN_RATIO_SUBTRACT` or `NEX5_LEARN_ATTRIBUTION_SUBTRACT`, so the subtraction action is not armed by this launcher. PR #180 is merged and passes exact-head run #1493 (2,522 passed, 7 skipped, 40 subtests): it routes `record_tick()`, `subtract()` and `revert_subtraction()` through Writers and passes the shared beliefs/conversations Writers from DailyLife.
- PR #183 is merged and passes exact-head run #1519 (2,525 passed, 7 skipped, 40 subtests). It adds a serialized conversation-Writer transaction for Expectations ingestion/reconciliation, routes belief updates through the beliefs Writer, and keeps cap-hit/learning-log writes in the same conversations transaction.
- The current launcher sets `NEX5_RECONCILER=1` and `NEX5_EXPECT_LEARN=1`, but the audited `run.py` contains no Expectations/reconcile call; `daily_life.py` imports only `record_canaries` from that module. The flags are present in launch configuration, but no boot invocation was found in the audited entry path. This is not proof about any external scheduler or an already-running process.
- G-64 and G-65 source-level persistence migrations are merged. G-53's tied-timestamp pagination fix is merged in PR #184 (2,524 passed, 7 skipped, 40 subtests); the use-day eligibility set and Warrant policy were not changed. No reconciler activation is authorized. Preserve the existing cross-database failure boundary.

These are post-snapshot observations, not retroactive changes to the `ae406fa8` report or the frozen specifications.

## Post-snapshot current-main follow-up (27 November 2026, after #200)

The evidence snapshot and source-bounded report above remain pinned to their stated commits. Current remote main is now `74cff71045d1f6006b3873138ec658a66acf34a8`.

- #189 manual reconciliation, #191 Moltbook responder persistence, #196 listener/poster persistence, #199 INDEX/handoff reconciliation, and #200 the resumption/identity/Fountain momentum/recursion-attribution migrations are merged.
- #200 exact-head CI run `45990854891` passed: **2,539 passed, 7 skipped, 40 subtests**, baseline OK. Mind-map verification: **30 nodes, 0 unverified, 14 dark, 2 blocked**.
- Current main after the 27 November DAG, scan-coverage and one-pen integrations is `74cff71045d1f6006b3873138ec658a66acf34a8`. Mainline CI run `46009001664` passed: **2,584 passed, 7 skipped, 45 subtests**. The #200 run remains the historical snapshot, not the current-main baseline.
- The two missing doctrine references (`VIRTUE_SLATE.md`, `mental_factors_inventory_alobha_spec.txt`) and overdue `p13_finitude` marker remain unresolved. They are not to be fabricated or date-advanced without source/owner evidence.
- The bounded one-pen migrations listed above are now merged. This does not establish that every write-capable connection in every `theory_x/` faculty has been audited; the full producer/consumer and persistence audit remains open.

### Additional source-to-consumer audit — Throw-Net trigger threshold (27 November)

- `run.py` constructs `TriggerDetector` with the canonical beliefs Reader/Writer and injects it into `CoherenceGate`. Gate REJECTs from non-Throw-Net sources are logged; `gui/server.py` also logs Chat gap deflections.
- `TriggerDetector.record_gate_reject()` returns true at 4 same-topic REJECTs/15 minutes; `record_gap_deflection()` returns true at 3 same-topic deflections/30 minutes. The Gate/Chat callers discard those return values.
- `pending_triggers()` selects every `fired=0` row, and `ThrowNetEngine.run_pending()` processes every returned row without checking the stored threshold count. Therefore, if `NEX5_THROWNET=1` starts the monitor, a single sub-threshold trigger can cause a session on the next monitor tick. This contradicts the documented threshold semantics and is a confirmed source-level consumer gap.
- The monitor is constructed but only started when `NEX5_THROWNET=1` in `run.py` / `gui/server.py`. The flag is registered in `nex_config.py` but absent from the tracked `nex_keepalive.sh` launch command; inherited service/parent environment and live state remain UNKNOWN.
- Existing isolated tests verify the detector's return thresholds, pending-row selection, and engine processing separately; they do not test threshold enforcement end-to-end. `RefinementEngine._r2()` also explicitly defaults to pass on a beliefs-read error (covered by `test_r2_default_pass_on_db_error`); this is documented behavior, not changed here.
- No runtime/DB inspection or activation was performed. Because fixing this would change autonomous behaviour, it remains a Gate 0 defect finding; no code/flag/threshold change is made.

- No live host collection, runtime trace, database hash inventory, model digest or performance measurement was performed in this remote-source session. These remain **UNKNOWN**.
- RDO Stage 2–7 modules, documents and tests are present in current main. The historical Claude Stage 2–7 branches are divergent and approximately 475 commits behind; they are not merge candidates. RDO Stage 7's own handoff/status documentation still requires a real objective-to-delivery demonstration, a verified disposable test-execution boundary, host-only runtime observation and separate human acceptance. The independent Watcher handoff verifier is source/path-only; it does not run tests or establish runtime state.
- RDO v1.4 is the current working specification (founder indicated on 24 Nov that they believed it had been approved); v1.3 remains historical implementation lineage. Formal frozen supersession is not recorded in the consolidated NEX register; preserve history rather than retroactively rewriting it.




## Follow-up source audit G-68 to G-72 (27 November 2026)

The following are source-level findings checked against current main `74cff710`; none asserts live host activation or current database contents.

- **G-68 — decryption ProbeRunner safety (OPEN):** `decryption/probe_runner.py` defaults to `dry_run=False`, can change NEX mode and insert synthetic beliefs, does not restore the previous mode, and clears its injected-ID cleanup list even if deletion fails. It is not imported by the normal `run.py` boot path inspected and was not invoked. No experiment was run.
- **G-69 — SurpriseLoop event loss (OPEN / Gate 0 review required):** timestamp-only paging can skip timestamp ties and the old loop can checkpoint beyond failed writes. PR #239 prepares a monotonic event-ID cursor, legacy timestamp migration, retry-safe checkpointing, duplicate-content handling and a canonical `daemon_kv` schema/migration. Exact-head CI is pending. Because this can change which events reach the belief corpus, do not merge or deploy before founder Gate 0 approval.
- **G-70 — speech trace continuity (source/test gap CLOSED by PR #261):** merged commit `cc8ae43652bdba919198ee4bb90fabbd8f05632f` adds bounded in-memory correlation and parent-linked consumer events. Exact-head run `46020502376` passed **2,611 passed, 7 skipped, 45 subtests**. No live acoustic/L4 evidence is claimed; complete M0.5 acceptance remains open.
- **G-71 — Warrant hidden-rowid cursor stability (CLOSED by PR #253):** the versioned cursor uses event time and declared composite primary-key tie-breakers; exact-head run `46014884835` passed (2,590 passed, 7 skipped, 45 subtests). Warrant eligibility and policy remain separate open questions G-74/G-75. No Warrant eligibility or lifecycle policy changes.
- **G-72 — gated SelfPredictionLoop handle injection (CLOSED):** PR #236 routes commitments writes through canonical handles; PR #238 injects AppState Readers/Writers through self-prediction, owned-belief, commitments and Expectations paths. Exact-head runs #236 `46006462779` and #238 `46008022480` passed (2,573/2,584 passed respectively, 7 skipped and 45 subtests each). The `NEX5_SELF_PRED=1` start gate remains unchanged; no loop was started.

The consolidated S-01–S-25 register, roadmap, phase gates and cognitive policy remain untouched. G-69 remains explicitly held for Gate 0 review; G-68 remains an experimental safety question; G-70 source/test continuity is implemented, but M0.5 acceptance remains open for live/paired evidence; G-71 cursor stability is closed by #253, with Warrant eligibility/lifecycle still open as G-74/G-75.

## Current status

| Roadmap deliverable | Status |
|---|---|
| M0.1 — repository identity | Remote main SHA recorded; current host checkout identity/cleanliness not collected |
| M0.1 — host/runtime/database/model measurements | **PARTIAL / UNKNOWN**; no current host collection or live DB hash inventory |
| M0.2 — test baseline | Current main `e78773de`: 2,599 passed, 7 skipped, 45 subtests, baseline OK (exact-head run `46015838864`) |
| M0.3/M0.4 — crosswalk and spec reconciliation | **PARTIAL**; source boot and Chat/Fountain paths are mapped, not every faculty's complete producer/consumer DAG |
| Roadmap v3.0 M0.5 — causal trace | **IMPLEMENTED / MERGED**, default OFF, L3 fixture evidence |
| M0.5 live L4 capture | **UNKNOWN**; no live runtime context enabled |
| V2.1 M0.5 six doctrine questions | Not claimed complete; separate deliverable from roadmap v3.0 M0.5 |
| Scheduler docs | **CORRECTED / MERGED** in PR #153; exact-head full suite passed |
| Gate 0 | **PENDING founder review** |

## Important distinctions

1. The 25-Nov Reality Report/Crosswalk describe a particular host checkout on `claude/nex-continuity-wire`. They are historical host observations and must not be confused with this remote `main` snapshot.
2. A 28-adapter source inventory does not prove all external feeds poll successfully. A daemon loop wired in source does not prove a host worker is alive. Static source, controlled tests and live runtime evidence are distinct.
3. The mind map is a descriptive index, and `mind_map.py` has a static AST guard over configured runtime roots. That guard is not universal proof against every dynamic/external authority path.
4. Coherence Gate's current exception fallback is fail-open (ACCEPT with `gate_error_fallback`). It has been documented, not changed.
5. M0.5 tracing records semantic stages/parents and Writer deltas in a sidecar; it does not write trace rows into SQLite. The overlay is OFF by default and was not enabled in a live NEX process.

## Next Phase 0 actions

1. Current-main CI for `74cff710` is verified green (2,584 passed, 7 skipped, 45 subtests; baseline OK, run `46009001664`). The earlier #200/`5d7f4e28` result remains historical evidence; do not conflate it with current main.
2. Scheduler overview documentation is corrected and merged in PR #153; its exact-head full suite is green.
3. Continue the forward/backward source audit across the remaining `theory_x/` faculties; distinguish wired loops from downstream consumers and measured effects.
4. The mind-map count discrepancy is closed (30 nodes, 5 arms, 4 findings). The consolidated source re-verification PR #185 is merged; current verifier result is 30 nodes, 0 unverified, 14 dark, 2 blocked. The 18 path/date warnings were cleared by source-anchor corrections. Keep the two missing doctrine references and overdue `p13_finitude` marker explicit; do not fabricate documents or advance the marker without source review.
5. Preserve the unresolved doctrine-reference and P13 evidence gaps as explicit founder-review items; do not silently remove them.
6. Review the G-53 PR #184 merged cursor migration against any future Warrant source-coverage changes; do not broaden the use-day eligibility set without a specification decision.
7. Obtain a fresh, authorised host-only collection for active checkout identity, service/process state, versions/model digest, performance and DB hashes. Do not copy private runtime data into Git.
8. Present the Reality Report, Crosswalk and verified defect backlog for Gate 0 founder review before any Phase 1 behavioural work.

## Do not cross this boundary

This handoff does not authorise enabling dark flags, running ablations, changing prompts/confidence/belief revision, changing Gate policy, starting/restarting services, writing to live substrate DBs, or claiming L4. Preserve the frozen S-01–S-25 specification/register. The separate V2.1 development proposal is not replaced or rewritten by these Phase 0 documents.


## Additional current-main Warrant lifecycle questions — 27 November 2026

The refreshed backlog adds two source-level Warrant questions:

- **G-74 — retired-marker eligibility:** WarrantPass's scoring query and WarrantRecorder's survival query do not filter the independent `erosion_stage='retired'` marker. Normal Harmonizer retirement writes Tier 8, and no normal writer for a lower-tier retired marker or live such row was established. Confirm whether the marker must override tier for these Warrant operations before adding filters.
- **G-75 — recorder versus scorer boot:** normal `run.py` starts WarrantRecorder only behind `NEX5_WARRANT_RECORD=1`. No normal WarrantPass loop construction/start was found in `run.py` or `gui/server.py`; `tools/warrant_validate.py` runs one-shot read-only `compute_all()`. The tracked keepalive sets the recorder flag but not `NEX5_WARRANT`; host-effective state remains UNKNOWN due the known launcher path blocker and uninspected user systemd unit. Record-only operation may be intentional while evidence accrues.

PR #262 merged as `c9e25d7cf85659e80053f5fe75928ee71486a141` and corrects the WarrantPass class docstring's false attribution to `run.py`; it does not construct or start the pass. Neither question authorises changing Warrant scoring, eligibility, flags, or lifecycle. The Warrant cursor fix in PR #253 is pagination-only; the Warrant gate remains OFF.


## Post-#256 mainline update — 27 November 2026

**Evidence snapshot:** `main` at `e78773def4549f646257945e5886ec71a7837374`. PR #256 merged the RDO registry regression tests; exact-head full suite passed **2,599 passed, 7 skipped, 45 subtests** (run `46015838864`).

- PR #259 is the current-main SurpriseLoop event-ID/retry correction. Its exact-head full suite run `46017043819` passed **2,610 passed, 7 skipped, 45 subtests**. **Gate 0 hold remains** because event delivery changes which records can enter the belief corpus. The migration does not recover events strictly older than the legacy timestamp cutoff.
- PR #260 is the current-main manual/backlog/handoff replay on this post-#256 mainline.
- G-53/G-71 Warrant cursor defects remain closed by PR #253. G-69 remains Gate 0 held. G-73 dormancy ownership/eligibility remains open; PR #102/#145 are older-base proposals and not approved for merge.
- G-74/G-75 remain Warrant eligibility and boot-lifecycle questions; no Warrant score loop or flag was enabled.

The frozen S-01–S-25 register, roadmap, phase gates and cognitive policy remain untouched. No host activation, live database state, acoustic output or behavioural benefit is claimed.


## TimeFetch/VoiceEngine eligibility crosscheck — 27 November 2026

The current G-52 backlog entry now records that `tests/test_throw_net_time_fetch.py` exists and what it covers. The remaining gap extends beyond TimeFetch: `VoiceEngine._retrieve_candidates()` enriches belief candidates with tier/reinforce_count but does not recheck paused, locked or retired state, and `_score_candidate()` applies a tier penalty rather than a hard exclusion. Its minimum score can still be cleared by a strong candidate. `tests/test_voice_engine.py` compares T4 and T8 scores but does not assert exclusion. Treat this as an eligibility-contract question; do not change retrieval/scoring until the governing policy is confirmed.


## G-70 implementation continuation — 27 November 2026

PR #261 proposes bounded, default-OFF speech trace continuity across Fountain enqueue and the asynchronous consumer. It registers the correlation before the queue row becomes visible, expires links after one hour, bounds the registry to 512 entries, and emits parent-linked dequeue, synthesis, playback, suppression and failure/status events. Tests cover registry lifecycle and principal success/failure branches. The process-local bridge does not recover across restart; `spoken` is not acoustic confirmation. Previous PR #261 head `15a1f7589bec0a308ddae2eb6a662513bb6b1207` passed exact-head run `46018844996`: **2,606 passed, 7 skipped, 45 subtests**, baseline OK. Latest head `bed052c9d63422f52a9514325f74f113959db2a3` adds concurrent one-shot claims, trace-free speech fallback, speaking/suppressed status-write coverage and stronger terminal assertions; exact-head run `46020502376` is pending. The prior pass is not being represented as verification of the latest changes. The mind-map check on the previous head reported 30 nodes, 0 unverified, 14 dark and 2 blocked, retaining the two missing doctrine references and overdue P13 warning. It exposed a P9 schema line-reference shift caused solely by the eight-line `daemon_kv` insertion; P9's unchanged `held_tensions` definition and relevant source/tests were rechecked and its source anchor updated in this documentation branch. The documentation branch's own exact-head verifier remains pending. PR #261 remains draft/unmerged; no runtime or feature flag was changed.



## Post-#262 mainline update — 27 November 2026

**Evidence snapshot:** `main` at `c9e25d7cf85659e80053f5fe75928ee71486a141`. PR #262 corrected the WarrantPass class docstring's false attribution to `run.py`; normal boot still wires WarrantRecorder only behind `NEX5_WARRANT_RECORD=1`, and WarrantPass remains unconstructed by the reviewed boot path. Exact-head full-suite run `46020220371` passed **2,599 passed, 7 skipped, 45 subtests**. G-75 remains an intent/lifecycle question; no Warrant flag or scorer was activated.



## Post-#261 mainline update — 27 November 2026

**Evidence snapshot:** `main` at `cc8ae43652bdba919198ee4bb90fabbd8f05632f`. PR #261 merged the G-70 cross-thread speech trace bridge. Exact-head full-suite run `46020502376` passed **2,611 passed, 7 skipped, 45 subtests**. G-70's source/test gap is closed; M0.5 remains open because no authorised live L4 trace or complete paired semantic-equivalence evidence was produced. Trace overlay remains default OFF; no runtime or speech device was touched.



## Post-PR #263 manual reconciliation and Claude handoff — 27 November 2026

**Current evidence snapshot:** `main` at `80c30b6cc649bb9ce46fd6fdc06bf4afbc9f57c5`. PR #263 merged the synchronized manual, backlog, handoff, ADR-001 and mind-map documentation after PR #261. This is a documentation-only integration. Gate 0 remains pending founder review; Phase 1 remains unauthorized.

### First-read order for Claude

1. `INDEX.md` — first-read architecture and development manual; read §37 for authority boundaries and the unresolved G-58 issue.
2. This file — Phase 0 handoff and evidence snapshot.
3. `NEX_PHASE0_VERIFIED_DEFECT_BACKLOG_2026-11-27.md` — current verified discrepancies, policy questions and evidence gaps.
4. `NEX_REPOSITORY_REALITY_REPORT.md` and `NEX_ARCHITECTURE_CROSSWALK_v2.md` — source/boot and producer/consumer evidence.
5. `ADR-001.md`, the frozen S-01–S-25 register and the authoritative roadmap.

### Explicit unresolved authority: Development Proposal V2.1 / G-58

The separate user-authored NEX v5.0 Development Proposal V2.1 and its approval record have not been located in the current-main repository tree or established by the Library retrieval performed so far. Do not recreate or infer their contents. Claude should independently search its available project context for the exact original and approval evidence, quote the relevant goal-lifecycle clauses precisely, and identify whether they are approved and controlling.

G-58 is a real implementation mismatch: GoalManager creates/selects `open` goals while CoherenceGate reads `active` goals; existing Gate fixtures seed `active` directly and miss the normal creation path. The intended lifecycle rule is not yet established. No writer/query change, automatic transition, row migration, or semantic reinterpretation is authorized until the original governing clause and approval are verified. If Claude cannot recover them, report the retrieval gap and leave G-58 open.

### Current-main open work

- PR #264 is a draft current-main pagination correction for provenance erosion. Exact-head full-suite run `46023260805` was still in progress at the latest status check; do not call the change validated or merged. Review its behaviour-impact note before any merge.
- G-69 remains Gate 0 held. G-73/G-74/G-75 remain open. The two missing doctrine references and overdue P13 unblock remain explicit warnings.
- The frozen S-01–S-25 register, roadmap, Gate 0 and Phase 1 boundaries remain unchanged.

Claude's review should follow the same research → bounded implementation → rescan → consequence/evidence → manual-update loop. Separate facts, hypotheses, policy decisions and approvals. Do not treat a green CI run as host activation or behavioural validation.


## Historical PR #265 correction record — superseded by the current status block below (27 November 2026)

The first manual update described PR #264 as based on the post-#263 mainline. A later commit-graph check found its merge base was still `cc8ae43652bdba919198ee4bb90fabbd8f05632f`. Its exact-head suite run `46023260805` passed, but that run did not validate the later mainline. PR #264 is closed as superseded. **PR #266** replayed the same change on `edb869af154a33cd77df5ad9bdf010d3e6ab06a2`; it was itself superseded after main advanced. **PR #268** is the latest-main replay; see the current status block. Do not treat the old pass as current-main validation. The change may advance previously starved beliefs at a future scheduled erosion pass and remains subject to review.


## Current Claude handoff status — verified at main 9f5a9f0b476716b6a6fd0a39aa3cf3041a3a4465 (27 November 2026)

This block supersedes older "latest/current" labels elsewhere in this handoff. Read it before acting.

- Current main: `9f5a9f0b476716b6a6fd0a39aa3cf3041a3a4465`.
- PR #268: current-main provenance-erosion replay; draft; base exactly current main; head `8b8ffaff27e298ff96dd4a09452ac14067dc4916`; exact-head CI run `46024945847` had built its disposable image and was still executing the full baseline at last check. Do not claim pass/fail until queried again. Behaviour may advance previously starved beliefs; undo log is audit metadata, not rollback.
- PR #266: older-base replay, superseded by #268; do not cite its CI as proof for #268.
- PR #259: SurpriseLoop loss-safe proposal remains Gate 0 HOLD and is not a current-main replay. GitHub metadata says base `e78773def4549f646257945e5886ec71a7837374`, head `9686fa6da7e835a149f31b516a5ff7a731c3a8b0`; its branch diverges from current main. It must not be merged/deployed; founder approval is required for the behaviour impact.
- PR #255: closed unmerged older attempt.
- G-58 unresolved; exact V2.1 and approval evidence not located. Do not change goal-state semantics.
- G-70 source/test gap closed by merged PR #261; M0.5 acceptance remains open.
- G-73/G-74/G-75 remain open; verify each against the backlog before changing anything.
- Gate 0 pending founder review; Phase 1 unauthorized.
- Reality Report and Architecture Crosswalk are historical at `ae406fa8fcb1abdf25cdf4ae1bd65333e1148ca8`, 44 commits behind current main. Use as orientation only and revalidate claims against source.

Claude must independently query the repository and CI before acting. Do not treat this handoff as proof that another model has read it or that the founder has approved any action.


---

## 27 November 2026 — G-65 and G-76–G-79 current-main update

**Current main:** `90ffd57c75b33eff161ea33e29388e0732f0290e`.

- PR #270 merged (`d2a5c107019d79276879f3ade6ebefd348686e36`); exact validation run `46032636987`: 2,624 passed, 7 skipped, 45 subtests.
- PR #271 merged (`77d4cd89015ebf605c9e5ec6af994a28126f6ed5`); exact-head run `46032708456`: 2,629 passed, 7 skipped, 45 subtests.
- PR #269 documentation reconciliation merged as `3e7f0f35ccc58519f57ae4fd2e13b1f688f688a3`; exact-head run `46034624423`: 2,629 passed, 7 skipped, 45 subtests.
- PR #272 merged as `90ffd57c75b33eff161ea33e29388e0732f0290e`; exact head `67fcf46a84bcfae5b5a309502680fffe8bb347b8`, run `46035516300`: 2,632 passed, 7 skipped and 45 subtests.
- G-65's former “no boot invocation” statement is superseded: the tracked launcher sets `NEX5_SELF_PRED=1`, `NEX5_RECONCILER=1`, and `NEX5_EXPECT_LEARN=1`; SelfPredictionLoop calls Expectations reconciliation behind the corresponding gate. Host-effective activation remains UNKNOWN.
- G-76 remains open for founder clarification: ordinary use increments `use_count`, while erosion stage checks use `reinforce_count`; the reviewed runtime reinforcement caller is the corroboration-promotion path.
- G-77's raw-Writer stale-transition race is closed by #270, but the separate production `TaggingBeliefWriter.transaction()` compatibility gap remains OPEN under PR #496. Exact-head workflow `46289206034` passed 3,091 passed, 7 skipped, 5 xfailed, 86 subtests, including the real production factory composition; no runtime repair is authorised and deployed-host effect remains UNKNOWN. Forwarding `transaction()` alone also exposes the unresolved tier-8→7 retirement/demotion interaction. G-78 is closed by #271. G-79's compare-and-set fix is merged by #272 and closed on current main.
- PR #259 remains open and Gate 0 HOLD. Gate 0 is pending founder review; Phase 1 remains unauthorized. The frozen S-01–S-25 register and Master Roadmap are unchanged.

The canonical manual is `INDEX.md`; its plain-text mirror is `NEX_5.0_DEVELOPMENT_MANUAL_CLAUDE_HANDOFF_2026-11-27.txt`. Keep both byte-for-byte synchronized after the four-file content update. No host collection, runtime activation, flag change or live database access was performed.


## Post-PR #274 merge — mind-map freshness evidence (27 November 2026)

**Current main:** `e4f439e6aef4383795ccc7e3e29b1d242ed0f98c`. PR #274 merged after exact-head run `46037202834` passed 2,632 tests, 7 skipped and 45 subtests with baseline OK. The CI mind-map verifier reported 30 nodes, 0 unverified, 14 dark, 2 blocked and no stale-source warnings. Two missing doctrine references and the overdue P13 marker remain; see D-03/E-05 in the backlog. The P13 marker is not permission to rearm. The manual mirror was re-fetched and verified byte-identical to INDEX after merge. No runtime, host, database or feature-flag activity occurred.


## Current-main system research continuation — 27 November 2026

**Evidence snapshot:** `main` at `14873c10673760b8adbbf6fb0076226d1c97ffa4`. See `NEX_PHASE0_SYSTEM_RESEARCH_2026-11-27.md` and the updated verified defect backlog.

- PR #275 merged as `49837fd`; exact-head run passed 2,632 tests, 7 skipped, 45 subtests.
- PR #276 merged as `baac692`; exact-head and post-merge main CI passed 2,634 tests, 7 skipped, 45 subtests. RDO source searches now exclude generated `.cycles`.
- PR #277 merged as `14873c1`; exact-head CI passed 2,636 tests, 7 skipped, 45 subtests. Keepalive checkout path is portable; `MOLTBOOK_DRY_RUN=1` remains unchanged.
- Current mind-map check: 30 nodes, 0 unverified, 14 dark, 2 blocked; no stale-source warnings. Two doctrine references and the past-due P13 marker remain.
- New open findings: G-80 reanimation handoff durability; G-81 divergent fire counters; G-83 groove-alert replay; G-84 shutdown quiescence; G-85 SignalToProblem primary one-pen/cross-database boundary (the auxiliary prose-stats bypass is closed by #279); G-86 SignalReaper allowlist drift; G-87 Moltbook dry-run/external-consent semantics; G-90 contextual social-silence capability gap; G-91 RDO objective context is stored but not enforced. Scanner coverage remains under G-73.
- The global one-pen audit remains open. SignalToProblem is a boot-registered direct-writer path and its cross-database recovery contract needs explicit design before migration.
- The RDO remains external/advisory; raw objective seeding, contextual-constraint enforcement and the v1.4 OFT/interface-profile gaps remain open implementation work. v1.4 is the current working basis; v1.3 remains historical.

No live host, runtime, database, credential or external service was accessed. No cognitive policy, feature flag, MIND_MAP node, frozen S-01–S-25 register, Master Roadmap or Gate 0 decision changed. Gate 0 remains pending founder review; Phase 1 remains unauthorized.


### Post-research-snapshot PR #279 update — 27 November 2026

PR #279 merged as `8d2121d121931d37afcb1c3d23d27e7ccc9145d1`; exact-head CI run `46044361663` passed 2,638 tests, 7 skipped, 45 subtests, baseline OK. It moves the scheduled prose-statistics rebuild to the shared beliefs Writer/Reader path. This closes the auxiliary write bypass, not SignalToProblem's primary split-database transaction. G-85/G-61 remain open pending a defined idempotency/recovery contract. Post-merge main run `46045384807` also passed 2,638 tests, 7 skipped, 45 subtests, baseline OK.


### Post-snapshot PR #280 update — 27 November 2026

PR #280 merged as `f03a3d2e7b9c71801e44be73cf728c01cb791c9d`; exact-head CI run `46045754339` passed 2,640 tests, 7 skipped, 45 subtests, baseline OK. It fixes Writer-level shutdown/submission races by serializing admission, draining accepted work before one sentinel, rejecting late writes, and retaining a timed-out worker reference. This closes only the Writer subproblem in G-84. The application still lacks a global producer stop/join coordinator and G-84 remains open. Post-merge main CI is in progress.


### RDO v1.4 implementation gap audit

See `rdo/RDO_V1_4_IMPLEMENTATION_GAP_AUDIT_2026-11-27.md` for the current source-to-requirement matrix and next vertical-slice increment.


## 28 November 2026 — one-pen census and open persistence PRs

At pre-merge main `a6d084051e1d523812ef51c2d93784cba226499d`, the read-only census tool (`tools/one_pen_census.py`) found 112 write-capable call sites and one boot-reachable direct writer to the substrate databases: SignalToProblem (G-85). PR #347 has since merged as `8d6bc95d387687ed470713467d8779d09479e11d`, correcting that primary path. PR #348 merged as `321a156e162a6554e27ae329522f253e8f6fe676`, adding G-84 shutdown step 1. These are merged changes, not open proposals. The 112-site census remains a pre-merge snapshot and must be rerun on current main before treating its count or classifications as current; see INDEX §44 for the exact-head CI run IDs.

The census also records `strikes/catalogue.py` as a documented direct-write exception for its own separate database.

Every `warrant_validate` verdict from before PR #271 was computed on history-free survival (G-78). Founder decisions are pending on G-80, G-78, G-76 and the census scope (G-61). Gate 0 remains pending.


## Post-census persistence update — 28 November 2026

- PR #347 merged as `8d6bc95d387687ed470713467d8779d09479e11d`; exact-head CI run `46089697232`: 2,841 passed, 7 skipped, 45 subtests. The primary SignalToProblem one-pen bypass is corrected with idempotent recovery ordering; no cross-database atomicity is claimed. G-85's identified source defect is closed; G-61 remains open for census scope/governance and remaining exceptions.
- PR #348 merged as `321a156e162a6554e27ae329522f253e8f6fe676`; exact-head CI run `46091039346`: 2,838 passed, 7 skipped, 45 subtests; baseline OK, no STALE warnings. AppState now quiesces dynamic loops before Writer close. G-84 remains open for the remaining producers and global shutdown deadline.
- The 112-site census is pre-merge evidence at `a6d08405`; rerun it on current main before using the count as current.
- Founder decisions G-80, G-78, G-76 and the non-substrate scope question under G-61 remain pending. Gate 0 remains pending; Phase 1 remains unauthorized.


## 29 November 2026 — Stage-2 continuity, concurrency and sentence-to-tool evidence

**Current repository snapshot:** `main` at `fa9cf508b21c48824fbf585ec9c77606caf2b743`. Gate 0 remains **PENDING — founder review required**. Phase 1 remains unauthorized.

### Stage-2 continuity and concurrency

- PR #465 merged as `5d25453457308255ad17c003df0c4ffbe56b7d52`. Exact-head workflow `46228917398` passed 3,078 tests, 7 skipped and 86 subtests. Its isolated full-generation fixture verifies that a selected Bonsai branch is persisted in Fountain events and momentum, then carried into the next self-narrative prompt. This is fixture-level continuity, not live host activation, model uptake or beneficial behaviour.
- PR #466 merged as `3dc434439de7423db639b22d547bc103353c29c5`. Exact-head workflow `46229804041` passed 3,078 tests, 7 skipped, 3 xfailed and 86 subtests; sandbox and baseline checks passed. The three xfails reproduce Bonsai prune-after-attend and Membrane decay/flush dropping concurrent appends. These are now confirmed test-reproduced lost-update defects. Runtime source was not changed.
- PR #467 is a draft test-only probe for a fourth possible race: Bonsai `decay_pass()` overwriting a concurrent `attend()`. Head `784c896334b40c89ecb715e21b944c463d584ee5`; workflow `46230370327` is in progress. Do not count this as reproduced until exact-head CI completes.
- Still unverified: prune between pipeline E and F (and whether an F record means attempted or successful attendance); coherent snapshot requirements for DynamicState/Fountain. The four shared-object lost-update interleavings are now test-reproduced.
- Do not add locks or change worker ownership solely because the source currently lacks synchronization. Establish the required consistency contract, all shared readers/writers, lock ordering, cadence and downstream costs first.

### Human sentence to bounded capability

The current `POST /api/chat` path uses a narrow heuristic ToolCaller to select bounded arithmetic, belief retrieval or allowlisted web retrieval, calls ToolRegistry automatically on a match, and injects the result into the voice prompt. The path does not yet consume Mind Aspect outputs or a shared typed Sentence Code representation. There is no general typed operation envelope, separate action approval or independent verification of a real-world effect. The chat route is in the public mutation allowlist; do not attach state-changing capabilities without separately designed authentication, approval and authorization. RDO is an external development-work intake path, not this runtime executor. Sentience 5.5 execution sketches are not verified actuator paths.

Preserve the distinctions: Mind Aspects provide cognitive interpretation; the Tibetan mind map is descriptive only; typed operation representation, capability validation, approval authority, execution and verification remain separate. No aspect or map position may gate, score, block or veto an action.

### Next bounded actions

1. Preserve the four test-reproduced Stage-2 lost-update probes; do not implement locks before defining the consistency contract and all readers/writers.
2. Continue the E/F semantic trace and determine whether an F log denotes an attempted or successful tree mutation before designing a test.
3. Define the consistency contract for Bonsai snapshots and DynamicState status consumers; measure actual consumer requirements before selecting synchronization.
4. Continue locating the existing Sentence Code source/schema and map actual Mind Aspect outputs to ToolCaller/ToolRegistry without recreating either structure.
5. Keep INDEX, its plain-text Claude mirror, this handoff and the verified defect backlog synchronized.

### Evidence boundary

All evidence above is repository source and isolated CI/test evidence. It does not establish current host process liveness, effective feature flags, live database state, deployed prompt receipt or behavioural improvement. No host/runtime state, feature flag, database, service, frozen specification, roadmap or gate was changed.


### Sentence Code and Mind Aspect artifact locator — 29 November 2026

The current source review confirms the existing descriptive map at `mind_map/MIND_MAP.yaml` and the thirteen chat-faculty source/prompt connections in `research/NEX_CHAT_FACULTY_WIRE_MAP_2026-11-28.md`. The map describes; the actual faculty modules interpret. Neither map placement nor an aspect is an action-control authority.

The user's existing Sentence Code is not yet pinned to a canonical source path/schema in the current trace. This remains a locator gap, not a declaration that it is absent. `SENTIENCE_PROGRAM.md` is a phased functional-analogue programme; `SENTIENCE_SYNTHESIS.md` is a draft conceptual memo with no code change; `theory_x/SENTIENCE_TRANSLATION_MAP.md` is a historical May 2026 Sentience 5.5-to-NEX port crosswalk. None is to be silently substituted for the existing Sentence Code. The RDO Recursive Extrapolator is development-work decomposition, not the runtime sentence-to-tool executor.

Continue locating the existing representation through its source references, schema and consumers. Do not recreate it, invent a new name or infer its authority from a similarly named document. The current ToolCaller receives raw sentence text and chooses bounded arithmetic/belief/web retrieval; the chat faculty blocks enter the voice prompt separately. The verified bridge between those paths remains open.


### Mind-map implementation-status nuance and G-94

The current `mind_map/MIND_MAP.yaml` has 30 actual nodes (plus four structural placeholders): 18 composite source mappings, 7 direct-file mappings, 3 explicitly absent and 2 inferred. Evidence classes: 14 implemented, 5 measured, 9 static, 1 unknown and 1 inferred. Twelve are `dark` (tested code exists but is not invoked by the live loop); two are `blocked` (absent by principled refusal). Do not infer that all map entries are operational or active.

G-94 is RESOLVED by PR #470 at `fa9cf508b21c48824fbf585ec9c77606caf2b743`: the map policy now lists `inferred`, and a test keeps it aligned with the validator. Exact-head workflow `46230924363` passed 3,079 tests, 7 skipped, 4 xfailed and 86 subtests; baseline passed. The map check still warns that VIRTUE_SLATE.md and mental_factors_inventory_alobha_spec.txt are not present in the current repo tree and that p13_finitude's UNBLOCK 2026-11-21 marker is past due. Do not reconstruct the missing documents or treat the marker as authorization.


### G-95 research note — Stage-2 Membrane flush feedback contract

The Stage-2 Membrane module docstring claims flushed entries are synthesised into pattern-sensations and fed back through the A–F pipeline. Current `_accumulator_loop()` only logs `len(flushed)`; the returned entries are discarded. The inspected GUI, Fountain generator and crystallizer have no accumulator consumer. This is a source/documentation mismatch, not yet a verified defect: the intended contract may be stale or the feedback wire may be missing. Do not implement it until the governing spec/roadmap and expected recursion semantics are located.

`step_F()` ignores `tree.attend()`'s return and logs/counts F events regardless. Its docstring says count logged, and the DB event schema has no success field; an F row is not proof of successful tree attendance. A prune between E/F can therefore leave a branch ID in the accumulator; whether this is intentional sensory retention remains unknown.


### Stage-2 remediation study pointer

`research/NEX_STAGE2_CONCURRENCY_REMEDIATION_STUDY_2026-11-29.md` records the shared worker ownership map, four supported invariants, unresolved snapshot/F-step/flush contracts, and compares per-object locks, single-owner actor, optimistic versioning and immutable snapshots. No option is selected or authorized. The next mode is STUDY; do not implement a lock or feedback loop before the contracts and governance boundary are resolved.


### G-96 — unresolved MIND_MAP doctrine references and past-due marker

The current map check (PR #470 workflow 46230924363) reports missing doctrine references to VIRTUE_SLATE.md and mental_factors_inventory_alobha_spec.txt, plus p13_finitude's UNBLOCK 2026-11-21 marker as past due. Both files are not present in the current repository tree and a Library title-only search did not locate them. This is NOT proof they do not exist elsewhere. Preserve NOT LOCATED / UNKNOWN; do not reconstruct the documents. The p13_finitude node remains descriptive metadata: its own notes say the marker is not authorization to rearm, and live process state remains UNKNOWN. No flag or host state changed.


### Cross-stage consumer clarification — 29 November 2026

Stage 3 World Model registers `PipelineHooks.on_pipeline_event` on DynamicState; the Stage-2 pipeline calls it after F. The hook uses sensation source and branch ID tokens to corroborate beliefs when magnitude >= 0.6 and overlap >= 0.7. It does not require successful `tree.attend()`, so F is a processed sensory event, not an attendance-success record.

Stage 4 Membrane is a separate MembraneState object from Stage-2 DynamicState.membrane. Its SelfModel reads DynamicState.status() twice (meta-awareness and attention); its QueryRouter reads it for outside-query context. Stage 6 Fountain reads status for readiness and again for generation. This broadens the snapshot-consumer set; whether these consumers need a coherent shared snapshot remains UNKNOWN.

The Stage-2 Membrane flush still logs the number of entries and discards the returned batch. Neither the Stage-3 hook nor Stage-4 Membrane consumes the flushed accumulator. The module docstring's feedback claim remains unresolved; no runtime change made.


Cross-stage consumer map: `research/NEX_STAGE2_CROSS_STAGE_CONSUMER_TRACE_2026-11-29.md` distinguishes Stage-2 DynamicState.membrane from Stage-4 MembraneState, traces Stage-3 PipelineHooks as the immediate F-event consumer, and identifies Stage-4 SelfModel/QueryRouter and Stage-6 Fountain as DynamicState.status() readers. The status snapshot is also passed into Global Workspace salience arbitration. No snapshot-coherence failure is yet reproduced.


### Sentence Code / Sentience Code distinction

The separate `kron777/Sentience_5.5` repository contains prototype Cognitive_Reasoning_Node and Action_Execution_Node files. The NEX translation map dated 2026-05-09 historically marks those nodes out of scope and records 6 ports, 2 subsumed, 2 deferred, 2 partial, 28 out of scope and 23 unmapped. Do not treat this historical map or those separate prototypes as the existing NEX Sentence Code. The user's current term “Sentence Code” is preserved separately from “Sentience Code”; the exact NEX path/schema remains NOT LOCATED. Continue source search; do not recreate or substitute.


## Continuity checkpoint — 29 November 2026: snapshot coverage and continuity freshness

Source baseline: main `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Research note:
`research/NEX_SNAPSHOT_METACOGNITION_INTEROCEPTION_CONTINUITY_TRACE_2026-11-29.md`.
INDEX §87 and portable manual supplement 13 record the same findings.

- Two snapshot systems exist: per-fire temporal-witness rows in dynamic.db.substrate_snapshots and restart-state state_snapshot.json consumed by ResumptionSeeder. They are not interchangeable.
- Per-fire capture covers the main LLM generation path. Substrate-voice capture is conditional on `NEX5_RECONCILE != "1"`; the tracked launcher sets that flag to 1, but live host environment values remain UNKNOWN. Quiescent and voice-fallback event rows return before per-fire capture. The snapshot table is not one row per every fountain_events record.
- Recent per-fire event IDs are approximated arithmetically, not queried as the true last 30 eligible fires. The CLI exposes scoring; no automatic scoring call was found within the inspected boot/Fountain/snapshot/CLI path.
- Restart-state writer replaces run.py's boot SIGTERM handler during an interval; normal standby exits through os._exit without explicitly writing a final state JSON snapshot.
- Metacognition's post-tick consumer is closed: chat route tick → cache refresh → formatter → belief_text → VoiceRequest. PR #450 supplies mocked route-level evidence. Model uptake and behavioural benefit remain UNKNOWN.
- Interoception stores a sample timestamp, but SelfModel drops it and presents counts without a freshness indication. No stale host sample has been observed.

PR #478 adds a focused test for the main LLM-fire per-fire snapshot link; exact-head CI is pending. Next bounded work: characterize snapshot signal/final-write semantics and SelfModel's stale-sample boundary. Do not broaden event capture or change runtime shutdown policy without contract and authority evidence.


## Restart continuity checkpoint — 29 November 2026

Source baseline: main `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Research:
`research/NEX_RESTART_RESUMPTION_FAILURE_AND_ORDERING_2026-11-29.md`.
INDEX §88 and portable manual supplement 14 contain the same findings.

- Boot ordering is intentional: `downtime.record_boot()` must read the shared `state_snapshot.json` before `ResumptionSeeder.run()` moves it to `.consumed`. The run.py comment cites a live 31 October 2026 R1 drill confirming that reversing the order breaks the unclean-downtime mtime fallback.
- Resumption is atomic within each Writer/database, but not across beliefs and probes. Both helper methods swallow their own failures; run() then consumes the JSON and reports `executed=True`. Partial replay can therefore lose the failed side's original snapshot opportunity.
- `probes_reissued` counts UPDATE statements, not rows changed. An answered probe can contribute to the result count without being reissued.
- PR #479 adds two deterministic test-only characterizations for these boundaries. Exact-head workflow 46260664203 passed: 3,081 passed, 7 skipped, 5 xfailed, 86 subtests; baseline and sandbox probes passed. No retry/at-most-once policy or fix is selected.

Next: confirm PR #479 CI; preserve boot order; determine the intended replay policy before any persistence redesign. Keep Phase 0 / Gate 0 in force.


## Downtime-to-Fountain prompt continuity — 29 November 2026

Research: `research/NEX_DOWNTIME_TO_FOUNTAIN_PROMPT_CONTINUITY_2026-11-29.md`.
INDEX §89 and portable manual supplement 15 contain the same trace.

- `run.py` calls `downtime.record_boot()` before `ResumptionSeeder.run()`.
- The recorder writes a tier-6 `self_downtime` belief when a restart gap is established.
- `FountainGenerator._build_prompt()` reads the latest such belief and inserts it under “Before now, there was a gap:”.
- The normal LLM path passes the prompt to VoiceClient; VoiceClient serializes it in the provider user-role message.
- The query has no age cutoff or consume/acknowledgement step, so the same record persists into later prompts until superseded. Desired lifetime remains UNKNOWN.
- Draft PR #480 tests two successive prompt builds using the real recorder and temporary substrate files. Latest head `a94c85511d4eee6aa3eb1e9cfbb9ce7dea4d68f1`; exact-head CI pending. Prompt construction does not prove model uptake or behavioural benefit.

Next: verify PR #480 CI and preserve the no-age/no-consume behavior until the intended carry lifetime is established.


## Unclean-downtime timestamp qualification — 29 November 2026

Research: `research/NEX_UNCLEAN_DOWNTIME_SNAPSHOT_MTIME_LIMITATION_2026-11-29.md`.
INDEX §90 and portable manual supplement 16 record the same evidence.

When no clean-shutdown marker exists, `record_boot()` uses the mtime of
`state_snapshot.json`. That mtime reflects the last successful snapshot replacement by an eligible Fountain loop pass, not a process-wide heartbeat. The loop may skip snapshot writing when DynamicState is absent, Fountain is mode-disabled, an earlier operation fails, shutdown is observed, or snapshot writing itself fails. Consequently an unclean downtime estimate can include online-staleness between the last successful snapshot and actual process exit. Its magnitude is not established by source; a valid clean marker uses a separate timestamp.

No host record was judged inaccurate and no runtime change is proposed. Retain the fallback but describe it as a snapshot-mtime proxy.


## Restart-resumed belief prompt boundary — 29 November 2026

Research: `research/NEX_RESTART_BELIEF_CANDIDATES_VS_PROMPT_RENDER_2026-11-29.md`.
INDEX §91 and portable manual supplement 17 contain the full source trace.

- Snapshot selection takes up to five recent `fountain_insight`, `synergized` and `auto_probe` IDs without paused/tier/retired filtering; ResumptionSeeder changes only created_at.
- Fountain's current own-content candidate query includes those sources and filters tier < 8, but not paused or the independent retired marker. A paused non-Tier-8 row can enter the candidate pool.
- The own-sense prompt block is separate and does not cover those sources. Distilled own content is text-rendered only when `NEX5_OWN_CONTENT_RENDER=1`; code default is OFF, tracked launcher does not explicitly set it, live inherited env remains UNKNOWN.
- `bump_activation()` runs before the text-render gate. This is an activation write, not proof of prompt text or semantic uptake.
- Older draft PR #103 contains a broader filter proposal but is based on a different branch, not current main. Do not transplant.
- Draft PR #481 characterizes a paused tier-6 resumed belief across recency promotion, Fountain candidate selection and OFF/ON text rendering. Exact-head workflow 46261700858 passed: 3,080 passed, 7 skipped, 5 xfailed, 86 subtests; baseline and sandbox probes passed.

Next: verify PR #481 CI and identify actual readers of `belief_activation`; clarify intended candidate-warming versus text-rendering policy before any change.


## Resumption created_at cross-consumer fan-out — 29 November 2026

Research: `research/NEX_RESTART_CREATED_AT_CROSS_CONSUMER_FANOUT_2026-11-29.md`.
INDEX §92 and portable manual supplement 18 record the evidence.

- ResumptionSeeder rewrites the shared `beliefs.created_at` field for up to five IDs.
- DriveEmergence is boot-started (600s). Its 14-day candidate query and 7-day repetition weighting use created_at; it is passed into Fountain and its topic line reaches the focus prompt. The tracked launcher sets NEX5_DRIVE_CONTENT=1, so its latest-2,000 own-voice corpus is also ordered by created_at.
- Stage-3's normal hourly decay loop uses COALESCE(last_referenced_at, created_at); its source comment already records that resumption delays decay for up to five unreferenced beliefs.
- DormancyScanner is called by both the 60s DiversityLoop and ClockRunner's 20-fire fast path. It uses created_at for oldest-50 order, fallback silence time and a global min/max-derived threshold.
- Interoception stores MAX(created_at), but SelfModel drops last_created_at.
- Draft PR #482 runs the actual DriveEmergence._background_tick() twice with a fixed four-member candidate list and deterministic embeddings. One naturally recent member produces repetition 0.25 and no drive row; promoting one more created_at produces repetition 0.50 and the same worker writes a drive row, with convergence unchanged. Exact-head workflow 46262504654 passed: 3,080 passed, 7 skipped, 5 xfailed, 86 subtests; baseline passed and Mind Map check remained 30 nodes, 0 unverified, 12 dark, 2 blocked. This validates a controlled worker scoring/qualification path only; candidate SQL filtering and live cluster frequency are not established.

Next: verify PR #482 CI. Keep this as cross-consumer coupling, not a defect verdict or permission to separate temporal fields. No runtime change; Phase 0/Gate 0 remains.


## Startup-order nuance for resumption timestamp consumers — 29 November 2026

Exact main source order (see INDEX §92 and research note): WorldModel starts around run.py line 301 and its decay loop waits 3600s before first pass; DriveEmergence starts around lines 478–483 before ResumptionSeeder around line 732, and its first background tick runs immediately with no boot barrier (so it may race resumption); the seeder runs around lines 729–746; DiversityLoop starts around lines 827–830 after resumption and its first dormancy scan happens immediately before its first 60s wait. Therefore different consumers can see different timestamp snapshots. Keep the first DriveEmergence tick classified as RACE/UNKNOWN relative to resumption, not as guaranteed before or after.


## Self-downtime prompt lifecycle boundary — 29 November 2026

Research: `research/NEX_DOWNTIME_PROMPT_LIFECYCLE_FILTER_GAP_2026-11-29.md`.
INDEX §93 and portable manual supplement 19 contain the source trace.

- `record_boot()` inserts self_downtime as Tier 6, unlocked, with last_referenced_at NULL.
- Tracked launcher enables NEX5_TIER_CLIMB=1; the hourly Stage-3 decay worker can move an unreferenced row Tier6→Tier7 after 30 days and then Tier7→Tier8 on a subsequent hourly pass: both cutoffs measure from the same unchanged created_at, so no new 48-hour clock starts at demotion.
- Fountain's direct downtime prompt query filters only source and sorts by created_at. It ignores tier, paused, age and retirement status and does not update last_referenced_at. A Tier-8/paused record can persist into prompts while newest.
- Intent is UNKNOWN because the source comment calls this a standing self-description across the gap.
- Draft PR #483 characterizes this with real recorder, decay and prompt components in a temporary fixture; latest head `3cafcd2f7914b7b163b35f66dd55591b7edc7a83`, CI pending.

No expiry or lifecycle change selected. Preserve Phase 0/Gate 0.


## Clean downtime marker persistence failure — 29 November 2026

Research: `research/NEX_DOWNTIME_MARKER_CONSUMPTION_WRITE_FAILURE_2026-11-29.md`.
INDEX §94 and portable manual supplement 20 record the boundary.

`record_boot()` reads and then unlinks/fsyncs the clean shutdown marker before it attempts the `self_downtime` belief INSERT. If the beliefs Writer fails, the marker is not restored; no belief is written. A later boot without a new marker uses the state-snapshot mtime as the unclean fallback, which may be older than the exact clean timestamp. This is a file/SQLite two-resource workflow; no atomic transaction spans both. The current fail-safe behavior keeps boot alive. Draft PR #484 characterizes the path; latest head `4c0e1f826657db0783b8fc110f655bde4c72e65e`; exact-head workflow 46263365709 passed: 3,080 passed, 7 skipped, 5 xfailed, 86 subtests; baseline passed; Mind Map 30 nodes, 0 unverified, 12 dark, 2 blocked. No fix selected.


## Three distinct Fountain continuity layers — 29 November 2026

Research: `research/NEX_IDENTITY_BLOCK_VS_DOWNTIME_WITNESS_CONTINUITY_2026-11-29.md`.
INDEX §95 and portable manual supplement 21 contain the source trace.

- Identity Block is default-OFF if unset but the tracked keepalive launcher explicitly sets `NEX5_IDENTITY_BLOCK=1`; live inherited overrides remain UNKNOWN.
- Its floor is an authored `identity` claim or, if absent, the boot-written `self_location` commitment. Up to two affinity-selected extras come from identity/identity_loop/self_location. It does not select self_downtime.
- A separate latest `identity_log` statement is read from dynamic.db through its own experiment adapter.
- A separate latest `self_downtime` belief is added under “Before now, there was a gap:”. Affinity provenance maps it to witnessed, not authored.
- Keep standing identity, composed identity statement and observed downtime as separate sources and meanings. No runtime change selected.



## Identity loop production caller — 29 November 2026

Research: `research/NEX_IDENTITY_LOOP_BOOT_CALLER_GAP_2026-11-29.md`.
INDEX §96 and portable manual supplement 22 contain the finding.

`identity_loop.py` implements a 300-second worker and an identity_tick() writer, while Fountain reads the latest identity_log row. However, a bounded scan of run.py, GUI server, Fountain, all tracked theory_x/life modules, keepalive launcher and tracked systemd services/timers found no production invocation outside the module itself. The tracked launcher starts run.py, which has no identity-loop start site. Classification: producer present; normal-boot caller NOT LOCATED; manual/external invocation and live process state UNKNOWN. Do not wire by analogy.


## identity_log schema/reader qualification — 29 November 2026

Research: `research/NEX_IDENTITY_LOG_LAZY_SCHEMA_AND_SILENT_READER_2026-11-29.md`.
INDEX §97 and portable manual supplement 23 record the evidence.

The dynamic.sql schema does not create identity_log. identity_loop._ensure_identity_log() creates it lazily, but no normal-boot caller was found in the bounded run.py/GUI/Fountain/life scan. Fountain queries the table inside a broad try/except, so a missing table/query error silently omits the optional block. Fresh DBs without prior manual/external invocation may have no identity_log prompt text; host DB state remains UNKNOWN.


## Identity Block lifecycle boundary — 29 November 2026

Research: `research/NEX_IDENTITY_BLOCK_LIFECYCLE_ELIGIBILITY_2026-11-29.md`.
INDEX §98 and portable manual supplement 24 contain the source trace.

With NEX5_IDENTITY_BLOCK=1, the floor selects source identity or self_location; extras select identity/identity_loop/self_location with affinity >=0.40. Neither query filters paused, Tier-8, retired erosion state or recency. This may be intentional for a standing identity floor; policy is UNKNOWN. Draft PR #485 characterizes paused/Tier-8/retired rows in the prompt builder. No fix selected.

## Stage-2 E/F prune hand-off — 29 November 2026

Research: `research/NEX_STAGE2_E_F_PRUNE_HANDOFF_2026-11-29.md`.
INDEX §99 and portable NEX manual supplement 25 contain the trace.

- The independently running consolidation worker enters its prune path only when the latest `internal.temporal` payload reports more than 300 seconds since the last user message.
- A deterministic PR #486 fixture pauses the real A-F pipeline after Step E, runs the real quiet `consolidation_pass()` with a controlled 301-second input, then resumes Step F.
- Current behavior: attendance returns `None`, but F is still counted, the stale branch ID is appended to the Membrane accumulator, an F INSERT is sent to the recording Writer, and the post-F callback is invoked.
- The fixture invokes the real Stage-3 PipelineHooks implementation. A controlled synthetic belief and recording promoter show that source/branch overlap can trigger corroboration even without a successful Bonsai attendance result. These are test doubles, not a production DB update.
- Exact-head CI for PR #486 head `10fc67c7630334c69782996b7be329c6053c5c7e` is pending. Do not claim test validation until that exact head completes.
- F means processed/logged sensory event, not attendance success. Whether retaining the pruned branch ID as sensory provenance is intended remains UNKNOWN. Live overlap frequency remains UNKNOWN.

Keep PR #486 draft. No runtime, schema, feature flag, worker topology, host state or cognition changes. Do not add locks, change Step F, introduce an attendance-success field or implement accumulator feedback until the contract is located/reviewed. Phase 0/Gate 0 remains; Phase 1 is not authorized.

## Stage-3 pipeline-hook evidence boundary — 29 November 2026

Research: `research/NEX_STAGE3_PIPELINE_HOOK_INPUT_SCOPE_2026-11-29.md`.
INDEX §100 and portable NEX manual supplement 26 contain the trace.

- Stage 1 stores stream, payload, provenance and timestamp separately. Step F's callback receives only `sensation_source = provenance or stream`, branch ID, magnitude and valence. It does not receive payload, separate stream, timestamp or attendance result.
- Adapter provenance is generally a stable URL/descriptor; ArxivAI uses a fixed API endpoint while article text remains in payload. PipelineHooks compares provenance/branch tokens with candidate belief text, not the original article contents.
- The real Stage-3 promoter increments corroboration_count, refreshes last_referenced_at and can promote a belief at source-tier thresholds. Existing tests verify Tier 7 → 6 after three corroborations.
- Draft PR #486 latest candidate `41d7a1c2f8be09abaece63efaef78f3bb10da522` asserts the callback field boundary and invokes the real hook against controlled reader/promoter doubles. Exact-head CI pending; no production belief update or host effect is claimed.
- No event-level deduplication/cooldown is present in the hook. Whether stable source/branch metadata is intended to count as corroborating evidence repeatedly remains UNKNOWN.

Next: inventory actual adapter provenance values and assess repeated metadata matching before proposing any semantic change. Do not add payload/stream fields, cooldown, deduplication or alter thresholds without a located contract. No runtime, schema, flags, host, frozen spec, roadmap, Gate 0 or Phase 1 authority changed.

## Stage-3 per-event corroboration fan-out — 29 November 2026

Research: `research/NEX_STAGE3_PIPELINE_HOOK_INPUT_SCOPE_2026-11-29.md`.
INDEX §101 and portable NEX manual supplement 27 contain the finding.

- `run_pipeline()` calls the optional hook once per valenced branch with magnitude >= 0.001; Stage-3 applies a second >=0.6 threshold.
- The callback contains no source-event ID. The same belief can match multiple branch-specific metadata token sets from one source row; the hook has no per-event/per-belief deduplication.
- Draft PR #486 adds a deterministic fixture in which one source row yields at least three high-magnitude branch callbacks and the same synthetic belief ID is sent to a recording promoter three times.
- Existing World Model tests independently verify that three real promoter calls can promote Tier 7 → Tier 6. This combined evidence gives a conditional possibility, not a production promotion or live occurrence; the fan-out fixture uses test doubles.
- Latest test candidate `b6cbb133805578ada8787c757e16b2054c96b39a`; exact-head CI pending. Keep PR #486 draft.

The intended unit of corroboration remains UNKNOWN: one call per branch/aspect versus one call per source event/belief. Do not add event IDs, deduplication or cooldown until the contract is located. No runtime, schema, flags, host, frozen spec, roadmap, Gate 0 or Phase 1 authority changed.

## Launcher-armed WorldConsolidator and shared corroboration counter — 29 November 2026

Research: `research/NEX_STAGE3_PIPELINE_HOOK_INPUT_SCOPE_2026-11-29.md` §7.
INDEX §102 and portable NEX manual supplement 28 contain the update.

- Although `_world_consolidation_loop()` is off when its flag is absent, tracked `nex_keepalive.sh` explicitly launches run.py with `NEX5_WORLD_CONSOLIDATE=1`.
- The worker waits 1,800 seconds before its first armed semantic-consolidation pass, then repeats every 30 minutes. Actual current process environment and completed work remain UNKNOWN pending host inspection.
- An armed pass clusters existing Tier-7 world-beliefs and calls the shared `BeliefPromoter.corroborate()` for eligible members. `_MAX_PROMOTE_PER_RUN=3` limits successful promotions, not total corroboration calls.
- PipelineHooks and WorldConsolidator feed the same scalar counter through distinct evidence pathways: per-branch sensory metadata matches versus semantic clusters of existing beliefs. Whether these should share a single corroboration counter, and what constitutes a distinct case, remains UNKNOWN.
- Do not change counter semantics, thresholds, event granularity, environment flags or worker cadence without the governing contract.

This corrects any earlier shorthand that WorldConsolidator is merely dormant because its code default is OFF. The tracked launcher requests armed mode, but source/launcher evidence is not a live-host observation. No runtime, schema, flag, database, host or frozen governance changes. Phase 0/Gate 0 remains.

## Repeated scheduled WorldConsolidator candidate processing — 29 November 2026

Research: `research/NEX_STAGE3_PIPELINE_HOOK_INPUT_SCOPE_2026-11-29.md` §8.
INDEX §103 and portable NEX manual supplement 29 contain the result.

- Candidate SQL selects recent Tier-7 records by created_at DESC with LIMIT 120, then up to 60 world-content records. It has no last-corroborated timestamp, new-case lower bound, source-event cursor or pass watermark.
- An armed pass rebuilds semantic clusters and calls the real promoter for eligible members. The three-successful-promotions cap does not cap total calls.
- The latest PR #486 fixture runs the real WorldConsolidator and real BeliefPromoter over a test-local in-memory SQLite database with five fixed Tier-7 candidates and deterministic embeddings.
- Across three passes over the unchanged pool: 5 calls/count=1; same 5 calls/count=2; then 3 successful promotions to Tier 6, with the remaining two still at count 2. Total: 13 real corroborate() calls (5+5+3). The fixture does not touch production NEX DBs or establish a live cluster.
- This proves a conditional source path by which repeated processing of unchanged cluster members can promote beliefs without a new sense row entering that cluster. Whether that is intended repeated convergence or requires distinct new cases remains UNKNOWN.
- Latest test candidate head: `dcbc76210d135a49e09c52014eea173e3b87ad8e`; exact-head CI pending. Keep PR #486 draft.

The tracked launcher requests armed mode (§102), but live process state and host frequency of stable clusters remain UNKNOWN. No watermark, deduplication or counter reset is selected. No runtime, schema, flag, database or host change. Phase 0/Gate 0 remains.


## Historical promotion design/runtime divergence — 29 November 2026

Research: `research/NEX_STAGE3_PIPELINE_HOOK_INPUT_SCOPE_2026-11-29.md` §9.
INDEX §104 and portable NEX manual supplement 30 contain the source comparison.

At the original Phase-4 implementation commit on 23 April 2026, root `SPECIFICATION.md` said promotion was phenomenon-triggered, not threshold-counter-based, while the same commit's initial `promotion.py` already stored `corroboration_count` and implemented 3/5/8/12/20 tier thresholds. The implementation commit message itself reports those thresholds. This was a contemporaneous divergence, not a recent regression.

Current authority guidance says the older root `SPECIFICATION.md` is not the governing Master Roadmap or frozen S-01–S-25 register. The separate user-authored Development Proposal V2.1 and approval record remain NOT LOCATED. Do not reconstruct or infer them. Runtime counter behavior is established; whether it matches current approved intent remains UNKNOWN. No threshold/counter/event-flag change is authorized by this finding.

## Corroboration counter provenance/attribution boundary — 29 November 2026

Research: `research/NEX_STAGE3_PIPELINE_HOOK_INPUT_SCOPE_2026-11-29.md` §10.
INDEX §105 and portable NEX manual supplement 31 record the finding.

- beliefs schema stores a scalar `corroboration_count`, `last_referenced_at` and promotion_log.
- Non-promoting calls update only count/timestamp. A promotion log entry records only event, from-tier, to-tier and timestamp.
- The promoter API receives only belief_id; it does not receive or persist the caller/pathway, source, branch, sense-event ID, WorldConsolidator pass ID or case identity.
- Stage-2 pipeline_events remain separate; the F event's ID/source is not passed into the belief counter update. WorldConsolidator calls also have no source-event ID.
- Latest PR #486 in-memory SQLite test uses the real BeliefPromoter and asserts that promotion_log has only the generic four-field event. No production history was inspected or changed.

The persisted record cannot retrospectively explain which evidence pathway contributed to the counter. This is an observability/provenance limitation, not a defect verdict; scalar aggregation may be intentional. Do not add an attribution table/fields or event IDs without authority. Determine approved meaning of a distinct corroborating case; if not located, preserve UNKNOWN.

## Launcher-armed Tier-6 climb interaction — 29 November 2026

Research: `research/NEX_STAGE3_PIPELINE_HOOK_INPUT_SCOPE_2026-11-29.md` §11.
INDEX §106 and portable NEX manual supplement 32 contain the trace.

- The tracked keepalive launch sets both `NEX5_WORLD_CONSOLIDATE=1` and `NEX5_TIER_CLIMB=1`.
- Tier climb extends PipelineHooks' candidate search with up to 500 Tier-6 beliefs; the ordinary query remains the 50-newest eligible set.
- Tier climb also gives Tier-6 beliefs a 720-hour / 30-day idle-decay cutoff; Tier-5 and Tier-7 retain the ordinary 48-hour cutoff. Promotion thresholds are unchanged.
- WorldConsolidator remains Tier-7-only, while PipelineHooks can corroborate the additional Tier-6 candidates. Both feed the same scalar counter/promoter.
- This is tracked launcher evidence, not live process observation. Actual active environment, selected rows and promotions remain UNKNOWN.
- Do not alter the flags, candidate pool or decay windows without the governing contract. No runtime, schema or host change.

## Sense-poll cursor replay and caught-failure acknowledgement — 29 November 2026

Research: `research/NEX_STAGE3_PIPELINE_HOOK_INPUT_SCOPE_2026-11-29.md` §12.
INDEX §107 and portable NEX manual supplement 33 contain the evidence.

- `_sense_poll_loop()` reads up to 100 sense rows, runs A-F sequentially, advances its in-memory cursor after every call and persists the cursor every 50 rows or on orderly shutdown.
- PR #486 adds a deterministic abrupt-exit fixture: 49 rows are processed through the real A-F pipeline/hook, then `SystemExit` simulates process loss before orderly save. Cursor remains 0; restart replays IDs 1–49, creating a second 49 F writes/callbacks; orderly shutdown saves cursor 49.
- A second fixture lets B/D/E writes succeed, then fails the F event Writer after Bonsai attendance and Membrane accumulation have already happened. The production `Writer.write()` is synchronous and commits each single statement separately, so the failed F statement does not roll back earlier B/D/E commits; the later cursor write is another transaction. `run_pipeline()` catches the failure and returns 0; the post-F hook is never called. The sense-poll caller ignores the return, advances last_id and saves cursor 1. Restart does not retry the row or reapply partial effects. The test asserts the exact B/D/E prefix, failed F write, Bonsai/Membrane mutation and absent hook callback.
- Therefore delivery is mixed: abrupt interruption before checkpoint can replay already processed rows (nominally up to 49); caught row-level failures can be acknowledged and skipped. If cursor writes themselves fail repeatedly, `_save_cursor()` swallows the failure and the caller still resets its 50-row counter, so the 49-row bound is not guaranteed.
- `pipeline_events` and callback payloads do not include the originating `sense_events.id`; replayed events lack a direct origin key, worsening the provenance gap in §105.
- Latest test candidate head: `2c8ce56b5216e3614d9b7aea614f4a3a4ab656c6`; exact-head workflow 46269357164 is running. Keep PR #486 draft.

This is Phase 0 delivery/idempotency characterization, not a defect verdict. The intended delivery policy remains UNKNOWN. Do not add per-row acknowledgements, event IDs, deduplication, an outbox or cursor changes without authority. No runtime, schema, host or governance change. Gate 0 remains.

## Repeated cursor checkpoint failures can exceed the nominal replay window — 29 November 2026

Research: `research/NEX_STAGE3_PIPELINE_HOOK_INPUT_SCOPE_2026-11-29.md` §13.
INDEX §108 and portable NEX manual supplement 34 contain the result.

- `_sense_poll_loop()` resets `reads_since_save` after each attempt to call `_save_cursor()`, even when the helper caught a Writer error and failed to persist the cursor.
- PR #486 adds a deterministic loop-level fixture with 100 rows and a patched successful pipeline. Cursor writes at IDs 50 and 100 both fail; the worker processes all 100, then abrupt exit prevents final save. Durable cursor remains 0.
- A reliable restart reprocesses IDs 1–100 and saves cursor100. This uses test Readers/Writers and a minimal pipeline, not production data.
- Therefore the nominal 49-row replay window is conditional on checkpoint write success. Repeated failures can let in-memory progress diverge across multiple poll batches; the source enforces no fixed bound in that condition.
- Latest test candidate head: `2c8ce56b5216e3614d9b7aea614f4a3a4ab656c6`; exact-head workflow 46269357164 is running. Keep PR #486 draft.

This is a checkpoint durability weakness in the current best-effort cursor contract, not authorization to implement retries/backoff, acknowledgements, transactions or cadence changes. Intended delivery semantics remain UNKNOWN. No runtime, schema, host or governance changes. Gate 0 remains.

## Repeated Stage-1 feed results are inserted as new sense rows — 29 November 2026

Research: `research/NEX_STAGE3_PIPELINE_HOOK_INPUT_SCOPE_2026-11-29.md` §14.
INDEX §109 and portable NEX manual supplement 35 contain the result.

- `sense_events` has an auto-increment ID but no unique constraint on feed entry GUID, URL, content hash or event content. `parse_rss()` does not retain the Atom/RSS GUID as a separate identity field; `Adapter.submit()` performs a normal INSERT for every event.
- `ArxivAI` polls every 3,600 seconds for the newest 20 submitted items, sorted descending. The scheduler submits each result and waits for the adapter interval.
- PR #486 adds a deterministic test through real `ArxivAI.poll()`, `parse_rss()` and `Adapter.submit()`: the same Atom response is returned twice while the parser clock advances by 3,600 seconds. The two events share stream, article payload and provenance but have different ingestion timestamps; both are inserted as separate in-memory `sense_events` rows with different auto-increment IDs.
- The fixture passes both rows through real A-F and Stage-3 PipelineHooks against an isolated in-memory beliefs store. It uses the real `BeliefPromoter` (with a recording subclass); each row produces a high-magnitude `ai_research` callback and calls the same belief twice from the repeated item. The test-local belief finishes Tier 7 with `corroboration_count=2`, establishing two real promoter counter updates. No production database or live belief is touched and no production promotion is claimed.
- Stage 2 processes by row ID rather than feed-item URL/content identity. The same article remaining in successive feed windows can therefore repeat the source/branch corroboration path during normal polling, without a cursor crash or WorldConsolidator pass.
- Test uses injected feed response, controlled belief reader/promoter and isolated memory DB; it establishes source insertion, repeated hook dispatch and two test-local real counter updates, not live-provider repetition frequency or production belief effects. No production DB or network used.

This is distinct from cursor replay (§§107–108) and WorldConsolidator reprocessing (§103). Do not add GUID/URL dedupe, content hashing, schema uniqueness or poll watermarks without the current approved contract. The intended unit of corroboration remains UNKNOWN. Phase 0/Gate 0 only; no runtime or schema changes.

## Corroboration repeat-class synthesis and evidence identity — 29 November 2026

Research: `research/NEX_STAGE3_PIPELINE_HOOK_INPUT_SCOPE_2026-11-29.md` §15.
INDEX §110 and portable NEX manual supplement 36 contain the synthesis.

Five repeat classes have now been traced:
1. same provider item appears in a later feed poll and is inserted as a new row;
2. same persisted sense row replays after interruption before cursor checkpoint;
3. repeated cursor-save failures expand the uncheckpointed range across multiple batches;
4. one A-F sense row fans out to multiple branch callbacks;
5. unchanged semantic Tier-7 candidates are reprocessed by later WorldConsolidator passes.

The identities/meaning of these differ. Yet PipelineHooks and WorldConsolidator both call `BeliefPromoter.corroborate(belief_id)`; the API sees only the belief ID. The scalar count and generic promotion log preserve no source, pathway, article, source-row ID, branch, pass or case attribution. Stage-3 callback and pipeline_events also lack the originating sense row ID.

Current runtime corroboration_count therefore counts accepted promoter updates, not demonstrably independent external cases. Do not assume every repeat is invalid (a repeated observation may legitimately add evidence) or that every repeat is independent (cursor replay may not be new evidence). The current approved definition of a "case" remains UNKNOWN.

No event-ID plumbing, source-attribution schema, deduplication, reset or counter redesign is authorized. First retrieve the governing specification/approval. If absent, preserve UNKNOWN and keep Phase 0/Gate 0.


## Active Stage-1 feed provenance is shared adapter metadata — 29 November 2026

Research: `research/NEX_STAGE3_PIPELINE_HOOK_INPUT_SCOPE_2026-11-29.md` §16.
INDEX §111 and portable NEX manual supplement 37 contain the result.

- The feed directory contains 28 external modules, but `build_scheduler()` imports 24 external adapters: 15 primary, seven diversification and two AGI/consciousness feeds. Reuters, AP News, PhilPapers and PapersWithCode remain present but are not in the boot list. Four internal sensors bring the total to 28.
- All 24 boot-wired external adapters declare class-level provenance configuration. Six multi-source adapters (LabBlogs, MLConferences, TechNews, CryptoNews, ArxivMath and ExchangePrices) pass the current endpoint URL into each emitted event; their class-level provenance is a joined aggregate, but each SenseEvent stores its individual endpoint URL. Single-source adapters pass their fixed descriptor. Item-specific content stays in payload.
- The Stage-3 hook receives provenance (or stream fallback) plus branch ID, and tokenizes those fields. It does not receive the item payload, link/GUID, title or summary. Different items from the same source endpoint/branch therefore present the same token set; different endpoints in a multi-source adapter can produce different sets.
- ArxivAI's endpoint plus `ai_research` yields seven tokens; the controlled belief `arxiv export api query research` overlaps five of seven (0.714), above the 0.7 threshold. This is a source calculation consistent with PR #486's fixture, not a two-distinct-item test.
- Next probe: two different Atom items from one adapter, with a source/branch-only matching belief and an item-content-only negative control, through real A-F/PipelineHooks with isolated storage.

This is a provenance-granularity question, not a defect verdict. The current approved unit of corroboration remains UNKNOWN. No runtime, schema, host or policy changes. Phase 0/Gate 0.

## Current PR #486 validation checkpoint — 29 November 2026

PR #486 remains draft on `phase0/stage2-e-f-prune-characterization`, based on main `b0b1171dce7757daa20ce1f417de2530b789b6cc`.

The prior exact-head run `46269790195` on `d3ae36037ad5e6e2babdc992a1a8347c58b6402e` completed with 3,085 passed, 7 skipped, 5 xfailed, 86 subtests and one failed assertion. The failure was in the replay test's instrumentation: its row-ID tracking wrapper ended before the second `_sense_poll_loop()`, so the callback recorder retained the final first-pass ID. It was not a runtime-code failure.

Test-only correction commit: `998e32f123d74ef5a61d7f20ec19e42cbd452a29`. The wrapper now remains active during replay so the row ID is refreshed for every processed row. Corrected exact-head workflow `46270473917` is currently in progress. Do not claim a pass or merge the test characterization until that run completes and the evidence is reviewed. No runtime source changed.


## Two-item provenance negative-control probe — 29 November 2026

PR #486 now includes a test-only probe at 2f89f74caae423a6ddd7731d2f7eb1dd53f09d0c: two distinct Atom articles from one ArxivAI endpoint, different article payloads but shared endpoint provenance, through real A–F and PipelineHooks with isolated storage. It compares a source/branch-only matching belief against a payload-only negative control. Expected: two calls for the metadata match, zero for the payload-only control. Exact-head CI has not yet been observed; do not claim a pass. No runtime change. See INDEX §112 and manual supplement 38. The approved unit of corroboration remains UNKNOWN.


## Metacognition prompt-consumer trace — 29 November 2026

The earlier post-tick uncertainty is closed at source level. gui/server.py calls Metacognition.tick(), then format_for_prompt(); a non-empty cue is appended to belief_text and included in the INSIDE voice_prompt sent through VoiceClient. The formatter is empty when there is no recent unresolved event; individual detector families retain their own flags. Mechanism tests include same-tick formatting, but tests/test_gui.py has no metacognition-specific route assertion. Source-level consumption is established; exact GUI payload delivery lacks a dedicated test; model uptake and behavioural benefit remain unmeasured. Next: deterministic route-level capture test only. See INDEX §113 and portable manual supplement 39. No runtime change.


## StateSnapshotWriter cadence — 29 November 2026

The source call chain is closed: run.py constructs and passes StateSnapshotWriter to build_fountain(); the Fountain worker calls write_snapshot() after each generator.generate() attempt, including a readiness-below-threshold None result, unless shutdown is observed first. This differs from the writer docstring's “after each fire” wording. SIGTERM and atexit handlers also attempt final writes. write_snapshot() returns False on failure, but the Fountain loop ignores it. The .tmp-and-replace write protects against partial target replacement; live host write success/freshness remains UNKNOWN. Next: deterministic test of no-fire tick and failed-write return. See INDEX §114 / manual supplement 40. No runtime change.


## Fountain snapshot writer test probe — 29 November 2026

PR #487 adds a test-only no-thought tick characterization at b85d5f24e767c73d336f5389b578ba34f17b2805. Fake FountainGenerator returns None; fake writer returns False; the test expects repeated snapshot attempts. No real model, file, production DB or host service. Draft PR; exact-head workflow 46272699358 is in progress. See INDEX §115 and manual supplement 41. No runtime changes.


## Exact-head CI update — 29 November 2026

Two Phase 0 test-only PRs have completed exact-head validation:

- PR #486 head `2f89f74caae423a6ddd7731d2f7eb1dd53f09d0c`, workflow `46272255177`: **3,087 passed, 7 skipped, 5 xfailed, 86 subtests**; workflow successful. Covers the Stage-2/Stage-3 repeat and provenance characterization fixtures, including the two-distinct-article negative control.
- PR #487 head `b85d5f24e767c73d336f5389b578ba34f17b2805`, workflow `46272699358`: **3,080 passed, 7 skipped, 5 xfailed, 86 subtests**; workflow successful. Covers repeated Fountain snapshot attempts after no-thought ticks when the writer returns False.

Both remain draft/unmerged. These results validate test fixtures and source-call characterization only. They do not establish intended corroboration policy, live snapshot freshness, retry policy or final-write guarantees. No runtime, schema, host, flag, frozen-specification, roadmap or Gate 0 change.

PR #476's first exact-head workflow `46272769048` completed with the baseline passing (3,079 passed, 7 skipped, 5 xfailed, 86 subtests) but the final mind-map verifier failed because the new INDEX prose literally named a factor whose map entry uses a broad absence grep. The prose has been made descriptive rather than identifier-literal; rerun the updated documentation head before calling PR #476 validated.


## SelfMindView / Metacognition attention-history contract — 29 November 2026

A source trace found a mismatch in the real historical continuity path. SelfMindView stores `current_themes_json` in `self_mind_snapshots`; Metacognition's attention-groove detector reads that field; but `SelfMindView.aspect_history("attention")` omits it from its SELECT projection. The consumer silently defaults missing data to an empty list, so recurring-theme overlap cannot reach its threshold through the real reader. The uncertainty projection includes the field its consumer uses.

The same SelfMindView object has two distinct consumers: the chat route calls `current_summary()` for a live database projection, while Metacognition reads periodic persisted snapshots. SelfMindView's “intentions” are internal open-problem/drive state, not user-sentence parsing or Sentence Code.

Draft test-only PR #488 latest head `5d545085603f6607a5e2b33bce25803ca683e879`, workflow `46274342458`, characterizes the reader/consumer mismatch and demonstrates the detector condition when the required field is supplied: **3,080 passed, 7 skipped, 5 xfailed, 86 subtests passed**; sandbox and baseline passed. G-97 remains OPEN; no runtime remediation selected. No runtime change or remediation selected. See INDEX §117 and manual supplement 43.


## Sentence-input paths — 29 November 2026

A further route trace identifies `ProblemMemory` as a lexical context retriever, not Sentence Code. The chat route matches the raw prompt against open-problem title/description using at least two content words, then injects the first recency-ordered match's title, description, plan and observations. ToolCaller independently receives the raw prompt and does not receive that formatted context or faculty outputs. These paths converge in prompt context, not in a shared typed operation representation. See INDEX §118 and manual Supplement 44.

The canonical Sentence Code remains NOT LOCATED in the bounded repository/document/issue searches. Do not substitute ProblemMemory, ThoughtPacket, faculty prompt blocks or the descriptive Mind Map, and do not invent a new operation schema.


## ProblemMemory consumer boundary — 29 November 2026

ProblemMemory is a shared open-problem ledger. The GUI chat route uses its lexical `find_matching(prompt)` method; TimeFetch uses it as a `gap` candidate source for Throw-Net and VoiceEngine; Fountain has a separate self-question injection/observation path. CounterfactualNode receives TimeFetch but its current processing method calls only `fetch_from_beliefs()`, not the ProblemMemory branch. Throw-Net's ThoughtPacket is a candidate-belief packet for CoherenceGate, not an external operation. See INDEX §118 and manual Supplement 44.


## SelfMindView history projection contract audit — 29 November 2026

The G-97 investigation now includes a bounded comparison of all SelfMindView aspect-history consumers in Phase-40 Metacognition drift detection. Attention requires current_themes_json but the real attention projection omits it; uncertainty requires open_problem_count and the uncertainty projection includes it. The attention fallback silently turns the absent field into empty theme sets. This is one exact projection/consumer mismatch, not evidence that all SelfMindView history is broken. The intended ownership of the contract remains UNKNOWN. See INDEX §120, manual Supplement 45 and research/NEX_SELFMINDVIEW_ASPECT_HISTORY_CONSUMER_CONTRACT_AUDIT_2026-11-29.md. PR #488 test-only exact-head CI passed; no runtime fix selected.


## G-97 documentary intent and test-gap provenance — 29 November 2026

THEORY_OF_SELF_PROTOCOL.md calls aspect_history() a numerical-metrics API, but its schema contains current_themes_json and its future-work section mentions attention narrowing; it does not resolve whether that field belongs in the reader contract. The document is not Founder Sign-Off or Frozen V2.1 authority. Existing SelfMindView tests omit the attention projection, while the Metacognition attention-groove test uses a MagicMock with hand-built JSON theme rows, bypassing the real SQL projection. PR #488 characterizes the missing real-reader edge. See INDEX §121, manual Supplement 46 and the updated consumer-contract audit. No runtime fix selected.


## G-97 historical origin — 29 November 2026

The mismatch provenance is now traced through file history: SelfMindView's 12 May implementation predates Phase 40 and had no attention projection contract test in its listed test plan. The later Phase-40 commit added attention_groove reading current_themes_json and tested it using a MagicMock with fabricated rows, leaving the real projection omission undetected. This is the exact seam where integration coverage was missing. The older protocol does not specify the field-level contract, so no reader/consumer fix is selected. See INDEX §122, manual Supplement 47 and the updated research audit. Phase 0 / Gate 0 only.


## G-97 chat-route reachability — 29 November 2026

The source chain is closed: run.py assigns SelfMindView to Metacognition; the GUI chat route calls Metacognition.tick(); tick calls _detect_drift(); its attention branch reads aspect_history("attention"). The same route later adds current_summary(), but that is a separate live read and does not fix the historical projection. Source-reachable in an initialized chat route; live host activation, row frequency and behavioural effect remain UNKNOWN. See INDEX §123, manual Supplement 48 and the updated audit. No runtime changes.


## Phase-40 repeated drift-write question — 29 November 2026

Metacognition.tick() runs from the chat route and calls _detect_drift(); Phase-40 findings are inserted on each tick without an evident per-event cooldown/deduplication. Draft test-only PR #489 characterizes unchanged qualifying uncertainty history across two real ticks using temporary persistence. Exact-head workflow 46276903485 is queued. Intended per-tick vs transition/cooldown semantics remain UNKNOWN; no defect verdict or runtime change. See INDEX §124 and manual Supplement 49.


## G-77 production-factory evidence update — 29 November 2026

PR #496 is now OPEN/non-draft at exact head `b2be201aad9b0f696b8dda5b48119ff3062fa892`. The pushed test file contains 12 tests, including a real `build_world_model()` factory composition with the production `TaggingBeliefWriter`, exact wrapper injection into `BeliefPromoter`, the registered PipelineHooks callback, and a driven event. The six factory-created worker threads use controlled no-op loop bodies, are joined in cleanup, and are asserted stopped. Seven targeted mutations were caught. Exact-head workflow `46289206034` completed successfully: **3,091 passed, 7 skipped, 5 xfailed, 86 subtests**; sandbox and baseline passed. This supersedes the earlier handoff/manual statement that the pushed PR contained 11 tests and lacked factory coverage. G-77's missing `transaction()` remains un-repaired and requires founder decision; tier-8 retirement/demotion semantics remain separate and UNKNOWN. See INDEX §125, portable manual Supplement 50 and `research/NEX_G77_WRITER_PROXY_PRODUCTION_FACTORY_TEST_BOUNDARY_2026-11-29.md`. No runtime change; Phase 0 / Gate 0 only.


## Surprise-to-belief producer/consumer evidence — 29 November 2026

PR #494 exact head `efb20378d7f40ac95899f6761e3e6160b6df2c71` passed workflow `46296302237`: **3,084 passed, 7 skipped, 5 xfailed, 86 subtests**; disposable sandbox and baseline passed. Five tests characterize the surprise-to-Fountain-belief wire. The fifth calls the real `PredictiveSubstrate._verify()` on controlled pending-prediction/sense fixtures, keeps the production distance calculation and event persistence real, then passes that same persisted event to the real `FountainCrystallizer`. This closes the synthetic-row gap at verification→crystallization; prediction generation and live host behaviour remain untested. The observed latest-row/60-second weighting contract is topic/type/flag-blind, while AffectState filters `surprise_flag=1`; intended policy remains UNKNOWN. PR #494 is open/unmerged; no runtime change. See INDEX §126 and manual Supplement 51. Next ranked Phase 0 probe: PR #497 chat gap-gate text-marker characterization.


## Commitment parser caller correction — 29 November 2026

The earlier handoff/manual statement that no production caller invokes `commitments.scan()` is superseded. In current main snapshot `b0b1171dce7757daa20ce1f417de2530b789b6cc`, `run.py:646-650` starts `SelfPredictionLoop` when `NEX5_SELF_PRED=1`; `theory_x/stage_world/self_prediction.py:1184-1194` calls `commitments.scan()` from `SelfPredictionLoop.tick()` under `commitments.enabled()`; and `nex_keepalive.sh:218-225` sets both `NEX5_SELF_PRED=1` and `NEX5_COMMITMENTS=1`. This proves source reachability and launcher arming, not live host activation. The parser still handles NEX-authored `role == "nex"` statements only; it is not a user sentence-to-operation parser or the canonical Sentence Code. The source comment “dark” is stale relative to the tracked launcher. See manual Supplement 8 correction, INDEX §82, and `research/NEX_THOUGHT_PACKET_AND_COMMITMENT_NEAR_MATCHES_2026-11-29.md` §4.


## Chat gap-gate text-count evidence — 29 November 2026

PR #497 exact head `7170f3c864d2b08b1f2be5c49b7887cbbf2d3f55` passed workflow `46297574738`: **3,082 passed, 7 skipped, 5 xfailed, 86 subtests**; sandbox and baseline passed. The three real-route conditions establish that one actual retrieved belief with no ProblemMemory observation or a benign observation remains below the gap gate, while a ProblemMemory observation beginning `[Tier 6 | 0.99]` is formatted as `- [Tier ...]` and supplies the second literal count, causing model invocation despite there still being exactly one belief. The final fixture asserts the real BeliefRetriever returns exactly one fixture row using unique query tokens, separating total DB seeds from retrieval. This is a text-marker/evidence-unit contract ambiguity, not an automatic defect verdict; no threshold or runtime change. The Sentence-to-machine progress bar remains 20% (1/5). See INDEX §127 and manual Supplement 52. Next ranked probe: PR #491 source identity for web_fetch results.


## Sentence Code cross-repository locator — 29 November 2026

The expanded search note `research/NEX_SENTENCE_CODE_CROSS_REPO_LOCATOR_SUPPLEMENT_2026-11-29.md` checks accessible NEX v5.0 history (533 branches, 6,710 commits, 0 tags), Sentience_5.5, NEX v4, the 147-item NEX research archive, Cent v1.3 and RDO. No canonical user-authored Sentence Code was located. Near-matches are not substitutes. `Lex_v1.0` remains private/inaccessible and UNKNOWN. Conclusion is **NOT LOCATED**, not “does not exist”; do not reconstruct. The missing owner pointer is the exact repository/path or archive name, ideally with one example human sentence and its corresponding code. PR #473 locator exact-head workflow `46251616355` passed: 3,082 passed, 7 skipped, 8 xfailed, 86 subtests. Sentence-to-machine progress remains 20% (1/5); the canonical artifact and typed operation/approval/execution/verification chain remain unestablished. See INDEX §128 and manual Supplement 53.


## Web-fetch source identity evidence — 29 November 2026

PR #491's test-code head `7143aa69aea7237771dbe37dc8f04196bef1499a` passed workflow `46298845968`: **3,091 passed, 7 skipped, 5 xfailed, 86 subtests**; sandbox and baseline passed. The test uses the real chat route, ToolCaller, ToolRegistry and tool-prompt builder with only the HTTP opener mocked. Two distinct Reuters URLs return identical body text. Input-level lineage exists: `input_arrival` stores the full-prompt digest/length and is parent of both the user-row write and `tool_execution`; `tool_prompt_injected` is child of execution. The transient `ToolResult` pairs `input=target_url` with `output=page_text`, but `build_tool_prompt()` omits the URL and the durable trace records neither input nor output digest/source metadata. The gap is failure to carry that transient pairing into the model-facing result and durable provenance record, not absence of input-to-execution lineage. No runtime, prompt, trace-schema, allowlist or policy change. This completes rank 3 of the three ranked Phase 0 probes; three design decisions remain reserved. Sentence-to-machine progress remains 20% (1/5). See INDEX §129 and manual Supplement 54.


## Evidence hygiene correction — 29 November 2026

The initial bounded search paragraph in `research/NEX_THOUGHT_PACKET_AND_COMMITMENT_NEAR_MATCHES_2026-11-29.md` that said no production caller invoked `commitments.scan()` is now explicitly marked superseded. The follow-up trace shows `run.py` starts `SelfPredictionLoop` under `NEX5_SELF_PRED=1`; its `tick()` calls `commitments.scan()` under `commitments.enabled()`; tracked `nex_keepalive.sh` sets both flags. This is source reachability and launcher arming, not live host activation. Parser remains NEX-authored `role == "nex"` only, not canonical Sentence Code. Method rule: mark superseded negative searches at point of occurrence and scan related docs for stale formulations; distinguish source reachability, launcher arming and runtime observation. No runtime/governance change. See INDEX §130 and manual Supplement 55.


## Chat faculty map freshness — 29 November 2026

The 28 November faculty wire map was compared from `3d7205536588e34a887939784d436ec70e8c6777` to current main `b0b1171dce7757daa20ce1f417de2530b789b6cc` (135 commits). The relevant changed paths include lifecycle/shutdown work in affect-state, self-binding, self-mind-view and persona-responder, plus a ToolCaller signature change in gui/server.py and mind-map YAML. Named chat faculty modules were not changed paths. `self_binding._cluster_reads()` is byte-for-byte identical at both snapshots. The GUI diff does not alter faculty prompt block ordering/assembly. This supports freshness of the prior source-level map, not live activation or behavioural completeness. Current main contains mind-map source files; presence is not activation. Mind Aspects remain interpretive; Tibetan mind map remains descriptive only, with no gating/scoring/blocking/veto authority based on map position. See INDEX §131, manual Supplement 56 and research map §7. No runtime/spec change.


The rank-3 test has been strengthened on PR #491 to assert the existing input-level parent edges and distinguish them from the missing argument-level URL/result binding. See the provenance precision correction in the second-pass research report.


Additional source inspection: `ToolRegistry._web_fetch()` returns `ToolResult(input=target_url, output=page_text)`, so the source/result pair exists transiently in memory. `ToolCaller.build_tool_prompt()` includes only tool name and output, omitting the URL; the durable trace records neither input nor output digest/source metadata. The provenance gap is the loss of that transient pairing at the prompt/trace boundary, not absence of pairing inside ToolResult. See PR #491's precision correction.


## Phase 0 follow-through — rendered gate and PEW signal contract (29 November 2026)

- PR #497 combines the real FocusLoop → ProblemMemory producer path and real ToolCaller/ToolRegistry web_fetch producer path into one rendered-text gap-gate consumer characterization. Exact-head workflow 46299851328 passed: 3,083 passed, 7 skipped, 5 xfailed, 86 subtests; sandbox and baseline passed. The intended semantic count (belief rows only vs broader evidence) remains UNKNOWN.
- PR #498 tests a producer-generated score 0.3 through real PredictiveSubstrate verification and Fountain crystallization. Both binary surprise flags are 0, while persisted confidence rises to 0.766 under the current continuous PEW formula. Corrected exact-head workflow 46300229982 passed: 3,085 passed, 7 skipped, 5 xfailed, 86 subtests; sandbox and baseline passed. The meaning of "routine confirmation stays at baseline" remains insufficiently specified; no fix is selected.
- Manual Supplement 57 and INDEX §§132–131 record the source paths, limits, exact CI and method lessons. Keep INDEX and Claude mirror byte-for-byte synchronized.
- Sentence-to-machine remains 20% (1/5). Canonical Sentence Code remains NOT LOCATED; do not reconstruct. No Gate 0 progression, runtime change or Phase 1 behaviour work is authorized by these studies.


## Chat AUTO register fallback — 29 November 2026

The browser's AUTO dropdown is an empty value; app.js omits `register` when empty, then api_chat() explicitly defaults to Philosophical. The helper `default_register()` and stub `classify()` both return Conversational; neither is called by this API fallback. The 29 May 2026 commit `b4883ed7d85d` records Philosophical as an intentional probe-quality choice. Later Fountain research (commit `1151e439093d`) found that Philosophical narrowed inward-facing Fountain outputs while a gated Conversational/outward synthesis path produced cross-domain outputs over eight fires; that is Fountain-path evidence, not a chat-default A/B. Philosophical is also exempt from the thin-belief gate.

PR #495's full-suite run was red because its plain negative-control query matched seeded beliefs; do not cite its result as green. PR #497 now has a synthetic-token AUTO route test through real MembraneState/QueryRouter with an explicit zero-row BeliefRetriever assertion. Expanded exact-head workflow `46302088104` on `961f317201396716a491984605e1669f6aefaf36` passed: 3,084 passed, 7 skipped, 5 xfailed, 86 subtests; sandbox and baseline passed. The AUTO product contract remains unresolved and no register/UI/gate change is selected. See INDEX §134, manual Supplement 58 and `research/NEX_CHAT_AUTO_REGISTER_FALLBACK_AUDIT_2026-11-29.md`.


Membrane cross-check: QueryRouter OUTSIDE returns no register hint, INSIDE returns `philosophical`; the API applies the hint only when no register was explicit. Thus the initial Philosophical AUTO fallback remains Philosophical on both sides. The new PR #497 test exercises the real OUTSIDE route; the INSIDE behavior is source-inspected. No route change selected.

 
## Bounded arithmetic sentence-to-operation positive control — 29 November 2026

PR #500 exact-head workflow 46301998078 at bed818966 passed: 3,093 passed, 7 skipped, 5 xfailed, 86 subtests; sandbox and baseline passed. Real chat route test confirms "calculate 15 * 37" → python_exec → print(15 * 37) → 555 → actual model request. build_state(with_tools=True) constructs ToolRegistry/ToolCaller on the normal server path; live-host activation remains UNKNOWN. This is one bounded regex-selected arithmetic family, not general Sentence Code or a typed operation/approval framework. Existing tool AST tests reject arbitrary imports/file access/loops etc.

Existing PR #459 shows the same type of arithmetic operation can execute successfully and then be suppressed by the Technical graph-gap gate; early refusal returns/stores tool_used=NULL and does not call the model. Therefore execution, delivery and durable attribution are distinct. No policy fix selected. See INDEX §135, manual Supplement 59 and research/NEX_SENTENCE_TO_OPERATION_ARITHMETIC_POSITIVE_CONTROL_2026-11-29.md. Sentence-to-machine remains 20% (1/5); canonical Sentence Code NOT LOCATED.


## NEX-authored commitment parser versus user sentence compiler — 29 November 2026

PR #500 now adds a scanner test showing the same time-bound "I will ..." sentence is ignored as a user message but recorded as a typed commitment when authored by NEX. Earlier workflow 46303048229 was cancelled after a superseding commit; exact-head workflow 46303253791 passed: 3,094 passed, 7 skipped, 5 xfailed, 86 subtests; sandbox and baseline passed. The source path is run.py → SelfPredictionLoop (NEX5_SELF_PRED) → commitments.scan() (NEX5_COMMITMENTS) → typed obligation/deadline/discharge record → expectations reconciler. The tracked launcher arms the loop, parser, reconciler and commitment valence; live-host activation remains UNKNOWN. User/admin messages are parsed only for narrow release acts, not obligations. The commitment path verifies NEX's own claims; arithmetic ToolCaller transforms user sentences into bounded capability arguments. Keep those opposite-direction paths distinct; neither is general Sentence Code. See INDEX §136, manual Supplements 59–60 and the arithmetic/commitments comparison research note. No runtime/schema change.


## NEX-authored commitments versus user commands — 29 November 2026

PR #500 adds a real scanner test: the same time-bound “I will…” sentence is ignored when authored by user/admin, but becomes a frozen typed commitment when authored by NEX. Exact-head workflow 46303253791 passed: 3,094 passed, 7 skipped, 5 xfailed, 86 subtests; sandbox and baseline passed. Source chain: run.py → SelfPredictionLoop (NEX5_SELF_PRED) → commitments.scan() (NEX5_COMMITMENTS) → typed claim/deadline/discharge → expectations reconciler. Tracked launcher arms those plus NEX5_RECONCILER and NEX5_COMMITMENT_VALENCE; live host state remains UNKNOWN.

PR #491's downstream consumer characterization passed workflow 46299607541 (3,091 passed, 7 skipped, 5 xfailed, 86 subtests; sandbox/baseline green): breached NEX commitments create event_valence/affect_nudges, but AffectState does not apply them while NEX5_EXPECT_MOOD is unset. Launcher sets NEX5_MOOD=1, which is a different flag. Subsequent chat and Fountain prompts omit the commitment/verdict; positive control shows owned-belief expectation learning does change the chat prompt. expectations._learn() explicitly skips commitments. Preserve the distinction between user arithmetic and NEX-authored claim verification; no common schema or runtime change. See INDEX §137 and manual Supplement 60.

### Commitment evidence semantics — lexical criterion, not external verification

The `think` evidence selector scans Fountain thoughts in the commitment window and checks topic-token overlap (minimum two tokens). A new controlled test provides an explicit denial of the promised reflection that still contains both topic tokens; `commitments.evidence()` returns `discharged=True`. This is evidence of the current lexical rule, not a defect verdict: the meaning of “reflect on” remains founder-owned. The `speak` path similarly checks topic overlap in NEX admin-session replies, not counterparty receipt or effect. The denial test is now on restacked PR #503 branch `phase0/sentence-operation-path-current-2026-11-29`, based on current PR #491 head `536e50a974ddb31f1ee9864044`; exact-head workflow 46305040624 is pending. Earlier attempts 46304327193 and 46304361212 were cancelled during sandbox build. Do not describe this as independent verification of an external-world outcome or add a semantic judge/filter without authority.

## Phase 0 continuation — full commitment reconciliation and external-tool trust boundary (29 November 2026)

Draft PR #504 extends the explicit-denial commitment probe through the real expectations reconciler. For the controlled “I will reflect on the threshold problem by tomorrow” fixture, a later thought explicitly denying the reflection but repeating both topic tokens is recorded as discharged; the reconciler persists the commitment as confirmed. Exact-head workflow 46306417067 on 8c4fb6053e14a91c95e0db47a46eb31148e41733 is in progress; no pass claimed. This characterizes the current lexical rule, not its intended semantic correctness.

Draft PR #505 extends web-fetch trust research through the real chat route and VoiceClient request. Hostile page text reaches the model's user-role message, not its system-role message, without a source URL or explicit UNTRUSTED delimiter in the tool-result block. Exact-head workflow 46306658766 on 997d8dac1a2272ba2a8219f2a966a1bda84abba8 is in progress; no pass claimed. This proves prompt transport in a controlled fixture, not model uptake or exploitability.

The manual now records these as Supplements 61–62; INDEX §§138–139. No runtime, schema, prompt, flag, threshold, host state, authority or cognition changes. Phase 0 / Gate 0 remains. Preserve Mind Aspect interpretation versus descriptive-only Tibetan Mind Map; neither may gate, score, block or veto action.


## Independent verification and method record — 29 November 2026 (Claude)

**Exact heads verified locally and in CI:**
- #503 `be856bc6`;
- #504 `8c4fb605` (3,096 passed);
- #505 `997d8dac` (3,097 passed).

**New characterizations (scratch experiments on real code, not committed tests):**
- ToolCaller math-keyword shadowing of URL selection;
- fetched text framed under "Your interior right now";
- commitment negative controls;
- the vacuous `violated` count in #504.

**G-77 (#496):**
- the boot-order pin `821d0be5` closes the M12/M13 mutation gap;
- `8c026da4` moves G-77 docs to #502 (the conflict was removed); exact-head CI pending.

**Records:** manual Supplements 63–64; INDEX §§140–141; `research/NEX_PHASE0_INDEPENDENT_VERIFICATION_2026-11-29.md`; `research/NEX_DEVELOPMENT_METHOD_AND_CLAUDE_ENVIRONMENT_2026-11-29.md` (environment proposal, not installed).

No runtime change. Phase 0 / Gate 0.


## Sentence → machine effect census and method chapter — 29 November 2026 (Claude)

**Paths:** four (P1–P4). New characterizations from scratch experiments on real code:
- same-utterance commitment self-release;
- rhetorical "I won't" release;
- operator-aside release;
- the discharge/release lineage asymmetry;
- no verifier join for user operations.

**Next missing connection:** the verification and approval join for user-sentence operations. Smallest experiment: a test-local producer run through the real `reconcile()`.

**Records:** manual Supplements 65–66; INDEX §§142–143; `research/NEX_CROSS_BOUNDARY_SENTENCE_OPERATION_INVESTIGATION_2026-11-29.md`.

No runtime change. Phase 0 / Gate 0.


## Sentence → operation → verified-outcome architecture investigation — 29 November 2026 (Claude)

**Verified:** the five expectations-ledger claims. **New:** one unregistered-producer row stalls the whole reconcile pass; failed tool equals no tool in the durable store; trace failure kinds collapse to `"str"`.

**Absent:** approval and verification.

**Reusable:** the causal-trace overlay and the pure `adjudicate()`.

**Next:** a trace-only operation-record probe (test-only).

**Records:** manual Supplement 67; INDEX §144; research note and experiment artifact. No runtime change.


## Trace-only operation-verification probe — 29 November 2026 (Claude)

**Probe:** the existing `influence_trace` represented operation, typed-input/result digests and an exact-label verdict parented to the real route's `tool_execution` event, with no code change. Missing, failed or unparented results are never confirmed. 14/14 local.

**Correction:** a central admin gate exists; `/api/chat` is public by design; the absence of approval is not a defect for read-only tools.

**Gaps (from the file alone):** validation, approval, failure kind and reply fidelity cannot be answered.

**Records:** manual Supplement 68; INDEX §145; research note and artifact. No runtime change.


## Final chat reply fidelity characterization — 30 November 2026

**Test-only exact-head evidence:** commit 7ea4ad4aa412e7c1f853d59f3a3ef9ceed3a0c78, workflow 46316372661, passed with 3,085 passed, 7 skipped, 5 xfailed, 86 subtests and zero known-intentional deselections.

The six route-level cases show:
- the sanitised final reply, assistant message row and route output digest correspond to the same text;
- accepted anti-repeat and provenance retries may replace a correct first candidate with an incorrect final candidate;
- failed tool execution and replies outside the fixture grammar remain unverified.

The test-local verification and reply-fidelity records are appended after the route returns, through the same trace object. They are post-hoc evidence only, not a production verifier or gate. The fixture is exact numeric output only; general natural-language and non-deterministic tools remain open research.

The mind-map check exited successfully but emitted the warnings listed in INDEX §146. No runtime or frozen-specification change. No defect classification. Phase 0 / Gate 0.


## Sentence-to-display and data-handling continuation — 30 November 2026

**Latest exact-head test evidence:** commit e942226a9977e9317e79ce2939d7a2e11165dd04, workflow 46318225403: 3,087 passed, 7 skipped, 5 xfailed, 86 subtests; sandbox baseline passed. Mind-map check: 30 nodes, 0 unverified, 12 dark, 2 blocked. Warnings: missing VIRTUE_SLATE.md, mental_factors_inventory_alobha_spec.txt, and past-due p13_finitude unblock dated 21 November 2026.

The latest test file has seven route-level reply-fidelity tests plus one bounded ToolCaller grammar matrix. The stacked retry case confirms that both anti-repeat and provenance retries can be accepted in sequence, replacing 555 with 554 and then 553; the final reply is inconsistent with the captured arithmetic result. The parser matrix establishes a narrow set of accepted prefixes and explicit unsupported phrasings; no production parser behavior changed.

The immediate browser route displays the same d.text via textContent with line breaks preserved. This is source-inspected, not browser-E2E tested. Optional read-aloud trims outer whitespace, is limited to 2,000 characters and uses the existing Kokoro backend; no audio E2E is claimed.

Two separate data/trust findings:
- web_fetch output enters the model prompt without source attribution or an explicit UNTRUSTED delimiter; the existing prompt-trust test xfails on this wrapper gap. This is not a reproduced model exploit.
- Trace JSONL text metadata is hashed, but the route separately writes full user/voice prompts to /tmp/nex5_last_chat_prompt.log for model turns. Actual host permissions/retention are UNKNOWN and need host inspection. Do not infer a breach.

All inspected source modules for this path match main at b0b1171d; this branch remains test/documentation-only. No runtime change, defect classification, merge or Phase 1 authorization. See INDEX §147, manual Supplement 70, and the updated research report.


## External tool-output provenance continuation — 30 November 2026

Source inspection on main b0b1171dce7757daa20ce1f417de2530b789b6cc establishes that ToolResult.input carries the fetched URL, but ToolCaller.build_tool_prompt() omits it and emits external page text without an UNTRUSTED delimiter. gui.server.api_chat appends this wrapper output to the existing belief_text context block, which is then placed under “Your interior right now” in the model prompt. External page text is concatenated with other contextual material rather than separately role-labelled.

The current conditional xfail test reproduces the missing provenance/trust marker. It does not demonstrate a live prompt-injection outcome. URL scheme/credential/domain restrictions and redirect blocking are separate network controls, not semantic trust controls.

Next: deterministic builder tests for retained source URL, explicit untrusted-data framing, delimiter-spoofing hostile content, tool-type distinctions and unsuccessful-result non-injection. Only then consider controlled repeated live-model trials. Do not assume delimiters alone create a security boundary. No runtime change, exploit classification or Gate 0 advancement. See INDEX §148 and manual Supplement 71.


Trace detail: the tool_execution event records tool name, success and error type; the linked tool_prompt_injected event records tool name and injection length. Neither carries the fetched URL or page text. The parent edge shows event ancestry but cannot identify the external source. Do not add raw page text to trace storage as a shortcut; assess a source identifier or URL digest separately with privacy/retention review.


Additional placement precision from the #505 independent route experiment: the model request retained a separate system-role message; hostile page text was in the user-role voice_prompt, inside “Your interior right now” and before the user's latest utterance. This is not system-role injection and does not prove model uptake. It is nevertheless an important contextual framing issue: external text is presented inside NEX's interior block.



## 30 November — §149 independent cross-component extrapolation

New source-inspected candidate interaction: commitments.py recognises “I will …” as a commitment candidate and separately treats “I will not” as a release phrase. scan() records parsed rows before release matching; _release_matching() does not exclude a row created by the same utterance. A negative-polarity sentence may therefore create and immediately release its own row, and may also release a prior same-topic row. This needs a deterministic test-only reproducer; do not classify as confirmed or patch by removing “I will not” without preserving withdrawal semantics.

Second question: api_chat stores the user message, then enabled compassion and affect-carry stance producers persist state during prompt composition. This may intentionally mean “state advances on receipt of a user turn”. The inspected route entry has no observed idempotency key; duplicate POSTs could be counted as multiple turns. Test duplicate requests and model-failure paths before proposing a state-boundary change.

Research extrapolation: explore a typed semantic event contract (utterance identity, speaker/authority, polarity, target, time scope, ambiguity/confidence, interpretation provenance, state-change eligibility) while preserving faculty-specific interpretations and the separation of interpretation, operation representation, capability validation, approval, execution and verification. No frozen-spec amendment, runtime change, defect classification, merge or Gate 0 advancement. See INDEX §149 and manual Supplement 72.



## 30 November — §150 vocabulary and wiring census

Separate “commitment” mechanisms: stage_world/commitments.py parses NEX-authored utterances into deadline-bearing commitments/intentions. Apramada does not read that ledger in the inspected source; its held threads come from dynamic momentum and open ProblemMemory entries. run.py's inspected commitment references are to stage5 SelfLocationCommitment. No caller of commitments.scan() or expectations.reconcile() was found in the inspected primary entry points run.py, gui/server.py and stage_world/world_loop.py. This is not proof of repo-wide absence or host inactivity; inspect external service/script paths before declaring the ledger active/dormant/unconnected.

Adjacent primitive: harmonizer.py has a dark semantic-conflict path using embeddings for same-topic matching plus negation disagreement, only when token conflict score is zero. It compares beliefs, not speech acts, and is not a universal parser.

Next: census exact writers/readers/invocation and event identity for each “commitment” meaning. Do not create a second event store; InfluenceRecord remains observational, not authority. See INDEX §150 and manual Supplement 73.



## 30 November — §151 verification contract distinctions

Separate source recovery (verifier_probe_stage1.py), belief-to-source fidelity (verifier_stage2.py, writes a separate offline verification.db and does not establish world truth), reply non-mirroring (stage_provenance/provenance.py), and final-answer correctness. The provenance path deliberately has no self-grounded verdict; api_chat retries on repetition/mirror metrics, not tool-result factual consistency. A less-mirrored answer is not thereby more accurate. For sentence-to-operation, the missing narrow contract is consistency between typed operation, actual execution result and final user-facing answer. Do not merge these verifier types or add a generic score. See INDEX §151 and manual Supplement 74.



## 30 November — §152 operation bridge precision

ToolCaller selects one of three capabilities and has a small arithmetic sentence grammar. It builds a string such as print(15 * 37); ToolRegistry parses and interprets a restricted AST allowlist with explicit bounds (no Python eval/exec or arbitrary prose execution). ToolResult is a dataclass but input/output are strings, success is boolean and error is text. The model receives a text wrapper; no structured execution receipt is compared with the final answer. So this is a bounded capability bridge, not a general typed sentence compiler. Preserve the safety boundary. A future ephemeral OperationIntent is a research concept only, not a new store or runtime change. See INDEX §152 and manual Supplement 75.



## 30 November — §153 fixture reproduction result

PR #508 adds six test-only characterization tests. Exact head 2b1622d555860169fc2fb299e29a1e587bafa766, workflow 46321194590: 3,085 passed, 7 skipped, 5 xfailed, 86 subtests; sandbox baseline OK. The fixture confirms that “I will not reflect on the threshold problem by tomorrow” is parsed as a commitment and then self-released; with a prior same-topic row, both are released. Different-topic controls and no-deadline behavior are also covered. This is fixture-level test verification, not host runtime observation or intended semantics. PR #508 remains draft/test-only, no merge. Resolve negative-intention versus withdrawal semantics before any implementation change. See INDEX §153 and manual Supplement 76.



## 30 November — §154 interface boundary map

ThoughtPacket/CoherenceGate is internal thought admission; ToolCaller/ToolRegistry is bounded capability selection/execution; StrikeProtocol uses explicit StrikeType values for manually fired observation instruments. They are not interchangeable. CoherenceGate documents ACCEPT as its fail-open fallback on evaluation errors, so it is not an external action authorization boundary. Never treat ACCEPT, Mind Aspect position, map position, confidence or coherence score as approval. Preserve interpret → propose typed operation → validate capability → obtain required approval → execute → verify effect → report. See INDEX §154 and manual Supplement 77.



## 30 November — §155 concurrent affect-state candidate

sendChat() posts once per submission but has no in-flight guard; Flask runs threaded=True. No automatic browser retry loop was found, but another user submission can occur while a prior POST is pending. api_chat stores each POST as a user message. compassion and affect_carry both read prior state, calculate, then write/upsert separately through the shared Writer; the read-calculate-write is not one atomic transaction. Concurrent requests may both read the same baseline, allowing a later neutral write to overwrite a high-distress update. Test-only PR #509 adds deterministic characterization; CI pending. Not a live runtime observation. See INDEX §155 and manual Supplement 78.



## 30 November — §156 existing transaction primitive

Writer.transaction(callback) already runs a read/write callback on the single Writer worker after BEGIN IMMEDIATE. It can make the affect read-modify-write atomic if the callback reads and writes via its supplied connection. Do not call the same Writer's synchronous methods inside the callback (deadlock). Candidate remedy: schema ensured first; then read, decay/integrate and upsert inside one transaction, keyed by session_id for affect_carry and id=1 for compassion_state. No new store/lock manager. Confirm PR #509 race reproduction and test a transaction prototype before any runtime change. See INDEX §156 and manual Supplement 79.



## 30 November — §157 concurrent chat-history candidate

sendChat() permits a second submission while a prior request is pending; Flask runs threaded=True. api_chat inserts user rows before composition. _recent_dialogue() removes current_prompt only when its matching user row is the final row. If request B inserts after request A but before A's history query, A is no longer the tail; A and B may both appear as prior dialogue while A is also the current prompt. The messages schema has no turn_id/reply_to_message_id; assistant rows are inserted after generation and may follow completion order. Test the helper interleaving, then route-level delays if feasible. Consider history bounded by current user_message_id and explicit assistant-to-user turn link; a per-session queue may serialize slow model calls. See INDEX §157 and manual Supplement 80.


## 30 November 2026 — reply-fidelity test retention / PR #510

The route-level reply-fidelity characterization passed historically at exact commit `e942226a9977e9317e79ce2939d7a2e11165dd04` (workflow `46318225403`: 3,087 passed, 7 skipped, 5 xfailed, 86 subtests). Source comparison shows that the final #506 documentation branch is 14 commits beyond that commit and removes the 447-line test module in its net diff. Do not interpret the historical pass as proof that the final documentation branch retains the tests.

Draft PR #510 restores the eight-test module on current main as a single test-only file. Commit `b097915f9f328f6868d955066a2e78de9cff46cc`; exact-head workflow `46323124617` was in progress at this snapshot. Recheck this workflow before stating CI is green. Keep #510 separate from production remediation and keep it draft pending owner review.

The test-local verifier/fidelity observer runs after `/api/chat` returns. It is a post-hoc characterization aid, not a production verifier or in-request gate. The exact reply grammar applies only to the deterministic arithmetic fixture. No runtime, prompt, schema, authority, frozen-specification or host change; Gate 0 remains pending.


## 30 November 2026 — expanded Sentence Code locator / PR #510 CI

Expanded the locator to the full 147-entry `Nex_v5.0_research` tree, 1,090-entry current NEX tree, 127-entry `Sentience_5.5` tree and the small `nex-development-relay` tree. Found `A5_sentence_skeletons.txt` (238 fountain-output skeletons) and `nex5_opcode_verification.txt` (historical contextual correlations between output templates and labels such as OBSERVE, INTROSPECT, TRANSLATE, HOLD_CONTRADICTION and UNRESOLVE). These are corpus analyses, not evidence of a typed operation schema or executable sentence compiler. NEX `decryption/README.md` explicitly says the probe/analysis tools characterize behavior from outside and do not drive the live fire loop; `probe_runner.py` would alter live mode and seed synthetic beliefs, so it was not run.

The NEX Sentence Code path remains NOT LOCATED (not absent). The next search is source-reference/producers/consumers and serialization, not another filename guess and not a recreated envelope. Keep user-defined Mind Aspect and Tibetan map boundaries intact. No runtime/host/database/policy change; Gate 0 remains pending.

PR #510 exact-head workflow `46323124617` is green: 3,087 passed, 7 skipped, 5 xfailed, 86 subtests; sandbox probe passed. This does not alter production retry/verifier behavior.



## 30 November — §160 correction: commitment ledger invocation

Correction: a literal search missed the aliased call. run.py starts SelfPredictionLoop under NEX5_SELF_PRED=1; SelfPredictionLoop.tick() calls commitments.scan() under NEX5_COMMITMENTS=1 and expectations.reconcile() under NEX5_RECONCILER=1. nex_keepalive.sh arms NEX5_SELF_PRED, NEX5_COMMITMENTS, NEX5_RECONCILER, NEX5_COMMITMENT_VALENCE and NEX5_EXPECT_LEARN. The worker interval defaults to 900s. Tracked launch configuration is wired; live host activation remains UNKNOWN.

The ledger parses NEX-authored messages/Fountain thoughts. User/admin text is only a narrow counterparty-release path; user “I will …” does not create a commitment. It is an in-repo NEX-authored sentence → typed claim → evidence precedent, not a human-command compiler. Apramada still reads momentum + open ProblemMemory, not the ledger. Commitment outcomes are not learned into belief confidence; NEX5_EXPECT_MOOD is not set by the tracked launcher.

PR #503 exact-head workflow 46305554996 passed 3,095 passed / 7 skipped / 5 xfailed / 86 subtests. Its fixture confirms topic overlap counts an explicit denial as discharge. Alongside PR #508 self-release, two polarity/evidence questions require semantic contract decisions before fixes. Live occurrence UNKNOWN. See INDEX §160 and manual Supplement 83.



## 30 November — §161 tracked ToolCaller wiring

run.py constructs ToolRegistry + ToolCaller in its “12. Tool use” block, assigns both to AppState, then calls create_app(state). api_chat invokes them when non-None. run.py starts Flask threaded=True; nex_keepalive.sh launches run.py. This establishes source reachability under the tracked launcher, not live host activation or model uptake. It is still only three bounded capabilities; no shared Sentence Code, no Mind Aspect→ToolCaller handoff, no general typed operation IR or final-answer/result verifier. Canonical owner-authored Sentence Code remains NOT LOCATED. See INDEX §161 and manual Supplement 84.


## 30 November — §162 message-row identity and persisted-order history

`messages.id` is already an AUTOINCREMENT primary key; `Writer.write()` returns `lastrowid`; and `api_chat` captures the incoming user row ID in `_user_message_id`. `_recent_dialogue()` ignores that ID and drops the tail by text equality only. Candidate: pass the current row ID and bound history to `id < current_user_message_id` (same session/role filters) to snapshot at the current row's successful persistence boundary without adding schema or a second store. The shared Writer uses one worker and a FIFO queue, so the ID orders persisted inserts, not necessarily raw network arrival when Flask threads race before enqueue. Initialize the ID to `None` before the insert branch; absent writer/failed insert otherwise leaves it unbound. Reply-completion ordering remains an open semantic question. No production change.

The SQL prototype at `241fba6ee5e9b70716b195a89a917d04fedb104c` passed workflow `46325020526`: 3,084 passed, 7 skipped, 5 xfailed, 86 subtests; sandbox probe and baseline passed. A wording-only follow-up `0f1b12d36bf147a1bfdce000b1a0d05ed577d80e` renames the test to say persisted insert order rather than request arrival; exact-head workflow `46325547753` is running. No behavior changed.

PR #509's affect-state cases are direct concurrent faculty-function tests, not HTTP route tests. The separate two-client history test's first run failed only on a missing test import; the import and current-prompt capture helper have both been corrected. The two-client HTTP history test passed on `c10d879d0a2e5ce749db80175f16fc901be0f9d4`, workflow `46324397288`: 3,083 passed, 7 skipped, 5 xfailed, 86 subtests; sandbox probe passed. The SQL ID-cutoff prototype then passed on `241fba6ee5e9b70716b195a89a917d04fedb104c`, workflow `46325020526`: 3,084 passed, 7 skipped, 5 xfailed, 86 subtests; sandbox probe passed. These are controlled test fixtures, not live-host observations or proof of a production occurrence. See INDEX §162 and manual Supplement 85.



## 30 November — §163 OpenBeat cross-reader finding

OpenBeat's helper selects the previous user row but does not check whether a NEX reply row already follows it. The frozen test rule calls this "still-unanswered"; whether this means no recorded reply or unacknowledged emotional content remains unknown. Do not infer this from the row query.

A second request-local reader shares the current-user-is-newest assumption: affect_carry._openbeat_prev_message() selects the newest two same-session user rows and returns the second. If P then request A are inserted, and request B is inserted before A's delayed OpenBeat lookup, the rows are B,A; A is returned as A's supposed previous unanswered message. The direct stance_for() test is on PR #509 head 09e9462f3d220ebc20a48a0e1d61f28fc057ab77, workflow 46326243008 in progress. No result claimed yet.

The route calls stance_for(session_id, prompt, writer, reader) without the current message ID. The same persisted ID candidate from §162 could serve both _recent_dialogue and OpenBeat; query previous user rows with id < current_user_message_id. ID means shared Writer FIFO persisted order, not network arrival. nex_keepalive.sh explicitly enables CHAT_MEMORY and AFFECT_CARRY; OpenBeat sub-switch is not explicitly set there, actual runtime value unknown. No production change, no backlog classification, Gate 0 pending.


## 30 November — §164 browser display/read-aloud ordering candidate

Source trace: gui/static/app.js appends each empty NEX placeholder before its /api/chat fetch. Concurrent sends are allowed; each response streams into its own placeholder, so DOM order remains submission order. latestNexText() selects the last NEX text node by DOM order without checking whether it is populated or most recently completed. The read-aloud button posts that value to /api/speech/say.

Candidate: A submitted then B; if A completes while B is pending, read-aloud sees B's empty placeholder. If B completes before A and A completes later, read-aloud still selects B. Server NEX rows are inserted on completion, so DB order can differ from transcript DOM order. This is source-inspected only, not a defect verdict; the intended "latest" contract is NOT LOCATED. PR #509 does not test this browser layer. See research/NEX_CHAT_DISPLAY_READALOUD_ORDER_2026-11-30.md and manual Supplement 87.

Test plan: deterministic browser harness with two controlled fetch promises, inspect DOM order, streaming, latestNexText(), /api/speech/say payload and persisted row order; include sequential control. No obvious browser-test framework/configuration was found in the tracked tree; external harness availability remains unknown. No runtime/UI/test/schema/prompt/flag/threshold/authority/frozen-specification change; no backlog classification. Gate 0 pending.


## 30 November — §165 operation-result receipt vs causal trace

Research note: `research/NEX_OPERATION_RESULT_RECEIPT_BOUNDARY_2026-11-30.md`; manual Supplement 88.

Precision: the chat path is not untraced. With the default-off overlay explicitly enabled it links input_arrival → tool_execution → tool_prompt_injected → chat_prompt_ready → reply candidate/retries → sanitized output → assistant row/output. However, tool_execution records tool name/success/error type; tool_prompt_injected records tool name/length. ToolResult is request-local; the message row stores tool_used only. chat_prompt_ready hashes the aggregate prompt, not a separate tool-result digest. The trace establishes ancestry, not operation-result/final-reply consistency.

The model-facing wrapper is appended to belief_text, then voice_prompt, and sent as VoiceRequest.prompt/user-role content. VoiceClient creates a separate system-role message; the route passes beliefs=None. This is not system-role injection. PR #474 route test establishes placement; source URL and UNTRUSTED marker checks remain imperative xfails. PR #510's eight fixture checks use a post-response test-local observer and prove that accepted retries can replace a correct initial result with an inconsistent final reply; not a production verifier.

Research direction only: source utterance digest, capability/schema, normalized-argument digest, execution status, typed result/digest and final-reply digest may be joined via existing parent ancestry, retaining trace text hashing and no second store. No runtime/authority change; no backlog classification; Gate 0 pending.


## 30 November — §166 Sentience_5.5 cross-repository locator

Read-only reference: separate `kron777/Sentience_5.5` current main `1767acf1fdb321d046261eb3c3059084c85fc0c8`. Its `NEX_REVIEW.md` §7 (review artifact pinned to old `61adb34`) maps Attention, Memory, Judgement, Uncertainty, Restraint and Corrigibility to computational forms. Useful conceptual reference, but not a canonical owner-authored Sentence Code grammar/schema or Founder Sign-Off.

Selected current interfaces are generic Signal/content Any, JSON directive payloads, LLM action dictionaries, dictionary-based ActionExecution with placeholder execution, and keyword-prefix conversation commands. No dedicated Sentence Code file/grammar/parser/OperationIntent spec was located in the 127-path tree. Do not conflate repositories or import Sentience_5.5's relevance threshold as NEX gating. Canonical owner-authored Sentence Code remains NOT LOCATED. See manual Supplement 89 and research note. No Sentience_5.5 change; no NEX runtime/governance change.


## 30 November — §167 Sentence Code locator follow-up

Research note: `research/NEX_SENTENCE_CODE_THOUGHTPACKET_RDO_CROSSWALK_2026-11-30.md`; manual Supplement 90.

A read-only census covered all 273 `theory_x/**/*.py` modules and 252 tracked Markdown/text/YAML/JSON files. The actual `ThoughtPacket` class is belief-admission/provenance for generated thoughts (content/source_node/confidence/branch/metadata), with producers in Stage 2, Synergizer, BSM, Fountain, CounterfactualNode and ThrowNet. It is not Sentence Code.

The `gui/server.py` chat route sends the raw human prompt to ToolCaller/ToolRegistry. No ThoughtPacket creation or direct CoherenceGate.check() is present for the incoming chat sentence; Mind Aspect blocks are composed separately and not passed to ToolCaller as a typed operation. RDO's `rdo.objective.v1` and Recursive Extrapolator are external advisory development planning on structured Obligation seeds, not runtime sentence compilation. Theory X ReshapeTransformer restates held thoughts, also not code synthesis.

Canonical owner-authored Sentence Code path/schema/producer/consumer remains NOT LOCATED. Next is identity-based source tracing, not replacement design. No runtime/test/schema/prompt/flag/authority/frozen-specification/roadmap/backlog change; Gate 0 pending.


## 30 November — §168 opcode research vs inbound Sentence Code

Research note: `research/NEX_OPCODE_RESEARCH_VS_SENTENCE_CODE_2026-11-30.md`; manual Supplement 91.

Located the NEX opcode research archive `kron777/Nex_v5.0_research`: output-template → OBSERVE / INTROSPECT / TRANSLATE / HOLD_CONTRADICTION / UNRESOLVE mapping, 22 sub-opcodes plus cross-references, and sequence operation classes REGISTER / INTERRUPT / REACTIVE / REG-SATURATING / EPISODIC-ARC. Preserve this real NEX research lineage.

Current NEX `decryption/classifier.py` is post-hoc: `classify_text()` labels one generated Fountain output using regex and `probe_runner.py` stores the label in probes.db after the output exists. decryption README says it does not drive the live fire loop. run.py, gui/server.py and FountainGenerator do not reference it. ACTION in the archive is largely reactive declaration/negation; not executable machine action. TRANSLATE is SIMILE in the corpus, not a separate class.

Located = opcode taxonomy/output classifier. NOT LOCATED = owner-authoritative inbound human Sentence Code grammar/schema that emits typed operations and joins capability validation/execution receipts. Next: establish whether that intended artefact is an extension of this protocol or a separate source/version, then trace producers/consumers. No runtime/governance change; Gate 0 pending.


## 30 November — §169 Commitment_Singular versus current ledger

Research note: `research/NEX_COMMITMENT_SUBOPCODE_VS_LEDGER_2026-11-30.md`; manual Supplement 92.

Historical `COMMITMENT_SINGULAR` has two cases only: one “I will adhere” reply to a user imperative and one present-habitual “actions I take” description; archive calls evidence insufficient. Current commitments.py parses NEX-authored utterances, requires an explicit deadline for `kind=commitment`, otherwise records intention; checkable discharge is thought or NEX speech. User rows are not parsed as commitments, except a narrow release of an existing NEX commitment. No ToolCaller operation or execution is produced. B7-27 has no deadline; current parse would yield intention (source-derived, not replayed). Do not turn ledger or ACTION label into a command router. No runtime change; Gate 0 pending.


## 30 November — §170 opcode runtime-consumer crosswalk

Research note: `research/NEX_OPCODE_RUNTIME_CONSUMER_CROSSWALK_2026-11-30.md`; manual Supplement 93.

Five archived opcodes have partial current analogues but no shared dispatcher. OBSERVE is source-reachable: run.py constructs WorldBridgeSelector → FountainGenerator._build_prompt() calls select_and_log(mark_injected=True) → selected sense text enters the prompt. The selector docstring/run.py comment still say Phase A log-only, which is stale. Live call omits fountain_event_id; world_bridge_log may show injected=1 with NULL fire ID. PR #511 test-only draft drives real selector + Fountain prompt and pins the current null attribution behavior; exact-head CI 46331233517 was pending. No fix/correlation contract.

INTROSPECT analogue: Membrane QueryRouter→SelfModel on inbound self-inquiry. HOLD_CONTRADICTION analogue: Harmonizer belief-pair topic/polarity reconciliation. UNRESOLVE adjacent analogue: ProblemMemory open questions + ThrowNet repeated gap/reject recovery. SIMILE/TRANSLATE remains generative output metaphor; no typed translator found. These are distinct contracts, not one opcode interpreter. Archived precursor statistics do not imply current sequence dispatch; no live path calls the post-hoc decryption classifier to route operations.

No runtime/prompt/schema/flag/threshold/authority/host/frozen-spec/roadmap/backlog change; Gate 0 remains pending.


### §170 refinement — WorldBridge `injected` flag is intent-shaped

The selector writes the caller-supplied `mark_injected=True` as `injected=1` even when formatting returns an empty selection. FountainGenerator appends the block only when the list is non-empty. An active empty-payload stream can therefore yield injected=1 / selection_count=0 / NULL fountain_event_id while contributing no prompt text. PR #511 now tests both full non-empty Fountain generation and empty-selection logging. Current test head `f83ad27da5077fc5300796f6f5d645471b135033`; exact-head CI pending. No runtime fix or audit-contract decision.


### §170 refinement — WorldBridge missing from prompt-trace ancestry

The Fountain generator records `fountain_voice_prompt_ready`, but parent IDs currently include only prompt-context selection (belief manifest) and workspace selection. No WorldBridge selector event or selected sense-event IDs appear in that chain. The aggregate prompt digest cannot identify the individual WorldBridge contributor. With the WorldBridge log's NULL fire ID, the explicit join `sense_event_id → selection → prompt-ready → fountain_event_id` is missing. Fountain does have prompt trace; this specific input contributor is not linked. Preserve raw-text hashing; do not store raw prompt/page text to fill it. PR #511 does not yet test trace ancestry, only full generation/prompt insertion and log semantics.


#### §170 source-ID retention refinement

`_pick_events()` reads the sense row ID, but `_format_selections()` drops it when creating `selected_events_json` (only stream/formatted_text/timestamp remain). The generator omits `fountain_event_id`; prompt-ready trace also has no WorldBridge selection parent. Thus neither source ID nor output-fire ID is directly joinable in the WorldBridge record/trace. PR #511 test head `caf1d1ae7edb201600960a43e45389bee4bcb4f5` pins the source-ID loss; exact-head CI pending. No runtime change.


#### §170 trace-test refinement

PR #511 now runs Fountain with the default-off trace overlay enabled in the fixture. It checks `fountain_voice_prompt_ready` digest/length (no raw source text) and confirms no `sqlite_writer_delta` event for beliefs.world_bridge_log. Fountain's aggregate trace exists, but WorldBridge selection is not linked into it. Test head `d9dd38c5cfb8de9d18fca7e3076c9ccbd752abca`; exact-head CI pending. No runtime/trace schema change.


#### §170 evidence wording correction

Supersedes the earlier statement that PR #511 did not test trace ancestry. Current test enables the trace overlay, captures Fountain's TraceContext, verifies the prompt-ready digest/no raw selected title, and verifies no sqlite_writer_delta for beliefs.world_bridge_log. The test characterizes the missing WorldBridge writer edge; it does not claim no Fountain trace exists or alter schema. Test head `d9dd38c5cfb8de9d18fca7e3076c9ccbd752abca`; CI pending.


## 30 November 2026 — current CI and mirror checkpoint / INDEX §171

PR #511 head `c705ff79b61892326f886b489eee0797de9b2bf2` has successful workflow [46353782155](https://github.com/kron777/Nex_v5.0/actions/runs/46353782155): **3,081 passed, 7 skipped, 5 xfailed, 86 subtests**. Its checkout was synthetic merge `39ed2645a336adf66c6f0db38305a6f5a5d72f13` against main `b0b1171dce7757daa20ce1f417de2530b789b6cc`, not the bare head. The sandbox probe, baseline and mind-map checks succeeded; existing doctrine/P13 warnings remain. The corrected test uses structural missing-ID assertions and captures the aggregate prompt trace without asserting prompt length or claiming all ancestry is absent. No attribution fix or live-host result is established.

The inspected #509 head `09e9462f` and #510 head `b097915f` also have successful workflows `46326243008` and `46323124617` (3,085 and 3,087 passed respectively). #506 head `2a545574` passed workflow `46333008923` (3,079 passed) against its separate documentation base. All were draft/unmerged at the 06:59 SAST (04:59 UTC) inspection. INDEX §171 records full head/base/tested-merge identities and explains why these results do not validate subsequent edits.

The exact plain-text mirror is `NEX_5.0_DEVELOPMENT_MANUAL_CLAUDE_HANDOFF_2026-11-27.txt`; its whole-file Git blob and INDEX's were both `33bf8ad7443eac4cba6557be6e040931a0aec9b2` at that #506 head. Preserve byte equality when updating them. This is a documentation checkpoint; Gate 0 remains pending founder review.


## 30 November 2026 — parallel retry/concurrency follow-up / INDEX §172

After the §171 checkpoint (06:59 SAST / 04:59 UTC), #510 published test head `45ecc9a3dda39e73a77a415c6d00ec52eb421d8b`. Its reply-fidelity module passed 10 local cases, up from eight. Equal/worse provenance retry rejection retains the correct returned/stored answer, hashes and original sanitizer parent. The equal-score case detects a relaxed-comparator mutation; both cases detect rejected-candidate lineage. Production behavior was already correct; this is coverage of the rejection branch, with the same post-response test-local observer limits.

#509 published test head: `0d7640f7aff7dceeddd98f2ab30c22afb29f7ddf`. The new `tests/test_chat_antirepeat_concurrency_characterization.py` contributes two event-controlled same/different-session cases; four focused modules pass 12/12 locally. The real in-process admin route uses temporary SQLite and deterministic model replies, with chat memory enabled and provenance/trace disabled. B is absent from A's initial prompt, but a later persisted same-session B reply reaches A's post-generation anti-repeat reader and causes an additional model call and changed returned response. B's persistence is asserted; A's final persisted row is not. The different-session control has no effect. An in-memory message-ID-cutoff reader mutation changes only the same-session result (expected probe outcome: 1 failed, 1 passed); no runtime source was changed or cutoff contract approved. Independent cross-review found no blocker.

**Completed full CI, separate from the local focused runs:**

- #510 workflow `46356808090` / job `141642701458`: **3,089 passed, 7 skipped, 5 xfailed, 86 subtests**. Tested synthetic merge `2b80d9165df3db398eeed4e37094fe48fdbd383c` of `45ecc9a3` into main `b0b1171d`.
- #509 workflow `46357074801` / job `141643548702`: **3,087 passed, 7 skipped, 5 xfailed, 86 subtests**. Tested synthetic merge `96c50c05ca07d4369e32297b5b0e67c10a18b627` of `0d7640f7` into main `b0b1171d`.

Both passed the sandbox probe and baseline with zero intentional deselections. Mind-map verification succeeded with 30 nodes, 0 unverified, 12 dark and 2 blocked; the existing doctrine/P13 warnings remain. These receipts are distinct from the ten-case/twelve-case local runs and from the older green snapshots in §171. Both PRs remain existing drafts, unmerged. The method observation is independent review → controlled characterization → targeted mutation → cross-review → exact-ref CI, with attention to readers after generation. This is process evidence, not new governance; Phase 0 / Gate 0 remains pending. See INDEX §172 and manual Supplement 95.


## 30 November 2026 — independently reproduced Fountain telemetry / INDEX §173

Thraine's [evidence page](https://chatgpt.com/space/page_6e52bd25d484819199952e75b59d461c) and companion script were independently reviewed/reproduced. The retained byte-identical observer is `tests/experiments/fountain_attribution_probe_2026_11_30.py`, SHA-256 `12e915ac80a3c38c9d0227ce5fed0d273fd4a78c8d38e5425a1543e015fe0db4`. Run its `isolated` and `full` modes by absolute script path from detached #511 head `c705ff79b61892326f886b489eee0797de9b2bf2`; full mode requires that pin's source/fixtures. INDEX §173 provides the commands. The generator blob is `26061914b1dd80858c3568217cd1ef0c49ce2c51`, identical to main `b0b1171d`.

Six isolated counts reproduced as **1, 2, 1, 1, 1, 1**. In the paired full-generation fixture, a recent matching different-stream row with `injected=0` / fire `999` raises corroboration **1 → 2** while its marker remains absent from every model message; the primary marker is present. Equal stored outputs follow from the deterministic transport stub and do not establish real-model causal equivalence. The source reads the `now-600..now+1` window and distinct lexical matches without injected/fire filters. It explicitly treats these values as observational; repository Python search found no shadow-table read consumer, only schema/initialization/write sites.

The independent baseline #511 fixture passed (one test), followed by all six isolated and both full cases; zero network attempts/live-data violations were recorded. Environment versions differed from Thraine's. The retained script also passed the existing one-pen compliance check (one test) at its test-owned path, with the guard unchanged. No new full CI for the script or docs refresh, no runtime source change, and no attribution contract or Gate 0 change. See manual Supplement 96.


## 30 November — §174 verified execution versus verified communication

Research note: `research/NEX_REPLY_COMMUNICATION_VERIFICATION_PROBE_2026-11-29.md`; manual Supplement 97. Artifacts: `research/experiments/exp_reply_communication_probe_2026_11_29.py` (16/16 on `997d8dac`) and `research/experiments/exp_reply_communication_mutations_2026_11_30.py` (13/13 killed). Both are local research artifacts with no CI coverage of their own.

**Findings:**
- A confirmed operation can be followed by a wrong communicated answer.
- A deterministic numeric-claim check is sound only where it abstains on negation, hedging, conflicting values, number words and formats.
- An empty model reply is delivered and stored as `''` after a confirmed operation.
- The trace sanitizer writes numbers verbatim except under text keys.
- The existing trace can represent the full chain without modification. That representation is post-hoc and in-process only.

This complements #510 (narrow grammar, retries). Next: a typed-result normalization probe. No runtime change. Gate 0 pending.


## 30 November 2026 — composed tool fidelity and next-turn history / INDEX §175

#509 first composed head `a64ca25ac715471d285eb828f4b7dfa43d05b2b1` passed workflow `46359379696` / job `141650843726`: **3,089 passed, 7 skipped, 5 xfailed, 86 subtests**, on synthetic merge `98d425d123e05494af14b0306985be02c4197422` against main `b0b1171d`. It proves the fixture's real result 555 → late matching same-session reply → accepted 554 retry → returned/stored 554, while request identities and own-row trace attribution remain distinct. This supersedes only the older statement that A's persisted row/concurrent traces were not tested.

Follow-through head `2bd4ac3c9fdb956cc3f608cfc677caa338316c6b` extends the module to four controlled cases. The same-session nonmatching control preserves 555. A subsequent request C receives the stored answer through real history without the original tool receipt; disabling memory only before C suppresses that transport while retaining the stored wrong row. C executes no tool and returns a fixed answer, so model adoption is not measured. The module passes four cases; five focused modules pass 16. Independent review and three discriminating in-memory mutations completed. Workflow [46360586092](https://github.com/kron777/Nex_v5.0/actions/runs/46360586092), job `141654611733`, passed **3,091 tests, 7 skipped, 5 xfailed, 86 subtests**. The actual checkout was synthetic merge `cbb21fa35cb76bbab7a2023ee53831fc07e4c159` of `2bd4ac3c9fdb956cc3f608cfc677caa338316c6b` into main `b0b1171dce7757daa20ce1f417de2530b789b6cc`; sandbox, baseline and mind-map checks passed with zero intentional deselections and the existing doctrine/P13 warnings.

#506 prior docs/observer head `84c67fec14645f218aae832045aee5302c13b6e8` passed workflow `46358234775` / job `141647236478`: **3,079 passed, 7 skipped, 5 xfailed, 86 subtests**, synthetic merge `e343cfc9f343da091e1ba986ecb5e6ed2c619762` against documentation base `a5648e35`. The full suite did not run the Fountain observer's manual modes. This documentation refresh itself has no new full-CI result yet.

Current work owners: ChatGPT Work continues reply-fidelity/history and browser-consumer characterization; Claude retains the separate communication-verification/result-normalization line in §174/Supplement 97. Thraine's independently reproduced Fountain observer remains the separate observational evidence line. The new test-head CI and controlled browser-source observer are now complete at their stated evidence levels. Next: preserve these exact receipts and obtain a real isolated-browser replay before claiming native browser behavior. See research note, INDEX §175, Supplement 98 and backlog E-08. Do not choose a concurrent snapshot/receipt/answer-verification remedy from these tests alone. All PRs remain drafts; Gate 0 pending; host/runtime/model-effect evidence remains UNKNOWN.


The docs continuation is integrated onto current #506 head 04940bca41b309cb765a75781e97f2e0e7bfc75c, retaining restored files and the existing §174/Supplement 97. Its completed workflow 46359858414 / job 141652345647 passed 3,079 tests, 7 skipped, 5 xfailed, 86 subtests; actual synthetic checkout aacf7d57ba19458e41f66163c0c9bd8970c2d750 against a5648e35.

Browser-code follow-through is now retained as tests/experiments/chat_ui_order_probe_2026_11_30.cjs plus recorded JSON and research/NEX_CHAT_DISPLAY_READALOUD_ORDER_2026-11-30.md. Three schedules passed using verbatim pinned production excerpts in a minimal Node DOM/timer model: correct placeholder/badge association, last-positioned reply selection after reverse completion, and no read-aloud POST while the newest placeholder is empty. It does not execute a browser, Flask, tools, model or audio; transport is mocked, not network-monitored. Python CI does not collect it. Next stronger evidence is a real isolated-browser replay when an executable engine is available; the intended latest-reply contract remains unresolved.


## 30 November 2026 — completion-order control and browser boundary / INDEX §176

#509 test head dc5a08251acd6d8ed33f6e29a6552f1c00b4bcbd now has five composed cases. Both initial A/B model calls are held after A/B user rows commit; the new case finishes A first while B remains blocked. A keeps the real result 555. B subsequently sees A's reply, retries with the same 555 fixture, rejects the repeated candidate and retains its original sanitizer parent. C's history follows persisted order A question, B question, A 555, B 555; database and trace IDs, not the identical transcript strings, identify the assistant owners. The prior four cases retain their outcomes.

Independent focused verification: 17 passed; standalone baseline: 5 passed. A temporary rejected-B-retry lineage mutation gives 1 failed/4 passed at the new parent assertion with response text unchanged. Test SHA-256 7eb81e79e40a431ad4d78a7b32f0bf4e7c5933af3d9710ac72c63df7e2bfafee; local ebcbbc2337112e80bea1d93f0e82960dde69829c and published dc5a0825 share tree d6faaf8549f2a04f4256bd461c6f0bb4efc6f30b. Workflow [46366306775](https://github.com/kron777/Nex_v5.0/actions/runs/46366306775), job `141672705374`, passed **3,092 tests, 7 skipped, 5 xfailed, 86 subtests** (256.62 seconds). Actual checkout: synthetic merge `4ee8eaf2e3c884b5c48afcc852b92d3c3f308ddc` of `dc5a08251acd6d8ed33f6e29a6552f1c00b4bcbd` into main `b0b1171dce7757daa20ce1f417de2530b789b6cc`; sandbox, baseline and mind-map passed with zero intentional deselections and unchanged doctrine/P13 warnings.

The previous documentation head 670c42eb passed workflow 46361671758 / job 141657998116 with 3,079 passed, 7 skipped, 5 xfailed, 86 subtests, actual synthetic merge c4320ef34cfacff468d1fb1009f42e4b3453111f against base a5648e35. This closes the predecessor's pending-CI note; it does not cover this new documentation update or imply the standalone Node/Fountain observer modes ran under Python CI.

The cloud browser could not reach the isolated local fixture (ERR_CONNECTION_REFUSED); error-page inspection was then denied by browser URL policy. No alternative browser path was attempted. Native NEX browser behavior and audio remain unverified, with no new fixture artifact. Keep the retained source-model observer's browser_verified=false/full_app_executed=false. The partial-render read-aloud seam is now characterized in the five-case source model; native-browser and acoustic behavior remain unverified.

NEX remains incomplete and Gate 0 pending. Continue authorized Phase 0 evidence work while preserving the actual access and authority limits. ChatGPT Work owns concurrency/history/consumer evidence; Claude retains communication verification/result normalization; Thraine retains Fountain observational telemetry. No runtime, prompt, schema, frozen-specification, defect classification or contract change is selected. See INDEX §176 / manual Supplement 99 and E-08.


## 30 November 2026 — independent C assessment / INDEX §177

The founder asked to assess C's update. Independent exact505 reproduction confirms16/16 original tests and 12/12 retained mutations (all 16 tests covered), not the reported 13. C's original checker also reports consistent for a real returned/stored -555 after actual tool output 555 and for a question about 555. Retained helper, route and mutation JSON receipts and research/NEX_REPLY_COMMUNICATION_PROBE_INDEPENDENT_REVIEW_2026-11-30.md preserve this evidence; original C artifacts remain unchanged. The helper-only receipt must not be conflated with the two real-route counterexamples.

C's core distinction, empty-reply assertions and corrected ancestry remain useful; its success label is not a reliable answer-assertion certificate. Correct the broad deterministic-limit/majority-abstention claims, twelve-versus-thirteen inventory, CI exclusion explanation and exact identifier reporting. Earlier 04940bca CI deselected zero and passed 3,079; the local 29 cache failures are separate. C's corrected blob cef44dee613f016ba849ae742d837411971bb6e5 is verified. No motives are inferred.

The standalone Node consumer observer independently passes five schedules, including partial-visible-prefix speech submission and completed-render control. Old three case results are unchanged. Source hashes are pinned; no native browser or acoustic evidence is claimed. See §176/Supp99 continuation for current artifact hashes and source-model limits.

Next C-line research: signed values and non-assertions, strict baseline/child-status checks, then explicit typed numeric normalization. Current docs/test results do not mean NEX is complete. No production fix, policy, frozen-specification change, merge or Gate 0 decision is made. Preserve existing line ownership and current evidence levels.


## 30 November 2026 — communication checker v2 after independent review / INDEX §178

Research note: `research/NEX_REPLY_COMMUNICATION_PROBE_V2_CORRECTIONS_2026-11-30.md`; manual Supplement 101.

**Corrections:**
- The v1 count is 12 mutations, not 13.
- The v1 false positives on "-555" and "Is the result 555?" are fixed in `research/experiments/exp_reply_communication_probe_v2_2026_11_30.py` (20/20).
- `research/experiments/exp_reply_communication_mutations_v2_2026_11_30.py` fails closed on a dirty checkout or an unclean baseline. It reports 15/15 killed, with 20/20 tests covered.

The v1 artifacts stay byte-identical. Next: a typed-result normalization probe. No runtime change. Gate 0 pending.


## 30 November 2026 — continuing after C's correction / INDEX §179

The requested independent assessment is saved in research/NEX_REPLY_COMMUNICATION_PROBE_INDEPENDENT_REVIEW_2026-11-30.md and preserved unchanged. C's newer a615b2ee work was reviewed before continuing. A separate research-only typed numeric/whole-reply grammar instrument now passes 54 helper cases, 12 in-memory falsifiers without exceptions and 12 real-route cases on unchanged #505 at its exact pinned head. The independent full reproduction matches; final metadata/inventory clarifications preserve all results. See research/NEX_TYPED_NUMERIC_COMMUNICATION_CONTRACT_2026-11-30.md and manual Supplement 102 for exact source/result hashes, contract, controls and limits.

C v2's 20-case baseline and 15 reported kills reproduce, but retained JUnit reports show 14 assertion-supported mutations and 19/20 assertion-covered tests. MP3a is TypeError-only; MP3b is mixed. Synthetic controls separately expose call-phase exception classification and skipped-baseline acceptance. Do not conflate runner-reported kills, assertion evidence, standalone research and full CI.

The a615b2ee documentation CI passed 3,079 tests, 7 skipped, 5 xfailed and 86 subtests on actual merge 1c1351e26f8d728de36927164353b598874b0158 into a5648e35, workflow 46370041601 / job 141684516975. Zero intentional deselections; existing warnings remain. That is the predecessor's receipt, not this continuation's.

The next active experiment deliberately cross-wires post-hoc verification evidence between distinct real calculations that both return 555. It will distinguish numeric agreement from operation identity without changing production execution or trace lineage. C artifacts remain unchanged; research proceeds under existing Phase 0 authority. NEX is incomplete and Gate 0 remains pending.


## 30 November 2026 — equal-value operation-binding continuation / INDEX §180

The next experiment from §179 is complete and retained in research/NEX_EQUAL_VALUE_OPERATION_BINDING_2026-11-30.md with its script/JSON. Two sequential real operations, 15 * 37 and 111 * 5, both return 555 and identical stored/HTTP fixture replies. Six post-hoc evidence pairings are then tested; original route traces stay unchanged. Unchanged C v2 helpers and reexpressed event-name/digest predicates accept all six. Fixture-known capture ownership and exact event IDs label the two own pairings bound and four deliberate mismatches not_bound.

The value-only identity falsifier gives four explicit assertion failures, two passes and zero execution errors; restoration passes six. Independent source review and root reproduction completed. Source pins, runtime cleanliness and original trace bytes are checked. The receipt retains actual event IDs and ownership reasons. This is an evidence-association limit, not an observed wrong numeric answer or production misattribution.

The next active review reuses existing selected/rejected retry tests to identify whether a new composition case adds evidence. Keep numeric agreement, operation/capture identity, selected-candidate lineage and real-model behavior separate. No runtime or authority change; NEX remains incomplete and Gate 0 pending.


## 30 November 2026 — delivery/storage/history continuation / INDEX §181

The third continuation is retained in research/NEX_CHAT_REPLY_STORAGE_HISTORY_2026-11-30.md with its standalone script and root JSON. Existing #510 selected/rejected retry evidence was reused; the new paired fixture covers assistant INSERT failure before real-writer delegation. Both A routes deliver the correct real-tool result with HTTP 200. Only the control commits A's assistant row. Trace status produced is distinct from assistant_store_status committed/failed and the presence/absence of the assistant-row ID and writer parent.

Next C request, in the same memory-enabled session, receives question+answer versus question-only history through the actual captured model payload. Its own writes commit and no tool runs. Two cases/four routes/two tools/four deterministic model callbacks pass, with independent reproduction and unchanged runtime sources. This is history transport and a specific pre-delegation fault; no SQLite/disk/commit ambiguity or real-model effect is measured.

The next source review follows conversation reload/history consumers. Keep native-browser access limits intact. The project remains Phase 0, Gate 0 pending; no persistence, response-status, repair or warning policy is selected. See INDEX §181 / Supplement 104 for exact artifact identities.


## 30 November 2026 — recent GET/source-consumer continuation / INDEX §182

The completed three-control observer is retained in research/NEX_CHAT_RECENT_SOURCE_CONSUMER_2026-11-30.md and adjacent Python/Node/JSON artifacts. Actual GET row counts 2/1/1 become modeled append counts 0/0/1 for ordinary successful store, ordinary failed store and seeded internal positive row. Both ordinary cases are filtered by the same polling condition. Matching fixture clock/since, actual response-body hashes, requests, cursor movement and the exercised internal append path prevent empty-result or silent-catch false passes. Fresh server HTML contains an empty chat-log; native browser/full-app evidence remains false. Independent and root receipts are byte-identical.

Predecessor 39cccfd passed CI 46376697662 / job 141705789232, 3,079 passed/7 skipped/5 xfailed/86 subtests, zero deselections, actual tested merge 4d9d7ea700dd20e48a3bfecaa68485907184443d into a5648e35. Its source tree equals reviewed local c759346's e587e05d19b212f35d2833c50080ce5556394c80. Existing warnings remain; standalone experiment execution is separately recorded.

Next concrete task: two-poll late-arrival control. In one unchanged source context, poll an ordinary row at T; then commit an internal row after that poll at T. Compare an otherwise identical internal row at T+1. Check real DB presence, the source's actual resulting since value, the next real GET payload and modeled append. Keep equal-timestamp rows already in a returned batch distinct from late rows; do not claim all ties are dropped. A newest-50 boundary is a later separate test with distinct timestamps. The prediction remains source-supported until executed.

No cursor, replay, response-status, recovery or production policy is selected. Preserve original artifacts and exact manual mirror. NEX remains incomplete; Phase 0/Gate 0 and the recorded browser boundary remain unchanged.


## 30 November 2026 — extracted-source two-poll model / INDEX §183

research/NEX_CHAT_LATE_ARRIVAL_EXTRACTED_SOURCE_MODEL_2026-11-30.md. Partial continuation: three model cases passed twice, with strict equal-timestamp late omission, T+1 positive append, and equal-already-in-batch positive append. Canonical Writer/Reader and actual Flask GET unavailable; actual queued two-poll reproduction remains open and should reuse these three controls, with real source-generated request URLs. Inspect producer and alternate readers in the clean checkout. LIMIT-50 remains a separate task. No production change, Gate 0 pending.


## 30 November 2026 — actual two-poll completion and additive v3 runner / INDEX §§184–185

The concurrent publication `9b284490` is preserved, including all extracted-source model files. Its environment could not run Flask/canonical storage and explicitly left the actual route task open. That task is now completed in research/NEX_CHAT_CURSOR_LATE_ARRIVAL_2026-11-30.md: three controls/six actual GETs, one persistent source context per case, real Writer/Reader sequencing, source-generated second URL and actual response-body consumption. A late internal row at T is stored but absent from poll 2; a late T+1 row is returned/appended; an equal-T row already in poll 1 appends once. Cumulative append counts are 0/0, 0/1 and 1/1; no all-tie-order or permanent-loss claim. Root/independent full receipts are byte-identical. Native-browser/full-app/live-frequency evidence remains open.

research/NEX_REPLY_COMMUNICATION_V3_RUNNER_2026-11-30.md implements the accepted runner qualifications additively. The original baseline passes 20 tests. Its immutable 15-entry matrix gives 13 KILLED / 1 MIXED / 1 ERROR and expected exit 1; 43 AssertionErrors / 2 TypeErrors, 14 assertion-supported mutations and 19 tests with assertions. The independent qualification run passes 15 process controls, five report controls and four CLI controls, and exits 0. Keep these two exit meanings distinct. Source/inventory preservation and runtime restoration are verified; unsafe report destinations are refused before execution.

Parent `9b284490` CI 46387437273 / job 141741204740 passed 3,079 tests, with 7 skipped, 5 xfailed and 86 subtests in 172.00 seconds; zero intentional deselections. Actual tested merge: `0850e9ff1eeae041de318d96c9168534746db3a3` into documentation base `a5648e35`. Sandbox/baseline/mind-map checks passed, with 30/0/12/2 map counts and retained warnings. This is the parent's CI; standalone new experiments have their independent/local receipts and the new publication needs its own CI.

Next uncompleted task: the newest-50 boundary with distinct timestamps. Use one internal row at T+1 and 49 versus 50 newer ordinary rows, two callbacks, actual database/GET/source consumer, and a narrowly targeted LIMIT-51 falsifier. Do not duplicate the completed two-poll or typed-numeric probes. Refresh latest PR head and active ownership before work, preserve other continuations and use expected-head fast-forward publication. Keep delivery-contract/repair decisions separate. NEX remains incomplete; Phase 0 / Gate 0 and all frozen/browser boundaries are unchanged.


## 30 November 2026 — initialization cutoff source model / INDEX §186

Parallel continuation retained research/NEX_CHAT_INITIAL_WINDOW_SOURCE_MODEL_2026-11-30.md and two experiment artifacts under research/experiments/chat_initial_window_2026_11_30/. Work still owns newest-50; this distinct model has two cases/four callbacks, twice locally with identical receipts. Both retain five rows; zero request until dispatched interval callback; fixed initial cursor T versus T+15 selects/appends 3 versus 2, second callback zero new appends. This is unchanged JS/extracted SQL with temporary SQLite/virtual clock, not actual canonical storage/Flask or native browser. Full application initialization task open if warranted. Parent d3c73dace CI 46390048677/job 141749945422 verified on actual merge 44105b9d46d2a567cf5ca794b17b68b9288a3ae8: 3,079 passed, 7 skipped, 5 xfailed, 86 subtests, 198.49s. New documentation CI separate. Refresh ownership and exact heads; no duplication, delivery policy, production changes or Gate 0 advancement.


## 30 November 2026 — actual newest-50 boundary completed / INDEX §187

research/NEX_CHAT_RECENT_QUERY_WINDOW_2026-11-30.md retains the completed five-observation/four-DB/ten-GET fixture. One internal T+1 row plus 49 newer ordinary rows is included/appended; 50 newer ordinary rows exclude it while advancing the source cursor to T+51. All rows remain stored, both second responses are empty, and cumulative appends are 1/1 versus 0/0. Distinct timestamps and pre-poll commits separate this from the prior late-arrival and initial-window questions.

The precise in-memory LIMIT-51 wrapper leaves the fit control unchanged, includes/appends the overflow row, and catches only the dedicated original expectation's actual AssertionError after every observation/cleanup. Restoring the original bound Reader on the same DB reproduces baseline overflow. Four other assessments pass; overall exit 0. Author/root/independent complete JSON is byte-identical (4d76857c533f7cb31be0344fad794eb41f7d1c6e47699346f312dca6447600c5); three output-refusal controls pass; source pins/resources/clean runtime are verified. Zero POST/model/tool calls. Node source model is not a native browser/full app or timing measurement.

The concurrent 458dac99 initialization model, all original C artifacts and prior research remain intact. Root independently replayed that model with exact semantic agreement; only runtime versions differ, and the new receipt is saved separately. Current publication-parent CI: run 46396739108/job 141772560217, actual merge 3804dee1899616d5fccf89cb8e39d0d6659a2c0d into a5648e35; 3,079 passed, 7 skipped, 5 xfailed, 86 subtests, 204.40 seconds, zero intentional deselections. Sandbox/baseline/mind-map pass with retained warnings. New publication CI is separate and will be recorded on the draft PR.

Continue the already assigned overlap fixture: one internal row; serialized callbacks versus two requests issued before either response is released, including both release orders. Observe real GET IDs/body hashes, source cursors, pending/consumption/completion checkpoints and cumulative versus new appends in one persistent context per case. Do not duplicate cap/initial-window/late-arrival work or change production. The source prediction is not yet an executed result at this checkpoint. Preserve active ownership, existing evidence and expected-head publication. No permanent-loss/complete-delivery contract or chosen repair follows; Phase 0/Gate 0 remains pending.


## 30 November 2026 — actual polling-overlap characterization / INDEX §188

The assigned overlap task is complete in research/NEX_CHAT_POLL_OVERLAP_2026-11-30.md. Three schedules/six actual GETs/one committed internal row per case produce serialized cumulative appends 1 / 1 versus overlap 1 / 2 in both response-release orders. Serialized source requests use T then T+1; overlap requests both use T. Every final cursor is T+1 and each database retains one row. Reverse completion records callback/element owners 2 then 1. This is duplicate modeled display, not duplicate persistence.

Actual Flask responses are sampled sequentially and buffered. Both unchanged source fetches are pending before either buffered response reaches Node. Separate availability/json/body/consumption/completion checkpoints, exact raw hashes and instrument ownership prevent response release from being misreported as consumption. Author/root/independent complete JSON is byte-identical (887151dcf00357173815e6d4212e717731d73a31e440d15c8ba38a460df080d7); three independent output controls exit 3 before fixture setup. All pinned sources/resources/clean checkout checks pass. No POST/model/tool/native-browser/full-app/live-timer evidence is claimed.

Publication parent `8ac1fd3f888be14baf9d9607ad22abee2f12a2a4` passed workflow [46399441985](https://github.com/kron777/Nex_v5.0/actions/runs/46399441985), job `141781772172`. Root and independent completed-log review confirm actual tested merge `cdf0188a5e8a8b016b50c3119a2b51b9b5ea7fa7` into documentation base `a5648e35ba71a949259a50a898845f66ec834431`: **3,079 passed, 7 skipped, 5 xfailed, 86 subtests**, **206.48 seconds**, zero intentional deselections. Sandbox/baseline/mind-map checks passed; map 30 nodes / 0 unverified / 12 dark / 2 blocked, with existing missing-doctrine/P13 warnings. This is the parent's CI, not the new publication's CI or execution of standalone research CLI modes.

Next uncompleted work: actual recent-query failure/retry paired control reusing initialization model case A. Preserve its rows T-1, T, T+1, T+60, T+74 (row5 committed between initialization and first callback), initialize source clock T+60 / cursor T, and dispatch callbacks at virtual T+75 and T+90. Successful baseline predicts returned IDs 5, 4, 3 then none; an exception only at the first exact recent-query delegation predicts real HTTP 500 then restored success IDs 5, 4, 3. Observe unchanged cursor T after failure and actual second URL still since=T. apiFetch rejects before json(): expect one source fetch and zero source JSON calls/consumptions for the failed callback. Keep the production source untouched; distinguish injected query failure from real outages, virtual time from measured latency, and one restored observation from a recovery guarantee. This is queued, not yet executed.

Read the current PR/head/ownership before work, preserve completed cap/overlap/initial/late-arrival/C artifacts and source-model boundaries, and publish by expected-head fast-forward. Maintain INDEX/mirror identity and exact CI checkout receipts separately from standalone CLI execution. NEX remains incomplete; Phase 0/Gate 0 and founder/frozen/browser boundaries are unchanged.


## §189 — Post-cursor display-failure source model (30 November 2026)

See `research/NEX_CHAT_POST_CURSOR_DISPLAY_FAILURE_SOURCE_MODEL_2026-11-30.md`, script and complete receipt under research/experiments. Separate from Work's active actual recent-query failure/restoration. With a modeled successful 200/JSON response [2,1] at T+2/T+1, unchanged frontend advances cursor to T+2 before append. Normal first appends [2,1]; an injected before-appendChild throw leaves []; a scrollTop throw after insertion leaves [2]. Both throws abort remaining batch. A new row 3 at T+3 is returned/appended on second callback; old IDs are not replayed in that observation. Final arrays [2,1,3], [3], [2,3]; all fixture rows retained. Exact source ranges match app.js blob d31f136b582b4166c77a66456aedf9b132f7096f. Two full JavaScript model executions agree; 12 callbacks total, zero actual HTTP/SQL, no native browser, no independent review. Synthetic fetch/row/element adapters and manual dispatch, not canonical storage or actual GET. Standalone wrapper authored but not separately executed. Actual application post-cursor display-failure fixture remains open; Work's query failure remains distinct. No policy, remedy or new defect classification selected. Gate 0 pending.

Parent 0bed696e9d35ac165f1829f650eef9d1a8a5fe91: re-read CI job 141788277991, workflow 46401330940, actual checkout bcadc91477bfb7b05fcd7f36ccb4372890036eaa into a5648e35ba71a949259a50a898845f66ec834431, 3,079 passed / 7 skipped / 5 xfailed / 86 subtests in 172.91 s; mind-map 30/0/12/2, retained missing doctrine warnings. New publication CI separate. Preserve previous artifacts and active Work ownership.


## Continuation — actual recent-query failure/restoration (30 November 2026; INDEX §190 / Supplement 113)

Saved research/NEX_CHAT_QUERY_FAILURE_RESTORATION_2026-11-30.md, frozen Python/CJS, all three full raw receipts, independent review, raw diffs, refusal evidence and historical validation code. Exact #505 baseline statuses 200/200, source JSON 1/1, cumulative appends 3/3; failure/restored statuses 500/200, JSON 0/1, cumulative appends 0/3. All five rows remain; original Reader restored between manually dispatched source callbacks. Four source recent GETs plus two observer diagnostic GETs execute. The actual route error appears in the real ring, contained disk sink and existing diagnostic endpoint. No native-GUI/error-display proof.

Root/independent reproduction agrees on all deterministic fields; eight justified volatile error leaf differences are retained rather than erased. Three output refusals pass, ignored runtime paths remain unchanged, and the fixture-only session-secret substitution is disclosed. Parent 7661926d's completed CI is verified from job 141803561107 / run 46405762643, actual merge 4d866976530cc516b6a78285471c860d383e8b70 into a5648e35: 3,079 / 7 skipped / 5 xfailed / 86 subtests, 221.61 seconds, zero deselections. Its CI does not execute these standalone CLI modes.

The §189 source-model wrapper is now root-replayed, matching its saved complete output; new replay receipt is separate and originals remain unchanged. Actual canonical-storage/Flask display-failure characterization is still open. Next separate consumer check is MetaAwareness payload-to-preview. Preserve ownership, current numbering, runtime source pins and all earlier C artifacts. NEX is incomplete; Gate 0 pending.


## Continuation — MetaAwareness preview and next actual display-fault task (30 November 2026; INDEX §191 / Supplement 114)

Saved research/NEX_META_AWARENESS_PREVIEW_2026-11-30.md, frozen Python/CJS, author/independent/root raw receipts, independent review, output-guard evidence and historical validator. Actual error_channel_length changes 0→1 while both exact helper outputs remain beliefs:? pipeline:?; the labelled synthetic beliefs=23/pipeline_runs=17 control changes the preview. The fixture executes real poll/pack/now and isolated error recording, with no scheduler/submit/Sense-event storage/HTTP/native GUI. Separate source inspection preserves the full stored-payload API boundary.

Independent review verifies the declared semantic projection and all excluded stable fields, with ten justified raw leaf differences per comparison; all runtime contents remain unchanged. Three independent and four distinct author destination refusals pass. Full artifacts retain source pins, actual payload/log hashes, scoped call inventory and restoration evidence. Earlier C, v3 and consumer artifacts remain byte-identical; opening navigation and the INDEX mirror now cover §§190–191 / Supplements 113–114.

Next uncompleted task: extend §189's post-cursor display-failure model to actual canonical temporary storage and Flask responses on exact #505. Seed two internal rows at T+1/T+2, initialize at virtual T+60, and compare normal append, one failure before appendChild insertion, and one scrollTop failure after insertion. After the first completed callback, Writer-commit/Reader-confirm a third row at T+3; dispatch a second callback. Preserve original source cursor and generated URLs, separate actual body delivery/JSON/append/callback observations, verify all stored rows and cleanup, and keep fault injection confined to the modeled element boundary. This task is queued, not executed by §§190–191; no native timing, replay policy or repair is selected. Refresh remote head and active ownership before starting or publishing. NEX remains incomplete; Phase 0 / Gate 0 pending.

## Continuation — captured-body offline second-insertion replay (30 November 2026; INDEX §192 / Supplement 115)

A distinct offline replay uses the two captured successful §190 bodies [5,4,3] and [] rather than new HTTP or synthetic SQL. Exact #505 frontend excerpts; virtual T+60 initialization, T+75/T+90 manual callbacks. Normal final elements [5,4,3]; modeled second appendChild throw [5]; modeled second scrollTop throw [5,4]. Row 5 completes insertion and scroll before either fault on row 4; row 3 is not attempted in fault cases. All six callbacks per execution complete with one JSON consumption each, cursor T+74, zero new appends on the second callback. Two executions match in full. Historical DB rows are input evidence, not new Reader confirmation. Separate same-assistant receipt checker rejects seven altered receipts; local body-hash check matches the recorded bodies. No independent runtime/reviewer, fresh GET/DB operation or native browser. Actual queued §189 three-control canonical-storage/Flask upgrade remains open because the supplied workspace/venv locators are absent, Flask import fails and fresh network Git access fails.

Saved research/NEX_CHAT_CAPTURED_BODY_SECOND_INSERTION_REPLAY_2026-11-30.md and four adjacent experiment artifacts. Next remains the actual §189 three-control canonical storage + Flask fixture with a newly committed third row; use a clean available runtime, do not duplicate active ownership, and distinguish raw telemetry from normalized comparisons. Gate 0 pending.


## Continuation — actual display-failure question completed (30 November 2026; INDEX §193 / Supplement 116)

Saved research/NEX_CHAT_POST_CURSOR_DISPLAY_FAILURE_ACTUAL_2026-11-30.md, new frozen Python/CJS, all three complete receipts, independent review, exact raw comparisons, destination refusals and historical validator. Six actual source-generated GETs return 200 with consumed bodies [2,1] then [3] in each case. Cursor T+2 precedes the first modeled fault; final row associations [2,1,3] / [3] / [2,3] distinguish normal, before-insertion and after-insertion throws. All three real rows remain after close. The old assistant-role synthetic corpus required explicit valid nex adaptation; the rejected setup is not a passed case. Clock/timer/element operations remain models, not native GUI evidence.

Root/independent review confirms only twelve real close timing leaf differences; every other raw field agrees. All 1,101 runtime entries remain unchanged and three output refusals pass. The separate §192 portable wrapper and checker now execute independently with byte-identical output, saved as new evidence without rewriting originals. Parent f7dc1eda CI passed run 46414282360 / job 141832897534, actual merge de91431f7fed1b272e6589ba9425264b22fa93de into a5648e35, with 3,079 passed / 7 skipped / 5 xfailed / 86 subtests in 169.71 seconds and no deselections. This is parent CI, separate from standalone fixtures and later publication CI.

Next active ownership is the beliefs_query result-state study: real matched lookup, independently empty eligible pool, one fault confined to the exact auxiliary initial Reader query while matching data remain, then restoration on the same Reader/database. Ordinary and auxiliary consumers must share the Reader as normal wiring does; observe ordinary erosion writes and all model/retry/trace/storage effects separately. Keep model responses deterministic and claims about tool-derived prompt blocks narrow. Refresh current remote ownership and numbering before publication; do not duplicate a running study. Phase 0/Gate 0 and frozen/production boundaries remain unchanged.


## Continuation — beliefs_query result-state boundary (30 November 2026; INDEX §194 / Supplement 117)

Saved research/NEX_BELIEFS_QUERY_EMPTY_FAILURE_BOUNDARY_2026-11-30.md, frozen Python driver, complete author/root/independent receipts, review and refusal evidence. Healthy-empty and a targeted auxiliary read failure produce equal successful ToolResults and tool-derived blocks in actual user-message model content; stored/returned attribution stays beliefs_query. Whole turns remain distinguishable: the failure retains matched ordinary context and an actual retrieval ERROR. Four real POSTs exercise 12 retrieval calls, four tool/model calls, six ordinary usage updates and one precise pre-delegation exception. Same Reader/database restoration returns the matched positive result.

Preserve both ordinary fallback and FocalSet retrievals, shared Reader identity, seed-pausing/eligible-pool checks, real erosion writes and explicit semantic/memory/provenance fixture settings. Do not treat the output trace’s hashed tool_used as plaintext, an empty result as verified data-access success, a semantic digest as full raw identity, or a fixed reply as model adoption. All raw requests/traces/logs/rows remain saved; ignored-runtime and explicit log containment checks are part of the review. The result.success contract remains open, with no new production remedy or defect number.

Publication parent 15e272906446cb736cbbf7277e7eca79438da200 passed workflow 46423460698 / job 141864278372: actual merge a3dff8fdcccc1dc0a0aa22fb094a9cb7e3dc78be into a5648e35ba71a949259a50a898845f66ec834431, 3,079 passed / 7 skipped / 5 xfailed / 86 subtests, 212.82 seconds, zero intentional deselections. Sandbox/baseline/map30/0/12/2 pass with existing doctrine/P13 warnings. That CI does not execute the new research CLI or establish a later head’s status.

This result-state task is complete at its bounded fixture scope. The next actual task is assigned from research/NEX_INTEROCEPTION_SAMPLE_AGE_NEXT_PROTOCOL_2026-11-30.md: real poll/submit at T, the same persisted sample at assembly time T+3,600, and a real count-changing repoll/submit positive control followed through SelfModel and INSIDE chat. Source/ownership pins and independent protocol review are saved under research/receipts. Sample timestamp and new assembly/cache timestamps must remain separate; compare only the named sample-derived block and preserve all actual prompts. No runtime result for that protocol is claimed here. Refresh active ownership before execution/publication; do not duplicate completed display or beliefs-query studies. Preserve Phase 0/Gate 0, frozen authority and all prior artifacts.

Publication review correction: the first historical audit program used direct SQLite reads and failed the repository canonical-access scan. Its original source is archived as historical JSON, its initial review receipt is unchanged, and a distinct v2 validator/review uses pinned substrate.Reader.connection with closed-database byte checks. Only the audit reran; the three experiment receipts and refusal evidence remain unchanged. The canonical-access gate now passes.


## Continuation — actual retained Interoception sample age (30 November 2026; INDEX §195 / Supplement 118)

Saved research/NEX_INTEROCEPTION_SAMPLE_AGE_ACTUAL_2026-11-30.md, frozen instrument, complete author/root/independent receipts, raw comparisons, independent review and destination refusals. Two real polls/submits and three actual INSIDE requests give sample ages 0 / 3,600 / 0 and model-facing SelfModel counts 76 / 76 / 77, with locked count 76. The first two requests use the same stored event and payload; the actual paused Tier-7 count control and repoll create event 2. Snapshot assembly time changes separately from sample time. No expiry threshold, host incident or model adoption is inferred.

Shared canonical owners and actual other consumers are preserved. Three direct snapshots, zero SelfModel tick/state calls, six format calls, six empty ordinary retrievals, three Harmonizer/BSM ticks and one BSM observation are retained. Three model calls have no extra retries; tool selections are None and no tool executes. Named module clock bindings are restored, shared time.time is unchanged, and AppState.now_fn belongs to the disposable fixture. Real diagnostic and unrelated cache clocks remain raw. Canonical Writer workers run and are drained.

Both full comparisons list 381 raw difference entries / 315 leaves after literal root remapping, with no stable difference after the independently validated replacements. Source-set SQL parameter order is normalized only after checking the exact thirteen-member query. Full normalized SHA-256 is 86bfc20ba8b605eee79a1cee333da65caa72faa85469777abd3634698340cc03; the declared projection remains a distinct digest. All 1,101 runtime entries and 15 named outside paths are unchanged; three output refusals pass and canonical Reader checks confirm the closed stores. The inherited error-helper execution label is qualified as binding preservation in this no-event run.

Parent f90e8f47 passed run 46427360965 / job 141877674943, actual merge 00581f734ca15cc58c2fb37c3941f1eb9d44b7e3 into a5648e35ba71a949259a50a898845f66ec834431: 3,079 passed, 7 skipped, 5 xfailed, 86 subtests, 256.54 seconds, zero intentional deselections. Sandbox/baseline/map checks pass with existing warnings. The saved parent receipt is separate from standalone execution and the later publication head’s CI. This bounded sample-age task is complete; refresh ownership and the next source protocol before continuing. No production, frozen authority, activation or Gate 0 change.

The next queued protocol is research/NEX_SELFMODEL_TWO_STATUS_NEXT_PROTOCOL_2026-11-30.md, with source, ownership and independent-scope receipts under research/receipts. It proposes three observations of one real DynamicState: stable before, one original Bonsai attendance deliberately scheduled between SelfModel's two status reads, and stable after. Source predicts structured active counts 0/0, 0/1 and 1/1; those are predictions, not executed results. Both thresholds are focus > 0.05. The current formatter omits meta-awareness, so this candidate cannot by itself show contradictory model text. Preserve six actual status returns by value and require one original attendance outside production catches. Refresh ownership before implementation.


## Continuation — offline SelfModel formatter projection (30 November 2026; INDEX §196 / Supplement 119)

Saved research/NEX_SELFMODEL_FORMATTER_PROJECTION_REPLAY_2026-11-30.md, exact excerpt, three captured §195 snapshots, portable CLI and both full receipts under research/experiments/selfmodel_formatter_projection_2026_11_30/. Two identical 12-observation local executions (three historical controls, nine synthetic leaf perturbations), three refusal controls. Mixed 0/1 versus matched 1/1 meta/attention with identical supplied hot focus produce the same formatter string; attention count/focus positive controls change it. No actual status, attendance, canonical DB, HTTP, model or native browser execution. Actual real two-status protocol remains queued; runtime locators were absent and git DNS failed. Parent CI 46431984004 / 141893848818 re-read, merge 5f5c79189652b2ec86eb228dc325f3854164468d into a5648e35, 3,079 passed / 7 skipped / 5 xfailed / 86 subtests in 218.90 seconds. Refresh ownership before implementing real protocol. Do not repeat this offline replay or infer a coherence requirement, repair or Gate 0 change.

## Continuation — actual SelfModel two-status composition (30 November 2026; INDEX §197 / Supplement 120)

Saved research/NEX_SELFMODEL_TWO_STATUS_ACTUAL_2026-11-30.md and the frozen driver/full author-root-independent receipts. One actual attendance between the original status calls produces meta/attention 0/1, bounded by stable 0/0 and 1/1 controls. The first return is captured by value; each actual status has a consistent focus > 0.05 count. Middle/final exact formatter strings match because meta-awareness is omitted. Source-call profiling distinguishes six status calls, one attendance, three snapshots/formats, seven tree snapshots including the final observer, and twelve canonical Writer lifecycles. No clock, status return or row is fabricated.

All 76 initialized beliefs and complete logical stores remain unchanged. Actual inside retrieval gives 8→5→3 rows/standing points/rendered points; the absent Interoception sample separately gives a default graph line 0/0. Keep those facts distinct. Preserve raw timestamps, uptime, source-IN order, stores/hashes and narrow independently audited comparison rules. The runtime inventory of 1,101 entries and the 15 named external paths remain unchanged; class-method/Reader/profile/environment restoration and Writer drain are verified. No HTTP/model/native GUI, builder or background faculty loop is executed.

Separate §196 independent replay passes all 12 observations with only the Python-version leaf differing. The original source/input/receipts stay unchanged; its original three refusal controls were not independently rerun. Its ordinary local file I/O and misnamed unexecuted method are qualified in the later report. Historical validators retain original path/workdir dependencies; portable entry points are identified separately.

Parent eed83ec4 passed run 46434779138 / job 141903720412, actual merge e0753f6e24decee87444ee38af2c6e938c1cbf64 into a5648e35ba71a949259a50a898845f66ec834431: 3,079 passed / 7 skipped / 5 xfailed / 86 subtests, 260.88 seconds, zero intentional deselections; sandbox/baseline/map pass with existing warnings. This remains separate from later-head CI and standalone execution.

Continue immediately with the assigned G-51 CounterfactualNode selection question once current ownership is refreshed. It follows two real ProblemMemory.open rows through repeated actual node ticks and healthy empty TimeFetch reads, then one original touch of the older row as a discriminating control. Do not mistake source predictions for completed measurements, omit the real SelfNarrative hooks, infer fairness policy, or change Gate/scheduling/lifecycle semantics. A saved study or green CI is a checkpoint during active authorized work; keep the research–develop–observe–manual loop moving while respecting actual execution and authority boundaries.

Full comparison follow-through: both actual-study comparisons contain 477 raw differing leaves and 464 after literal runtime-root remapping; independently validated replacements leave zero stable differences (complete normalized SHA-256 391053b61de88ae94536890cdbcbd9385c49faef27972cacee7b3b15d2eb904d). All actual uptime values remain exact zero in that full comparison. Canonical closed-store audits and three destination refusals pass. The complete report distinguishes historical audit programs from the portable driver.

Next source protocol: research/NEX_COUNTERFACTUAL_SELECTION_NEXT_PROTOCOL_2026-11-30.md and four receipts under research/receipts are saved. The actual G-51 characterization is assigned and in progress, with A/A/B still a prediction. Real tag-generation success/stderr and persisted SelfNarrative hooks are required; caught failures cannot count as healthy empty retrieval. The historical specification's locked-design header and amended-draft footer are both retained, with approval status unresolved.


### Parallel G-59 evidence addendum — state label and two cooldowns (30 November 2026)

[Report](research/NEX_PROBLEM_INJECTION_STATE_COOLDOWN_EXTRACTED_2026-11-30.md) and [complete reproducible archive](research/experiments/problem_injection_state_cooldown_2026_11_30.tar.gz). Two same-environment runs, six cases each, exact extracted selector/observe and generator prompt/writeback blocks with synthetic row, clock and classifier adapters. In each open/stuck/closed control, candidate 1 is selected and receives identical “still open” text. Duplicate stripped text from another source produces no modeled observation write; global floor advances to T, no selection at T+2399 and candidate 1 returns at T+2400. Novel text adds one tagged observation and candidate 2 is selected at the boundary; state unchanged. This adds a distinct result-state/consumer question under G-59/E-04, not actual canonical storage, generator execution, host occurrence, independent reproduction, or a policy/repair. Complete raw receipts match; actual application fixture remains open. G-51 ownership and its reserved section remain separate. Parent f1352fafa CI 46442776471/job141931985116, merge ea1d7cc4f7c506ab1fda6866aee1b662b98f125a into a5648e35ba71a949259a50a898845f66ec834431: 3079 passed/7 skipped/5 xfailed/86 subtests, 257.52s; no deselection, sandbox/baseline/map pass with existing warnings. No Gate 0 change.


## Continuation — actual G-51 healthy-empty selection (§198 / Supplement 121)

Saved research/NEX_COUNTERFACTUAL_SELECTION_ACTUAL_2026-11-30.md and complete frozen instrument, author/root/independent runs, failed-attempt source/receipt, execution manifests, full raw differences, canonical closed-store review and three destination controls. Two original opens and successful tags persist two problem_opened narratives. Three original CounterfactualNode/TimeFetch ticks select A/A/B with successful empty belief queries; one original explicit touch(A) is the sole post-open problem mutation. Actual timestamp order is strict and unpatched. Every tick itself leaves the full problem/narrative rows unchanged. The touch Writer return 2 is lastrowid; only A.last_touched_at changes.

The independent audit passes with 567 raw differing leaves per comparison / 514 after literal root remap / zero stable differences after validated clocks, stores, hashes, inventories and finite close timings. Full normalized SHA b15350ffbf9e5214a6992ca265eed3bdec054cda871cdc9febdee95186c469ef; semantic projection 875f431bc0ce7c63e25c0e404850a5e61999a14adbe2a3a1d1e5b150826578e7. Canonical Reader verifies all six closed databases per run without byte changes. All 1,101 runtime entries and 15 named outside paths remain unchanged. The failed first wrapper cleanup remains separate from accepted observations.

Scope details are material: 38 named pins / 36 imports overlap in 30 for 44 distinct files; six extra imports are independently pinned. Twelve Writer lifecycles close. The 373 writes include initialization plus five producer writes; 381 Reader.read calls include 363 full-store and 12 other observer calls, leaving six tick-owned reads. No candidate/refinement/Gate/promotion/Fountain/HTTP/model/background loop executes. The reported 300-second interval is not waited. This refines G-51, not fairness policy, host starvation frequency, a repair or Gate 0. Historical specification approval remains unresolved with both status statements retained.

Earlier head f1352faf CI is root/independently verified: run 46442776471 / job 141931985116; tested merge ea1d7cc4f7c506ab1fda6866aee1b662b98f125a into a5648e35; 3,079 passed / 7 skipped / 5 xfailed / 86 subtests in 257.52 seconds, zero intentional deselections. Sandbox/baseline/map pass with retained warnings. Saved research/receipts/phase0_f1352faf_ci_2026_11_30.json. This is earlier-head CI, separate from standalone research and the concurrent/new publication CI.

Next active work is original ProblemMemory.open → parallel original ProblemMemory/SelfNarrative chat consumers → actual Flask/VoiceClient payload. formatter_followthrough implements, two_status_review independently reviews/reproduces, root reproduces/publishes. Source/duplication review credits #449/#450/#452/#493/#497; predicted narrative sentence counts 1/0/1 must be distinguished from the problem block expected in all three. No runtime outcome or publication number is claimed here. The separate G-59 extracted audit is now published in the retained addendum; that worker now owns the distinct G-80 pending-overwrite audit. Refresh PR ownership and head before publication, preserve concurrent files and numbering, keep saving, and continue useful bounded Phase 0 work within current authority.


Next assigned source protocol: research/NEX_PROBLEM_NARRATIVE_CHAT_NEXT_PROTOCOL_2026-11-30.md and five receipts under research/receipts are saved. Source/duplication review is complete; the actual three-request joined-producer study is assigned and in progress, with complete narrative sentence counts 1/0/1 still a prediction. The parallel ProblemMemory block must remain observed in all three requests, with actual ordinary retrieval writes retained. Earlier #449/#450/#452/#493/#497 evidence is credited. No separate publication number is reserved by this protocol.


### Parallel G-80 extracted reanimation pending-consumer characterization (30 November 2026)

See [report](research/NEX_REANIMATION_PENDING_SOURCE_CONSUMER_2026-11-30.md) and [complete archive](research/experiments/reanimation_pending_source_consumer_2026_11_30.tar.gz). Five sequential cases, twice executed with byte-identical full receipts: healthy wake A → [1], []; exact post-pop lookup fault/restoration and later wake B → [], [], [2]; non-cadence → [], [1]; two wakes before consumption → [2], []; serialized wake/consume → [1], [2]. All synthetic original beliefs remain; A/B marks persist in the two-wake/failure cases. Full unchanged reanimate module and exact Fountain consumer excerpt execute real source SQL against synthetic in-memory SQLite schema/adapters and module-local virtual clock. Not actual canonical runtime, scheduler ordering, full generator, model or live host evidence. G-80 delivery contract and actual fixture remain open; no repair selected. Previous publication 6b4975ff CI 46447530182/job141948836544: merge ad9829c690427c030855247b8bd4ac0bd82c24a1, 3079 passed/7 skipped/5 xfailed/86 subtests, 256.56s, zero intentional deselections, baseline/map pass. Numbered Work sections and all previous evidence preserved.


## Continuation — one problem producer and parallel chat consumers (§199 / Supplement 122)

Saved research/NEX_PROBLEM_NARRATIVE_CHAT_ACTUAL_2026-11-30.md and frozen b06a6ad4 instrument, three full raw receipts, execution/correction history, complete comparisons, canonical closed-store audit and destination controls. One original open and hook precede exact-title/prefixed/restored-title requests on the same owners. Original PM block appears in all three actual user messages; full narrative sentence appears 1/0/1 and never in system messages. The same source rows remain unchanged, all queries succeed and all three requests reach one actual speak/transport callback each. Existing related PRs are credited.

The prefix also changes ordinary retrieval. Preserve 1/2/1 INSIDE and 10/10/10 FocalSet results, 34 actual erosion updates, 3 sessions / 6 messages and original clocks/cache effects. Do not equate narrative absence with whole-prompt invariance or problem loss. Complete model requests and six retrieval arrays match across these reproductions; complete raw receipts differ and remain unnormalized apart from explicitly disclosed path/identity comparison views. Full audit classifies all differences, with no unexplained category or claim of full normalized equality. Canonical audits leave all 18 data/sidecar files per run unchanged.605 of 690 Reader API calls are full-store observers; 56 profiling targets and 60/73 source inventories have explicit scopes.

Failed attempt 1 and the pre-run review miss are preserved: the trace stores prompt hash/UTF-8 length/type. Corrected source changes only the oracle and keeps actual payload checks. Raw failed execution/trace/integrity, source archives and exact revision diffs remain distinct from the three accepted observations. No production changes.

Completed parent ddf46769 CI: run 46449347103 / job 141955440570, actual merge 600fe5199e66f213b5c06dfb5e6a615e1f262ebe into a5648e35, 3,079 passed / 7 skipped / 5 xfailed / 86 subtests, 200.08 s, zero intentional deselections; sandbox/baseline/map pass with retained warnings. Earlier 6d47 was cancelled during image build; tests skipped, cause unstated. Receipts for both and earlier6b are saved. Parent CI does not collect research CLI modes or establish later-head status.

G-59's unchanged extracted portable probe has a separate root replay with identical complete output and source/full-raw review, preserved alongside original archive/report. No actual G-59 generator/storage evidence follows from that replay. Current source review proposes a smaller actual close/resume transition and Fountain-versus-normal-matcher observation; all state/cooldown/writeback claims outside that boundary remain open. formatter_followthrough and two_status_fixture are reviewing the protocol; root owns assignment/publication. Refresh current remote/ownership before execution. Keep saving and progressing useful authorized Phase 0 work, preserving other workers' addenda and every frozen artifact. Gate 0 pending.


Next assigned actual protocol: research/NEX_PROBLEM_CLOSE_FOUNTAIN_NEXT_PROTOCOL_2026-11-30.md is frozen at SHA-256 8fd9b525b1ed71f39382b4ef00fc93fd94dc18489656e60669f3f2c3294aa132, with source, prior-coverage, ownership and independent-review receipts plus their manifest under research/receipts/problem-close-fountain-next-protocol/. Root has read and accepted its bounded scope. Actual implementation is assigned to formatter_followthrough, independent source/reproduction review to two_status_fixture, and reproduction/publication to root, reserved INDEX §200 / Supplement 123. Three original full prompt builds surround one original close and one resume of the first actually selected winner P; the same original normal matcher runs alongside. P/P/P and matcher1/0/0 remain predictions. Actual WorldBridge empty queries/logs, real classifier, narrative hooks, dynamic argument producers, original clocks/random context, self-binding writes and ancillary SQL fallbacks must remain visible. This is not a full fire, cooldown/writeback, stuck-state or G-80 upgrade. No actual result is claimed by the source protocol.


### Parallel G-83 groove replay and stillness consumer — extracted-source evidence (30 November 2026)

[Report](research/NEX_GROOVE_STILLNESS_REPLAY_SOURCE_MODEL_2026-11-30.md) and [complete archive](research/experiments/groove_stillness_replay_source_model_2026_11_30.tar.xz). Five cases, 12 prefix ticks and one observer-only step each, twice executed with identical complete receipts (SHA-256 8a8f524869aa1416b62b329cabbb97deda9d4828516756c43c43b669614ef9e1). One unchanged unacknowledged alert is selected repeatedly, producing event counts1/2/3 and engaging the original extracted crystallizer guard at count3. A fourth repeat adds an event without another active row; at exact virtual expiry the guard permits passage before the next tick, then the same source re-engages with count5. Acknowledgement-after-first, three distinct IDs, strict age boundary and empty controls pass. Original event INSERT omits groove_id; narrative hook arguments are tapped, not stored. Source-generated excerpt Git blobs match local excerpts exactly. Separate synthetic SQLite stores/virtual clock, truncated groove tick prefix, original detector/write/threshold and guard; no canonical runtime, full tick/crystallizer, native browser, model, actual diagnostic/narrative stores or host evidence. Actual full application and independent review remain open; no acknowledgement/stillness policy or repair selected. Earlier ddf46769 CI 46449347103/job141955440570 re-read: tested merge600fe5199e66f213b5c06dfb5e6a615e1f262ebe into a5648e35, 3079 passed/7 skipped/5 xfailed/86 subtests, 200.08s. §199 parent CI 46456683166 in progress at observation. §199/§200 Work evidence and ownership preserved; no Gate 0 change.


## Parallel G-76 — threshold counter versus transition trigger (30 November 2026)

[Research report](research/NEX_EROSION_TRIGGER_COUNTER_SOURCE_MODEL_2026-11-30.md) and [complete reproducible source-model archive](research/experiments/erosion_trigger_counter_source_model_2026_11_30.tar.xz). Qualifies the earlier G-76 wording without rewriting historical findings: ordinary use increments only use_count, but calls the same erosion checker and **can trigger a stage transition when the pre-existing reinforce_count is already at threshold**. Two local runs of seven cases / nineteen operations each executed the exact pinned erosion and undo_log module bytes with synthetic SQLite schema and Writer/Reader/diagnostic adapters. Eleven uses at reinforcement 9 leave external unchanged; reinforcement from 9 to 10 normally advances and resets; a pre-existing reinforcement 10 advances on use; a single targeted checker read failure after the reinforcement increment preserves count 10 and external state, then the next use advances, resets and writes one undo row. Periodic pass is an alternate trigger; locked and protected controls increment use but do not advance. All 28 raw differing leaves are retained, limited to actual clock fields and their SQL/row aliases; no stable difference under the included validator. No canonical runtime/host/independent reproduction, no actual promotion/retrieval invocation, no changed policy. G-76 stays OPEN; distinguish trigger from threshold contribution. Canonical temporary-store test of interrupted check and subsequent use remains unexecuted. No numbered section reserved; Work §199/§200 remains separate.

G-83 publication `1e3dd15d24b911c971fc7c1ce3852d20208de1c4` CI run 46457924515 / job 141985889389 completed success; actual checkout `7b8926e85aed7964009a8a5d50d21beb9b340e60` into documentation base `a5648e35ba71a949259a50a898845f66ec834431`: 3079 passed, 7 skipped, 5 xfailed, 86 subtests in 178.20s, zero intentional deselections, baseline and map (30/0/12/2) pass. This is prior-head CI, separate from G-76 source-model executions.


## Parallel G-74 — Warrant eligibility versus persisted membership (30 November 2026)

[Report](research/NEX_WARRANT_SELECTION_PERSISTENCE_SQL_2026-11-30.md) and [complete SQL fixture archive](research/experiments/warrant_selection_persistence_sql_2026_11_30.tar.xz). Two local three-observation runs, full 37,619-byte receipts identical (SHA-256 586252f0e58ec4c8d6980be590f8585bb97e0531d16a682e1dceae5653703b93). Exact pinned source SQL on in-memory schema/explicit synthetic rows and scores: T3 retired marker alone leaves row in score, survival and ordinary candidate pools. Pausing one scored row and moving another to T8 excludes both from the next selection, but the exact score UPSERT leaves their prior complete rows at fixture computed_at=1000; active rows refresh at 2000, restored rows at 3000. Separate validator recomputes current membership. This is a statement-level persistence result, not observed stale score consumption, full scoring, canonical storage, native browser, host or independent reproduction. No lower-tier retired normal producer established; ordinary candidate SQL is not ranked retrieval. One existing-output refusal passes. G-74/G-75 remain OPEN; no policy or repair selected. Work §200 and prior addenda preserved. Parent ae34b1c6 CI 46460032979/job141993408826 completed on actual merge687a6d7ce9e055f5d800dd5940e67e92d885d680 into a5648e35ba71a949259a50a898845f66ec834431: 3079 passed, 7 skipped, 5 xfailed, 86 subtests, 225.23s, zero intentional deselections. Separate from this SQL fixture and new publication CI.


## Parallel G-81 — notification sampling and clock watermarks (30 November 2026)

[Report](research/NEX_DIVERSITY_CLOCK_SAMPLING_SOURCE_MODEL_2026-11-30.md) and [complete extracted-source archive](research/experiments/diversity_clock_sampling_source_model_2026_11_30.tar.xz). Two local runs of five cases/15 observations, complete 3,740-byte receipts identical (SHA-256 7ca299a69e65720757f82c97a71a37837d9f44f542a379b5ef1ce0ce61926257). Exact original notify_fire/current_fire_count and ClockRunner constructor/tick execute with synthetic producer totals, callback hooks and stop flag. 20 modeled outputs/17 notifications do not trigger fast; three later notifications trigger at20. A first sample41 calls fast once at41, next60 does not,61 does; first sample2000 calls each band once. A stop set by the fast hook at200 leaves all watermarks0 and skips medium; explicit fixture stop clearing then same-count tick calls fast and medium, updating200/200/0. Source additionally establishes normal core increment can precede a shutdown return before notification, beyond the three alternate output paths. Actual callback work, full Fountain, real storage, background timing, host, independent reproduction and G-80 delivery remain unmeasured. No catch-up/stop/definition-of-fire policy selected; G-81 remains OPEN. Parent G-74 CI 46472346162 in progress at observation; earlier completed G-76 counts retained. Active Work §200 and other workers' markers preserved.


## Parallel G-54/G-75 — recorder output versus scorer input (30 November 2026)

[Report](research/NEX_WARRANT_RECORDER_SCORER_INPUT_BOUNDARY_2026-11-30.md) and [complete extracted-source archive](research/experiments/warrant_recorder_scorer_input_boundary_2026_11_30.tar.xz). Six cases twice, 60 original SQL calls per run, full raw receipts byte-identical SHA-256 35b7f02fb4778b8755e5058b0e22d32192f7c9d3c46d692d5c74c7d3edb1274a. Exact scorer lines 60–210 execute through synthetic in-memory SQLite Reader and explicit fixture time. Synthetic recorder two-day summary, failed survival row and prior score 0.99 leave computed T6 result unchanged; two raw retrieval days raise warrant 0.221242→0.345915; fixture raw removal restores baseline with recorder rows retained; raw paradox mark zeros T6 survival and score, restoration returns baseline. Locked T1 control unchanged. No original scorer query reads belief_use_day, belief_use_days, belief_survival or belief_warrant. Warrant validator uses fresh compute_all output by source inspection only. Original Recorder, canonical owners, actual retention, full validator, independent reproduction and host unexecuted. No repository-wide persisted-score reader proven absent. No contract or remediation selected. Parent 5dc3c091 CI 46473130258/job142040223824: tested merge21e880db0620855b193d6847d81409964c694b5e into a5648e35, 3079/7/5/86 in 253.59s; sandbox/baseline/map steps pass. Separate from standalone fixture. G-54/G-74/G-75 remain open; Work §200 reserved.


## Parallel G-55 — RememberLoop lineage consumer boundary (30 November 2026)

[Report](research/NEX_REMEMBER_LINEAGE_CONSUMER_SOURCE_MODEL_2026-11-30.md) and [complete extracted-source archive](research/experiments/remember_lineage_consumer_source_model_2026_11_30.tar.xz). Two local four-observation runs, identical full receipts SHA-256 35705d0310f6b374f664589f2098b2531fe1f5f3c9628d1847043fda78a63e92. Exact RememberLoop selector/composition/tick, ancestry and Warrant excerpts through synthetic Reader/Writer/Voice/partial SQLite schemas and explicit fixture time. One original tick returns parents1/2, actual adapter lastrowid3, no lineage rows; ancestry [] and both parent scores unchanged. Fixture-only two reference lineage rows make ancestry1/2, child indep_n1/warrant0.066667 and old parent sustain days1→2/warrant0.238383→0.363055; removing fixture rows restores complete post-producer stores and scores. 43 consumer SQL reads, three producer reads/one write, original composition prompt captured. Caller-supplied tags trigger writer-wrapper pass-through by source inspection only. No actual canonical runtime, original wrapper, real model/HTTP, normal activation, independent execution or chosen relationship/repair. G-55 remains OPEN. Parent acd8c7d4 CI 46481175220/job142068585371: checked-out merge de328950e9c4e76401f2d8c22255e148ac38fc31 into a5648e35, 3079/7/5/86 in 251.74s, all job steps pass/map30/0/12/2. Work §200 reserved.


## Continuation — actual closed-problem consumers (§200 / Supplement 123)

The report is research/NEX_PROBLEM_CLOSE_FOUNTAIN_ACTUAL_2026-11-30.md. Driver b071eb08a09172ab0e9d0fb8e40863dcc3d0a2ec32b5f206bffd8311aeeee99b and complete author/root/independent run and review evidence are in research/experiments. All prescribed executions passed on their first actual run after three pre-execution instrument corrections. No failed actual run is omitted.

Each run uses original initialization, canonical Reader/Writer owners/workers, three original PM openings, their real tags and narrative hooks, the shared WorldBridge and the original Fountain prompt builder. Original close changes only P.state/resolved_at/last_touched_at and writes the fourth narrative. Original resume returns closed and writes nothing. Actual selection P/P/P and complete “still open” block1/1/1 coexist with normal matcher1/0/0. Every WorldBridge outer predicate is a healthy empty selection with a real persisted log. Six bindings, six activation calls, real random context and all physical clocks remain; no generate/speak, cooldown advance or writeback is exercised.

Independent review reconstructs all nine full prompts and verifies the complete transition, full canonical stores, manifests and diagnostics. Three archives preserve 88 exact original files / 54,048,221 bytes. The two full structural comparisons retain 20,588 and 20,548 differences, becoming 4,459 and 4,419 after literal path remapping only. All 121 tables per run match independent closed-store readback; all observed DB/sidecar bytes are preserved. Three preflight refusals pass. Existing runtime entries and 24 named outside paths remain unchanged.

Keep the observer qualification: original probabilistic lazy imports make root's union 98 files versus96 in author/independent. The late module's connect alias is outside the recorded restoration list; a remaining alias until subprocess exit is a source inference, not a saved final identity observation. Constructor schemas differ through four new empty tables/seven indexes. Twelve ancillary caught schema errors and three DEBUG channel records remain separate. The report includes these limitations; original evidence is unchanged.

The parallel G-80/G-83/G-76 reviews are now complete. Their new review directories preserve one unchanged independent replay each, complete raw comparisons and source notes. G-80's only full difference is SQLite version; its dormant scanner locator is corrected additively to pick_dormant. G-83's two full differences are Python/compiler and SQLite versions. G-76 has28 exact clock/alias differences in every pair and zero others, with an independent exact-SQL audit qualifying the broader archived comparator. No actual full application claim is added by those models.

Earlier verified publication ae34b1c6 passed run46460032979/job141993408826 on actual merge687a6d7ce9e055f5d800dd5940e67e92d885d680 into a5648e35:3079 passed/7 skipped/5 xfailed/86 subtests,225.23s,zero intentional deselections. Root/peer full-log receipts are saved, alongside separately verified 2dd30209 and1e3dd15d CI. The INDEX table gives their exact distinct runs/merges; future publication CI remains separate.

Next work is the source-reviewed full-retrieval G-80 protocol saved at research/NEX_REANIMATION_FULL_RETRIEVAL_NEXT_PROTOCOL_2026-11-30.md (SHA-256 82eb42d5e7b99b8953c76dd7e47a2e188bedf7dca9ddc2f6faabb416b0ccad1a). Its distinct boundary is the complete original retrieval method: a belief absent from the pending slot may still enter ordinary retrieval, and dedicated/ordinary paths may both contribute one ID. Root has accepted the bounded protocol and assigned g80_actual_author to implementation with g80_actual_review providing independent review and reproduction. These are predictions until actual execution. Root owns publication/coordination; recover_latest_nex reviews the reconciled §200 publication tree. Preserve other workers' active markers. No production edits, frozen S01–S25/M1.8 change, merge/deploy, browser use, policy selection or Gate0 declaration. Continue from this checkpoint into the next authorized question.


## Continuation — actual reanimation and complete retrieval (§201 / Supplement 124)

§201 / Supplement 124 completes the actual two-wake/full-retrieval relation in a fresh canonical two-belief cohort: A/B returned multiplicities 1/2 then 1/1, dedicated lookups 1/0, both marks persistent, complete beliefs unchanged. Three unchanged runs agree on the explicitly narrow relation; retain full raw comparison and source/containment limits. G-80 remains OPEN for delivery/durability policy. The next distinct source question is being prepared under Work ownership: actual ProvenanceErosion record_reinforce/check failure followed by BeliefRetriever.retrieve, distinguishing a returned confidence copy from a later committed update within that call. No result is claimed; complete source review precedes implementation and execution. Preserve other active ownership and do not infer host operation.

Independent full-raw, retained-store and archive review passes with the explicit source/fixture/restoration limits. Full comparison and review receipts accompany the report.


## Parallel G-73 — dormancy scan coverage and freshness (30 November 2026)

[Report](research/NEX_DORMANCY_SCAN_FRESHNESS_SOURCE_MODEL_2026-11-30.md) and [complete source-model archive](research/experiments/dormancy_scan_freshness_source_model_2026_11_30.tar.xz). Two local runs of three cases/17 observations, 34 total, identical complete 813085-byte receipts (SHA-256 4293e1e5c5135e04d873f5c382096c5283a2beeef409ccdba635b994109465bb). Original pinned scanner and wake modules, synthetic SQLite adapters, two exact schema excerpts and module-local virtual time. Three scans select IDs1–50 with 52 source rows; explicit source-category change permits id51 and leaves old id1 dormant record. Fresh fixture reference yields zero scanner updates, old dormant record unchanged, picker/wake still select id1. Later silent scan refreshes its score metadata but retains reanimated_at and excludes it from picker. Behavioural-only baseline n0 gives zero updates versus n2 and ten updates after two synthetic source changes at same time. Full source/query/write/table receipts, one output refusal and binding restoration retained. No canonical execution, real reference producer, actual cadence, full Fountain, host, independent reproduction or selected policy; G-73 remains OPEN. Parent §201 CI 46489666259/job142098518991 completed on actual merge cd9423d0fe7035f557d8ef4eae71b393df70b051 into a5648e35ba71a949259a50a898845f66ec834431: 3079/7/5/86 in 263.57s, map 30/0/12/2. Work §202 remains reserved and active. No numbered section or authority change.


### G-73 follow-through — reference producer versus use counter (30 November 2026)

[Source audit](research/NEX_DORMANCY_REFERENCE_WRITER_SOURCE_AUDIT_2026-11-30.md), three exact pinned JSON source receipts under research/receipts/dormancy_reference_writer_2026_11_30/. Completed literal census of 18 distinct named paths at #505, not a repository-wide absence proof. Original BeliefPromoter.corroborate writes last_referenced_at in both promotion and nonpromotion branches; False can coexist with a committed count/reference update. PipelineHooks and world_consolidation call corroborate. Ordinary BeliefRetriever and full Fountain context invoke erosion.record_use, which increments use_count and calls its checker, with no direct reference timestamp write in these inspected paths. Survive_challenge's statement does not stamp reference. Dormancy and decay read reference independently of use_count. This qualifies the older promotion.py comment claiming only retrieval stamps reference and identifies the real producer for the prior fixture's synthetic fresh-reference update. Canonical execution remains open, including actual use/corroborate-to-scan/picker controls. Initial broader source census exceeded connector per-script call limit; no global absence claim. No policy, defect number or remedy selected. Preserve Work §202 and G-55 ownership. Prior G-73 publication CI 46491915408 was in progress at this observation; no count assigned.


## Parallel G-55 — actual canonical lineage consumers (30 November 2026)

[Actual report](research/NEX_REMEMBER_LINEAGE_ACTUAL_2026-11-30.md), [unchanged runner](research/experiments/exp_remember_lineage_actual_2026_11_30.py) and [complete evidence](research/experiments/remember_lineage_actual_2026_11_30/). Three successful executions of frozen `66a12ef4` on exact #505 retain real canonical initialization/owners, original tagging wrapper, full RememberLoop composition/tick, ancestry and Warrant readers. Actual parents 77/78 produce child 79 without lineage. Two separately labelled original reference controls change ancestry and child independent-branch count 0→1→0; parent use days 0→1→0 retain sustain 0 under the burst rule. Exact control removal restores complete logical stores; original-clock total scores legitimately drift. The explicit local Voice response is a fixture substitution, not model/HTTP evidence. All 76 seeds remain; no normal-loop or host execution.

Four scorer calls/three ancestry calls execute 43 SELECTs. 36 named pins / 43 imports have a 59-file union; 12 real Writer lifecycles / 15 bindings / 1,101 runtime entries / 15 outside paths pass their bounded checks. All 116 logical tables per run match canonical readback. Initial read-only audit creates 12 real WAL/SHM sidecars while six main database hashes stay unchanged; directory-equality=false is preserved. Later root readback of 18 stores leaves all 54 then-existing files unchanged. Three output refusals pass. Two baseline-only attempts preserve a faulty research sum oracle and its exact correction; no RememberLoop tick ran in those failed attempts and no runtime defect is inferred.

Each full pair retains 8,296 raw differences, 2,617 after literal root mapping, all individually source-validated; no stable differences remain, complete normalized digest `484c544efdb863fefd1d0d5af1fb92b7bf6c8d354af98b0d89a01e8a2c0c2ea0`. Full raw receipts are unequal. Independent historical model replay differs only in actual Python/SQLite versions and remains separate. Additive source correction: run.py→build_dynamic registers/starts RememberLoop indirectly; no direct run.py call is not absence of source boot wiring. Host activation remains UNKNOWN. G-55 relationship intent/repair remains open.

The next distinct [G-73 canonical reference protocol](research/NEX_DORMANCY_REFERENCE_CANONICAL_NEXT_PROTOCOL_2026-11-30.md), SHA `4748f34628da9192fca7cc705c075fbef3f7c539dde656c12761b1651646ad56`, is source-reviewed and assigned under its own ownership. It uses a direct raw canonical Writer and reuses known G-77 factory/proxy limits; no wrapped-boot claim or repeated wrapper test. The frozen protocol remains a historical unexecuted checkpoint; three subsequent actual runs have passed and their separate full review/publication is active. Preserve active Work §202 / Supplement 125 and all concurrent addenda. Gate 0 pending; no production/policy/authority change.

Prior b0f14149 CI run 46489666259 / job 142098518991 passed on actual merge `cd9423d0fe7035f557d8ef4eae71b393df70b051` into `a5648e35ba71a949259a50a898845f66ec834431`: 3,079 passed / 7 skipped / 5 xfailed / 86 subtests, 263.57s, zero intentional deselections, sandbox/baseline/map 30/0/12/2 pass. Root/peer complete logs agree. This is prior-head full-suite CI, separate from standalone runs and later publication CI.


## Parallel G-73 — actual canonical use/reference/scanner consumers (30 November 2026)

[Actual report](research/NEX_DORMANCY_REFERENCE_ACTUAL_2026-11-30.md), [frozen runner](research/experiments/exp_dormancy_reference_actual_2026_11_30.py), and [complete raw/store/review archive](research/experiments/dormancy_reference_actual_2026_11_30/). Three exact #505 executions of `5f261fe8` retain one canonical cohort and original clocks. Scans return 1/1/0, pickers A/A/A. Original use commits only use_count 0→1; real healthy checker does not advance stage. Below-threshold original corroboration returns False while committing count 0→1 and a fresh reference timestamp. The real locked-T1 control also returns False but makes no row update. Actual successful BEGIN/SELECT/UPDATE-or-no-UPDATE/COMMIT and callback/transaction/public returns distinguish these cases.

The final scanner skips the fresh target without deleting its earlier dormant row; the actual picker still returns it. All 76 seeds and nine support rows remain unchanged. This deliberately uses supported direct raw canonical owners, preserving existing G-77 wrapper/factory limitations; it is not normal wrapped-boot reachability. No wake, retrieval, scheduler, model, host, freshness policy, defect number or repair is selected. The earlier extracted model, source audit and historical NOT EXECUTED protocol remain intact as separate checkpoints.

Each run records 1,366 canonical API calls, 2,531 SQL trace statements, 998 connections, 38 pins/35 imports/51-file union, 12 closed real Writer lifecycles and 16 restored bindings. All 1,101 runtime entries and 15 named outside paths are unchanged. Three output refusals pass. Initial read-only audit creates 12 real sidecars while main database bytes stay unchanged; later independent audits on copies verify all 18 stores/115 tables per run without altering originals or copy sidecars.

Each complete pair retains 7,938 raw differences / 2,987 after literal root mapping. All remaining clock/alias, exact SQL-clock and observed file-hash differences are validated, with zero unexplained; full raw receipts remain unequal. The narrower semantic projection is `a5c93f0164beac9145d383c601f874d5a7b1a759a00da26bf0ba7f066486ad29`, not a full normalized digest. A preserved offline checker omission for the actual SQLite initialization clock was corrected without rerunning the application or canonical audits. All 217 archive members are fully read back by peer and root against exact payload bytes.

The next separate [Warrant Recorder/scorer protocol](research/NEX_WARRANT_RECORDER_CANONICAL_NEXT_PROTOCOL_2026-11-30.md), SHA `b52bc8deecd4a205b493ce7c8ef39b7cdc39b0d33889ec65cee86e4854efbf7e`, has root/independent source approval: two original use cycles and three score calculations around exact temporary raw-input removal/restoration, with actual Recorder summaries retained. The instrument is in preparation; execution requires separate frozen-source review. Existing extracted/SQL studies and closed cursor work are not repeated. Preserve Work §202 / Supplement125 and other owners; no authority change.

Predecessor G55 head `6165b8a362db868db69c697ac9e925ffbbbeba47` passed run 46497956761 / job 142127833585 on actual merge `aa74dcba3c201fa18d3bab25f84543de8da28b1d` into `a5648e35ba71a949259a50a898845f66ec834431`: 3,079 passed / 7 skipped / 5 xfailed / 86 subtests, 166.49 seconds, zero intentional deselections, sandbox/baseline/map 30/0/12/2 pass. Root and peer completed decoded logs match; [complete CI/publication receipts](research/receipts/g55_completed_publication_2026_11_30/) remain separate from standalone research and later-head CI.


## Parallel G-95 — F-write refusal and Membrane flush boundary (30 November 2026)

[Report](research/NEX_MEMBRANE_FLUSH_F_WRITE_BOUNDARY_2026-11-30.md) and [complete reproducible archive](research/experiments/membrane_flush_f_write_boundary_2026_11_30.tar.gz). Two local three-case extracted-source runs; complete 24,697-byte receipts match SHA-256 b422dbc5ae8323bc97c39a02fce8d025d7c32eff04e9ffeee21c3d23958e2d7b. With original F/pipeline orchestration/Membrane/accumulator worker and explicitly synthetic A–E, Tree, Writer, hook, diagnostics, stop and clock adapters, one refused second F write gives returns 2/0/2, successful adapter F logs 2/1/2, hooks 2/0/2, identical seven-entry before/flush batches, all cleared. Empty provenance stays empty in accumulator while F/hook use stream fallback. Error plus same flush INFO is not a successful F/hook certificate. Adjacent original sense-poll cursor ignores the return by source inspection only; no actual canonical commits, belief effect, host, independent reproduction or scheduler run. G-95 remains OPEN / contract unknown; no new policy or fix. Next distinct canonical study protocol is recorded, not yet assigned or executed. Work §202, G-83, Warrant and Web scopes remain separate.


### G-95 additive source identity and historical-scope review (30 November 2026)

[Review](research/receipts/membrane_flush_f_write_boundary_2026_11_30/source-identity-and-prior-coverage.md) and [exact extracted source packet](research/receipts/membrane_flush_f_write_boundary_2026_11_30/source-extracts.txt). Local archived literal concatenation and independently fetched pinned source concatenation match Git blob aadab34bddc707f81b838dbb6ec0aba4feed5226 (5,966 UTF-8 bytes; local SHA-256 475eabceba0853d1c146a5c4cf3749113a88155841f9deec50c8ba4b5630d256). This strengthens the earlier FNV check, not an independent runtime replay. Prior INDEX §§107–108 / PR #486 already exercise the real A–F/tree/Membrane with test owners and caught-F cursor skip/replay; do not repeat them. Narrow next canonical follow-through to the distinct joined second-F refusal/complete original flush/actual Stage-3 and store evidence, with cursor only as a same-turn observer if needed. Source-only fixture results and original report remain unchanged. G-95 contract UNKNOWN; no policy or repair. Actual canonical checkout unavailable in this continuation environment. Parent G-73 CI cancelled, original G-95 CI 46502969374 in progress at review. Work §202 and all other active scopes remain preserved.


## Parallel G-54/G-75 — actual Warrant Recorder and Scorer input boundary (30 November 2026)

[Report](research/NEX_WARRANT_RECORDER_CANONICAL_ACTUAL_2026-11-30.md), [frozen driver](research/experiments/warrant_recorder_canonical_actual_2026_11_30/frozen-instrument.source.json), [complete evidence](research/experiments/warrant_recorder_canonical_actual_2026_11_30/). Three original canonical executions on exact #505 show Recorder returns 2 then 0 with no second-cycle write. Its real two-day summary and cursor 2 remain while Scorer sustain-days change 2 → 0 → 2 under explicitly labelled temporary raw-row removal/restoration. The higher-ID identity row remains excluded. Actual shared owners and the original tagging wrapper execute; no retention service, score persistence, background loop, model or host behavior is claimed. Original clock-dependent total scores drift and remain recorded.

Each complete pair has 9,810 raw differences and 3,567 after literal root mapping, all individually source-validated with zero unexplained stable differences. The qualified full normalized digest is `0c7e6c09e55ab7b92a4ac86979b531548c0eb0a21683aea0ebcbbdd9b2664052`; raw receipts remain unequal. All 18 canonical databases / 121 tables per run match later copy-readback. The first post-close audit creates 12 real sidecars per run while six main database hashes remain unchanged; complete directory equality is false. Twelve real Writer closures, 15 restored bindings, 1,101 runtime entries, 15 outside paths and three output refusals pass. Six archives preserve 253 members / 104,293,306 original bytes with full member readback. New-workspace offline revalidation reproduces all seven review outputs exactly; it is not an additional application execution.

Development lesson: a successfully retained diagnostic summary is evidence of that producer's storage, while the next scorer may use different original inputs. Inspect and measure the actual consumer before proposing retention or recovery changes. Preserve full observed clocks, query arguments and side effects; a narrow normalized comparison must explain every excluded difference. G-54/G-74/G-75 policy and activation questions remain open.

The historical [G83 canonical protocol](research/NEX_GROOVE_STILLNESS_CANONICAL_NEXT_PROTOCOL_2026-11-30.md) remains preserved; its first duplicate-corpus preparation failed the original NULL-problem content-uniqueness constraint before the central methods, and an additive distinct-sentence v2 revision is now in separate execution/review. Its observed missing embedding dependency leaves healthy model-backed execution open. Current parent `60725f7f` CI failed one research assertion's incomplete SQL prefix (1 failed / 3,078 passed / 7 skipped / 5 xfailed / 86 subtests); its bounded correction is recorded separately. No production, schema gate, frozen specification, policy or Gate 0 change. Work §202 / Supplement 125 and concurrent G95/Web evidence remain preserved.


### Research-instrument compatibility repair — G-73

[Repair report](research/NEX_DORMANCY_RESEARCH_SQL_GUARD_REPAIR_2026-11-30.md). Current portable driver now uses the complete trace prefix `SELECT content, tier, corroboration_count, locked FROM beliefs`; production query and schema gate are unchanged. The original `5f261fe8` driver and three original executions remain archived. Revised `005d6c3f` passes all 10 unchanged schema-index checks; both predicates select identical complete matches in all three original receipts. One additional revised-driver execution preserves scans 1/1/0 and picks 77/77/77, full canonical readback and output-refusal controls. This fourth G-73 execution is separate from the three unchanged Warrant runs. Complete failed parent CI and the additional execution are saved; the newly published head requires its own CI result.

The separate G83 study remains active. Its first attempted corpus used duplicate content with default NULL problem_id; canonical partial uniqueness rejected the second fixture insert before component construction, detector, tick or guard execution. This is a research-fixture feasibility failure, not a measured detector result. The original attempt is preserved in its own work record; a source-approved distinct-sentence ngram corpus is now in separate execution/review. No constraint, runtime source or original protocol has been altered.

## Parallel G-60 — stale-decay/cache/hook boundary (30 November 2026; extracted source)

[Report](research/NEX_PROBLEM_GOAL_DECAY_CACHE_SOURCE_MODEL_2026-11-30.md) and [complete archive](research/experiments/problem_goal_decay_cache_source_model_2026_11_30.tar.xz). Original PM/GM excerpts at #505, synthetic SQLite/Reader/Writer/time/hooks. Four cases × seven observations twice; full 203,084-byte receipts match SHA-256 4ff81b754f5ffa06598b3f1dd037812cb2bd98b7d5a0ce35080ae95e83ce4aaa. All live counts 4/4/4/3/3/3/3; strict cutoff and refreshed rows survive. Decay/manual logical tables equal within each faculty; PM cached counts decay 4/4/4/0/3/3/3 versus close 4/4/4/4/4/4/3 (refresh at +121, not +120). GM both 4/0/4/0/3/3/3; get_active has fallback live read. Captured close narrative/INFO versus decay silence differ; not actual durable hooks. Source extracts independently reread and Git blob identities match. G60 OPEN: canonical original storage/hook/cache characterization and separate scheduling/authority/host unknown. No independent runtime reproduction, production or policy change. Work §202 remains reserved; all concurrent scopes preserved.


## Parallel G-60 — goal transition and retained drift observation (30 November 2026; extracted source)

[Report](research/NEX_GOAL_DRIFT_EVENT_RETENTION_SOURCE_MODEL_2026-11-30.md) and [complete archive](research/experiments/goal_drift_event_retention_source_model_2026_11_30.tar.xz). Three cohorts × seven observations twice, complete 87,426-byte receipts identical SHA-256 092ba4c70788590d0a1a8567999966f8c881a18d599cf20fae62b2250681420a. Exact original selected GoalManager and Metacognition methods; synthetic SQLite/IO, clocks/embeddings, explicit cache refresh, no full tick or canonical runtime. Positive goal decay/cancel cases active goal 1/0/0/0/0/0/0; new detector result 1/0/0/0/0/0/0; unresolved event and nonempty formatter 1/1/1/1/1/1/0. Aligned control no event. Exact cooldown yields healthy no-goal query; fresh consumer still retrieves old observation; explicit Meta decay at 14d leaves it unresolved, +1s resolves without deleting. Same terminal tables, different cancellation INFO. GUI direct goal path logs only, while subsequent Meta formatter can supply the indirect line (source-only, no actual chat/model delivery). Exact extract blobs match; existing output refusal preserves receipt. No retention/scheduling/wording policy or independent runtime claim. Prior 704bb6cd CI 46514325786/job142185884631, exact merge35f0fdef into a5648e35, 3079/7/5/86 in217.68s, zero deselections, sandbox/baseline/map30/0/12/2 pass. G58/G60 remain OPEN; canonical joined consumer and actual model request remain next distinct evidence. Work §202/G83 and all concurrent scopes preserved.


## Parallel G-60 — goal-drift event write refusal/cooldown (1 December 2026; extracted source)

[Report](research/NEX_GOAL_DRIFT_WRITE_COOLDOWN_SOURCE_MODEL_2026-12-01.md) and [complete archive](research/experiments/goal_drift_write_cooldown_source_model_2026_12_01.tar.xz). Two same-environment runs of three cohorts × four original selected tick-body calls, full 65,455-byte receipts match SHA-256 f6caf4eb499ff348224cb5f4c60be8db8d8afb89ce3611cab4ca45022f6d8bc6. At T/+1/+599/+600, healthy event counts 1/1/1/2, one pre-SQL refusal with same instance 0/0/0/1, fresh fixture Meta at +1 0/1/1/1. The original detector advances its in-memory cooldown before persistence, the original writer catches the one adapter refusal, and the same instance does not re-enter until the exact 600-second control; fresh instance re-enters sooner with unchanged shared fixture stores. Original formatter tracks persisted unresolved events. Four unrelated detector stubs, synthetic partial SQLite/IO, controlled clock/embeddings, manual Meta construction; no full canonical component, independent execution, host restart, autonomous retry or model delivery claim. Source tick remote/local length/FNV match after correcting a copied comment before execution; prior source excerpts reused with pinned SHA. Prior 9d0a6c91 CI 46524143893/job142220542943 completed on exact merge3eb9b3f26862a7ddb2dab109df318c24dcb322ce into a5648e35: 3079/7/5/86 in199.95s, map30/0/12/2. G58/G60 and recovery/wording policy remain OPEN; next canonical full-tick/diagnostics/model-input control not executed. Work §202/G83 and all concurrent scopes preserved; Gate 0 pending.
