# NEX v5.0 — Phase 0 Mainline Handoff

**Date:** 29 November 2026  
**Repository:** https://github.com/kron777/Nex_v5.0  
**Evidence snapshot:** `main` at `fa9cf508b21c48824fbf585ec9c77606caf2b743`  
**Gate 0:** **PENDING — founder review required**

## Read these together

- `NEX_REPOSITORY_REALITY_REPORT.md` — mainline source/CI reality and host/runtime unknowns.
- `NEX_ARCHITECTURE_CROSSWALK_v2.md` — source boot graph, key producer/consumer paths and partial faculty crosswalk.
- `NEX_PHASE0_VERIFIED_DEFECT_BACKLOG_2026-11-27.md` — verified discrepancies and unresolved evidence gaps.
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
- G-77 is closed by #270; G-78 is closed by #271. G-79's compare-and-set fix is merged by #272 and closed on current main.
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


### Genius → rut mirror → narrative continuity correction — 29 November 2026

Genius score rows have a downstream consumer: the persistent stage_self_narrative.SelfNarrative._maybe_notice_rut() reads recent genius_tags. Active api_chat invokes this through Metacognition.tick(), which directly calls the private method. The detector checks a 90-minute window, needs at least four rows, writes a rut_notice when STRIKING fraction is <=5%, and throttles notices to two hours. The persistent SelfNarrative is queried later in the same chat route, but the exact prompt[:100] substring filter makes narrative injection conditional/narrow. Do not repeat the earlier broad “Genius is log-only with no downstream effect” claim: it is not read by the coincidence tag_retrieval module, but it does feed this separate narrative path and GUI display endpoints.

**G-97 (OPEN):** SelfNarrative.tick() checks NEX5_RUT_MIRROR_OFF=1, but the active chat path calls Metacognition.tick(), which invokes _maybe_notice_rut() directly without checking the flag. Source-level kill-switch bypass; host activation UNKNOWN. Tests lack coverage.

**G-98 (OPEN characterization risk):** genius_tags permits one event under multiple weight versions; the rut detector's 90-minute query doesn't deduplicate event IDs or select one version. A re-backfilled event could be counted more than once. No live DB evidence; fixture characterization required.

Two SelfNarrative classes must remain distinct: the persistent conversations-DB class used by chat, and the optional stage_tom Fountain-prompt class behind NEX5_SELF_NARRATIVE=1. The latter builds narrative from recent fires/T6/branches/HOT/momentum and does not read the persistent narrative_log; its private write list is not consumed by get_narrative().

No runtime code, DB, weights, environment flags or tests changed. Source inspection only; no test suite run. Continue with fixture-only characterization and verify the intended kill-switch contract before any fix. Phase 0/Gate 0 unchanged.

### SelfNarrative registry/spec clarification — 29 November 2026

NEX5_RUT_MIRROR_OFF is correctly registered in nex_config.KNOWN_FLAGS as str; NEX5_SELF_NARRATIVE is registered as bool. The G-97 concern is not a forgotten registry entry: Metacognition bypasses the guard in the active chat path.

theory_x/SELF_NARRATIVE_SPEC.md remains explicitly DRAFT — awaiting Phase 26-build. It describes tick() as no-op and only two v1 write triggers, whereas current source includes rut checking and more trigger call sites. Its status has not been elevated; do not rewrite or treat it as authority. The test named test_tick_is_noop uses a fixture without eligible Genius rows and does not prove universal no-op behaviour.

No spec or code changes. No tests executed. Preserve G-97/G-98 as above; continue with fixture design for the kill-switch and versioned scoring denominator. Phase 0/Gate 0 unchanged.

### Genius timestamp-window correction — G-99 (29 November 2026)

GeniusTagger backfills a default 14-day event window on its immediate first tick. It selects fires by original fountain_events.ts but writes every score row with current ts_now as genius_tags.tagged_at. The rut detector takes its previous-90-minute sample by tagged_at, so the first rut check after backfill can include source events spread across 14 days that were scored in one recent batch. This is a source-level time-basis mismatch; intended clock (event time versus evaluation time) is UNKNOWN, and no live rut event is claimed.

Also refine G-98: the Genius panel lists versioned score rows and computes all-time class totals by raw row count, while /api/decoder/recent collapses to newest score per fountain event. Rut-rate also counts raw recent score rows. Treat row/version and unique-event measures separately until the design specifies which population each metric represents.

