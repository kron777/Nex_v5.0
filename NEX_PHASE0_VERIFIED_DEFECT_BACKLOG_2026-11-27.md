# NEX Phase 0 — Verified Defect and Evidence-Gap Backlog (Mainline)

**Snapshot index:** `main` at `b0b1171dce7757daa20ce1f417de2530b789b6cc`  
**Date:** 30 November 2026
**Purpose:** Separate confirmed documentation/source discrepancies from unknown host/runtime evidence and incomplete audits. This backlog is not approval to change cognition or policy. The header SHA is the latest repository snapshot for navigation only; each finding retains its own source/test evidence date and must be revalidated before being called current.

## A. Confirmed documentation discrepancies

### D-01 — Sense adapter count / startup overview (corrected)

- **Evidence:** The factory wires 28 adapters (4 internal, 24 external); the scheduler constructor calls `start_all()`. The scheduler overview and `ARCHITECTURE.md` were corrected in PR #148.
- **Additional drift found:** the `run.py` module overview still said five DBs and paused external feeds; `gui/server.py` still said 23 adapters.
- **Disposition:** all known scheduler overview discrepancies are corrected in PR #148 and PR #153. PR #153 merged as `66a97964f0531c16d60637dc8291b42e0b73f00b`; its exact-head full suite passed.

### D-02 — MIND_MAP node-count convention (resolved; prior audit count corrected)

- **Evidence:** Direct section count of the audited `MIND_MAP.yaml`: `nodes:` contains exactly 30 entries (18 arm nodes, 9 ring nodes, 2 boundary nodes and 1 straddle node); `arms:` contains 5 entries; `findings:` contains 4 entries. The earlier count of 39 came from aggregating all 30 nodes + 5 arms + 4 findings, not from counting the `nodes:` section alone.
- **Impact:** The 30-node convention is correct. The prior Phase 0 report/crosswalk mislabelled the aggregate 39 entries as nodes.
- **Disposition:** CLOSED as an audit counting error. No map entries were removed, merged or changed. Preserve the existing 30 nodes, 5 arms and 4 findings.

### D-03 — MIND_MAP doctrine references absent

- **Evidence:** Current-main CI warns that `VIRTUE_SLATE.md` and `mental_factors_inventory_alobha_spec.txt` are missing. Both paths are absent from the current Git tree; path-specific commit-history searches returned no source-file history. Library searches found references to the filenames in an audit/carry-over text, but did not surface either authoritative source document.
- **Disposition:** unresolved source-authority gap. Do not fabricate substitutes or silently remove the metadata references. Restore/repoint only when the founder supplies or identifies the authoritative source copies and approves a traceable documentation change.

## B. Verified policy / documentation boundary

### P-01 — Coherence Gate exception fallback is fail-open

- **Evidence:** `CoherenceGate.check()` catches evaluation exceptions, records them, and returns ACCEPT with `gate_error_fallback`.
- **Disposition:** current behavior is documented; no change to outcomes or policy in Phase 0. Any fail-closed or other policy change requires the governing specification and the applicable founder approval.

### P-02 — Coherence Gate outcome documentation had drifted

- **Evidence:** code persists HOLD through the Holding Zone and queues RESHAPE; old module docs described them as logged-only.
- **Disposition:** corrected in PR #149 (merged), doc-only.

### P-03 — DAG buildability description had drifted

- **Evidence:** executable `_SATISFIED` set is `built`, `live_unproven`, `terminal`, not `built` only.
- **Disposition:** corrected in PR #150 (merged), text-only; caveats retained.

## C. Evidence gaps / incomplete verification (not code defects)

### E-01 — Current host/runtime baseline absent

No current host collection establishes which checkout is deployed, whether a NEX process is running, whether user services are active, or the current OS/kernel/hardware/process state. The older 25-Nov report belongs to a different host/branch snapshot and must not be relabelled as current.

### E-02 — Live database integrity inventory absent

No current SHA-256/size/WAL inventory was collected for the six substrate databases or runtime snapshots. No private data was copied into Git.

### E-03 — Model/runtime performance baseline absent

Python/SQLite/Ollama exact versions on host, exact Qwen model digest, loaded-model state, idle/load RAM/VRAM and prefill/decode tokens/sec remain UNKNOWN.

### E-04 — Full faculty producer/consumer DAG incomplete

The boot graph and key Chat/Fountain paths have been mapped from source. A complete forward (declaration → boot → scheduler → emission → consumer) and backward (output/write → upstream producers) audit for every `theory_x/` faculty is not yet complete.

### E-05 — MIND_MAP freshness warnings (stale-source portion resolved)

- **Fresh evidence:** PR #274 exact-head run `46037202834` executed `python mind_map/mind_map.py --check --verify` and reported 30 nodes, 0 unverified, 14 dark, 2 blocked, with **no STALE source-drift warnings**.
- The two missing doctrine references (`VIRTUE_SLATE.md`, `mental_factors_inventory_alobha_spec.txt`) remain tracked under D-03. The past-due `p13_finitude` marker remains a deliberate warning, not permission to rearm.
- **Disposition:** stale-source warning subset RESOLVED on this check. Residual source-authority and P13 warnings remain open under their respective entries; do not change timestamps to suppress warnings.

### E-06 — L4/runtime causal trace not captured

M0.5 currently has L3 synthetic fixtures and paired test evidence. No authorised live run has set `NEX5_TRACE_OVERLAY_CONTEXT=runtime`; L4 remains UNKNOWN.

### E-07 — V2.1 / doctrine authority boundary

Roadmap v3.0 M0.5 (technical causal trace) is distinct from V2.1 M0.5 (six doctrine questions). This backlog does not claim the six doctrine questions are answered, does not recreate a missing Frozen V2.1 source, and does not alter the frozen S-01–S-25 register.

### E-08 — Tool-answer fidelity, concurrent history and attribution contract (OPEN / fixture evidence; contract unresolved)

At production source `b0b1171d`, draft #509 test revision `2bd4ac3c9fdb956cc3f608cfc677caa338316c6b` composes a real successful `python_exec` result `555`, a later same-session matching reply, an accepted anti-repeat answer `554`, final storage, and a subsequent chat request receiving that stored statement as history. Different-session and nonmatching-reply controls preserve `555`; disabling memory only before the final request removes the history from its model prompt while retaining the incorrect stored row. Four local cases and the 16-test focused suite pass; workflow `46360586092` / job `141654611733` passed **3,091 tests, 7 skipped, 5 xfailed, 86 subtests** on synthetic merge `cbb21fa35cb76bbab7a2023ee53831fc07e4c159` against main `b0b1171d`. The earlier two-case head `a64ca25a` passed workflow `46359379696` with 3,089 passed, 7 skipped, 5 xfailed and 86 subtests, testing synthetic merge `98d425d123e05494af14b0306985be02c4197422` against main `b0b1171d`.

The current retry metadata has no influencing-history row ID; inspected request traces have no cross-request history parent edge. The next history reader selects role/content without the original tool receipt. The badge's located historical purpose is tool-use attribution, not answer verification; transcript replay is not itself proof of a contract violation. Concurrent snapshot timing, persisted turn pairing and the intended answer-fidelity/history receipt contract remain UNKNOWN. No new verified-defect ID or production remedy is assigned. See INDEX §175 and `research/NEX_CONCURRENT_TOOL_REPLY_HISTORY_TRACE_2026-11-30.md`. No live-model adoption, host occurrence or Gate 0 advancement is claimed.

Follow-through: #509 dc5a08251acd6d8ed33f6e29a6552f1c00b4bcbd adds a fifth, overlapping A-first completion control. Both model calls start before either reply completes. A keeps 555 when it commits first; B's later repeat read sees A, and B rejects its unchanged 555 retry while retaining the original sanitizer parent. C's transcript follows A question, B question, A 555, B 555; actual row/trace IDs establish ownership. The five-case module and 17-test focused run pass; a rejected-B-candidate lineage mutation gives 1 failed/4 passed. Workflow [46366306775](https://github.com/kron777/Nex_v5.0/actions/runs/46366306775), job `141672705374`, passed **3,092 tests, 7 skipped, 5 xfailed, 86 subtests** (256.62 seconds). Actual checkout: synthetic merge `4ee8eaf2e3c884b5c48afcc852b92d3c3f308ddc` of `dc5a08251acd6d8ed33f6e29a6552f1c00b4bcbd` into main `b0b1171dce7757daa20ce1f417de2530b789b6cc`; sandbox, baseline and mind-map passed with zero intentional deselections and unchanged doctrine/P13 warnings. See INDEX §176 / Supplement 99. Native-browser verification remains blocked/unverified after the local-fixture connection failure and browser-policy denial; the retained Node observer supplies only source-model evidence. The intended concurrency/fidelity/receipt/speech contracts and Gate 0 remain unresolved.

Independent C review (INDEX §177 / Supplement 100): the original 16-case probe and all 12 retained mutations reproduce; earlier 13-mutation claims exceed the retained inventory. Its test-only communication checker has a real false positive: actual tool 555 with returned/stored -555 is labeled consistent, and a question about 555 receives the same label. The original artifacts remain unchanged. This refines the research evidence and does not assign a production defect or authorize a verifier. The source-model read-aloud observer now has five passing schedules, including prefix-only speech submission while full response text is still being animated; native/audio behavior remains unverified. See the independent-review note and display addendum.

## D. Test / CI evidence

- Exact M0.5 PR head `6d371fe385fc02a2c238247b39aff82681888745`: 2,491 passed, 7 skipped, 40 subtests, baseline OK, CI run #1392.
- Push run #1393 (`45939220368`) is on parent commit `612022e81f749a99de665372704d7acc0645de67`, before PR #153 merged; it is not post-merge evidence for `66a9796`.
- Current main `ae406fa8fcb1abdf25cdf4ae1bd65333e1148ca8`: 2,508 passed, 7 skipped, 40 subtests, baseline OK, CI run `45951932639`.
- Current mind-map verification on PR #274 exact head (run `46037202834`): 30 nodes, 0 unverified, 14 dark, 2 blocked; no stale-source warnings; 2 missing doctrine references and 1 past-due `p13_finitude` marker remain.

## E. Additional bounded producer/consumer findings verified on current main

These are source-level conditions and test-coverage gaps recovered from older audit notes and re-checked against the current `main` snapshot. They are **not** findings about live rows, active processes or measured incidents.

### G-51 — CounterfactualNode can repeatedly select one unchanged oldest problem

- **Source:** `theory_x/stage_counterfactual/counterfactual_node.py`; `ProblemMemory.touch()` exists in `theory_x/stage7_sustained/problem_memory.py`.
- **Verified:** `_process_one()` selects one `state='open'` row using `ORDER BY last_touched_at ASC LIMIT 1`. It returns on empty TimeFetch, no buildable results, or after Gate processing without updating `last_touched_at` or calling `ProblemMemory.touch()`. The auto-promotion path is disabled.
- **Test gap:** `tests/test_counterfactual_node.py` tests a single open problem and individual packet/Gate behavior; it has no multi-open-problem progression/rotation test.
- **Risk/qualification:** if no other producer touches the selected row, subsequent ticks can select it again and delay newer problems. No live problem rows or tick history were inspected. Whether persistent focus is intended is unresolved.
- **Disposition:** design/evidence question; do not wire `touch()` or change selection until policy is established.

### G-52 — TimeFetch and VoiceEngine candidate eligibility are broader than their test inventory

- **Sources:** `theory_x/stage_throw_net/time_fetch.py`, `theory_x/stage_throw_net/voice_engine.py`, `tests/test_throw_net_time_fetch.py`, and `tests/test_voice_engine.py`.
- **Verified:** `TimeFetch.fetch_from_beliefs()` filters confidence and minimum content length but does not constrain `tier`, `paused`, `locked` or `erosion_stage`. Novel-association retrieval joins the paired belief rows without current-state eligibility filters; arc retrieval filters arc type/quality/summary but does not prove current-state eligibility of the beliefs represented by an arc.
- **Consumer path:** `VoiceEngine._retrieve_candidates()` consumes `TimeFetch.run()` results and enriches belief candidates with `tier` and `reinforce_count`; it does not recheck paused/locked/retired state. `_score_candidate()` gives non-T3–T6 tiers a score penalty (0.5), not a hard exclusion. The configured minimum score is 0.6, so a strong semantic/confidence/recency/drive/genius candidate can still clear it. The tier penalty alone does not establish retired-content exclusion.
- **Test inventory (corrected):** `tests/test_throw_net_time_fetch.py` exists and covers confidence/content-length filters, novel-association matching/similarity ordering, arc type/quality filtering, problem routing, deduplication/capping and provenance. It does not test the above belief-status exclusions or current-state eligibility of association/arc endpoints. `tests/test_voice_engine.py` compares T4 and T8 scores but does not assert that T8/paused/locked/retired content is excluded. The prior statement that no TimeFetch test file was found was an incomplete search result.
- **Disposition:** policy/coverage gap only. Whether Tier 8, paused, locked or otherwise retired content should be excluded is a governing eligibility decision, not inferred here. Add path-level tests after the canonical eligibility contract is confirmed; do not change retrieval candidates or scoring without specification/approval.
### G-53 — Warrant use-day timestamp cursors can skip tied rows at a page boundary (RESOLVED)

- **Source:** `theory_x/stage_warrant/recorder.py`; lineage and arc-membership use-day cursors.
- **Original finding:** the strict-greater-than timestamp-only cursors could skip equal-timestamp rows that straddled a 20,000-row page boundary.
- **Resolved by:** PR #253, merged as `c80d9dbb878ac15a39d6707a9c89ab2a51f8518c`. The recorder now orders lineage by `(created_at, child_id, parent_id, relationship)` and arc membership by `(joined_at, arc_id, belief_id)`. Event time is primary; declared composite-key fields break ties. This avoids hidden-rowid dependence and also sees later events attached to older child/arc IDs.
- **Verification:** exact-head full suite run `46014884835` passed (2,590 passed, 7 skipped, 45 subtests). Regression coverage includes tied timestamp pages, rowid remapping, late additions to older arc/child keys, malformed typed cursor fallback and idempotent use-day replay.
- **Disposition:** **CLOSED — cursor pagination correctness only.** Warrant eligibility, use-day source population, survival scoring, sustain policy and feature gates were not changed. Query-plan/performance measurement remains outstanding before enabling the Warrant recorder on a data-bearing host.

### G-54 — Warrant scorer and recorder consume different anchor sources