Next fixture characterization: (1) old fountain ts values backfilled at one tagged_at; (2) same fountain_event_id under two weights versions; (3) NEX5_RUT_MIRROR_OFF through both tick callers. No code/DB/flag changes; Phase 0/Gate 0 unchanged.

### Fountain-side SelfNarrative prompt route — 29 November 2026

The optional stage_tom SelfNarrative is built inside FountainGenerator only when NEX5_SELF_NARRATIVE=1 and injected into the Fountain prompt before static spectrum standing-points. It reads up to six substantive recent fires, two-hour branch counts, latest T6 beliefs, latest tier<8 HOT observation, aggregate self-model and momentum. Those sources have different age windows; it is a multi-window synthesis, not one coherent timestamp snapshot.

tests/test_fountain.py::test_selected_bonsai_branch_is_carried_into_next_self_narrative_prompt verifies a forced branch and momentum appear in the next assembled Fountain prompt. It is fixture prompt-assembly evidence, not model-behaviour evidence. This class does not read the persistent chat narrative_log and is not the same class instance as run.py wires into Metacognition and the chat route.

Keep the two prompt routes distinct. A previous EmphasisEngine integration of the Fountain narrative was removed after a self_relevance contamination finding; do not rejoin them without tracing the original contamination and proving the intended contract. No test run or runtime flag change in this audit.

### Fountain path-label / branch-label collision — G-100 (29 November 2026)

Fountain writes actual dynamic branch IDs to fountain_events.hot_branch on the main LLM path, but writes the literal path labels substrate_voice, quiescent and voice_fallback to the same column for alternate paths. stage_tom.self_narrative._active_branches() groups all non-empty hot_branch values from the last two hours without producer/path filtering. A sufficiently frequent path label can thus be represented in the generated line as a subject/attention branch. Duplicate-retrieval stillness rows use NULL hot_branch and do not enter this aggregate.

G-100 is OPEN as a source-verified semantic aggregation risk; actual top-three frequency and prompt effect are unknown. Measure event volumes and settle the hot_branch contract before changing a filter/schema/prompt.

build_narrative uses separate helper reads/connections, not an atomic multi-source snapshot: event recency, 2h branch count, 24h HOT aggregate, latest T6/HOT and a 30-minute momentum expiry. Paused-belief nuance remains an open edge case: Harmonizer appears to use pause transiently during resolution, then unpauses held tensions or resets pause during retirement/synthesis; do not label missing paused=0 in the narrative reads a defect yet.

No source/schema/test/runtime/flag changes. Phase 0/Gate 0 unchanged.

### Momentum/core-event shutdown seam — G-101 (29 November 2026)

Main Fountain generation writes the singleton momentum row through capture_momentum() BEFORE the paired sense_events/fountain_events inserts, then checks _stopping() again. A stop arriving after momentum commit but before that check leaves a carried thread without either core event row. This is a narrow source-level race, not reproduced. It can influence the next fire only through the optional Fountain SelfNarrative path when enabled, fresh (<30 min) and other substantive fires exist.

Current shutdown tests stop during voice generation or prompt assembly; momentum unit tests test the row independently. Neither covers stop immediately after momentum persistence. G-101 OPEN; deterministic seam fixture required before deciding whether to move/rollback momentum. Durable momentum row has no fountain_event_id, though optional trace can link to candidate.

No tests or code run/changed; Phase 0/Gate 0 unchanged.

### Direct Genius prompt feedback — 29 November 2026

Correction: Genius has a direct Fountain prompt consumer. Unless NEX5_GENIUS_PROMPT_OFF=1, _build_recent_striking_block() selects up to two STRIKING fires scored within 24h (by tagged_at, excluding last five minutes) after score ranking, 5-gram de-dup, optional topic gate and groove filtering, then inserts their actual text into the next Fountain prompt. The flag is registered as str; unset enables this path. G-99 backfill scoring-time can therefore make older-than-24h event text enter this prompt shortly after the 14-day backfill. G-98 multi-version rows can consume slots before event-text dedup.

A separate Layer-3 CONTINUITY prompt block reads top score rows globally when NEX5_CONTINUITY_N>0; default is 0. Persistent chat SelfNarrative rut feedback is another distinct reader. No targeted unit/integration test found for the recent-STRIKING prompt query/assembly.

### HOT observer actual prompt seam — G-102 (OPEN)

The dedicated retrieval slot selects one HOT belief from a 72h pool and bumps its activation, but _build_prompt partitions context beliefs into own/seed sets that exclude hot_observer; no HOT text append or retrieval_manifest entry exists for that selected row. A separate `NEX5_SELF_NARRATIVE=1` route reads the latest hot_observer belief (tier<8) and includes it in the living narrative if fires exist. Thus HOT text may enter the prompt through the narrative route, but the dedicated retrieval selection itself appears activation-only despite a comment claiming it reaches prompt. Decide intended contract before changing behavior; align comment/manifest/tests. No tests directly assert this seam. No changes; Phase 0/Gate 0 unchanged.

### Genius design-note status — 29 November 2026

GENIUS_SCORE_v2.md §7 still describes the tagger as signal-only and Fountain prompt context as a future consumer. Current source already has a direct recent-STRIKING prompt block (default enabled unless NEX5_GENIUS_PROMPT_OFF=1), plus separate optional global-score continuity and persistent rut/narrative readers. Treat as historical design/current-source drift; it is not permission to amend the old design doc or proof of sign-off. Do not let producer-only inspection hide current consumers. No change to GENIUS_SCORE_v2.md.

### Prompt-block manifest ordering — G-103 (29 November 2026)

`_build_prompt()` captures `_last_prompt_blocks` and the belief-manifest trace before applying the optional `NEX5_PHRASING_ROTATE=1` text change. It returns the transformed prompt, which the caller sends to the model and later records in `fountain_voice_prompt_ready`. The persisted `fountain_prompt_blocks` hash/length/prefix can therefore represent pre-rotation text while model input is post-rotation. This affects audit fidelity only; the manifest does not alter generation. Existing phrase-rotation tests cover the pure helper, not manifest correspondence. G-103 OPEN; settle desired evidence contract before a fix. No tests/code run/changed; Phase 0/Gate 0 unchanged.

### Retired belief → HOT retrieval/use count → DriveEmergence — G-104 (29 November 2026)

Fountain own-content query filters tier<8, but its dedicated HOT query does not. HOT observer creates tier3/confidence0.6/paused0 with source=hot_observer and a branch_id. Harmonizer retirement changes tier=8, locked=0, paused=0 and prefixes content while retaining source/branch/confidence. So a recently retired HOT record can still be selected by the 72h HOT query; every selected result has use_count incremented.

DriveEmergence's 14d candidate query filters confidence>=0.15 and paused=0 but no tier/source. Its design spec mirrors that broader domain. Its repetition score uses use_count and 7d created_at fraction; qualifying clusters require ≥4, embedding similarity, rep/convergence thresholds and ≥2 branches. run.py starts it immediately then every 600s and passes it to VoiceEngine; drive topic enters chat prompt, and drive_alignment contributes 0.10 to VoiceEngine score on use_substrate. Thus retired beliefs can conditionally shape drive/chat retrieval. No live event proved.

Fountain docstring claims DriveEmergence bounds tier≤5/6/7, but code/spec do not. G-104 OPEN scope contract, not automatic defect. Tests use mock candidates without tier and do not assert SQL domain. Resolve intended DriveEmergence retired-tier scope before adding a filter. No changes; Phase 0/Gate 0 unchanged.

### Retrieval selection versus model exposure — G-105 (29 November 2026)

`_retrieve_context_beliefs()` calls `record_use()` on every selected candidate BEFORE `_build_prompt()` partitions for text rendering. `_build_prompt()` also bumps activation for every candidate. The HOT observer row gets both counters but is not in `_OWN_CONTENT_SOURCES` or `_SEED_SOURCES`, and the dedicated path has no HOT text renderer. Thus use_count means retrieval selection in this implementation, not guaranteed model prompt exposure.

DriveEmergence uses use_count for repetition scoring, so it measures repeated candidate selection. `ProvenanceErosion._erosion_check()` uses reinforce_count, not use_count, to advance stage. Tests separately prove counter increments and drive scoring, not actual exposure. G-105 OPEN metric-contract question. Do not infer model consumption from counters or add a second event store.

### Drive → predictive surprise → next-fire feedback (29 November 2026)

DriveEmergence is passed into PredictiveSubstrate. Internal prediction centroid = 0.6 latest belief embedding + 0.3 open-problem embedding + 0.1 drive embedding. When the next prediction window is verified, its minimum distance to newly created beliefs becomes surprise_score, written to surprise_events. Global Workspace reads recent surprise rows (last60s, score>0.3; W=1.0), and FountainCrystallizer uses the latest 60s surprise to assign new T6 belief confidence (default NEX5_SURPRISE_WEIGHT=1; score1 → confidence .92). Thus the drive topic can conditionally feed a prediction, a later workspace frame and the confidence of a subsequent belief.