- **Source:** `theory_x/stage_warrant/warrant.py`, `theory_x/stage_warrant/recorder.py`, `theory_x/stage6_fountain/generator.py`, `nex_keepalive.sh`.
- **Verified:** the Warrant scorer includes `dynamic.substrate_snapshots.walk_anchor_id` as a use signal. The recorder's use-cycle reads Fountain retrievals, `fountain_events.anchor_belief_id`, synergizer parents, `belief_lineage` parents and `arc_members`; it does not read `substrate_snapshots`.
- **Conditional source interaction (corrected 2026-11-27):** there are two Fountain calls. The main-fire call at `generator.py:2779` passes `walk_anchor_id=None`; `snapshots.py:51-95` persists that NULL, and the scorer explicitly filters `walk_anchor_id IS NOT NULL`, so ordinary main-fire snapshots do not contribute to this Warrant use signal. The non-NULL anchor call is the substrate-voice path at `generator.py:1528`, inside the `NEX5_RECONCILE != '1'` branch at `generator.py:1745`. The tracked `nex_keepalive.sh` recipe sets both `NEX5_RECONCILE=1` and `NEX5_WARRANT_RECORD=1`, so that source path is disarmed in the launch configuration. This describes the tracked script only; effective live host environment remains UNKNOWN.
- **Disposition:** scorer/recorder source sets differ, but the only identified non-NULL snapshot producer is disabled by the tracked launcher; the ordinary main-fire snapshot passes NULL and is intentionally not a walk-anchor signal. Preserve this distinction. Before broadening the recorder source set, establish whether a future non-NULL walk anchor is an intended Warrant use signal and test it with isolated fixtures. No claim about actual host use-day undercount is made.

### G-55 — RememberLoop temporal-link lineage is not durable