**G-106 (OPEN): empty windows can masquerade as maximum surprise.** No observations → score=1.0, actual_content=NULL, flags surprise/big_surprise=1. `NEX5_GW_SURPRISE_NONEMPTY` is default off, so Global Workspace can select it at W=1 and frame an empty quote as surprise; `confidence_for_fire()` also admits it and may give next belief .92. Existing test explicitly asserts empty candidate wins when flag off and is skipped when on. Surprise-loop promotion helper rejects NULL actual/predicted rows, but no startup wiring found in run.py, so not established active.

Define absence-of-evidence separately from observed expectation violation for each consumer. Do not change code/flags before Gate 0. Existing helper test is not end-to-end proof; live flags/data unknown.

### DriveEmergence same-instance fan-out — 29 November 2026

One DriveEmergence instance is passed from run.py to VoiceEngine (drive alignment +0.10 in retrieval scoring), PredictiveSubstrate (drive embedding +0.10 in internal-belief centroid), SelfMindView (live current_drive_theme, summary and persisted snapshot), Fountain (Global Workspace candidate plus a separately appended direct focus line), and chat AppState (direct drive text plus SelfMindView current-summary block). These are distinct consumer contracts, not one action authority.

Fountain DRIFT can repeat the same drive topic if it wins Global Workspace and is appended again as a direct line; wide-mode `_wide_fac` intentionally excludes both. Chat can also describe the topic both directly and through SelfMindView. Source-level duplication opportunity, not measured influence. Test full prompt capture separately for DRIFT, wide and chat. Predictor uses latest ten beliefs without tier/paused filter; don't equate with WorldModel retrieval filter.

No source or tests changed; current host flags/runtime unobserved. Phase 0/Gate 0 unchanged.

### Surprise consumer contract correction — G-106/G-107 (29 November 2026)

PREDICTION_PROTOCOL §5 explicitly defines an empty comparison window as score=1.0 (nothing happened where activity was expected), and predictor tests verify it. Do not call producer scoring a defect. The question is consumer eligibility/representation. Current consumers differ: AffectState uses surprise_flag=1; Global Workspace uses score>0.3 and accepts empty unless NEX5_GW_SURPRISE_NONEMPTY=1; surprise_weighting uses newest raw score and gives empty=1 a confidence .92; life.surprise_loop rejects empty actual/predicted (no run.py startup found).

G-107 OPEN: producer flag threshold is >.5, while GWT threshold is >.3 and confidence weighting is continuous. A real .40 event (flag=0) can reach GWT and set confidence .788, but not AffectState or promotion. Decide consumer-specific intended semantics and test score bands; do not harmonise by assumption.

### Genius → AffectState → chat path (29 November 2026)

AffectState is an active run.py loop (300s), registered and stored in AppState; chat injects its mood_label + valence. Its `_compute_valence_delta()` requires at least one eligible tier≥5/confidence>0 belief, then reads Genius tags by tagged_at over 90m and, at ≥5 rows, computes STRIKING rate around 20% baseline with 0.30 blend into belief polarity. Because backfill stamps current scoring time, 14-day historical fires can affect this “recent” valence nudge; multiple weights versions can multiply-count the same event. This extends G-98/G-99 to ordinary chat affect context.

AffectState also receives flagged surprise scores into arousal (mean ×0.2); empty-window rows are flagged too. Its ordinary chat formatter omits arousal. Fountain `NEX5_VALENCE_DRIVE` (default OFF) is the separate arousal×valence novelty modulation; `NEX5_MOOD` (default OFF) gates composed-emotion prompt text. Do not claim default prompt/selection effect from arousal without those flags.

Correction: SocialPresence is NOT active in current run.py. The code explicitly records it was cut and assigns `_social_presence=None`; GUI injection is conditional on AppState non-None. Its class can read arousal, but that is not an active boot consumer. No test/runtime/flag changes.

### AffectState tests and boot sequencing — evidence boundary (29 November 2026)

`tests/test_affect_state.py` proves mocked flagged surprise rows raise arousal and no row/no reader does not; it has no `actual_content=NULL` database case. It contains no Genius valence (`genius_tags` / `genius_nudge`) test. `format_for_prompt` tests prove only mood+valence, not arousal.

run.py starts GeniusTagger before AffectState, both with immediate background first ticks, but there is no join/barrier that guarantees backfill completes before AffectState's first query. First-tick consumption is therefore a race; later 300s ticks may see the backfill. Tests don't exercise startup scheduling. No tests run or source changed.

### NEX5_EXPECT_MOOD dual-effect / pre-registration blocker — G-108 (29 November 2026)

`mood_on()` is used twice: in `_compute_valence_delta()` it immediately changes the baseline belief sample from all `tier>=5/confidence>0` to only `source_kind IN (authored,self,seeded)`; in `_background_tick()` it separately gates the capped expectation mood_nudge on `mood_eligible()`. Thus NEX5_EXPECT_MOOD is a dual-effect switch. The Nov7 pre-registration says ON/OFF are identical until the first negative admitted event opens the gate, but the source-kind filter is active before that gate and may change valence immediately when the sample has external/read beliefs with different polarity.

The source filter already existed in the Oct27 snapshot before the Nov7 pre-registration. tests/test_affect_state.py has no flag/source_kind/own_only test. G-108 OPEN and blocks arming until the treatment is properly specified. Decide whether the own-only restriction is part of the treatment and pre-register/source-control it explicitly. Do not silently alter the pre-registration or set the flag. No code/flag changes.

## Post-snapshot source continuation — Fountain/Genius causal path (29 November 2026)

**Source snapshot:** current remote main at b0b1171dce7757daa20ce1f417de2530b789b6cc. This is source-only remote inspection. No host files, live databases, service state, model state or runtime counters were collected.

- The GeniusTagger's own module/class documentation, run.py startup log and schema comment still say “log-only”, but source consumers exist. Added D-04 to distinguish score producer from Fountain prompt/selection consumers, chat rut mirror, AffectState and HUD readers. This is a documentation/source-map discrepancy, not measured behavioural effect.
- G-98/G-99 already cover multi-version row counting and the scoring-time/event-time mismatch for rut/AffectState. G-99 has been extended to include the Stage 6 adaptive governor: the same 90-minute tagged_at query can alter 20→5 belief-reanimation cadence and write a tier-6 self_rut_notice belief. The 24-hour recent-striking prompt path also uses that score timestamp.
- Added G-109: NEX5_RUT_MIRROR_OFF is guarded in SelfNarrative.tick(), but the active chat route invokes Metacognition.tick(), which directly calls _maybe_notice_rut() without the flag. This is a source-confirmed control-path defect; qualifying host data/trigger occurrence remain UNKNOWN. The flag is registered in nex_config.KNOWN_FLAGS.
- Checked-in default Genius weights compute five features but give T6-promotion/F3 zero weight. The optional F2-V2 file also gives F3 zero; the runtime-selected weights path/version remains unverified. 97.1% accuracy in the default artifact is training-set accuracy, not a holdout result.
- INDEX.md §§87–90 and wire trace §§24–27 contain the source detail. The Claude handoff mirror remains byte-for-byte aligned to the INDEX body.

**Disposition:** no production code, weights, feature flags, tests or runtime settings changed. No behavioural experiment was run. PR #473 remains a documentation-only draft; its exact-head workflow status must be checked independently and is not assumed passed. Phase 0 remains active; Gate 0 remains pending founder review; Phase 1 remains unauthorized.


## Post-snapshot source addendum — AffectState Genius consumer (29 November 2026)

Follow-up to the Fountain/Genius continuation: source review confirms an additional consumer in `theory_x/stage_affect/affect_state.py`. Its 300-second background worker reads Genius rows from the prior 90 minutes, requires at least five rows, computes a striking-rate nudge (0.30 blend weight) into persisted valence, and `gui/server.py` later injects that affect row into ordinary chat. Its query does not deduplicate by event ID or select one weights version, so this shares G-98/G-99. Startup initial ticks of GeniusTagger and AffectState are asynchronous without a barrier; initial backfill consumption is a race, not a guaranteed sequence. `tests/test_affect_state.py` has no Genius-specific consumer coverage.

`INDEX.md` §91 and wire trace §28 record the full path. The source map now lists the five score-consuming routes plus HUD presentation, and preserves G-98/G-99 rather than duplicating them. No runtime/test/weights/flag changes. Phase 0/Gate 0 remain unchanged.


## Post-snapshot source addendum — arithmetic capability boundary (29 November 2026)