- Source: theory_x/life/remember_loop.py.
- Verified on current main: remember_tick() selects an old and recent belief, composes a linking sentence and inserts a Tier-6 remember_loop belief through the injected shared beliefs Writer (PR #160). The dedicated tests/test_remember_loop.py covers persistence, daily cap and duplicate handling.
- Remaining gap: the function returns the two source IDs to its caller/log, but does not persist them to belief_lineage or another durable parent table. No direct run.py start call was found; live activation is not established.
- Additive current evidence (30 November): [canonical producer/consumer verification](research/NEX_REMEMBER_LINEAGE_ACTUAL_2026-11-30.md) confirms the bounded storage/lineage result. Source boot wiring is indirect through build_dynamic; the earlier direct-call locator is not evidence of missing registration. Actual host activation and governing lineage policy remain unresolved.
- Disposition: lineage provenance gap if/when this producer is authorised and active; define the intended relationship type and parent contract before adding writes. The former raw-connection one-pen bypass is resolved by PR #160.

### G-56 — Diversity EdgeBuilder's cumulative write counter (resolved)

- Source: theory_x/diversity/edge_builder.py.
- Verified: the former connection-cumulative cx.total_changes check was replaced in PR #158 by per-statement rowcounts through Writer.write_many_with_counts(). tests/test_edge_builder.py covers ignored duplicates after successful inserts.
- Disposition: CLOSED as a telemetry defect. This did not change graph admission or edge classification; G-57 remains a separate unresolved design question.

### G-57 — Generic Stage-2 edges can make beliefs ineligible for Stage-3 typed classification

- **Sources:** `theory_x/diversity/edge_builder.py`; `theory_x/stage3_world_model/edge_generator.py`; `theory_x/stage2_dynamic/__init__.py`; `run.py`.
- **Verified:** Stage-2 EdgeBuilder creates generic `cross_domain` edges from a recent comparison pool for under-connected beliefs. Stage-3 EdgeGenerator selects recent `fountain_insight`/`synergized` beliefs only when they have no edge in either direction. A generic edge can therefore remove a belief from the Stage-3 candidate set before typed `supports`, `refines` or `opposes` classification.
- **Qualification:** this may be intended early graph saturation; no live graph coverage or lost classification was measured. The Stage-2 loop is registered through the dynamic factory; Stage-3 EdgeGenerator is separately started in `run.py`.
- **Disposition:** graph-admission ordering/ownership question for the crosswalk. Do not change edge types, queue criteria or loop order without specification/approval.

### G-58 — GoalManager's normal open state does not match CoherenceGate's active-goal query

- **Sources:** `theory_x/stage8_goal_manager/goal_manager.py`; `theory_x/stage_gate/coherence_gate.py`; `gui/server.py`; `tests/test_coherence_gate.py`.
- **Verified:** GoalManager.open() inserts `state='open'`; `list_open()` and `get_active()` select `state='open'`. The GUI goal API creates/lists goals through this manager. CoherenceGate._load_context() queries `goals WHERE state='active'`. Its test helper `_seed_goal()` defaults to `active`, so its fixture does not exercise goals created by GoalManager.
- **Impact:** Goals created through the normal GoalManager path are not returned by the Gate's active-goal context query unless another writer changes their state to `active`. No such state transition was established in this focused source review.
- **Disposition:** reconcile the state contract and add an integration test using GoalManager.open() plus CoherenceGate context assembly. Do not change `open`/ `active` semantics without the governing lifecycle spec.

- **Authority check (27 November 2026):** a recursive path inventory of current `main` found no tracked file identifying the separate user-authored Development Proposal V2.1; earlier Library retrieval did not establish its authoritative original or approval record. This is a retrieval gap, not proof that the document does not exist. The consolidated S-01–S-25 register remains frozen and must not be reconstructed from secondary descriptions.
- **Disposition refinement:** G-58 remains OPEN. The source/test mismatch is verified, but intended `open` versus `active` semantics are not. Do not change GoalManager writes, CoherenceGate queries, add state transitions, migrate rows or alter lifecycle policy until the exact governing clause and approval are recovered. Next step: map the approved clause to the producer/consumer state machine and add a GoalManager.open() → CoherenceGate integration test. If authority cannot be recovered, retain the mismatch as an explicit unresolved blocker rather than guess.

### G-59 — FocusLoop's stuck state is excluded by open-only consumers

- **Sources:** `theory_x/sustained/focus_loop.py`; `theory_x/stage7_sustained/problem_memory.py`; `theory_x/stage_counterfactual/counterfactual_node.py`; `theory_x/stage_gate/coherence_gate.py`.
- **Verified:** FocusLoop marks a problem `stuck` when it surfaces a chat ping (and can also mark it stuck while a global ping cooldown suppresses the message). ProblemMemory.list_open(), its find_matching(), CounterfactualNode._process_one(), CoherenceGate context and TimeFetch's ProblemMemory-backed problem retrieval consume `state='open'` and therefore skip stuck rows.
- **Important alternate path:** ProblemMemory.select_for_injection() explicitly considers candidates in any state, including stuck and closed, subject to its lookback, anchor and cooldown filters and a minimum surviving pool. This can re-surface a stuck item into a Fountain prompt without changing its state.
- **GUI lifecycle:** resume() returns the stored row without changing its state; GET can inspect it, and observe()/update_plan() can append data without reopening it. The reviewed GUI API has no explicit `stuck -> open` transition.
- **Impact:** stuck items are excluded from normal open-problem paths, but are not universally unreachable. Whether this represents human escalation, a terminal hold or a resumable workflow state remains unresolved.
- **Test gap:** `tests/test_problem_memory.py` covers open/close/decay and matching but not stuck-state behavior/re-entry; `tests/test_counterfactual_node.py` does not cover stuck-problem routing or the Fountain any-state injection path.
- **Disposition:** define the stuck-state contract and test both its normal-path exclusion and intended any-state injection/re-entry. Do not broaden open-state queries or transition states without policy review.


### G-60 — Problem/Goal stale-decay methods are not orchestrated in reviewed normal boot/chat paths

- **Sources:** `theory_x/stage7_sustained/problem_memory.py`; `theory_x/stage8_goal_manager/goal_manager.py`; `theory_x/__init__.py`; `run.py`; `gui/server.py`.
- **Verified:** ProblemMemory exposes `decay(now)` to close `open` problems older than 30 days; GoalManager exposes `decay(now)` to cancel `open` goals older than 60 days. `run.py` constructs and registers both. The Theory X registry only stores/returns registered nodes (`register()` / `all_nodes()`); it contains no scheduler. In the reviewed normal `run.py` and `gui/server.py` paths, neither node's `tick()` nor `decay()` is invoked. Chat uses `find_matching()` / `get_active()`, while GUI uses CRUD/list APIs.
- **Test boundary:** `tests/test_problem_memory.py` and `tests/test_goal_manager.py` test manual decay calls, not an orchestrator invoking them. The repository search API returned incomplete code-search results; therefore this finding is limited to the reviewed boot/chat paths and is not a proof that no operator or auxiliary entry point ever calls these methods.
- **Impact:** The documented 30-day/60-day stale close/cancel rules are callable methods, but automatic execution is not established in the reviewed normal process path.
- **Disposition:** clarify whether stale cleanup is intended to be scheduled, manually invoked, or deliberately dormant. If scheduled, identify the authoritative lifecycle owner and add an integration test before implementation. No scheduler or retention behavior changed.

### G-61 — One-pen Writer migration (partially resolved; full census remains open)

- Specification: SPECIFICATION.md §8 states exactly one writer thread per database and that all writes submit through the single Writer queue; substrate/writer.py explicitly says direct writes elsewhere are a bug by definition.
- Resolved on current main with isolated regression coverage:
  - RememberLoop — PR #160.
  - Diversity EdgeBuilder — PR #158 (including per-statement rowcount handling).
  - Sustained FocusLoop — PR #159.
  - Fetch and Wonder — PR #163.
  - Surprise — PR #165.
  - Pattern and Witness — PR #164.
- **Historical PR status rechecked 27 November:** PRs #162 and #166 are closed unmerged; their bounded work was superseded by later merged persistence integration, including PR #200. PRs #168 and #169 are merged. PRs #180/#183 and #191/#196/#200 also merged their respective one-pen migrations. The older “four migrations in flight” status is superseded.
- **Additional current-main active path:** `signal_to_problem_loop` is registered in the Stage 2 dynamic factory. It opens raw write-capable connections to beliefs and conversations, adds `signals.actioned_at` at runtime, commits the two databases separately, and invokes `prose_stats.build_direct()` every 30 ticks. See G-85 and the 27 November system research report.
- The Writer/Reader-based `prose_stats.build()` exists but is not used by the scheduled loop. No dedicated SignalToProblem or prose-stats integration test was found.
- **Impact/qualification:** the global one-pen audit remains open. The cross-database ordering/recovery contract is unresolved; do not mechanically replace the two-DB transaction or imply atomicity. No live lock contention or runtime incident is claimed.
- **Disposition:** continue the remaining census and define idempotent recovery before migrating SignalToProblem. A separate prose-statistics Writer migration may be evaluated after equivalence/performance tests.
- **Repository census, 28 November 2026 (pre-merge baseline `a6d08405`):** `tools/one_pen_census.py` (read-only static scan; `tests/test_one_pen_census.py`) lists 112 write-capable `connect()` call sites outside `substrate/` and the tests. Classified by enclosing-function write SQL/commit and by caller tracing:
  - **Boot-reachable direct writers to the six substrate databases:** only `signal_to_problem_tick()` (G-85; fix proposed in PR #347).
  - **Documented exception:** `strikes/catalogue.py` writes its own `strikes_catalogue.db` directly by design (module docstring: observation data, not operational substrate); it is constructed at boot (`run.py:634`) and written from the strike protocol and the GUI notes endpoint. Whether SPECIFICATION.md §8 should cover non-substrate databases is a governance question, not a defect fixed here.
  - **Present but not boot-reachable:** `groove_breaker` (`ENABLED=False`, never constructed), `value_drift_monitor` (no importers), `genius_provenance_tag.backfill/undo` and `source_identity.backfill` (no callers), `prose_stats.build_direct` (no callers since PR #279), the `hot_observer` `__main__` demo, and 10 standalone script/tool sites.
  - **Read-only use of a write-capable connection:** 68 runtime sites read through a non-`mode=ro` connection; 7 hand their connection to a helper or caller and were traced by hand (all readers, apart from the strikes catalogue). These are hygiene, not one-pen writes.
  - **Limits:** a source-text heuristic, not proof; SQL assembled elsewhere, connections stored on attributes and dynamic imports can evade it, and reachability was traced by hand. Host/runtime state was not inspected.

### G-62 — Internally generated reflective beliefs bypass the declared Coherence Gate boundary

- **Declared contract:** `theory_x/stage_gate/coherence_gate.py` says every thought generated by a faculty node passes through the gate before joining the substrate, and its design commitments call this universal.
- **Verified source paths:** `theory_x/life/remember_loop.py` composes an old/recent temporal-link sentence and inserts it directly as a Tier-6 `remember_loop` belief; Fountain's `_build_prompt()` writes a first-person `self_rut_notice` Tier-6 belief directly to `beliefs` when the striking-rate trough condition and two-hour throttle pass. Neither insert invokes `CoherenceGate.check()` in the inspected code.
- **Declared exception:** Stage-2 `_write_sense_belief()` also writes Tier-7 `precipitated_from_sense` content without the Gate, but its own loop explicitly classifies this as raw external perception rather than a generated thought. Keep this source-perception exception distinct from the two reflective producers above.
- **Disposition:** reconcile the universal wording with explicit non-thought/system-observation exceptions, or decide whether RememberLoop/self-rut observations should be passed through the Gate. No gate calls or persistence behavior changed.

### G-63 — ProblemMemory duplicate-observation rationale (resolved)

- Source: theory_x/stage7_sustained/problem_memory.py and theory_x/sustained/focus_loop.py:_append_observation().
- Verified: the stale ProblemMemory.observe() rationale was corrected in PR #159. _append_observation() retains its same-text early return, and the new tests/test_focus_loop.py provides isolated regression coverage. No ocount >= 10 close gate was found in the inspected current modules.
- Disposition: CLOSED as a documentation/test-coverage defect. The FocusLoop behavior itself was not changed.

### G-64 — Learning Guards retain direct write paths outside the one-pen Writer

- **Sources:** `theory_x/stage_world/learning_guards.py` (`record_tick()`, `cap_blocks()`, `subtract()`, `revert_subtraction()`, `run()`); `theory_x/life/daily_life.py:_activity_expectation_canaries()`.
- **Verified at this report's `ae406fa8` snapshot:** `record_tick()` opens `conversations.db` with write-capable `connect()`, inserts `learning_guard_ticks`, and commits directly. `cap_blocks()` inserts `learning_cap_hits` through its supplied connection. `subtract()` opens write-capable connections to both `conversations.db` and `beliefs.db`, updates `beliefs.confidence`, inserts the corresponding `learning_subtractions` ledger row, and commits the two databases separately. `revert_subtraction()` similarly updates belief confidence and the ledger through direct connections. These paths bypass the per-database Writer contract in `SPECIFICATION.md §8`.
- **Scheduled path:** `_activity_expectation_canaries()` calls `learning_guards.run()`. That function can invoke `subtract()` when the corresponding ratio/attribution condition is met and `NEX5_LEARN_RATIO_SUBTRACT=1` and/or `NEX5_LEARN_ATTRIBUTION_SUBTRACT=1`. The flags are OFF unless explicitly set; this is a conditional source-level bypass, not evidence that either flag is enabled or that a live subtraction occurred.
- **Impact/qualification:** the one-pen persistence audit is not complete while these paths remain. The cross-database update/ledger sequence is not atomic today; a Writer migration must preserve and explicitly test the existing ordering/failure semantics rather than imply a cross-database transaction. No live DB or runtime state was inspected.
- **Disposition / post-snapshot status:** addressed across merged PRs #168, #180 and #183. PR #180 (exact-head run #1493: 2,522 passed, 7 skipped, 40 subtests) routes `record_tick()`, `subtract()` and `revert_subtraction()` through Writers and passes shared beliefs/conversations Writers from DailyLife. PR #183 (exact-head run #1519: 2,525 passed, 7 skipped, 40 subtests) moves `cap_blocks()` into the serialized Expectations conversations-Writer transaction with the learning log. No flags, thresholds, confidence policy, or live state are changed. The two databases remain separate transactions, with belief updates preceding ledger writes; a second-Writer failure can still leave a confidence change without its ledger row.

### G-65 — Dormant Expectations ledger/reconciler uses direct database writes

- **Source:** `theory_x/stage_world/expectations.py` (`ingest()`, `reconcile()`, `_learn()`, `record_canaries()`). The same path calls `learning_guards.record_tick()` after reconciliation; see G-64 for that module's additional direct-write paths.
- **Verified at this report's `ae406fa8` snapshot:** `ingest()` opens `conversations.db` with write-capable `connect()`, inserts expectation-ledger rows, and commits directly. `reconcile()` opens another write-capable conversations connection and directly writes resolution state, `event_valence`, and `affect_nudges`. When `NEX5_EXPECT_LEARN=1`, `_learn()` opens `beliefs.db` with write-capable `connect()`, updates `beliefs.confidence`, and commits separately while the associated learning ledger rows are written through the conversations connection. `record_canaries()` also writes its log directly; PR #168 proposes migrating that one canary-log write to the shared conversations Writer, but does not migrate the ingest/reconcile/learning paths.
- **Activation boundary:** `reconciler_on()` is controlled by `NEX5_RECONCILER`; the audited `run.py` snapshot contains no reference to this module or its reconciler. Treat the reconciler as a dormant source path, not a live worker. `NEX5_EXPECT_LEARN` is a separate OFF-by-default gate for belief-confidence updates. No runtime activation, live database contents, or incident is established.
- **Impact/qualification:** if these functions are invoked, they bypass the one-pen rule in `SPECIFICATION.md §8`. The belief update and conversations-ledger commits are separate database transactions, so their existing cross-database failure boundary must be preserved and explicitly tested; do not imply atomicity across the two files.
- **Disposition / post-snapshot status:** source-level persistence defect addressed by merged PR #183 (exact-head run #1519: 2,525 passed, 7 skipped, 40 subtests). `Writer.transaction(callback)` serializes `ingest()` and `reconcile()` on the conversations Writer; `_learn()` reads beliefs read-only and routes confidence updates through the beliefs Writer; cap-hit and learning-log inserts remain in the same conversations transaction. PR #168's canary Writer migration and PR #180's Learning Guards Writer migration are also merged. **Historical activation boundary (main `99ae476`; superseded by the 27 November current-main re-audit below):** at that earlier snapshot, the audited entry path did not show an Expectations/reconcile invocation. That “no boot invocation” conclusion is no longer current. The later SelfPredictionLoop integration provides a boot-reachable caller under the tracked launcher. The two databases remain separate transactions: belief updates commit before the enclosing conversations transaction, so a later conversation commit failure can leave a belief update without its ledger row. PR #183 changed persistence routing only; it did not change flags, thresholds, adjudication, valence or confidence policy.

### G-66 — Mind-map source-drift warnings are invalid under the shallow CI checkout

- **Sources:** `mind_map/mind_map.py:last_commit_ts()` and `.github/workflows/tests.yml` at this report's `ae406fa8` snapshot.
- **Verified mechanism:** `last_commit_ts()` asks `git log -1 --format=%ct -- <path>` for each source. The tests workflow uses `actions/checkout@v4` without `fetch-depth`, so the action's default one-commit shallow checkout is used. In a shallow checkout, path history is unavailable; the command returns the checkout commit for tracked paths, making unrelated files appear to have changed on the CI date.
- **Observed evidence:** run `45951932639` reported dozens of source refs as changed on 2026-11-27, including `theory_x/stage_tom/global_workspace.py` and `gui/server.py`, whose relevant source blobs are unchanged between the `ae406fa8` snapshot and current main and whose path history predates that date. The reported 2026-11-27 dates therefore cannot establish which nodes are genuinely stale. Do not bulk-update `last_verified` from this output; the real per-path dates remain to be recomputed with complete history and then reviewed against source changes.
- **Disposition:** PR #175 merged the `fetch-depth: 0` checkout, shallow-history guard and regression tests; exact-head full-history CI passed as run #1476 (`45968094769`). PR #174 merged the P13 correction. PR #185 is the current consolidated source re-verification, rebased onto current main after G-65 and the other merged work; it includes P1/P6/dṛṣṭi, prices, memory, P2/P3, vitarka/vicāra, P7/vedanā, episodic and HRI source reviews, plus all verifier line-range corrections. Exact-head CI for PR #185 is pending. PRs #176, #177, #179 and #181 were closed as superseded; PR #178 remains a passing p8-only backup until #185 passes. Do not claim the remaining path/date warnings cleared until PR #185's verifier output is reviewed. Preserve the two known missing-doctrine warnings and the overdue `p13_finitude` marker; they are separate from this shallow-history defect.

## F. Gate boundary

This backlog is evidence input for Gate 0. It is not permission to enable Phase 1 experiments, change prompts, change confidence/belief revision, modify Coherence Gate policy, alter dark flags, start/restart services or touch live databases.


## G. Post-snapshot current-main follow-up (27 November 2026)

The defect/evidence findings above remain pinned to the stated `ae406fa8` source snapshot. The following later merge/CI facts do not retroactively change that snapshot:

- PR #191 migrated Moltbook responder persistence; PR #196 migrated listener and poster persistence; PR #200 migrated boot-time ResumptionSeeder, IdentityLoop and Fountain momentum/recursion-attribution persistence. #200 exact-head CI run `45990854891` passed (2,539 passed, 7 skipped, 40 subtests). These close the listed bounded migration branches, not the repository-wide one-pen audit.
- PR #185 mind-map source re-verification is merged. Current verifier result on #200: 30 nodes, 0 unverified, 14 dark, 2 blocked. Two missing doctrine references and the overdue `p13_finitude` marker remain warnings and remain unresolved.
- Current main SHA: `5d7f4e28eb6760d206eed455429c90e967a5bf10`.
- No current host/runtime collection or live database inspection was performed. Host process state, runtime flags, database integrity/hashes, model digest/performance and L4 trace remain UNKNOWN.

This follow-up is evidence-status maintenance only. It does not authorise behavioural changes, dark-flag activation, live DB writes, experiment execution, Gate policy changes or Phase 1. Gate 0 remains pending founder review.

### G-67 — Throw-Net trigger thresholds are not enforced by the pending-session consumer

- **Sources:** `theory_x/stage_throw_net/trigger_detector.py` (`record_gate_reject()`, `record_gap_deflection()`, `pending_triggers()`); `theory_x/stage_gate/coherence_gate.py:check()`; `gui/server.py` Chat gap-refusal path; `theory_x/stage_throw_net/throw_net_engine.py:run_pending()`; `run.py` Throw-Net wiring.
- **Verified on current main `5d7f4e28` (post-snapshot source audit):** the detector documents thresholds of 4 same-topic REJECTs in 15 minutes and 3 same-topic gap deflections in 30 minutes. Each `record_*()` returns a boolean indicating threshold crossing, but both call sites discard the return. `pending_triggers()` selects all rows with `fired=0` without testing the stored `threshold_state`; `ThrowNetEngine.run_pending()` processes every returned row as a session. Thus, if the monitor runs, one sub-threshold event can launch a Throw-Net session on the next tick. The detector's boolean threshold is not the session gate.
- **Activation boundary:** `run.py` and the GUI construct the monitor but start its loop only when `NEX5_THROWNET=1`. The flag is registered in `nex_config.py` but is not explicitly set in the tracked `nex_keepalive.sh` command. An inherited systemd/parent environment and current host flag state were not inspected; do not claim the loop is definitely off on the host.
- **Test coverage:** isolated tests cover threshold-return counts, pending-row selection and engine processing independently (`tests/test_throw_net_trigger.py`, `test_throw_net_engine.py`, `test_throw_net_monitor.py`). They do not assert end-to-end threshold gating. The full repository suite passed on exact head #200, but that does not prove the missing integration condition.
- **Related qualification:** `TimeFetch.fetch_from_beliefs()` filters by confidence and content length but not tier/paused/locked/erosion state; this is a separate eligibility-policy question already identified in the crosswalk. `RefinementEngine._r2()` returns true on DB read error, explicitly tested; do not alter either policy by inference.
- **Impact:** if the monitor is enabled, sub-threshold trigger rows can cause candidate retrieval, scoring and Gate resubmission, potentially reintroducing the high-volume churn that motivated the monitor's historical retirement comment. No live session or current runtime impact is established.
- **Disposition:** **OPEN — source-level consumer/threshold defect.** No code, flag, threshold, Gate or live state changed. Corrective design and validation require Gate 0 review because they alter autonomous behaviour.


---

## Follow-up source audit — G-68 to G-72 (27 November 2026)

These findings were rechecked against current main after the bounded persistence integrations. They are source-level findings, not claims about current host activation or live data.

### G-68 — decryption ProbeRunner live-mutation and cleanup risk

- **Source:** `decryption/probe_runner.py`, distinct from `theory_x.probes.probe_runner.ProbeRunner`.
- **Verified:** `dry_run` defaults to `False`. Live setup calls `/api/mode/set` and inserts synthetic `fountain_insight` beliefs using a raw SQLite connection. Teardown deletes the recorded IDs but does not restore the previous NEX mode. The ID list is cleared in `finally` even if deletion fails, removing the in-memory retry list. Process termination before teardown bypasses cleanup. Dry-run suppresses mode changes and synthetic writes/deletes but still performs read-only DB inspection.
- **Activation boundary:** not imported by the normal `run.py` boot path inspected. It was not invoked; no synthetic rows or mode changes were made.
- **Disposition:** **OPEN — experimental safety/cleanup risk.** Do not run against live NEX without explicit experiment approval and a verified disposable database/runtime. No code or runtime change.

### G-69 — SurpriseLoop timestamp cursor and failed-promotion loss (OPEN / Gate 0 review required)

- **Source:** `theory_x/life/surprise_loop.py`; producer `theory_x/stage_prediction/predictive_substrate.py::_verify()`.
- **Original finding:** timestamp-only pagination with `triggered_at > since` and `LIMIT 20` can skip tied rows at a page boundary; the old loop also advanced its checkpoint past non-integrity conversion/write failures. Ordinary surprises could receive a duplicate `surprise` tag.
- **Current-main proposal:** PR #259 replays the event-ID cursor correction on the post-#256 mainline. It uses monotonic `surprise_events.id`, persists timestamp and ID together, migrates by replaying rows exactly at the legacy cutoff, stops at the first non-duplicate failure so the failed and later events retry, and treats only duplicate belief-content collisions as already represented. It also fixes duplicate tags. Source review confirms the producer writes `actual_content`, `surprise_flag` and `big_surprise` at event insertion.
- **Migration limitation:** events strictly older than the legacy timestamp cutoff are treated as historical and are not replayed. Recovering that history requires a separate, explicit corpus-backfill decision.
- **Verification:** predecessor PR #257 passed its exact-head suite on the pre-#256 base (2,601 passed, 7 skipped, 45 subtests). PR #259 is the authoritative post-#256 current-main replay; exact-head full suite run `46017043819` passed (2,610 passed, 7 skipped, 45 subtests).
- **Governance:** **GATE 0 HOLD — NOT FOR MERGE OR DEPLOYMENT.** Previously skipped events may now reach the belief corpus and change downstream retrieval inputs. Founder review and explicit approval are required. No prediction scoring, surprise thresholds, event generation, cadence or feature gates are changed.

### G-70 — M0.5 trace continuity across the speech queue (IMPLEMENTED / source-test gap CLOSED; M0.5 acceptance OPEN)

- **Sources:** `theory_x/stage6_fountain/crystallizer.py`, `influence_trace.py`, `speech/queue_consumer.py`, and `speech/player.py`.
- **Verified baseline:** the crystallizer records speech-queue enqueue in the trace sidecar. Persisted `spoken` means the blocking playback call returned without raising, not independent acoustic confirmation that sound reached a listener.
- **Merged correction:** PR #261 merged as `cc8ae43652bdba919198ee4bb90fabbd8f05632f`. A process-local correlation registry keyed by belief ID (512-entry bound, one-hour TTL, one-shot consumption) is registered before queue insertion becomes visible. The originating TraceContext continues through parent-linked dequeue, synthesis, playback, suppression and terminal status/failure events. Failed insertion discards the correlation and records a categorical failure event.
- **Regression coverage:** registry capacity/expiry/one-shot/discard semantics, concurrent one-shot claims, successful playback, synthesis/playback failures, suppression, speaking/spoken/suppressed status-write failures, and speech without a trace link. Trace metadata excludes speech text/audio and records categorical exception types.
- **Limitations:** correlation is process-local and is not reconstructed after restart. `spoken` remains an operational return status, not proof of acoustic delivery. No schema, speech selection, queue ordering, cadence, synthesis/playback behaviour, feature flags or cognitive decisions were changed. The trace overlay remains default OFF.
- **Exact-head evidence:** PR #261 head `bed052c9d63422f52a9514325f74f113959db2a3`; run `46020502376` **PASSED** (**2,611 passed, 7 skipped, 45 subtests; baseline OK**). The code-only branch mind-map check still reported P9 stale; its corrected source anchor was reverified in documentation run `46020611137` (**2,599 passed, 7 skipped, 45 subtests**, no P9 stale warning).
- **Disposition:** **G-70 source/test gap CLOSED. M0.5 acceptance remains OPEN** pending complete roadmap evidence, including authorised live L4 capture and paired semantic-equivalence evidence. No live runtime, speech device, database or feature flag was touched.

### G-71 — WarrantRecorder hidden-rowid cursor stability across VACUUM (RESOLVED)

- **Sources:** `theory_x/stage_warrant/recorder.py` and `substrate/schema/beliefs.sql`.
- **Original finding:** PR #184's timestamp-plus-hidden-rowid cursor could be invalidated when SQLite VACUUM remapped rowids; the tables instead declare composite primary keys `belief_lineage(child_id, parent_id, relationship)` and `arc_members(arc_id, belief_id)`.
- **Resolved by:** PR #253, merged as `c80d9dbb878ac15a39d6707a9c89ab2a51f8518c`. The versioned JSON cursor uses event time plus the declared primary-key columns as tie-breakers; hidden rowids are not used.
- **Verification:** exact-head full suite run `46014884835` passed (2,590 passed, 7 skipped, 45 subtests). Tests force rowid remapping and exercise later additions to older arc/child keys.
- **Disposition:** **CLOSED — cursor identity and ordering.** The feature gate and Warrant eligibility/policy are unchanged. The timestamp/key access path has not yet been benchmarked on live row counts; see the current INDEX manual's Warrant query-plan note.

### G-72 — gated SelfPredictionLoop canonical database-handle injection

- **Source:** `run.py`, `theory_x/stage_world/self_prediction.py`, `theory_x/stage_world/owned_belief.py`, `theory_x/stage_world/commitments.py`, and `theory_x/stage_world/expectations.py`.
- **Resolved:** PR #236 routes commitments schema, scans, cursors and standalone releases through the canonical conversations Writer and dynamic Reader. PR #238 injects AppState conversations/beliefs Writers and conversations/dynamic/beliefs Readers into the gated `SelfPredictionLoop`, self-prediction functions, owned-belief producer, commitments scan and Expectations reconciler. It adds actual Writer-injection and nested handle-propagation tests.
- **Verification:** PR #236 exact-head run `46006462779` passed (2,573 passed, 7 skipped, 45 subtests). PR #238 exact-head run `46008022480` passed (2,584 passed, 7 skipped, 45 subtests). PR #238 merged as `74cff71045d1f6006b3873138ec658a66acf34a8`.
- **Activation boundary:** `NEX5_SELF_PRED=1` remains the loop start gate. No loop was started, no feature flag was changed, and no host environment/process state was collected. This closes the source-level handle-injection defect only; it is not evidence of runtime activation or completion of the global write-path census.
- **Disposition:** **CLOSED — persistence ownership/integration fix merged.** Cadence, prediction rules, selection, thresholds and feature gates were preserved.


### G-73 — Dormancy scan coverage, duplicate ownership and eligibility boundary (OPEN / policy review)

- **Additive actual evidence, 30 November:** [canonical use/reference/scanner study](research/NEX_DORMANCY_REFERENCE_ACTUAL_2026-11-30.md) completes three direct raw-owner executions and full review. Use leaves reference NULL; below-threshold corroboration returns False with committed reference/count; final scan skips while picker reads the older dormant row. This preserves G-77 normal wrapper limits and keeps G-73 policy/host/repair questions OPEN. Full receipt/archive details follow in the latest addendum.

- **Sources:** `theory_x/diversity/dormancy.py`, `theory_x/diversity/loop.py`, `theory_x/diversity/consolidation.py`, `theory_x/diversity/reanimate.py`, and `theory_x/stage6_fountain/generator.py`.
- **Verified on current main:** `DormancyScanner.scan_incremental()` selects the oldest 50 rows from three source categories by `created_at ASC`, without a cursor or exclusion for already-scanned rows. It therefore reselects the same oldest cohort on every call; rows after the first 50 are starved. The scan includes `behavioural_observation`, but `_average_gap()` computes its baseline from only `fountain_insight` and `synergized`. `DiversityLoop` owns one scanner and calls it on its loop cadence. `ClockRunner._run_fast()` constructs a second scanner on each fast tick (20-fire boundary), so that path does not preserve scanner cursor state. The two paths target the same beliefs population/table but are separate owners; actual combined work rate was not measured. `wake_one()` filters only `reanimated_at IS NULL`; it does not recheck tier, paused, locked or retired eligibility.
- **Pending proposal:** PR #102 adds an in-memory ID-keyset cursor with wraparound, makes ClockRunner's scanner persistent, and adds tier/paused/retired filters to scan, dormant selection and reanimation. PR #145 adds tests for partial-tail wraparound and persistent-instance reuse. Both exact-head runs passed on their own older base, but neither branch has been revalidated on current main. The proposal still leaves DiversityLoop and ClockRunner with separate scanner instances/cursors.
- **Defence-in-depth gap in the proposal:** its final Fountain reanimation fetch rechecks `tier <= 7` and `paused = 0` but does not recheck `erosion_stage != 'retired'`, unlike the preceding dormant/reanimation queries. Add a regression for a belief retired between selection and final injection before treating the path as fully guarded.
- **Disposition:** **OPEN — scan coverage/ownership and eligibility contract.** Confirm whether two scan cadences are intentional and whether the retired marker must be enforced at every injection boundary. Do not merge/replay the behavioural filters or alter maintenance cadence before the governing policy/Gate 0 review. No live dormancy rows or runtime scan frequency were inspected.


### G-74 — Warrant scoring and survival scans do not filter the retired-stage marker (OPEN / eligibility contract)

- **Sources:** `theory_x/stage_warrant/warrant.py::compute_all()`; `theory_x/stage_warrant/recorder.py::survival_cycle()`.
- **Verified on current main:** WarrantPass selects unpaused beliefs with `tier <= max_tier` (default 7) but does not read/filter `erosion_stage`. WarrantRecorder survival selects unlocked, unpaused Tier 3 / 5–6 / 7 rows and likewise does not filter `erosion_stage`.
- **Qualification:** `erosion_stage='retired'` is an independent marker in the broader eligibility system. Harmonizer's normal retirement path writes Tier 8; no normal runtime writer for a lower-tier retired marker was established, and no live rows were inspected.
- **Conditional impact:** if a lower-tier, unpaused row carries the retired marker, WarrantPass may include it in scoring and WarrantRecorder may include it in shadow survival checks.
- **Disposition:** confirm whether the retired marker overrides tier for Warrant scoring and survival. If yes, add isolated lower-tier-retired fixtures and filters to both paths. No scoring, recorder, schema or runtime behavior changed.

### G-75 — WarrantRecorder and WarrantPass have distinct normal-boot boundaries (OPEN / lifecycle question)

- **Sources:** `run.py`, `theory_x/stage_warrant/recorder.py`, `theory_x/stage_warrant/warrant.py`, `gui/server.py`, `tools/warrant_validate.py`, and tracked `nex_keepalive.sh`.
- **Verified on current main:** `run.py` constructs and starts WarrantRecorder only behind `NEX5_WARRANT_RECORD == '1'`. No normal construction/start of the periodic WarrantPass loop was found in the inspected `run.py` or `gui/server.py` paths, although WarrantPass has its own `NEX5_WARRANT` start guard and its module docstring describes background operation. `tools/warrant_validate.py` calls `compute_all()` once for read-only validation; it does not start the periodic loop.
- **Configuration qualification:** the tracked keepalive declares `NEX5_WARRANT_RECORD=1` but not `NEX5_WARRANT`. The known launcher path blocker and uninspected user systemd unit mean host-effective activation remains UNKNOWN.
- **Documentation correction:** PR #262 merged as `c9e25d7cf85659e80053f5fe75928ee71486a141` and corrects the WarrantPass class docstring, which incorrectly attributed its construction/start to `run.py`. The normal boot source actually starts WarrantRecorder behind `NEX5_WARRANT_RECORD` and does not construct WarrantPass. The merge is documentation-only; it does not add a caller or change flags.
- **Disposition:** record-only operation may be intentional while Warrant evidence accrues after its failed validation gate. Clarify the intended lifecycle; do not wire WarrantPass, alter flags or change its gate without founder approval. No live process or `belief_warrant` state was inspected.


## Provenance erosion replay status correction — 27 November 2026

PR #264's exact-head full-suite run `46023260805` completed successfully, but PR metadata/commit comparison established that its merge base was the pre-PR #263 commit `cc8ae43652bdba919198ee4bb90fabbd8f05632f`. The run therefore does not validate a current-main replay. PR #264 was closed as superseded. PR #266 carries the same bounded keyset-pagination implementation and regression tests on current main `edb869af154a33cd77df5ad9bdf010d3e6ab06a2`; it is draft and requires its own exact-head full-suite result. Behavioural impact and review boundary are documented in #266. Do not merge or deploy until that run is green and the changed belief-evolution consequences are reviewed.


## Current-main PR status correction — 27 November 2026

At main `9f5a9f0b476716b6a6fd0a39aa3cf3041a3a4465`:

- PR #268 is the latest-main replay of provenance erosion keyset pagination. Base equals current main; head `8b8ffaff27e298ff96dd4a09452ac14067dc4916`; run `46024945847` was still executing the exact-head full baseline at last check. Do not claim validated/merged until it finishes and the behavioural impact is reviewed.
- PR #266 is an older-base replay and is superseded by #268. PR #264 is also superseded; its green run is not evidence for the latest replay.
- PR #259 remains an open but stale-base SurpriseLoop proposal. Its base is `e78773def4549f646257945e5886ec71a7837374`; head is `9686fa6da7e835a149f31b516a5ff7a731c3a8b0`; its branch diverges from current main. G-69 remains Gate 0 HOLD; do not merge/deploy or replay into current main without explicit founder approval of the behaviour impact.
- The Repository Reality Report and Architecture Crosswalk are source snapshots at `ae406fa8fcb1abdf25cdf4ae1bd65333e1148ca8`, 44 commits behind current main. Their findings are historical until rechecked. The backlog header SHA does not automatically refresh the evidence for each finding.


---

## Current-main source revalidation — G-65 and G-76 to G-79 (27 November 2026)

**Snapshot:** `main` at `3e7f0f35ccc58519f57ae4fd2e13b1f688f688a3`. This follow-up supersedes the earlier G-65 activation statement and records the new G-76–G-79 evidence. Host-effective state remains UNKNOWN unless explicitly stated otherwise.

### G-65 — Expectations reconcile/learning path is launcher-armed and boot-reachable

The former “no boot invocation” conclusion from main `99ae476` is superseded. Current source shows `run.py:511–514` starts `SelfPredictionLoop` behind `NEX5_SELF_PRED=1`; `theory_x/stage_world/self_prediction.py:1149–1154` calls `expectations.reconcile()` when `reconciler_on()` holds; and `reconcile()` reaches `_learn()` when `learning_on()` holds. The tracked `nex_keepalive.sh:218–219` sets `NEX5_SELF_PRED=1`, `NEX5_RECONCILER=1` and `NEX5_EXPECT_LEARN=1`. The path is therefore launcher-armed, but actual host launcher use, process state and effective environment remain UNKNOWN. This does not establish that a live host currently runs the loop.

### G-76 — Provenance erosion's use/reinforcement description does not match its counter (OPEN)

- **Sources:** `theory_x/stage3_world_model/erosion.py` and `theory_x/stage3_world_model/promotion.py:118–182`.
- `record_use()` increments `use_count`; `_erosion_check()` reads `reinforce_count`. `record_reinforce()` increments `reinforce_count` and invokes the check. The reviewed caller inventory found the runtime call in `BeliefPromoter.corroborate()` after a corroboration promotion (`promotion.py:182`). Thus ordinary use does not itself advance erosion; progression is currently reinforcement-count driven.
- Thresholds are 10 (`external`), 30 (`nex_absorbed`) and 80 (`nex_integrated`); `nex_core` has no next threshold. The module docstring's “through use and reinforcement” wording is inaccurate for the current mechanism.
- **Disposition:** OPEN for founder clarification of intended erosion semantics. No counter, threshold, stage transition or confidence bump changed. No live population/max figure is asserted.

### G-77 — BeliefPromoter stale-transition race (CLOSED by PR #270)

- **Sources:** `theory_x/stage3_world_model/promotion.py`; `tests/test_promotion_atomicity.py`.
- Corroboration's read/decision/write is serialized in the canonical beliefs Writer transaction. Decay writes are conditional on the snapshot tier, unlocked state and unchanged idle cutoff; decisive contradiction performs its read/decision/write transactionally.
- PR #270 merged as `d2a5c107019d79276879f3ade6ebefd348686e36`; run `46032636987` passed 2,624 tests, 7 skipped and 45 subtests with baseline OK. Thresholds and promotion/demotion policy are unchanged.


**Production-wrapper correction (29 November 2026; PR #496):** the PR #270 raw-Writer atomicity closure does not cover the production `TaggingBeliefWriter` wrapper, which lacks `transaction()`. Three production consumers fail/no-op on that wrapper: corroboration, decisive contradiction and prose-statistics rebuild. PR #496's 12-case test-only characterization, including the real production World Model factory composition, passed exact-head workflow `46289206034` (3,091 passed, 7 skipped, 5 xfailed, 86 subtests; sandbox/baseline green). Forwarding the method alone also exposes tier 8→7 after Harmonizer retirement. **Status:** raw-Writer race closed; production-wrapper contract gap OPEN, no fix authorised, host effect UNKNOWN. See `research/NEX_G77_WRITER_PROXY_PRODUCTION_FACTORY_TEST_BOUNDARY_2026-11-29.md`.

**G-77 mutation recheck (29 November 2026):**
- On `b2be201a`, removing the wrapper install from `run.py::main` or `gui/server.py::build_state` left all 12 cases green.
- PR #496 `821d0be5` adds a static boot-order pin that catches both.
- `8c026da4` removes #496's own INDEX/backlog hunk; this documentation channel carries G-77.
- The tier-8 interaction dates from `aa0e4d56` (23 April).
- The repair remains founder-gated.

### G-78 — Warrant survival parser did not decode stored promotion-log strings (CLOSED by PR #271)

- **Sources:** `theory_x/stage_warrant/warrant.py::_promotion_events()`, `_survival()`; `tests/test_warrant_promotion_log_format.py`.
- The producer stores each JSON event as a JSON-encoded string element. The consumer now decodes both string and object forms and skips malformed elements without losing valid history; tests include a row written by the real BeliefPromoter.
- PR #271 merged as `77d4cd89015ebf605c9e5ec6af994a28126f6ed5`; exact-head run `46032708456` passed 2,629 tests, 7 skipped and 45 subtests with baseline OK.
- **Consequence for earlier validation results (verified from source at `a6d08405`):** `tools/warrant_validate.py` judges its gate on the composite `warrant` (`WEIGHTS`: survival 0.35, sustain 0.35, indep 0.20, xsynth 0.10) through group AUCs and Spearman correlations, including decayed-tier groups. Before PR #271, survival ignored all promotion history for every belief that had any, so any `warrant_validate` verdict produced before `77d4cd8` -- including the failed validation gate G-75 refers to, whose source run was not located in the repository -- was computed with history-free survival and is not evidence about the current scorer. A read-only host re-run needs founder authorisation; none was performed.

### G-79 — Expectations _learn compare-and-set (CLOSED by PR #272)

- **Source:** `theory_x/stage_world/expectations.py::_learn()`; tests: `tests/test_expectations.py::TestLearningDoesNotOverwriteConcurrentChanges`.
- Before PR #272 (main `3e7f0f3`), the read-then-unconditional absolute confidence write could overwrite an intervening confidence change, modify a belief locked after the read, and record a stale before-value.
- PR #272 implemented compare-and-set on ID + previously read confidence + unlocked state, with at most three read/re-decide retries. Only applied transitions are logged; unchanged factor/clamps/cap policy and beliefs-before-conversations ordering are preserved. No cross-database atomicity is claimed.
- The three race tests fail on unmodified main and pass with the fix; mutation checks detect removal of the confidence guard, lock guard and retry. Focused local suites: 154 passed after the fix; original implementation left the three new tests failing.
- Exact head `67fcf46a84bcfae5b5a309502680fffe8bb347b8`, run `46035516300`: 2,632 passed, 7 skipped, 45 subtests; baseline OK. PR #272 was squash-merged to main as `90ffd57c75b33eff161ea33e29388e0732f0290e`.
- The path is boot-reachable under the tracked launcher (G-65). The competing learning-guard subtraction flags are not set in that launcher, `revert_subtraction()` has no runtime caller, and erosion's confidence bump only occurs on stage advance. This is preventive integrity hardening, not evidence of an observed live race. Host-effective state remains UNKNOWN.

### Governance boundary

G-76 remains a founder decision. G-79 is closed by PR #272, merged as `90ffd57c75b33eff161ea33e29388e0732f0290e`. Gate 0 remains pending founder review; Phase 1 is unauthorized; G-69 / PR #259 remains Gate 0 HOLD. No runtime flags, live database state, frozen specification, roadmap or cognitive policy were changed by this evidence update.


## Post-PR #274 mind-map freshness recheck — 27 November 2026

**Current main:** `14873c10673760b8adbbf6fb0076226d1c97ffa4`. PR #274 merged as this commit after its exact-head run `46037202834` passed **2,632 tests, 7 skipped, 45 subtests; baseline OK**. Its CI mind-map check reported 30 nodes, 0 unverified, 14 dark and 2 blocked, with no stale-source warnings. The two missing doctrine references remain unresolved under D-03; the past-due P13 marker remains intentionally retained and is not permission to rearm. No MIND_MAP node or runtime state changed.


## Current-main system research continuation — 27 November 2026

**Evidence snapshot:** `main` at `14873c10673760b8adbbf6fb0076226d1c97ffa4`. Detailed source anchors and limits are in `NEX_PHASE0_SYSTEM_RESEARCH_2026-11-27.md`.

### G-80 — Reanimation mark-before-delivery loss window (OPEN)

`wake_one()` persists `reanimated_at` before placing the selected row in process-local `_pending_reanimation`; `pop_reanimated()` clears that global. There is no durable pending-delivery record or restart recovery for a row already marked reanimated. A process loss between marking and Fountain consumption can strand the handoff. No incident is established. Define at-most-once versus recoverable delivery and add crash/restart tests before choosing an outbox or retry design.

### G-81 — Fountain and ClockRunner fire counters diverge (OPEN)

Fountain increments `_total_fires` at four output paths, while `notify_fire()` appears only in the normal LLM path. ClockRunner thresholds and Fountain reanimation cadence therefore count different populations. Define the intended meaning of “fire”; do not change cadence until that contract is explicit.

### G-82 — Folded into G-73: dormancy scan coverage and ownership

The current scanner selects the first 50 beliefs by creation time without a cursor. ClockRunner constructs a new scanner in its fast path, while DiversityLoop has a separate scanner. G-82 is not a separate defect: it is additional current-main evidence for G-73's existing scan-coverage/ownership/eligibility question. PR #102/#145 remain old-branch drafts and do not resolve final retired-state revalidation.

### G-83 — Metacognition re-emits unacknowledged groove alerts (OPEN)

The Chat route calls `Metacognition.tick()`; its groove detector reads recent unacknowledged alerts and writes meta-cognition event rows without acknowledging the source alert. The stillness threshold counts event rows, so repeated Chat turns can count one alert multiple times. Define idempotency/acknowledgement and distinct-source evidence before changing reflective behaviour.

### G-84 — Shutdown does not quiesce all producers before Writer close (OPEN; legacy G-34)

`AppState.close()` calls scheduler shutdown and closes Writers but does not call `stop_dynamic()` or coordinate all other workers. `run.py` starts SpeechQueueConsumer, SignalLoop, DiversityLoop and EdgeGeneratorLoop; AppState ignores the first three during close and does not retain the EdgeGeneratorLoop. The decoder is signaled but not joined. Scheduler stop signals are not joined because adapter thread handles are not retained. Writer close enqueues a sentinel and joins; submit has no closed-state guard on the pre-PR-280 snapshot. The keepalive supervisor has a 15-second SIGKILL deadline. This is a conditional data-loss/hang risk, not an observed incident. A central lifecycle coordinator and global deadline are required.

**Step 1 proposed (PR #348, 28 November 2026):** `AppState.close()` stops and joins the dynamic layer through `stop_dynamic()` between the scheduler shutdown and the Writer close, bounded by 5 s inside the keepalive's 15 s SIGTERM window. The other worker families listed above remain unjoined; the coordinated global deadline is still open.

### G-85 — SignalToProblem direct Writer bypass and split commit (OPEN; legacy G-44, under G-61)

The boot-registered SignalToProblem worker's primary `signal_to_problem_tick()` still uses direct connections to beliefs and conversations, dynamically adds `actioned_at`, and commits the beliefs database before the conversations database. This bypasses the one-pen contract and has a cross-database failure window. The separate hourly prose-statistics rebuild was migrated to the shared beliefs Writer/Reader by PR #279; that does not alter the primary tick. Define recovery/idempotency before migrating the primary transaction; do not claim cross-database atomicity.

**Fix proposed (PR #347, 28 November 2026):** conversations-Writer transaction for the cap/debounce/dupe/insert decisions, then `actioned_at` marks through the beliefs Writer after that commit; re-deciding a signal is idempotent on the `Auto-opened from signal #<id> (type: ...)` stamp. A scratch check of main showed the old order loses the problem when the conversations commit fails, and a signal whose problem exists can open a second one. No cross-database atomicity is claimed; gates, thresholds and cap are unchanged.

### G-86 — SignalReaper preservation allowlist drift (OPEN; legacy G-43)

SignalReaper preserves obsolete signal types while omitting current `4_branch` and `advancements_drift` types from its allowlist. Because reaping only targets rows older than seven days and promotion looks back six hours, this does not establish loss of a currently eligible promotion. It does create a retention-contract mismatch and can retain obsolete unconsumed types indefinitely.

### G-87 — Moltbook dry-run is not offline (OPEN; legacy G-35 updated)

Current main sets `MOLTBOOK_DRY_RUN=1`, which suppresses non-GET requests only. GET ingestion remains live; local records can still be marked `posted`/`sent` after synthetic success, and eligible inbound DMs are processed with `needs_human=0`. Related-belief retrieval does not filter tier/paused/locked/retired state. No external calls or host credentials were inspected. Review external consent, human approval, belief eligibility and simulated-state labels before live mode.


### G-88 — Keepalive checkout path portability (CLOSED by PR #277)

PR #277 derives `SCRIPT_DIR` from the script location, updates Git/journal paths and adds a portability regression test. Exact-head run `46042032164`: 2,636 passed, 7 skipped, 45 subtests; baseline OK. The merged main tree matches the tested head. Current main's `MOLTBOOK_DRY_RUN=1` was preserved. Host systemd unit identity remains unknown.

### G-89 — RDO generated-cycle source-evidence contamination (CLOSED by PR #276)

PR #276 excludes ignored `rdo/.cycles` from both RDO source-search paths and adds regression tests. Exact-head run `46040900959`: 2,634 passed, 7 skipped, 45 subtests; baseline OK. Post-merge main run `46041833321` also passed 2,634. RDO-generated plans can no longer become their own source anchors through these grep paths.

### G-90 — Social silence is not yet represented as a contextual social act (capability gap)

**Sources:** `theory_x/SOCIAL_PRESENCE_PROTOCOL.md`; `theory_x/stage_social/social_presence.py`; `theory_x/conversation_memory.py`; `theory_x/stage9_metacognition/metacognition.py`; `theory_x/stage6_fountain/generator.py`.

The Social Presence Protocol and isolated module define response-count and average-response-latency metrics, but the module is disabled in current boot (see G-91). ConversationMemory retains a bounded turn history. The two implemented “stillness” mechanisms are different: Fountain detects repeated retrieval overlap and eventually force-fires after a stillness streak; Metacognition writes a time-limited `stillness_log` entry after a groove-event threshold. These are internal generation/pacing signals, not a model of social silence. Fountain also contains natural-language self-reflection about silence, but the reviewed paths do not turn that into a structured social-silence state or classifier.

No reviewed current-main path distinguishes deliberate social silence from technical failure, or interprets silence in relation to duration, relationship, conversational dynamics, emotional circumstances and likely human interpretation. The system has adjacent context signals, but response latency alone is not an interpretation of silence.

This is a capability gap against the founder's stated social-silence design principle, not a claim that a frozen S-01–S-25 requirement is violated. Do not equate retrieval stillness or groove suppression with social silence. A future design should distinguish listening, companionship, respect, familiarity, reflection, restraint, rejection, avoidance and abandonment, while also detecting technical failure and expected-response context.

### G-91 — SocialPresence protocol claims autonomous boot, but current boot disables it (OPEN)

**Sources:** `run.py`; `theory_x/SOCIAL_PRESENCE_PROTOCOL.md`; `theory_x/stage_social/social_presence.py`; `gui/server.py`; `theory_x/stage9_metacognition/metacognition.py`; `tests/test_social_presence.py`.

The protocol says SocialPresence is registered in `run.py`, starts a daemon loop and snapshots every 300 seconds. Current `run.py` explicitly records its removal, sets `_social_presence = None`, and assigns `metacognition._sp = None`. The GUI's `current_summary()` injection and Metacognition's `_sp` consumers are conditional, so they are inactive under this boot path.

The removal comment says the module had no GUI/chat consumers, but current main now contains guarded consumer call sites in `gui/server.py` and Metacognition. The comment's consumer rationale is therefore stale even though the module remains disabled. The isolated SocialPresence unit tests do not establish boot integration or live operation.

**Disposition:** treat SocialPresence metrics and its autonomous loop as disabled on current main. Decide whether to restore it with meaningful consumers, or explicitly mark the protocol deferred/archived. Do not re-enable it merely to make the protocol text true; if restored, add boot-wiring, consumer and shutdown tests.

### RDO capability boundary (not a defect ID)

Current objective intake requires externally supplied seed obligations and reconciliation signatures. The deterministic extrapolator expands a bounded rule catalogue (default depth 4); it does not independently compile arbitrary raw intent into those initial seeds. RDO remains an external advisory tool, not NEX runtime. The founder-supplied v1.4 text was provided in a prior conversation, but its raw bytes are not available in the current repository/Library for direct comparison; v1.3 §16 remains the verified staged sequence, while v1.4 precedence is unresolved. See the system research report.


### Post-snapshot persistence update — PR #279 (27 November 2026)

PR #279 merged as `8d2121d121931d37afcb1c3d23d27e7ccc9145d1` after exact-head CI run `46044361663` passed 2,638 tests, 7 skipped, 45 subtests, baseline OK. The scheduled SignalToProblem loop now invokes `prose_stats.build()` with the shared beliefs Writer/Reader; the builder performs its upserts in one Writer transaction. The new tests compare its output with the direct builder and verify that the scheduled loop does not call `build_direct()`.

This resolves only the auxiliary prose-statistics direct-write path. The primary `signal_to_problem_tick()` direct writes to beliefs and conversations, runtime `actioned_at` schema alteration, and split commit boundary remain open under G-85/G-61. No cross-database atomicity is claimed. Post-merge main run `46045384807` also passed 2,638 tests, 7 skipped, 45 subtests, baseline OK. The mind-map check reported 30 nodes, 0 unverified, 14 dark, 2 blocked, two missing doctrine references and the overdue P13 marker.


### G-91 — Objective intake context is preserved but not enforced by planning (OPEN / RDO capability gap)

The v1 intake validates and stores `intent`, `owner`, `scope`, `constraints`, `exclusions`, and `acceptance_criteria` in its append-only revision ledger. However, `submit_objective()` passes only `original_text`, top-level `assumptions`, supplied seed obligations, relationships, reconciliation signatures and max depth into `run_cycle()`. The cycle's `objective_input` metadata contains identity/revision/digest/repository SHA, not the contextual fields. The planner does not translate constraints/exclusions into obligations or check proposed work packages against them; acceptance criteria are not used as a completion-verification contract. Existing tests validate input/revision integrity but do not prove contextual constraint enforcement.

This is an advisory capability/contract gap, not an execution incident: RDO does not apply work. The full input remains auditable, but the plan may not be constrained by all fields the caller supplied. Next design a typed translation into traceable obligations/anti-requirements and a separate acceptance-verification record. Until then, describe these fields as preserved context, not enforced constraints. Use v1.4 as the current working specification and preserve v1.3 as historical; change schema v1 only through a specific, traceable design increment.


### G-84 post-snapshot partial resolution — PR #280 (27 November 2026)

PR #280 merged as `f03a3d2e7b9c71801e44be73cf728c01cb791c9d`; exact-head run `46045754339` passed 2,640 tests, 7 skipped, 45 subtests, baseline OK. Writer now serializes submit/start/close admission, queues one shutdown sentinel after accepted requests, rejects late submissions synchronously, retains the worker reference and raises on timeout, and permits explicit restart after clean shutdown.

This closes the Writer-level late-submit/forgotten-worker race. G-84 remains OPEN for the application-level shutdown sequence: AppState still does not stop/join all producer loops, the EdgeGeneratorLoop is not retained in AppState, scheduler adapter threads are not joined, and the global shutdown deadline is not coordinated with the supervisor's 15-second SIGKILL window. Post-merge main CI is in progress.


### RDO v1.4 implementation audit reference

The current OFT module is partial. The Interface Tension Profile, explicit q/tau performance margins, headroom/operating envelopes, Pareto/net-value assessment, hysteresis/marginal-value stopping and several v1.4 adversarial cases remain open. See `rdo/RDO_V1_4_IMPLEMENTATION_GAP_AUDIT_2026-11-27.md`.


### Post-census persistence implementation update — 28 November 2026

PR #347 merged as `8d6bc95d387687ed470713467d8779d09479e11d` after exact-head run `46089697232` passed 2,841 tests, 7 skipped and 45 subtests. The primary `signal_to_problem_tick()` path now uses the AppState conversations Writer for the problem transaction, a read-only beliefs Reader for lookup, and the beliefs Writer to mark signals only after the problem commit. Signal-derived problem descriptions provide an idempotency key, so a retry after the first commit does not create duplicates. No cross-database atomicity is claimed. G-85's identified primary direct-writer defect is closed; G-61 remains open for the scope question about non-substrate databases and the limits of the static census.

PR #348 merged as `321a156e162a6554e27ae329522f253e8f6fe676` after exact-head run `46091039346` passed 2,838 tests, 7 skipped and 45 subtests, baseline OK with no STALE mind-map warnings. `AppState.close()` now stops Stage-2 dynamic loops before closing Writers, with a five-second bounded wait. This is only G-84 step 1: Fountain, SelfPrediction/WorldPrediction, speech/other consumers, decoder and scheduler adapter threads are not all joined under a global deadline. G-84 remains OPEN.

The one-pen census of 112 sites is a pre-merge snapshot at `a6d08405`; rerun `python tools/one_pen_census.py` on current main before treating its count or classifications as current. The scan remains heuristic and does not prove reachability.


### G-93 — Stage-2 Bonsai/Membrane concurrent mutation lost updates (OPEN / Phase 0 characterization)

**Current source snapshot:** main at `30cc14221aa9c0acab8bbcc3012d5b72b32b79a6`. Relevant paths: `theory_x/stage2_dynamic/bonsai.py`, `theory_x/stage2_dynamic/membrane.py`, `theory_x/stage2_dynamic/__init__.py`, `theory_x/stage2_dynamic/pipeline.py`, and `tests/test_dynamic_concurrency_characterization.py`.

**Ownership path:** the Stage-2 sense-poll worker runs the A–F pipeline and mutates Bonsai through `attend()`; the accumulator worker calls Bonsai `decay_pass()` and Membrane `decay_accumulator()`/`flush_accumulator()`; the consolidation worker can call both `decay_pass()` and `prune_pass()`. These operations share in-memory objects without explicit synchronization in the inspected source.

**Reproduced defects:** merged PR #466, exact-head workflow `46229804041`, passed **3,078 tests, 7 skipped, 3 xfailed, 86 subtests**; sandbox probe and baseline checker passed. The three expected failures deliberately reproduce:
1. `prune_pass()` deletes a non-seed branch after a concurrent `attend()` returned that node and reset its prune counter;
2. `decay_accumulator()` replaces its list/total using a stale iteration view and drops an append that completed concurrently;
3. `flush_accumulator()` resets the accumulator/total after copying the old list and drops a concurrent append without returning it.

Main follow-up commit `52b93ddddf3e06e7701d291442f4e1992c07a862` adds the fourth deterministic probe to the existing `tests/test_dynamic_concurrency_characterization.py`: `decay_pass()` pauses at the focus assignment after reading the old value, a concurrent `attend()` completes, and the stale decay write overwrites the increment. The commit message records **3,078 passed, 7 skipped, 4 xfailed, 86 subtests**, sandbox and baseline passed. GitHub currently exposes no workflow run attached directly to this commit.

The equivalent standalone probe in draft PR #467 passed exact-head workflow `46230370327`: **3,078 passed, 7 skipped, 4 xfailed, 86 subtests**; sandbox, baseline and mind-map checks passed. PR #467 was closed as superseded because the integrated equivalent test is already on main. No runtime method, lock, feature flag, database, service or host state changed. The four xfails are active defect detectors, not accepted behaviour.

**Adjacent unresolved questions:** the E-to-F interval can allow pruning after `step_E()` reads a node but before `step_F()` calls `attend()`; `step_F()` currently ignores the `None` return and still adds to Membrane/logs an F event. No deterministic reproduction or agreed event semantic (attempted vs successful attendance) is recorded. `DynamicState.status()` combines Bonsai snapshot fields with independently read Membrane/worker fields; readiness and Fountain prompt framing also make separate status calls. Whether consumers require a coherent transaction-like snapshot remains unresolved.

**Disposition:** OPEN. Preserve the three xfail probes. Continue source/consumer/ownership and contract study before proposing locks, immutable snapshots or worker serialization. Do not change runtime synchronization before Gate 0/governance review. A lock is not justified merely by the absence of one.

**Boundaries:** Phase 0 characterization only. No frozen S-01–S-25/M1.8, Master Roadmap, Gate 0, cognitive/action-authority separation or host state changed.


### G-94 — Mind-map source-kind legend omits supported `inferred` kind (CLOSED / corrected by PR #470)

**Source snapshot:** main at `30cc14221aa9c0acab8bbcc3012d5b72b32b79a6`. `mind_map/MIND_MAP.yaml` `meta.policy.source` says the source kind must be `file | absent | composite`. The validator in `mind_map/mind_map.py` defines `SOURCE_KINDS = ("file", "absent", "composite", "inferred")` and accepts `inferred`; current nodes `p7_valence` and `p12_selfreport` use that kind. The mismatch is in the descriptive policy prose, not the validator or runtime.

**Resolution:** PR #470 merged as `fa9cf508b21c48824fbf585ec9c77606caf2b743`. The metadata legend now includes `inferred`, and `tests/test_mind_map_policy.py` asserts that every validator source kind appears in the legend. Exact-head workflow `46230924363` passed 3,079 tests, 7 skipped, 4 xfailed, 86 subtests; baseline passed. The map remains descriptive only.


### G-95 — Stage-2 Membrane flush feedback contract not present in current worker (OPEN / contract unknown; not a verified defect)

**Source snapshot:** main at `30cc14221aa9c0acab8bbcc3012d5b72b32b79a6`. `theory_x/stage2_dynamic/membrane.py` module docstring claims flush synthesises pattern-sensations and feeds them back through the A–F pipeline. In the current `theory_x/stage2_dynamic/__init__.py::_accumulator_loop`, the returned `flushed` entries are used only for an INFO log containing `len(flushed)`; the list is then discarded. The Stage-2 README describes patterns of engagement but does not specify the feedback mechanism. The inspected GUI, Fountain generator and crystallizer have no Stage-2 accumulator consumer.

Related nuance now source-traced: `pipeline.py::step_F` ignores the return from `tree.attend()`, then appends to the Stage-2 Membrane, logs an F event and increments the count. Stage 3 `PipelineHooks` consumes the F event using sensation-source and branch-ID tokens for belief corroboration at magnitude/overlap thresholds; it does not check attendance success. F therefore means processed sensory event, not successful Bonsai mutation. Stage 4 Membrane is a separate object; its SelfModel and QueryRouter read DynamicState.status().

**Disposition:** OPEN / intended contract UNKNOWN. This may be a stale/aspirational module docstring or a missing feedback wire. It is not yet a verified defect because the controlling specification and expected feedback semantics have not been located. Stage 3's F-event hook is a separate immediate consumer and does not consume flushed accumulator batches; Stage 4 Membrane is a different object. Do not implement feedback, silently rewrite the docstring, add a second event store, or change F-step semantics until the contract and consumers are traced. Phase 0 only; no runtime code changed.


### G-95 continuation — remediation options recorded, no fix selected

`research/NEX_STAGE2_CONCURRENCY_REMEDIATION_STUDY_2026-11-29.md` compares per-object locks, single-owner command queue, optimistic versioning and immutable reader snapshots. It defines the four reproduced lost-update invariants and leaves snapshot consistency, F-step success semantics and Membrane flush feedback as UNKNOWN. No runtime change or remediation selection is authorized.


### G-96 — MIND_MAP doctrine references not located; p13_finitude unblock marker past due (OPEN / authority gap)

**Source snapshot:** main at `30cc14221aa9c0acab8bbcc3012d5b72b32b79a6`. The CI map check in workflow `46230924363` warns that `meta.doctrine` cites `VIRTUE_SLATE.md` and `mental_factors_inventory_alobha_spec.txt`, neither present in the current repository tree. A Library title-only search for both exact names returned no results. Preserve status as **NOT LOCATED / UNKNOWN**; this does not prove the files do not exist in another archive or source. Do not reconstruct them.

The same check warns that `p13_finitude` carries `UNBLOCK 2026-11-21 PAST DUE`. Its map note explicitly says this is not authorization to rearm; the launch line removal and live process state are separate facts. The Tibetan mind map is descriptive only. No feature flag, process, service or host state changed.


### G-97 — SelfMindView attention history omits theme field required by Metacognition (OPEN / source-confirmed projection mismatch)

**Source snapshot:** main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Relevant paths: `run.py`, `gui/server.py`, `theory_x/stage_tom/self_mind_view.py`, `theory_x/stage9_metacognition/metacognition.py`, `tests/test_self_mind_view.py`, and `tests/test_metacognition.py`.

The SelfMindView snapshot writer stores `current_themes_json` in `self_mind_snapshots`. Metacognition's attention-groove detector reads that key from `aspect_history("attention")`, but the real SelfMindView attention projection selects only `taken_at`, `recent_belief_count_5m`, `recent_gate_count_5m` and `current_drive_theme`. It omits `current_themes_json`. The consumer uses `row.get("current_themes_json") or "[]"`, so the mismatch is silent: each row becomes an empty theme set and the recurring-theme overlap threshold cannot be reached through the real reader, even when the stored snapshots contain repeated themes. The detector requires at least four rows in its one-hour window.

This is specifically a **historical attention-trend** failure, not absence of all attention context. The chat route separately calls `SelfMindView.current_summary()`, which computes a concise live database projection and can include recent processing themes. The same SelfMindView object is also assigned to Metacognition for historical snapshot analysis. The uncertainty projection includes `open_problem_count`, which its consumer reads correctly.

The existing history tests cover beliefs and uncertainty but not the attention field contract. Draft test-only PR #488 adds an integrated fixture: four real temporary snapshots with repeated themes, the real reader's omission, and a controlled history provider showing that the detector condition is reachable when the expected field is supplied. Its first exact-head workflow `46273829269` passed **3,080 passed, 7 skipped, 5 xfailed, 86 subtests**. Latest head `5d545085603f6607a5e2b33bce25803ca683e879`, workflow `46274342458`, also passed **3,080 passed, 7 skipped, 5 xfailed, 86 subtests**; sandbox and baseline passed. The latest test head remains draft and unmerged.

**Disposition:** OPEN / source-confirmed projection-contract mismatch; no runtime correction selected. The future contract must decide whether the attention projection should expose `current_themes_json` or the detector should consume fields the projection intentionally exposes. Do not change cadence, schema, threshold, event store, host state, flags or cognitive/action authority in Phase 0. Mind Aspects remain interpretive; the Tibetan Mind Map remains descriptive only.


**Consumer-contract cross-check (29 Nov 2026):** A bounded audit of the other Phase-40 aspect_history consumer found that uncertainty-stagnation reads open_problem_count, which the uncertainty projection does select. This confirms the known mismatch is specific to the attention projection/consumer pair in the inspected detector, not a general failure of every SelfMindView history aspect. The reader docstring says numerical metrics, while the attention consumer expects current_themes_json; whether the reader or consumer owns the intended interface remains UNKNOWN. See research/NEX_SELFMINDVIEW_ASPECT_HISTORY_CONSUMER_CONTRACT_AUDIT_2026-11-29.md. No remediation selected; Phase 0 / Gate 0 only.


**Document/test provenance (29 Nov 2026):** THEORY_OF_SELF_PROTOCOL.md describes aspect_history() as numerical metrics, while its schema includes current_themes_json and its future-work section mentions attention narrowing; it does not settle the field-level contract and is not Founder Sign-Off/Frozen V2.1 authority. Existing SelfMindView tests omit attention history; the Metacognition attention-groove test uses a MagicMock with hand-built current_themes_json rows, bypassing the actual SQL projection. PR #488 adds real-reader characterization. This explains the integration seam where the defect escaped; it does not select whether reader or consumer should change. See manual Supplement 46 and the updated research audit. No runtime remediation; Phase 0 / Gate 0 only.


**Historical provenance (29 Nov 2026):** SelfMindView's implementation commit 7418358c2a184cc8528e51e70305c8db3b35d81d predates the Phase-40 consumer. The later Phase-40 commit fc8a8b2fe457ef6d17c8eb390a9c27fc5a767e89 introduced attention_groove's current_themes_json read and added a MagicMock-based test with fabricated attention rows; the real SQL projection was not exercised. The older protocol predates both and does not define the field-level contract. This explains the seam and test escape, but does not determine which side should be changed. See manual Supplement 47 and the updated research audit. G-97 remains open; no runtime fix selected.


**Chat-route reachability (29 Nov 2026):** run.py assigns SelfMindView to Metacognition; gui/server.py calls Metacognition.tick() in the chat route; tick invokes _detect_drift(), which calls the attention history projection. current_summary() is appended separately later in the route and does not repair the historical read. The path is source-reachable from an initialized chat request. Live host activation, row availability, event frequency and model effect remain UNKNOWN. See manual Supplement 48 and the updated research audit. No runtime change.


### Unclassified Phase-40 cadence question — 29 Nov 2026

Metacognition.tick() is called from the chat route; each tick invokes _detect_drift(), and Phase-40 findings are inserted by _write_event() without an evident per-event deduplication/cooldown. PR #489 test-only head ab01cf6efce874159852b08ae400dc2bc93eab57 characterizes unchanged qualifying uncertainty history across two real ticks; workflow 46276903485 is queued. Intended event semantics (per tick, transition-only, or cooldown reminder) remain UNKNOWN. No defect ID assigned; no runtime remediation. Phase 0 / Gate 0 only.


### Unclassified ToolCaller selection-precedence question — 29 Nov 2026

**Behaviour (EXP, real `ToolCaller`):** `ToolCaller.should_use_tool()` returns `None` when a math keyword (`evaluate`, `result of`, `math`) matches but no arithmetic expression is extractable. The URL branch is never reached, so `Evaluate this article: <url>` selects no tool.

**Status:** characterization only. The intended precedence contract is UNKNOWN. No change is proposed. See INDEX §140.


### Unclassified commitment release semantics — 29 Nov 2026

**Behaviour (EXP, real `scan()`/`reconcile()`):**
- `_RELEASE` includes bare "I won't" / "I will not".
- Release matching reuses the topic-overlap rule (≥ `min(2, |topic|)`), implemented separately from `evidence()`.
- Consequences:
  - an utterance can create and release its own commitment;
  - a rhetorical negation releases;
  - an admin operator's aside that repeats the topic releases operator-owed commitments.
- Releases count toward the `release_rate()` canary.
- A discharge verdict does not record its evidencing thought; a release does record its trigger.

**Status:** characterization only. The intended semantics are UNKNOWN and founder-owned. No change is proposed. See INDEX §142.


### Unclassified reconciler pass-wide failure on unregistered producers — 29 Nov 2026

**Behaviour (disposable-database experiment, real `reconcile()`):**
- `expectations.producer` is unconstrained, and `reconcile()` sends unknown producers to `_evidence_owned()`.
- One such due row makes the entire pass raise: `OperationalError` without the owned table, `TypeError` with it.
- Legitimate due commitments therefore stay open, and the caller's catch-and-log repeats the failure every tick.

**Status:** latent. No such row is written today. No change is proposed.

### Documentation discrepancy — expectations schema header (29 Nov 2026)

`substrate/init_db.py:684-689` says commitment and goal are rejected on insert, and that `breached`/`released` are unreachable. The trigger rejects only `goal`, and commitments have shipped.

### Evidence gap — tool failure classification (29 Nov 2026)

A failed tool leaves `messages.tool_used = NULL`, the same as no tool, and trace `error_type` is `"str"` for every failure kind. Characterization only.


### Evidence gap — causal-trace properties relevant to any operation record (29 Nov 2026)

**Properties (disposable experiment, real `influence_trace.TraceContext`):**
- `record()` accepts unvalidated `parent_ids`;
- a second context on the same `trace_id` restarts `sequence`;
- `_safe_metadata()` digests strings but writes numbers verbatim;
- a disabled context or rejected sink drops events silently.

**Status:** characterization only. These are not defects for an observability overlay. They matter only if the trace were made an authoritative operation record. No change is proposed.


### Evidence gap — verified execution is not verified communication (30 Nov 2026)

**Behaviour (disposable route experiment: real `/api/chat`, ToolCaller, ToolRegistry and TraceContext; deterministic model; INDEX §174):**
- With the arithmetic result confirmed against a fixture expectation, the route returns whatever final text the model produced. No production step compares that text with the result.
- An **empty model reply** after a confirmed operation is returned as `''` with HTTP 200 and stored as an empty NEX row. The fallback sentence is used only when `speak()` raises.
- `ToolResult.output` is an untyped string, so equivalent values in other formats (`555.0`) compare unequal, and no contract defines equivalence.
- `_safe_metadata()` writes numbers verbatim unless they sit under a `_TEXT_KEYS` key. This refines the causal-trace properties entry above.

**Status:** characterization only. The intended contracts for reply fidelity, empty replies and result typing are UNKNOWN. No change is proposed.


### Independent typed-result experiment and v2 runner qualification (30 Nov 2026; INDEX §179)

The execution/communication evidence gap remains open. A separate research-only exact-decimal and whole-sentence fixture passes 54 helper cases, 12 in-memory falsifiers and 12 real-route cases. It recognizes equivalent signed/decimal/scientific forms, preserves a near-equal value beyond 28-digit normalization precision, avoids operand deletion, and abstains outside its declared grammar. Typing/units/verification are fixture supplied; no production result type, answer-verification contract or runtime remedy is selected. See research/NEX_TYPED_NUMERIC_COMMUNICATION_CONTRACT_2026-11-30.md and manual Supplement 102.

C v2 independently passes 20 baseline cases and reports 15 mutation kills. Actual JUnit records support assertion failures for 14 mutations and 19 tests; MP3a is a TypeError-only failure and MP3b is mixed. Synthetic controls show call-phase exceptions may be counted killed and an all-skipped baseline may proceed. This qualifies the research instrument, not a new production defect classification. Original C sources and the independent assessment remain preserved.

Result-to-operation association remains a separate evidence question: distinct operations can share the same numeric output. The next bounded experiment varies post-hoc evidence pairing while leaving runtime execution and trace ancestry unchanged. Gate 0/Phase 0 and all frozen authority constraints remain unchanged.


### Equal-value operation-binding control (30 Nov 2026; INDEX §180)

The operation-association question now has a bounded observation: two real, isolated calculations both yield 555; six deliberately constructed post-hoc execution/capture pairings all receive confirmed/consistent from C v2's unchanged helpers. Exact-ID ancestry and independently established fixture capture ownership distinguish two own pairings from four mismatches. A value-only identity falsifier produces four assertion failures/two passes, with no execution errors. See research/NEX_EQUAL_VALUE_OPERATION_BINDING_2026-11-30.md and manual Supplement 103.

Both actual numeric replies remain correct; original runtime streams are unchanged. This is a research-instrument association limit, not a new production misattribution defect. Fixture ownership fields do not establish a production receipt contract. Selected/rejected retry composition is the next evidence review; existing concurrency/history findings retain their separate scope. Gate 0 remains pending.


### Correct delivery with assistant-write failure and next-turn history (30 Nov 2026; INDEX §181)

A paired exact-#505 fixture now follows a correct real-tool reply across a targeted assistant INSERT failure before Writer delegation. Both routes return HTTP 200 and the correct 555 reply; only the control commits the assistant row. Generic output status produced remains distinct from assistant_store_status committed/failed, assistant-row identity and the committed writer edge. C's actual memory-enabled model-request history contains question+answer versus question-only; C's writes remain real/committed. Two cases, four routes and two real tools pass with independent reproduction.

See research/NEX_CHAT_REPLY_STORAGE_HISTORY_2026-11-30.md and manual Supplement 104. This is a bounded pre-delegation fixture exception, not an actual SQLite/disk/ambiguous-commit fault or a measured model effect. The intended successful-delivery/failed-persistence contract remains unresolved; no production fix or policy is selected. Next source consumer is conversation reload/history. Gate 0 unchanged.


### Recent-message GET/source consumer (30 Nov 2026; INDEX §182)

Three controls now follow real committed rows through GET /api/chat/recent into unchanged polling/append source under a minimal Node model. Ordinary successful storage, ordinary failed assistant storage and a seeded internal row give actual GET counts 2/1/1 and modeled append counts 0/0/1. The successful ordinary control limits causal attribution to the failed write. Fresh server GET HTML has an empty chat-log, but native reload/session restoration/full-app behavior remains unverified. Actual body hashes, matching clock/cursor values, the internal positive append and unexpected-operation checks are retained; independent/root JSON receipts are identical.

See research/NEX_CHAT_RECENT_SOURCE_CONSUMER_2026-11-30.md and manual Supplement 105. The next two-poll same-second late-arrival versus T+1 control is a source-supported hypothesis, not a measured omission. Equal-timestamp rows already in one returned batch are not excluded by the append condition. Newest-50 completeness is separate. No new production defect classification, replay guarantee or cursor remedy is selected. Gate 0 unchanged.


### Late-arrival cursor model (30 Nov 2026; INDEX §183)

research/NEX_CHAT_LATE_ARRIVAL_EXTRACTED_SOURCE_MODEL_2026-11-30.md: extracted handler SQL and unchanged frontend excerpts reproduced the late-equal versus T+1 and preexisting equal-timestamp controls with temporary SQLite and adapters. This is additional source-model evidence, not a verified production defect or actual Flask/canonical-storage reproduction. Do not promote the backlog classification; full two-poll experiment remains pending, producer/alternate readers unresolved. No cursor or recovery policy selected.


### Actual two-poll late-arrival characterization (30 Nov 2026; INDEX §184)

The actual Flask/canonical-storage task left open by §183 is now executed. Three controls/six GETs show a late internal row at the first poll's timestamp T remaining stored but absent from poll 2, while T+1 is returned/appended and an equal-T row present before poll 1 appends then. Same-batch cumulative appends 1/1 mean one initial append and no new second append. Real Writer return/Reader confirmation, actual source-generated URLs, raw body hashes and one persistent VM are checked; independent/root JSON matches exactly. See research/NEX_CHAT_CURSOR_LATE_ARRIVAL_2026-11-30.md and Supplement 107.

This closes that bounded characterization, not the intended delivery-completeness contract. No permanent-loss, all-tie-order, native-browser or live-frequency claim. The extracted-source model and earlier artifacts are unchanged. The next separate evidence question is the newest-50 global window, with 49 versus 50 newer ordinary rows and distinct timestamps; still unexecuted here. No new production defect number or remedy is assigned; Gate 0 remains pending.

### V3 research-runner qualifications (30 Nov 2026; INDEX §185)

A separate runner now rejects skipped/incomplete baselines and classifies actual exception objects/phases while preserving original C v1/v2 and the 15-entry inventory. The original baseline passes 20 tests; the matrix gives 13 clean kills / 1 mixed / 1 error, exit 1; 43 AssertionErrors and 2 TypeErrors, 14 mutations with assertions across 19 tests. The separate qualification exits 0 for 15 process, five report and four CLI controls, independently reproduced. Output integrity now includes pre-execution destination refusal. See research/NEX_REPLY_COMMUNICATION_V3_RUNNER_2026-11-30.md and Supplement 108. This is an instrument correction, not a production answer-verification contract or runtime change.


### Initialization-sensitive recent-message eligibility (30 Nov 2026; INDEX §186)

research/NEX_CHAT_INITIAL_WINDOW_SOURCE_MODEL_2026-11-30.md: virtual-clock unchanged-JS/extracted-SQL model, two locally repeated cases; five stored rows, no initial request before registered interval dispatch, initial cutoff T versus T+15 produces 3 versus 2 first appends and zero new second appends. Actual application initial-window behavior and native browser remain unverified; no new defect classification, complete-delivery contract or remedy selected. Newest-50 actual fixture remains Work-owned and separate. Gate 0 pending.


### Actual newest-50 query window (30 Nov 2026; INDEX §187)

A committed internal T+1 row is included with 49 newer ordinary rows and omitted with 50, despite remaining Reader-visible. Five observations/four canonical DB fixtures/ten actual GETs exercise the two baselines, exact-query LIMIT-51 falsifier and restored same-DB overflow. The first response advances the source cursor; all second responses are empty. Fit and falsifier-overflow cumulative appends are 1/1; baseline/restored overflow are 0/0. Independent/root full receipts match byte-for-byte, with actual URLs/body hashes, completed callbacks, cleanup/restoration and output-destination guards.

See research/NEX_CHAT_RECENT_QUERY_WINDOW_2026-11-30.md and Supplement 110. This closes a bounded characterization; it does not declare permanent loss, complete-delivery policy, required repair, native-browser evidence or a new production defect number. Other diagnostic/memory readers can inspect the stored rows, but no alternate automatic chat-log replay was located. The separate initialization model remains preserved, with an independent semantic replay; actual application initial-window verification remains distinct. The next assigned overlap experiment is in progress. Gate 0 unchanged.


### Overlapping recent-message callbacks (30 Nov 2026; INDEX §188)

Three actual-GET/source-model schedules now distinguish serialized delivery from overlapping callbacks for one canonical stored internal row. Serialized requests T/T+1 return [1]/[] and append once; overlapping requests T/T both return [1], and either completion order appends twice. Exactly one DB message remains. Six real Flask GETs execute sequentially with responses buffered to control frontend overlap; this does not establish server concurrency or native browser latency.

The full report and independent/root receipts are at research/NEX_CHAT_POLL_OVERLAP_2026-11-30.md and adjacent exp_chat_poll_overlap artifacts. Exact source-generated URLs, raw hashes, separate body-consumption events, callback/element ownership, output refusals and clean-resource/source checks pass. This closes the bounded characterization without choosing deduplication, scheduling or delivery policy or a new defect number. Earlier artifacts remain unchanged. Next is one precise recent-query failure and restoration using the existing five-row initialization control, with zero source JSON consumption on the failed response. It is queued, not executed; Gate 0 remains pending.


## §189 — Post-cursor display-failure source model (30 November 2026)

See `research/NEX_CHAT_POST_CURSOR_DISPLAY_FAILURE_SOURCE_MODEL_2026-11-30.md`, script and complete receipt under research/experiments. Separate from Work's active actual recent-query failure/restoration. With a modeled successful 200/JSON response [2,1] at T+2/T+1, unchanged frontend advances cursor to T+2 before append. Normal first appends [2,1]; an injected before-appendChild throw leaves []; a scrollTop throw after insertion leaves [2]. Both throws abort remaining batch. A new row 3 at T+3 is returned/appended on second callback; old IDs are not replayed in that observation. Final arrays [2,1,3], [3], [2,3]; all fixture rows retained. Exact source ranges match app.js blob d31f136b582b4166c77a66456aedf9b132f7096f. Two full JavaScript model executions agree; 12 callbacks total, zero actual HTTP/SQL, no native browser, no independent review. Synthetic fetch/row/element adapters and manual dispatch, not canonical storage or actual GET. Standalone wrapper authored but not separately executed. Actual application post-cursor display-failure fixture remains open; Work's query failure remains distinct. No policy, remedy or new defect classification selected. Gate 0 pending.

Parent 0bed696e9d35ac165f1829f650eef9d1a8a5fe91: re-read CI job 141788277991, workflow 46401330940, actual checkout bcadc91477bfb7b05fcd7f36ccb4372890036eaa into a5648e35ba71a949259a50a898845f66ec834431, 3,079 passed / 7 skipped / 5 xfailed / 86 subtests in 172.91 s; mind-map 30/0/12/2, retained missing doctrine warnings. New publication CI separate. Preserve previous artifacts and active Work ownership.


### Recent-query failure/restoration and diagnostic transport (30 Nov 2026; INDEX §190)

The assigned canonical-storage/Flask experiment is complete. One exact first-query exception returns 500, leaves source cursor T and consumes no source JSON; restored Reader on the same database returns IDs 5/4/3 on the next manually dispatched callback. Successful control returns those first and none second. All five messages remain stored. Four source polls and two separate observer diagnostic GETs execute, with the failure's actual event confirmed in the real ring, contained disk log and diagnostic response.

See research/NEX_CHAT_QUERY_FAILURE_RESTORATION_2026-11-30.md and Supplement 113. Independent/root reproduction, exact volatile-field review, output refusals and full runtime filesystem checks pass. This closes a bounded restoration observation, not a live-outage/automatic-retry/native-GUI/complete-delivery contract. No new production-defect number, behavior change or repair is selected. The separate §189 display-failure wrapper is now root-replayed with byte-identical output; its actual-route upgrade remains open. Gate 0 unchanged.


### MetaAwareness payload-to-preview boundary (30 Nov 2026; INDEX §191)

Two actual producer payloads have error_channel_length 0 then 1 after a separately recorded fixture ERROR, while both exact extracted previews remain beliefs:? pipeline:?. A labelled synthetic beliefs/pipeline_runs positive control changes the preview. The normal producer emits neither field consumed by that special preview branch. Independent/root reproduction and complete raw review pass; all runtime contents remain unchanged. See research/NEX_META_AWARENESS_PREVIEW_2026-11-30.md and Supplement 114.

This closes a component/source observation, not scheduler, Sense-event persistence, HTTP or native display verification. The full stored payload remains available in the API's source-defined response; the inspected Sense-row source exposes only its preview with timestamp/badge/stream, not a raw-payload detail. The recent-ring length is not a total historical failure count. No approved display contract, production-defect number or remedy is selected. Next remains actual canonical-storage/Flask post-cursor display failure; earlier source-model evidence is preserved. Gate 0 unchanged.

### Captured-body second-insertion replay (30 Nov 2026; INDEX §192)

A distinct offline replay uses the two captured successful §190 bodies [5,4,3] and [] rather than new HTTP or synthetic SQL. Exact #505 frontend excerpts; virtual T+60 initialization, T+75/T+90 manual callbacks. Normal final elements [5,4,3]; modeled second appendChild throw [5]; modeled second scrollTop throw [5,4]. Row 5 completes insertion and scroll before either fault on row 4; row 3 is not attempted in fault cases. All six callbacks per execution complete with one JSON consumption each, cursor T+74, zero new appends on the second callback. Two executions match in full. Historical DB rows are input evidence, not new Reader confirmation. Separate same-assistant receipt checker rejects seven altered receipts; local body-hash check matches the recorded bodies. No independent runtime/reviewer, fresh GET/DB operation or native browser. Actual queued §189 three-control canonical-storage/Flask upgrade remains open because the supplied workspace/venv locators are absent, Flask import fails and fresh network Git access fails.

See research/NEX_CHAT_CAPTURED_BODY_SECOND_INSERTION_REPLAY_2026-11-30.md. This is additional source-model evidence, not a new production defect number, current storage observation, delivery policy or remedy. No new application/host verification; actual §189 upgrade remains open.


### Actual post-cursor display faults and later replay evidence (30 Nov 2026; INDEX §193)

The queued actual-storage/Flask experiment is complete with a disclosed role adaptation from synthetic assistant to schema-valid nex. All six actual GETs succeed and are consumed. With cursor T+2 already advanced, the two modeled first-element faults yield final inserted row associations [3] and [2,3], versus normal [2,1,3], after a genuine later row3 commit and second callback. All three stored rows remain, including after close. Author/root/independent complete receipts agree apart from twelve validated close timings; three output refusals and all-runtime filesystem checks pass. See research/NEX_CHAT_POST_CURSOR_DISPLAY_FAILURE_ACTUAL_2026-11-30.md and Supplement 116.

The separate §192 portable captured-body wrapper/checker is now independently executed with byte-identical output; this adds no fresh HTTP/storage evidence to that historical replay. Original artifacts stay unchanged. Empty contained error-state observations are not record-call counts or native visibility proof. No complete-delivery contract, permanent loss, native-browser occurrence, new production-defect number or remedy follows. The next core evidence gap is healthy-empty versus failed-read attribution through beliefs_query; a four-observation study is active and not yet a result in this entry. Gate 0 unchanged.


### Beliefs-query healthy-empty versus failed-read attribution (30 Nov 2026; INDEX §194; E-08 refinement)

Four actual chat observations establish a narrow result-state collapse: a genuinely empty eligible pool and one injected failure at the auxiliary initial Reader query return equal successful ToolResults and equal tool-derived model blocks. Matching data remain in the failure case, ordinary fallback/FocalSet retrieval succeeds, and a real retrieval ERROR is recorded. Raw storage/response attribution remains beliefs_query; the output trace retains its existing digest representation. Whole prompts/turns are not equal and no factual model answer is measured. Same-Reader/database restoration returns the matched positive result.

The actual shared Reader and two ordinary erosion consumers produce six usage writes across the three matched-data requests. All four POSTs return 200, with 12 retrieval calls and four actual model/tool calls under explicit fixture settings. Complete raw evidence, source pins, independent/root reproduction and bounded comparisons are saved at research/NEX_BELIEFS_QUERY_EMPTY_FAILURE_BOUNDARY_2026-11-30.md and its experiment artifacts; Supplement 117 records the method. No approved result.success contract was established by the located tests/source. This refines E-08 without assigning a new verified production-defect number, activation, prompt/schema change or repair. Gate 0 unchanged.


### Actual Interoception sample age at the INSIDE input (30 Nov 2026; INDEX §195; E-04 refinement)

Two actual producer polls/submissions and three actual INSIDE chat requests close the retained-sample evidence question. The same event supplies 76-belief/76-locked SelfModel text at fixture ages zero and 3,600 seconds despite a new snapshot assembly timestamp. A canonical paused Tier-7 insert and real repoll create a new sample and change that model-facing count to 77/76. All stored rows and complete raw payloads remain. The measured projection omits sample age; actual responsiveness is separately controlled. See research/NEX_INTEROCEPTION_SAMPLE_AGE_ACTUAL_2026-11-30.md and Supplement 118.

Author/root/independent reproduction and canonical closed-store review pass. Full comparisons account for path/trace/physical-clock/log/hash differences and the exact source-set SQL parameter order, leaving no stable difference. Scope remains the measured SelfModel contribution and fixture conditions: no live stale-data occurrence, general prompt invariance, model reliance, freshness policy or repair is selected. This adds producer/consumer evidence under E-04 without declaring a new production-defect number or changing Gate 0.


### Offline SelfModel formatter projection (30 Nov 2026; INDEX §196; E-04 evidence refinement)

research/NEX_SELFMODEL_FORMATTER_PROJECTION_REPLAY_2026-11-30.md executes the exact #505 formatter against three captured §195 snapshots and nine labelled synthetic field perturbations. Two 12-observation runs have identical complete receipts. Synthetic mixed meta/attention 0/1 and matched 1/1 with identical attention map to identical complete text; count/focus positive controls distinguish outputs. This is not evidence of a real mixed snapshot or thread race. The actual two-status canonical protocol is still open; no new defect identifier, atomicity requirement, selected repair, host observation or Gate 0 change.

## E-04 refinement — actual two-status SelfModel composition (30 November 2026; §197 / Supplement 120)

The source-reviewed two-status question now has actual author/root/independent executions on exact #505. One real Bonsai attendance between two original DynamicState.status returns yields a structured meta/attention count 0/1, with stable 0/0 and 1/1 controls. Each status has an internally consistent count and both thresholds match. The formatter omits meta-awareness; middle and final complete strings are identical. This establishes a controlled composite-state relationship, not a host race, frequency, lost update, contradictory model output or approved atomicity violation. No new defect ID or production repair is assigned.

The complete canonical stores stay unchanged, including 76 seed beliefs; actual inside retrieval gives 8→5→3 while an absent Interoception event separately gives graph default 0/0. The direct experiment does not execute HTTP/model, stage builders or background loops. Original clocks, complete raw evidence and scoped actual call counts remain. See the full report, source pins, independent comparison and output controls. §196's separate synthetic formatter replay now has an independent execution with only a Python-version receipt difference. Historical artifacts remain byte-identical. G-51's separate CounterfactualNode problem-selection characterization is the next assigned core question; its fairness/lifecycle policy remains unresolved. Gate 0 and frozen authority are unchanged.


### Parallel G-59 evidence addendum — state label and two cooldowns (30 November 2026)

[Report](research/NEX_PROBLEM_INJECTION_STATE_COOLDOWN_EXTRACTED_2026-11-30.md) and [complete reproducible archive](research/experiments/problem_injection_state_cooldown_2026_11_30.tar.gz). Two same-environment runs, six cases each, exact extracted selector/observe and generator prompt/writeback blocks with synthetic row, clock and classifier adapters. In each open/stuck/closed control, candidate 1 is selected and receives identical “still open” text. Duplicate stripped text from another source produces no modeled observation write; global floor advances to T, no selection at T+2399 and candidate 1 returns at T+2400. Novel text adds one tagged observation and candidate 2 is selected at the boundary; state unchanged. This adds a distinct result-state/consumer question under G-59/E-04, not actual canonical storage, generator execution, host occurrence, independent reproduction, or a policy/repair. Complete raw receipts match; actual application fixture remains open. G-51 ownership and its reserved section remain separate. Parent f1352fafa CI 46442776471/job141931985116, merge ea1d7cc4f7c506ab1fda6866aee1b662b98f125a into a5648e35ba71a949259a50a898845f66ec834431: 3079 passed/7 skipped/5 xfailed/86 subtests, 257.52s; no deselection, sandbox/baseline/map pass with existing warnings. No Gate 0 change.


## G-51 refinement — actual healthy-empty Counterfactual selection (30 November 2026; §198 / Supplement 121)

research/NEX_COUNTERFACTUAL_SELECTION_ACTUAL_2026-11-30.md closes the bounded two-open-row execution gap on exact #505. Actual author/root/independent runs select A/A/B across three original direct ticks. Both original opens generate successful tags and persist their actual SelfNarrative hooks. All actual TimeFetch queries succeed with a separately verified empty matching pool. Ticks leave complete problem/narrative rows unchanged. One explicit original touch(A) changes only A.last_touched_at and makes B next by the actual ascending query; strict real clock ordering is checked, not manufactured. Tick counters reach three while problems_processed remains zero.

Complete source-qualified observations, raw receipts, 567→514-leaf comparisons with validated volatility, canonical audits of all six closed stores, three output refusals and full unchanged-runtime inventories are saved. The failed first instrument cleanup and its exact source remain separately archived. The source/import inventories have 38/36 entries with 30 overlap, not a subset relationship. Writer lastrowid is not a changed-row count. Full report and Supplement 121 retain these qualifications.

This is evidence about the existing healthy-empty branch and its dependence on another timestamp writer. It does not establish behavior for nonempty/refinement/Gate branches, a live starvation rate, a host touch caller, a required fairness contract or an approved repair. The historical specification's locked-design header and amended-draft footer are both recorded; governing approval status remains unresolved. No new production-defect ID or selected touch/promotion remedy is assigned. The broader lifecycle and policy question remains open; Phase 0/Gate 0 and frozen authority are unchanged.


### Parallel G-80 extracted reanimation pending-consumer characterization (30 November 2026)

See [report](research/NEX_REANIMATION_PENDING_SOURCE_CONSUMER_2026-11-30.md) and [complete archive](research/experiments/reanimation_pending_source_consumer_2026_11_30.tar.gz). Five sequential cases, twice executed with byte-identical full receipts: healthy wake A → [1], []; exact post-pop lookup fault/restoration and later wake B → [], [], [2]; non-cadence → [], [1]; two wakes before consumption → [2], []; serialized wake/consume → [1], [2]. All synthetic original beliefs remain; A/B marks persist in the two-wake/failure cases. Full unchanged reanimate module and exact Fountain consumer excerpt execute real source SQL against synthetic in-memory SQLite schema/adapters and module-local virtual clock. Not actual canonical runtime, scheduler ordering, full generator, model or live host evidence. G-80 delivery contract and actual fixture remain open; no repair selected. Previous publication 6b4975ff CI 46447530182/job141948836544: merge ad9829c690427c030855247b8bd4ac0bd82c24a1, 3079 passed/7 skipped/5 xfailed/86 subtests, 256.56s, zero intentional deselections, baseline/map pass. Numbered Work sections and all previous evidence preserved.


## E-04 refinement — actual problem producer and parallel chat contexts (30 November 2026; §199 / Supplement 122)

research/NEX_PROBLEM_NARRATIVE_CHAT_ACTUAL_2026-11-30.md joins one original ProblemMemory.open and its actual narrative hook to both real consumers in three Flask/VoiceClient requests. Exact-title/prefix/restored-title patterns yield complete narrative sentence 1/0/1 while the original PM block remains 1/1/1. Both source rows remain unchanged; exact original narrative queries all succeed. This adds the shared actual producer/parallel-consumer integration to previously inspected hook/filter/positive-transport evidence. It does not establish global memory loss, model uptake or an approved relevance violation.

Ordinary retrieval also changes1/2/1, and FocalSet retains10rows per request with 34 real usage updates overall. Complete receipts preserve actual source order, clocks, cache/working-memory state and all store effects; full normalized equality is not claimed. Three accepted executions, complete raw review, canonical closed-store audits and destination refusals pass. The separate failed trace oracle and pre-run review miss remain archived, excluded from accepted case counts. No new production-defect identifier or selected remedy. Existing E-04 remains a broader evidence question; frozen authority and Gate 0 are unchanged.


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


## G-59 / E-04 refinement — actual closed-problem consumer divergence (30 November 2026; §200 / Supplement 123)

[Actual report](research/NEX_PROBLEM_CLOSE_FOUNTAIN_ACTUAL_2026-11-30.md) and [complete evidence](research/experiments/problem_close_fountain_actual_2026_11_30/) retain three independent canonical-store executions on #505. After one original close of the first actual Fountain winner, the same stored row remains selected and described by the complete original “still open” block; original resume returns its closed state and writes nothing. Observed selected IDs1/1/1, stored states open/closed/closed, full block1/1/1, normal matcher target1/0/0. Successful actual WorldBridge emptiness, original tags/narrative hooks/classifier and real dynamic prompt arguments are retained.

This establishes a bounded actual difference between the persisted transition and two consumers. It does not establish live prevalence, universal tie order, elapsed cooldown, full-fire writeback, stuck-state handling, desired policy or a repair. No new defect identifier is created, no earlier closed gap is reopened, and G-59/E-04 remain subject to their existing authority boundaries.

Complete random/physical-clock differences and real binding/activation/schema effects remain. Independent audit reconstructs all nine prompts and validates all121 logical tables per run. The full comparisons are explicitly unequal. Runtime/outside-path invariance is measured, while a late-imported connect alias lies outside the driver's restoration proof and is source-qualified. Twelve ancillary schema errors remain separate from healthy central APIs and three DEBUG records. No blanket no-errors, no-effects or universal restoration claim is made.

### Additive independent review status for G-80 / G-83 / G-76

Each parallel source model now has one unchanged independent replay and a complete comparison saved in its corresponding experiment directory. G-80 reproduces all five case records, corrects the unexecuted dormant scanner locator to pick_dormant and leaves full ordinary retrieval open. G-83 reproduces its full cases with only actual environment metadata differences. G-76 reproduces seven cases/nineteen operations, with28 precisely audited clock/alias differences per pair and zero others; its original broader comparator predicate is qualified additively. Original published reports/archives remain byte-identical. These reviews do not upgrade synthetic stores, truncated consumers or tapped diagnostics into full canonical application evidence. Policies and actual follow-through remain open; no fix or Gate0 advancement is selected.


## G-80 follow-through — actual complete-retrieval membership (30 November 2026)

The complete actual Fountain retrieval study observes that pending overwrite does not remove A from ordinary returned context in its two-belief cohort. Dedicated B appears in addition to ordinary B on the first call. This qualifies the scope of the prior extracted pending-consumer evidence without closing mark-before-delivery durability, crash recovery, failed post-pop lookup, naturally produced eligibility, scheduling population or model-delivery questions. No remedy is selected. See §201 / Supplement 124 and the preserved complete receipts.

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