Rechecked the historical `observation_reports/fire_path_tools_SCOPE.md` against current-main `tool_caller.py`, `tools.py` and `tests/test_tools.py`. Its claim that `python_exec` is a subprocess sandbox with a broad import allowlist is stale. Current source is a bounded, in-process AST numeric-expression interpreter; the human chat selector accepts only numeric expressions behind recognized calculation prefixes and constructs `print(...)`. It does not expose general Python execution, subprocess, filesystem or network use. No Fountain caller was found in the bounded `generator.py` read. A dated addendum preserves the original report; D-05 records the discrepancy; INDEX §92 / wire trace §29 map the current boundary.

This interpreter is not the missing general Sentence Code, nor a typed operation/approval/verification contract. Canonical Sentence Code remains NOT LOCATED. No production code, flags or runtime changed; Gate 0 remains pending.


## Post-snapshot correction — PR #369 status and current route (29 November 2026)

The sentence-to-tool wire trace has been reconciled with repository history: PR #369 merged as `194c75c313e695b60f61d1f02b16f99434e2847d`; exact head `f9bd490eebab6c82f1a3704f7527291ff5489869` passed workflow `46119302748` / run #2294. The obsolete `should_use_tool(prompt, [])` route depiction was corrected to the current `should_use_tool(prompt)` call, and the no-longer-applicable empty-belief-list context claim was removed. The selector still receives raw user text rather than cognitive-faculty blocks or a located Sentence Code object.

The existing arithmetic route is a narrow verified terminal capability, not a general operation compiler. It does not locate or replace the user's Sentence Code. The next trace must identify that existing artifact and its actual extrapolator/consumer path.


## Post-snapshot source addendum — decryption classifier lead resolved (29 November 2026)

`decryption/classifier.py` is an analysis classifier only. `decryption/README.md` says this package does not drive the live fire loop; `probe_runner.py` classifies a Fountain output after the live probe has generated it. The classifier emits eight regex-derived template strings and a broad register bucket, not an operation object. Current-main `run.py`, `gui/server.py`, Stage6 generator and ToolCaller do not import or call it. The sister `NEX_v5.0_research` repository is a text-only decipherment corpus, not an executable Sentence Code implementation. INDEX §93, wire trace §30 and the locator §7 record this evidence.

This candidate is ruled out as the canonical runtime Sentence Code, but the user's statement that Sentence Code exists remains the search constraint. Canonical path/schema/producer/consumer remain NOT LOCATED, not absent. No runtime change or experiment. Phase 0/Gate 0 unchanged.


Additional candidate check: live Stage-4 Membrane classifier is also not Sentence Code. It returns only INSIDE/OUTSIDE to select retrieval side. This active query-interpretation route is distinct from decryption's post-probe output classifier and the raw-prompt Stage-B capability selector. None forms the missing structured operation join.


## Post-snapshot source addendum — classifier candidates distinguished (29 November 2026)

Two classifier candidates have now been explicitly separated from Sentence Code:

- `decryption/classifier.py` is used by `decryption/probe_runner.py` after a live Fountain probe has already produced an output. It records an eight-way regex-derived template label and broad register bucket. The decryption README says the subsystem does not drive the live fire loop; the runtime chat/Fountain/tool paths do not import this classifier.
- `theory_x/stage4_membrane/classifier.py` is live in chat, but it returns only INSIDE/OUTSIDE to choose self-model/inside-belief retrieval versus ordinary world-belief retrieval. It is not an opcode or operation representation.

The NEX_v5.0_research repository is a text-only protocol-decryption corpus. Its opcode taxonomy, SIMILE/TRANSLATE mapping and sentence skeletons are analytical findings, not executable typed operations. The user-specified Sentence Code remains to be located by tracing original references, source creation and consuming call sites; no replacement schema may be designed from these candidates.

INDEX §93, wire trace §30 and locator §7 carry the evidence. No runtime change or experiment; Phase 0/Gate 0 unchanged.


## Post-snapshot source addendum — tool provenance boundary and classifier census (29 November 2026)

`problem_classify.py` is a live filter over stored open-problem records, not a current-user-sentence parser. The Stage-B web-fetch result already has source URL in `ToolResult.input`, but `build_tool_prompt()` drops it and injects returned page text without an explicit UNTRUSTED boundary. `tests/test_tool_prompt_trust.py` deliberately xfails on exactly these two omissions. D-06 records this as a source/test-characterized gap, not a demonstrated prompt-injection outcome. Existing HTTP/domain/redirect/size guardrails remain intact. INDEX §94 and wire trace §31 describe the boundary. No runtime change or experiment.

The classifier candidate matrix still does not locate the canonical Sentence Code. Its exact source/schema/producer/first consumer remains NOT LOCATED, not absent.


## Post-snapshot source addendum — descriptive mind map verified in remote main (29 November 2026)

Current remote main contains `mind_map/MIND_MAP.yaml`: 30 substantive aspect/phenomenological entries plus four structural rows, sorted into Prices/Writes/Readers/Consumers/Scope markers. Its YAML explicitly forbids any node gating/scoring/blocking/vetoing actions. `mind_map.py::check_descriptive_only()` enforces descriptive-only status, and eight policy tests plus the CI `--check --verify` step verify that runtime imports/loads remain disallowed while external RDO evidence reading is allowed. This is the descriptive aspect map, not Sentence Code. A prior local host snapshot that lacked the directory is a different snapshot and does not negate its presence on remote main. INDEX §95, wire trace §32 and locator §8 record this distinction.

Canonical Sentence Code source/schema/producer/consumer remains NOT LOCATED. No change to runtime or authority. Phase 0/Gate 0 unchanged.


## Post-snapshot source addendum — V2 scorer launch and Mind Aspect continuity (29 November 2026)

Correction to the score note: the optional V2 weight JSON says “Not live until approved”, but `nex_keepalive.sh` sets `NEX5_SCORE_F2_V2=1`; commits f9bfbc5 and f95ae19 record the graceful swap/armed-live state. The tagger's first worker tick backfills up to 14 days under V2 and stamps the backfill batch with current `tagged_at`; 90-minute and 24-hour consumers use that field as freshness. This makes G-99 a high-priority configured temporal issue, although current host backfill completion remains UNKNOWN. INDEX §96 and wire trace §33 record the proof; G-99 has been extended without creating a duplicate ID.

Positive mind-aspect trace: MIND_MAP's vitarka/vicara pair corresponds to `_last_focal_item` recorded by wide-mode Fountain generation and used on the following fire by `_associative_recall()` when `NEX5_ASSOC_RECALL=1`. The launcher sets that flag; eight tests cover retrieval mechanics. This is a Fountain cross-fire continuity path, not the user chat Sentence Code or an operation authority. INDEX §97 and wire trace §34 record the boundary.

No runtime changes, feature flags or tests were changed. Phase 0/Gate 0 remains unchanged.


## Post-snapshot correction — both vitarka/vicara launch gates (29 November 2026)

`nex_keepalive.sh` sets `NEX5_WIDE_MODES=1` and `NEX5_ASSOC_RECALL=1`, enabling both focal-item recording and next-fire associative retrieval in the repository launch configuration. The MIND_MAP vitarka entry records 2,821 historical `[WIDE MODE] item=...` hits in the 15-Nov soak log; treat this as historical runtime evidence, not current host process state. INDEX §98 and wire trace §35 preserve this distinction. This remains a Fountain cross-fire continuity mechanism, not the user-facing Sentence Code or operation authority.


## Post-snapshot correction — Genius consumer gates (29 November 2026)

Consumer inventory and launch matrix are now explicitly separated. `NEX5_GOVERNOR_OFF=1` disables the Fountain adaptive reanimation governor in the current keepalive configuration; `NEX5_CONTINUITY_N` is unset/default 0, disabling the optional score-continuity block. `NEX5_GENIUS_PROMPT_OFF` is absent, so recent-striking prompt exemplars are enabled by code predicate; `NEX5_RUT_MIRROR_OFF` is absent, and the active Metacognition→SelfNarrative path is conditionally enabled; AffectState's worker starts from run.py and its Genius valence nudge is part of the 90-minute query. Therefore a completed V2 backfill can affect the last three, but not the governor or optional continuity block under this launch configuration. Current host process/backfill remains UNKNOWN. INDEX §99 and wire trace §36 record this correction; G-99 has been qualified accordingly.

No flags changed. Phase 0/Gate 0 unchanged.


## Post-snapshot lineage addendum — Sentience 5.5 action prototypes (29 November 2026)

Reviewed the separate Sentience_5.5 action-related files. Directive capture, LLM action proposal, deterministic approval and action execution are distinct classes, with no evidenced end-to-end call chain between them. The Behavior_Execution_Node records generated fields as 'executed' in a log but does not perform a physical/tool action in the inspected method; Action_Execution_Node's `_perform_action()` is a random placeholder and is not wired to The_Central_Column. The CentralColumn has a generic Signal and node protocol that these action classes do not implement. This is historical lineage, not the canonical Sentence Code. INDEX §100, wire trace §37 and locator §9 record the boundary. Keep Sentience_5.5 separate from NEX.

Canonical Sentence Code in active NEX remains NOT LOCATED. No production code or runtime changed; Phase 0/Gate 0 unchanged.


## Post-snapshot test addendum — G-109 rut-mirror OFF caller coverage (29 November 2026)

The Phase 0 evidence branch adds `tests/test_metacognition.py::TestRutMirrorGateCharacterization` at commit `159c86067c7aa687ba92d0424cc019e5e4df250f`. The fixture seeds four recent ordinary Genius-tag rows, then compares the positive Metacognition path with the OFF-flag paths through both SelfNarrative and Metacognition. The Metacognition OFF-path test dynamically xfails if a rut note is written despite `NEX5_RUT_MIRROR_OFF=1`; the direct SelfNarrative entrypoint is expected to suppress it. The exact-head CI result must be checked before treating the characterization as validated.

This is a test-only Phase 0 probe. It does not repair the source guard, change any flag or host configuration, inspect live databases, or establish a runtime occurrence. G-109 remains OPEN. A later repair requires the relevant approval and should place the guard at the shared effect boundary, then re-check every caller. INDEX §101 records the source comparison and method refinement. Frozen specification, Master Roadmap, Phase 0/Gate 0 and Phase 1 boundaries remain unchanged.


## Post-snapshot continuity addendum — FocalSet to session WorkingMemory (29 November 2026)

Source trace `research/NEX_WORKING_MEMORY_CROSS_SESSION_TRACE_2026-11-29.md` follows the actual GUI wire. One process-global FocalSet (K=4) selects from up to ten World Model candidates per chat request; the route copies matching current-request candidate records into a lazily created WorkingMemory object keyed by session ID. Later, up to five active items are appended to `belief_text` for Conversational register when at least two belief matches exist. WorkingMemory has capacity seven and a 300-second base half-life; it is volatile and separate from dialogue history.

This corrects stale GUI comments calling it log-only. The upstream attention selector is process-global while the downstream buffer is per session. Request ordering can therefore influence shared focal priorities, but only IDs found in the current request's candidate set are copied into its buffer; no private dialogue text is copied by this path. No cross-session privacy defect is demonstrated. The session buffer map has no removal path found in the inspected GUI file; global selector scope, session-object retention, same-turn RAG overlap and same-ID content refresh remain study questions.

INDEX §108 records the evidence and boundaries. Next step is an isolated Flask route fixture with two synthetic sessions and captured prompts. No runtime code, flags, schema or host state changed. Phase 0/Gate 0 unchanged. The G-109 test characterization remains subject to exact-head workflow 46248838265; at the last check, its sandbox image build was still running.


## Post-snapshot WorkingMemory side/concurrency/trace addendum — 29 November 2026

See research/NEX_WORKING_MEMORY_CROSS_SESSION_TRACE_2026-11-29.md, Phase 0 addendum. The later FocalSet retrieval in api_chat uses no Membrane side filter, unlike the initial INSIDE route; selected candidates are placed in WorkingMemory and injected later in that same request if the effective register is Conversational and the initial belief count is at least two. A route-level characterization was added. The first exact-head run 46249745610 at f46463ac passed 3,081 / 7 skipped / 7 xfailed / 86 subtests; its test assertion was then refined at 951e63f4 to remain forward-compatible and needs a new exact-head validation.

Additional source findings: the WorkingMemory buffer is not admin-gated and can persist across logout because chat_session_id is retained; this carries attended belief text, not raw dialogue history. The GUI is threaded, but the global FocalSet's next_tick → update → get_focal_ids request sequence has no transaction boundary, while the per-session WorkingMemory registry also lacks synchronized creation. Existing WorkingMemory locks/tests cover object operations only. The optional InfluenceTrace final prompt event captures the prompt but does not include explicit parents for the secondary FocalSet/WorkingMemory source path.

These remain Phase 0 study questions, not confirmed requirements violations or live-host occurrences. Next: deterministic interleaving probes, intended side/session contract clarification, and causal-lineage comparison. No production code changed and Gate 0 remains in force.
