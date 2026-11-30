# NEX 5.0 — INDEX / DEVELOPMENT MANUAL

**Source snapshot:** main at b0b1171dce7757daa20ce1f417de2530b789b6cc (29 November 2026); source claims remain anchored to that snapshot unless a section names a later ref.
**Record extends through:** §201 (30 November 2026); the Claude handoff mirror is byte-for-byte identical to this INDEX.
**Current evidence checkpoint:** INDEX §201 / manual Supplement 124 remains the latest numbered checkpoint; Work's separate G-76 §202 / Supplement 125 is reserved. Parallel actual G55 and G73 are complete. The separate actual Warrant Recorder/Scorer study is now complete with three original runs, full independent review, recovery revalidation and sealed evidence: summary days stay 2 while raw-input-dependent sustain days change 2 → 0 → 2. G83's first preparation encountered canonical uniqueness before any detector/tick/guard; a distinct-sentence v2 fixture is now in separate execution/review, and healthy model-backed execution remains open. G95's extracted F-write/flush boundary is preserved and its canonical follow-through remains unexecuted. Parent 60725f7f CI failed the G73 research SQL-prefix assertion; the accompanying bounded research-only repair is separately verified. NEX remains incomplete; Phase 0 / Gate 0 pending. Parallel G60 exact-source cache/hook replay and distinct retained goal-drift observation follow-through are complete; canonical, scheduling and retention/wording questions remain open. Parent 704bb6cd exact CI passed 3079/7/5/86. The separate G60 goal-drift event-write refusal/cooldown source model is now complete; canonical full-tick and actual model-input evidence remain open. Parent 9d0a6c91 exact CI passed 3079/7/5/86 in 199.95s.
**Evidence date:** 30 November 2026  
**Purpose:** first-read guide for development, architecture review and operational investigation.

**Current lookup:** §§155–163 concurrency/reply fidelity; §170 WorldBridge; §§171–173 earlier CI/Fountain checkpoints; §§174–178 C/review/corrections; §§179–182 typed numeric checking, operation identity, storage/history and single-poll consumption; §§183–184 late arrival; §185 v3 qualification; §§186–188 initialization/newest-50/overlap; §189 display-failure model; §190 actual query restoration/diagnostics; §191 MetaAwareness preview; §192 captured-body replay; §193 actual display faults; §194 beliefs-query empty/failure result states; §195 actual retained Interoception sample age at the INSIDE model input. §196 offline SelfModel formatter projection; §197 actual two-status composition and independent formatter replay; §198 actual healthy-empty Counterfactual selection; §199 actual problem producer and parallel chat consumers; §200 actual closed-problem Fountain/normal-matcher divergence; §201 actual reanimation and complete ordinary retrieval. See manual Supplements 94–124, backlog E-04/E-08/G-51/G-59/G-80 and the latest PHASE0_HANDOFF checkpoint.

This is a living orientation document, not a governing specification, roadmap, runtime-state report or proof of cognitive capability. Source code and approved project documents take precedence. When this index conflicts with source, correct this index rather than bending source to fit it.

---

## 1. What NEX is

NEX 5.0 is an experimental, continuously executable cognitive architecture. It coordinates persistent state, sensing, dynamic formation, structured beliefs, attention, self-modelling, memory, metacognition, affect, language-model interaction and external interfaces.

The language model is one component, not the whole system. NEX's longer-term direction includes a reusable, locally operable cognitive layer for robotics. Robotics/cloud deployment, fleet intelligence and production-grade embodied autonomy remain development directions, not capabilities established by this repository snapshot.

NEX does **not** claim to have established consciousness or subjective experience. Implemented functional analogues and observed behaviour do not prove an experiencing subject. Keep claims proportional to evidence.

### Evidence vocabulary

Use these distinctions consistently:

- **Specified:** described in an approved specification or design.
- **Present:** source code or a testable component exists.
- **Boot-wired:** the normal boot path constructs or starts it.
- **Enabled:** its relevant runtime flag/configuration is active in the environment being examined.
- **Consumed:** its output reaches a downstream decision, prompt, retrieval surface, persistence path or user-facing effect.
- **Measured:** a controlled probe or runtime observation demonstrates the claimed effect.
- **Validated:** the effect survives an appropriate falsifier, baseline comparison and regression coverage.

These are not synonyms. A module can be present but dark; boot-wired but disabled by a flag; enabled but not consumed; or consumed without a demonstrated beneficial effect. A unit test of a module alone does not prove end-to-end runtime behaviour.

---

## 2. Authority and development governance

Do not infer project authority from repository convenience or from this index.

- Follow the current user-approved Master Roadmap and its phase gates. The known project position is **Phase 0 / Gate 0 pending founder review**; do not move into Phase 1 without the required explicit approval.
- The consolidated **S-01–S-25 specification/register is frozen**. Do not edit or reinterpret it as part of ordinary documentation maintenance.
- The separate user-authored **NEX v5.0 — DEVELOPMENT PROPOSAL V2.1** is not interchangeable with S-01–S-25. Its exact authoritative original/approval record must be retrieved before relying on its detailed contents.
- Do not substitute the older root `SPECIFICATION.md`, `ARCHITECTURE.md`, `DOCTRINE.md`, a mind map, the DAG, a handover or this index for the governing roadmap or frozen register.
- `mind_map/MIND_MAP.yaml` is explicitly descriptive. It must not gate, score, block or veto runtime action.
- `sentience_dag.json` with `nex_next_dev.py` is a separate development/buildability graph. It is not the Master Roadmap.
- Watcher and the Recursive Development Orchestrator (RDO) are external development/evidence instruments, not NEX runtime faculties. Human authority remains outside consequential project changes.

If an authority document is absent or ambiguous, retrieve it or ask. Do not invent a replacement.

---

## 3. Repository and runtime orientation

### Core entry points

| Path | Role |
|---|---|
| `run.py` | Unified NEX boot sequence and AppState wiring |
| `nex_keepalive.sh` | Single-instance supervisor, restart and standby handling |
| `nex_config.py` | Registry/validation for NEX5 environment flags |
| `substrate/init_db.py` | Six-database schema and migration initialization |
| `substrate/writer.py` | Serialized per-database write queue |
| `gui/server.py` | Flask cockpit and Chat API |
| `theory_x/` | Cognitive faculties, stages and experimental mechanisms |
| `voice/`, `speech/` | Model and speech interfaces |
| `mind_map/MIND_MAP.yaml` | Descriptive source-linked mind map |
| `sentience_dag.json`, `nex_next_dev.py` | Separate development dependency graph/tool |
| `tests/` | Controlled and regression tests |
| `journal/`, `observation_reports/` | Historical investigations and experimental evidence |

### Boot sequence (source-level)

The audited `run.py` sequence initializes the substrate, creates shared Readers/Writers, commits self-location, builds the mode state and sense scheduler, constructs dynamic formation, world model and membrane, then wires supporting faculties, Fountain and the GUI. Speech and numerous additional loops are conditional or separately started.

The six database identities are:

1. `beliefs`
2. `sense`
3. `dynamic`
4. `intel`
5. `conversations`
6. `probes`

Each has its own Reader/Writer path. The 28 sense adapters comprise 4 internal and 24 external adapters in the source inventory. Adapter construction does not prove that every external feed successfully polls, produces observations or influences downstream behaviour.

The Flask cockpit defaults to **127.0.0.1:8765**, configurable through `NEX5_HOST` and `NEX5_PORT`. Do not repeat the historical port-8770 claim. Verify current deployment settings from the host before assuming the listener is available.

### Deployment caution

The repository contains host-specific paths and service assumptions. Do not copy them into another installation without checking the actual checkout, virtual environment, systemd unit, data directory and environment file. A source-level inspection cannot establish which process, flags, services or databases are currently active on the user's machine.

---

## 4. Persistence and data ownership

The one-pen rule is a core persistence invariant: **one canonical Writer per database; all writes to that database go through its Writer**. Readers provide read access. See `substrate/writer.py`, `substrate/reader.py` and `substrate/init_db.py`.

A Writer serializes work for its own database. A transaction callback or multi-statement write can be atomic within that database. It does **not** create an atomic transaction spanning multiple SQLite databases. If one logical operation updates beliefs and conversations, a failure between those commits can leave partial cross-database state. Do not describe cross-database work as globally atomic.

The 27 November mainline includes the merged one-pen migrations for daily-life scheduled activity and canary persistence (#168), affinity (#169), learning-guard subtraction (#180), and Expectations persistence/reconciliation transaction support (#183). Important distinction: the shared-Writer migration does **not** establish that the Expectations reconciler is activated. The tracked launcher sets `NEX5_RECONCILER=1` and `NEX5_EXPECT_LEARN=1`, but the audited `run.py` has no Expectations/reconcile invocation, and `daily_life.py` imports only `record_canaries`; do not infer a live reconciliation loop from those flags. No activation is authorised by this documentation. PR #184 also fixes tied-timestamp pagination for Warrant lineage/arc reads; it does not broaden use-day eligibility or change Warrant policy. The current mainline includes the remaining bounded one-pen migrations: responder (#191), listener/poster (#196), and resumption, identity, Fountain momentum and recursion attribution (#200). #200 passed exact-head full baseline CI (2,539 passed, 7 skipped, 40 subtests) before merge. This closes those identified migration branches, not the repository-wide one-pen audit; every remaining writer path still requires source-to-sink verification.

Do not use direct `sqlite3` writes to live substrate databases as a shortcut. Test fixtures and isolated diagnostic databases are different from production persistence.

---

## 5. Cognitive pathways and integration boundaries

NEX is not a collection of independent modules that all automatically influence one another. Trace each pathway from producer through selection and gates to persistence and downstream consumer.

### Sense and dynamic formation

Sense adapters emit observations into the sense substrate. Stage 2 dynamic formation organises incoming signals, attention and branch/focus state. The source inventory contains many loops, but their successful start, liveness and downstream effect must be checked separately.

### World model and beliefs

The world-model layer retrieves and relates structured beliefs, with source, tier, confidence, provenance, edges and lifecycle state. Belief creation, reinforcement, promotion, pause, demotion, retirement and retrieval are separate operations. Audit eligibility at every consumer; do not assume that a filter in one retrieval path protects all others.

Recent work has identified inactive/paused/retired belief eligibility as a cross-cutting issue across Fountain context, special slots, self-narrative, graph/edge construction, pairing, affinity feedback, reification and other consumers. The G-53 Warrant cursor correction (#184) is merged, but it does not settle eligibility policy. Other corrective PRs must be checked individually for base, merge status and exact-head tests; do not assume branch-only changes affect current `main`.

### Coherence Gate

The Throw-Net trigger path is source-wired but its autonomous monitor is separately gated. `run.py` constructs a shared-Writer `TriggerDetector` and injects it into the Gate; non-Throw-Net REJECTs and Chat gap deflections write trigger rows. The documented 4-REJECT/3-gap thresholds are not enforced by the current consumer: callers ignore the detector's boolean return, `pending_triggers()` selects every unfired row, and `ThrowNetEngine.run_pending()` runs a session for each one. If `NEX5_THROWNET=1` is supplied, even a sub-threshold trigger can therefore launch a session. The monitor is not started unless that flag equals `1`; the tracked keepalive command does not set it, but any parent/systemd environment is unknown. This is a source-level defect and an inactive-by-default path, not evidence of live execution. Do not enable or change its thresholds without the relevant approval.

`theory_x/stage_gate/coherence_gate.py` evaluates ThoughtPackets into ACCEPT, REJECT, HOLD or RESHAPE and records decisions. The current implementation is **fail-open on evaluation exceptions**: an exception is recorded and the packet returns ACCEPT with reason `gate_error_fallback`. This is an availability policy, not a fail-closed safety boundary.

The Gate's documented design intent is universal coverage for generated thoughts, but source review has identified specific producer paths that write beliefs without calling it. These are policy/scope reconciliation findings, not permission to change the Gate or silently classify those paths differently. Read the current source, tests and approved policy before changing coverage.

### Fountain and Chat are different pathways

Fountain is an internally initiated thought/generation path. Chat is an input-driven conversational path through the GUI, membrane/routing, faculty context, voice/tool handling and message persistence. They do not necessarily share the same workspace, retrieval, gates or feature flags.

The Global Workspace implementation in `theory_x/stage_tom/global_workspace.py` arbitrates candidate framing/salience. Its output can lead the focus framing while other contributions remain present; it is not automatically equivalent to selecting or retrieving the body of the thought. Prompt framing, retrieval selection and persistent attention change are different mechanisms.

Check `NEX5_GLOBAL_WORKSPACE`, `NEX5_CHAT_WORKSPACE` and their actual call sites independently. A flag's presence in `nex_config.py` or a launcher is not proof that the corresponding path is active.

---

## 6. Continuity, memory, affect and stakes

The word **continuity** is overloaded. Keep these mechanisms distinct:

1. **Single-subject/process continuity:** single-instance supervision and protection against competing NEX processes.
2. **Cross-restart thought resumption:** `theory_x/memory/resumption.py` promotes real prior beliefs from a recent snapshot for post-boot context; it does not synthesize a new belief or prove uninterrupted subjective experience.
3. **Self-state history:** `theory_x/stage_tom/self_binding.py` composes faculty readings and records a self-state/history.
4. **SelfMindView:** `theory_x/stage_tom/self_mind_view.py` snapshots structured aspects of the system's current mental state; it does not consume the separate self-state history as a continuity mechanism in the audited mainline.
5. **Episodic reconstruction:** `theory_x/memory/episodic.py` is dark by default (`NEX5_EPISODIC=1`), not wired into the normal Fountain/Chat/live loop in the audited source. It can be called manually; its test coverage is not evidence of live episodic operation.
6. **Prompt/content continuity:** `NEX5_CONTINUITY_N` carries prior high-scoring thought content into prompts. This is not same-subject continuity or a no-forked-writer guarantee.

Self-binding is wired into the recursive-self path in Fountain in the audited mainline. The recursive prompt nudge is not evidence of mechanical attention change: the recorded test found P(move | active)=0.333 versus P(move | inactive)=0.337 over n=258. The DAG classifies that particular recursion mechanism as terminal/null; this does not invalidate the separate self-binding/history mechanism.

**Quantitative reading of the recursive-reflection attention probe (reported n=258):** the observed absolute difference is ΔP(move) = 0.333 − 0.337 = −0.004, i.e. −0.4 percentage points. Relative to the inactive-condition rate, this is approximately −1.19%; the observed rate ratio is 0.333 / 0.337 ≈ 0.988. This is a small descriptive difference, not evidence that reflection causes harm or that the conditions are equivalent. The available summary does not provide per-condition sample sizes, raw counts, allocation method, repeated-measures structure or uncertainty intervals, so a confidence interval, significance test and causal estimate cannot be reconstructed from n=258 alone. The result supports the narrower conclusion that this probe did not demonstrate an attention-movement benefit. Follow-up research should recover the original protocol/raw counts and distinguish prompt/self-report changes from measured changes in selection, salience or persistent attention. Do not promote this calculation into a new specification or roadmap gate.

Affect, drives, rāga, readiness, stakes and salience must each be traced to a real behavioural consumer. A scalar that is saturated or only written to a log may be present without materially changing selection. Do not infer a behavioural effect from a prompt label, variable name or module description.

---

## 7. Cost, trace and ledger boundaries

The Cost-and-Trace Ledger (CTL) is an architectural synthesis direction, not one unified live primitive in the audited code. Several separate structures currently carry related but non-identical information, including held tensions, expectations, commitments, undo events, belief warrants, shadow-budget spends, beliefs and episodes.

`theory_x/stage3_world_model/ledger_primitives.py` is explicitly not in the live path and depends on the shadow budget. Its episode consolidation branch is a documented no-op because no existing lossy episodic consolidation function was found.

The M0.5 causal trace overlay is a separate, default-OFF observational sidecar. It records explicit parent-linked events to JSONL, hashes text-bearing content and does not write to substrate databases or participate in decisions. The synthetic Fountain/Chat traces and paired tests are L3 fixture evidence, not live runtime captures. When enabled, synchronous file I/O can affect timing even where tested semantic outputs remain equivalent. Retention/rotation for the sidecar must be checked before any authorised long capture.

---

## 8. Autonomous activity and external effects

NEX contains autonomous and recurring processes in addition to request/response handling. Examples include sensing, Fountain, diversity/edge generation, metacognition, drive/affect updates, prediction, resumption, daily-life routines, speech and optional social integrations.

For every such process, distinguish:
- module exists;
- object is constructed;
- loop is started;
- environment flag permits the activity;
- credentials/network are available;
- external action is dry-run or live;
- action is authorised;
- result is persisted and consumed.

Moltbook components are separate listener, responder and poster pathways. Their persistence migrations have been merged in two steps: responder (#191), then listener/poster (#196). This is a persistence-ownership change, not proof that any Moltbook loop is running or authorised to act. The tracked launcher has been reported with `MOLTBOOK_DRY_RUN=1`, but only host environment and runtime logs can establish actual deployment state. Never infer live posting or interaction from source presence.

Daily-life routines and other autonomous processes require an explicit outbound-side-effect audit before being described as live or safe. Do not activate external actions as part of a source stocktake.

---

## 9. Architecture inventories and status maps

Do not conflate these inventories:

- The 30 entries in `mind_map/MIND_MAP.yaml` are descriptive mind-map nodes; they are not 30 active runtime faculties.
- The `sentience_dag.json` entries are a separate build/dependency graph; they are not the Master Roadmap.
- The 27 stage-named directories and other `theory_x/` packages are filesystem inventory, not proof of instantiated or active faculties.
- Python file counts are repository size, not cognitive capability counts.

The 27 November exact-head verification in PR #185 completed the full baseline (2,527 passed, 7 skipped, 40 subtests) and mind-map verifier: **30 nodes, 0 unverified, 14 dark, 2 blocked**. The earlier 18 source/path-date warnings were cleared by source-anchor corrections. The verifier still reports two absent doctrine references (`VIRTUE_SLATE.md` and `mental_factors_inventory_alobha_spec.txt`) and the overdue `p13_finitude` unblock marker (dated 2026-11-21); these remain explicit and unresolved. The two absent files are not recreated from inference, and the overdue marker is not advanced without source review.

The DAG uses `built`, `live_unproven`, `terminal`, `gap` and `gorge`. `nex_next_dev.py` treats `built`, `live_unproven` and `terminal` prerequisites as satisfied for dependency progression, while surfacing caveats. A terminal/null mechanism is not proof of success; a live_unproven mechanism is not validated.

The DAG contains a status/documentation mismatch worth preserving for review: `L4_teeth` remains labelled `gap` although its note says the retrieval/phrasing frontier was closed on 2026-11-07 and no further work is queued. Verify the intended status with the owner before changing the graph. Do not edit generated mind-map outputs by hand; `MIND_MAP.yaml` is the source for its generated representations.

**DAG consistency snapshot (27 November 2026):** a source-only check of `sentience_dag.json` found 15 nodes and 15 prerequisite edges; status counts were 9 `built`, 2 `terminal`, 2 `gap`, 1 `gorge` and 1 `live_unproven`. All prerequisite references resolved, with no duplicate prerequisite entries or unknown status values. Under the DAG's existing rule, both gap nodes (`L4_stakes` and `L4_teeth`) classify as buildable and both carry a terminal-null caveat through `L3_teeth_test`; no gap node is classified as blocked. The single `live_unproven` node is not a prerequisite of either gap. This is a consistency/inventory result for the descriptive development DAG only, not Master Roadmap progress, proof of implementation efficacy, or authority to change any node status.

---

## 10. Research and evidence practice

Use the source-to-sink method:

1. Identify the producer and the state/event it emits.
2. Follow selection, filtering, arbitration and gate conditions.
3. Identify the database/table and canonical Writer.
4. Follow every consumer and determine whether it can affect output, retrieval, ranking, memory or an external action.
5. Check flags, defaults, boot wiring and host configuration separately.
6. Read tests and determine whether they test a function, an integration boundary or a full production path.
7. Compare against measurements, preregistrations and falsifiers. Look for disconfirming evidence.
8. Record what is verified, inferred, unknown and contradicted.

Prefer controlled experiments and reversible changes. Do not add a new named faculty or duplicate a cognitive twin, genome or event ledger merely because a concept is interesting. First establish whether an existing mechanism already covers the function and where the actual gap lies.

A successful unit test does not establish runtime liveness. A successful boot does not establish cognitive efficacy. A model's first-person self-report does not establish subjective experience.

**Development-tool correction (27 November 2026; merged in PR #228):** source review found that `nex_next_dev.py --buildable` unpacked each `classify()` result as two values although the classifier returns three (`node`, unproven prerequisites, terminal-null prerequisites). The command therefore raised a tuple-unpacking error when a buildable gap was present. The full report also described a `live_unproven` prerequisite as a hard gate, contradicting `sentience_dag.json`'s explicit rule that `built`, `live_unproven` and `terminal` are all dependency-satisfied statuses, with the latter two surfaced as caveats rather than blockers. PR #228 fixes the unpacking, prints both caveat types in `--buildable`, corrects the full-report language and exposes a testable `main(argv)` entry point. Exact-head CI run `46000586294` passed: **2,552 passed, 7 skipped, 45 subtests passed**, baseline OK. This is a developer-tool correction only: no DAG status, runtime code, cognitive behaviour, flags, specifications or roadmap changed.

---

## 11. Current mainline snapshot and open work (27 November 2026)

Mainline inspected: `5d7f4e28eb6760d206eed455429c90e967a5bf10` (27 November 2026, after #189 manual reconciliation, #191 responder, #196 listener/poster, #199 manual refresh and #200 remaining one-pen migrations). Exact-head full baseline CI for #200 passed: 2,539 passed, 7 skipped, 40 subtests; mind-map verifier: 30 nodes, 0 unverified, 14 dark, 2 blocked. These are repository CI/source-verification results only; they do not establish host/runtime state.

Post-snapshot reconciliation recorded in the Phase 0 handoff branch identifies the following merged changes already present in that mainline SHA: #168 (DailyLife/canary Writer routing), #169 (affinity Writer routing), #174 (P13 finitude re-verification), #175 (full-history mind-map verifier guard), #180 (learning-guard Writer routing), #183 (Expectations transaction/Writers), and #184 (Warrant composite pagination cursors). The source reality report and crosswalk carried by PR #188 remain pinned to `ae406fa8`; its handoff reconciles changes through `99ae476`. The later mind-map source-verifier outcome from PR #185 is recorded separately above. Treat each evidence artefact as snapshot-bounded, not as a single fully refreshed audit of `ddb9f15`.

Relevant pull requests and integration state at this update:

- **#187** — INDEX/manual stocktake update; merged after exact-head CI.
- **#185** — consolidated mind-map source re-verification; merged after exact-head full baseline and verifier (2,527 passed, 7 skipped, 40 subtests; 30 nodes, 0 unverified, 14 dark, 2 blocked). Two missing doctrine references and the overdue P13 marker remain unresolved.
- **#188** — Phase 0 evidence-pack carry-forward; merged after exact-head CI. Its report/crosswalk snapshots remain pinned to `ae406fa8`, while the handoff reconciles through `99ae476`. Do not treat these artefacts as a fully refreshed audit of current main.
- **#189** — manual reconciliation after #185/#188; merged.
- **#191** — responder one-pen migration; merged after exact-head full baseline CI.
- **#196** — listener/poster one-pen migration; merged after exact-head full baseline CI. Together, #191 and #196 migrate all three Moltbook loop persistence paths without activating external posting.
- **#200** — ResumptionSeeder, IdentityLoop, Fountain momentum and recursion-attribution one-pen migrations; merged after exact-head CI (2,539 passed, 7 skipped, 40 subtests). This closes the previously outstanding bounded migration PRs #162/#166/#170 and does not prove the global writer audit complete.
- **#198** — superseded by #200 after #199 advanced main; closed without merge.
- **#197** — superseded by #198/#200 after main advanced; closed without merge.
- **#192–#199** — intermediate or documentation carry-forward PRs; #199 is merged, the others are closed/superseded by #200 or the final merged changes.
- **#162, #166, #170, #171–#173** — original stale-base migration branches; closed/superseded. Their old-head CI results are not current-main evidence.
- **#178** — episodic read/write boundary audit; closed after review found its `p8_episodic` mind-map node unchanged from current main. This does not validate episodic runtime activation; it remains dark by default and unwired in the audited live loop.

**External RDO/Watcher status (not NEX roadmap progress):** current `main` contains the RDO Stage 2–7 modules, stage documents and tests. The historical `claude/rdo-stage2…stage7` branches are divergent and roughly 475 commits behind current main; do not merge them or rely on their old test claims. The Stage-7 handoff manifest and independent Watcher source/path verifier are present, but Stage 7's own document says its full objective-to-verified-delivery exit criterion remains incomplete: real objective demonstration, safe test-execution boundary, host-only runtime observation and separate human acceptance remain. Watcher source/path verification does not run tests or establish runtime behaviour. RDO v1.4 is the current working specification (founder indicated on 24 Nov that they believed it had been approved); v1.3 remains historical implementation lineage. Formal frozen supersession is not recorded in the consolidated NEX register.

PRs based on other branches (including the earlier continuity branch) are not automatically part of `main`. Check the base branch and merge commit before describing their changes as current NEX behaviour.

The repository-level Phase 0 evidence pack and the NEX first-read index serve different purposes: the evidence pack records bounded findings and unknowns; this index tells a developer how to orient, investigate and avoid repeating stale assumptions.

---

## 12. Operational checks and session handoff

Before making a runtime claim, inspect the actual host:
- current checkout and commit;
- process tree and single-instance lock;
- systemd unit and supervisor state;
- effective environment flags and configuration;
- listening ports and HTTP health;
- data directory and database paths;
- logs, Writer health and scheduler/loop liveness;
- whether external credentials and integrations are enabled.

Do not run destructive database operations, activate external posting, change live flags or alter runtime services during a read-only stocktake. Obtain explicit approval for consequential live actions.

For each development session, state:
- exact base commit and branch;
- governing documents consulted;
- files and pathways inspected;
- tests run and their scope;
- verified findings versus hypotheses/unknowns;
- code/document changes and rollback path;
- remaining dependencies and required approvals.

**Phase gates require the founder's explicit greenlight.** Present the evidence and wait for the required approval; do not treat a positive review or a technically mergeable PR as phase authorisation.

---

## 13. Living-document protocol

This INDEX is hand-maintained. When the architecture or operating procedure materially changes, update the relevant section in a separate, traceable commit describing what changed and what was learned. Keep it aligned with current source and approved governance documents.

The public `README.md` is the concise project overview and local setup guide. This INDEX is the developer's first-read orientation/manual. Phase 0 evidence documents are audit artefacts, not replacements for either.

When in doubt: the current source and approved governing documents win—not this index.

---

*Last amended: 30 November 2026 — see the current evidence checkpoint at the top of this INDEX; historical evidence remains pinned to its stated revisions.*



---

## 14. DAG prerequisite-reference integrity (27 November 2026)

A source audit found that `classify()` and `topo_sort()` silently ignored prerequisite IDs absent from the DAG's `nodes` mapping. In classification, filtering an unknown prerequisite could make `all([])` pass and incorrectly report a gap as buildable; topological sorting could produce an apparently valid order for an incomplete graph.

The current `sentience_dag.json` snapshot contains 15 nodes and 15 prerequisite edges, with no unresolved references. The latent defect is nevertheless important because a future misspelled or deleted node ID could corrupt the tool's output.

**PR #229 is merged** to `main` as `9002291b1fd36624e895a8635a8b916888442548`. It adds deterministic prerequisite-reference validation to both classification and topological sorting, with regression coverage. Exact-head CI run `46002918341` passed. The change is confined to the DAG developer tool, tests and this manual; it does not change DAG content/status, runtime behaviour, cognitive settings, frozen specifications, roadmap or phase gates.

## 15. DAG status and duplicate-edge integrity (27 November 2026)

A second pass found two additional latent defects in the same developer-tool path:

1. **Unknown or missing status values** could fall through every classifier branch and silently disappear from the report.
2. **Duplicate prerequisite edges** could increment Kahn's indegree more than once while successor traversal decremented only once, creating a false cycle report.

The current graph was checked independently: 15 nodes, 15 edges, no unresolved references, no duplicate edges, and all statuses belong to the five values declared in `sentience_dag.json`. These are latent tool defects, not current graph corruption.

PR #232 is the clean mainline replay of the PR #230 changes and is **merged** as `1d133035dd8337a76f65225e8255bd13b655cf17`. It adds duplicate-edge validation, rejects unknown/missing statuses, and applies shared graph validation before classification and topological sorting. The original PR #230 exact-head CI run `46003289108` passed; the clean mainline replay exact-head run `46004897984` also passed. Four regression tests cover duplicate edges in both paths and unknown/missing statuses.

This work remains limited to `nex_next_dev.py`, its tests and this manual. It does not alter `sentience_dag.json`, runtime code, cognitive behaviour, flags, frozen specifications, roadmap or phase gates. Rollback is by reverting the isolated developer-tool change.


---

## 16. DAG input-shape validation (27 November 2026)

A further developer-tool audit found that reference/status validation could still receive malformed node structures: non-object node definitions, non-list prerequisite containers, non-string prerequisite IDs, empty node IDs, and non-string statuses. These inputs could produce incidental Python exceptions rather than a deterministic graph-validation error.

PR #235 adds fail-fast shape checks before prerequisite-reference, duplicate-edge and status validation, with six focused regression tests. It does not change the current DAG or the meaning of any status or dependency. The change is limited to `nex_next_dev.py`, its tests and this manual; runtime behaviour, cognitive settings, frozen specifications, roadmap and phase gates remain unchanged.


---

## 17. Mind-map policy scan boot-path coverage (27 November 2026)

A source-to-guard audit found that the descriptive-only policy scanner did not cover two paths imported by the normal runtime boot graph: `run.py` imports `strikes.catalogue` and `strikes.protocols`, while `gui/server.py` imports top-level `influence_trace`. The scanner's `RUNTIME_ROOTS` omitted both `strikes/` and `influence_trace.py`.

**PR #233 is merged** with both roots added and a regression test proving that prohibited `mind_map` imports in those paths are detected. Exact-head CI run `46005619584` passed. This was a scan-coverage gap, not evidence that either path had violated the descriptive-only constraint.

No runtime imports, cognitive behaviour, policy semantics, flags, DAG content, frozen specifications, roadmap or phase gates were changed. The policy scanner remains descriptive-only enforcement.

## 18. Additional bounded one-pen migrations (27 November 2026)

Four previously open, independently tested persistence migrations are now merged:

- **PR #223 — WorldBridge:** injects the shared sense Reader and beliefs Writer; Phase-A selection/log-only behaviour is preserved. Exact-head run `45997969694`: 2,550 passed, 7 skipped, 45 subtests.
- **PR #224 — GUI, Compassion and AffectCarry:** routes the reviewed GUI mutations and affect persistence through shared Writers/Readers. Exact-head run `45998065075`: 2,557 passed, 7 skipped, 45 subtests.
- **PR #225 — SelfBinding:** routes current self-state and append-only history persistence through the canonical dynamic Writer. Exact-head run `45998142261`: 2,551 passed, 7 skipped, 45 subtests.
- **PR #226 — Decoder:** places dynamic reads, word-context inserts and cursor advancement inside the canonical dynamic Writer transaction, with sense timing read through the shared Reader. Exact-head run `45998199987`: 2,551 passed, 7 skipped, 45 subtests.

These migrations preserve the existing feature gates and decision logic. They close the four bounded persistence branches only; they do not prove the repository-wide one-pen audit complete or establish host/runtime activation. Cross-database operations remain separate transactions unless explicitly documented otherwise.


---

## 19. Phase 0 follow-up audit and gated SelfPredictionLoop integration (27 November 2026)

The current-main follow-up audit has rechecked G-68 to G-72. G-68 (experimental ProbeRunner safety), G-69 (SurpriseLoop delivery, Gate 0 held), and G-70 (speech playback trace continuity, proposed in PR #261 with exact-head CI pending) remain separately tracked. G-71's hidden-rowid cursor defect is closed by PR #253; Warrant eligibility questions remain separately tracked as G-74. No proposal is treated as activated.

G-72 is closed by **PR #236** (commitments canonical Writer/Reader path) and **PR #238** (AppState handle injection through the gated SelfPredictionLoop, self-prediction, owned-belief, commitments and Expectations paths). Exact-head full-suite runs passed: #236 `46006462779` (2,573 passed, 7 skipped, 45 subtests) and #238 `46008022480` (2,584 passed, 7 skipped, 45 subtests).

The `NEX5_SELF_PRED=1` gate and all other feature gates remain unchanged. No loop was started and no cognitive decision logic, cadence, thresholds, frozen specifications, roadmap or phase-gate state was changed. This closes the persistence-ownership integration finding only; it does not certify host activation or a complete repository-wide one-pen census.


---

## 20. Phase 0 continuation: G-68 to G-72 and shared daemon checkpoint schema (27 November 2026)

This section records follow-up work after the previous manual update. It is a remote-repository/source-and-CI stocktake, not a live-host inspection. The current mainline at the time of this update is `36624b7106ebaec801f6d744e87cd37b73279021`.

### Verified integration

- **PR #241 — G-68 to G-72 evidence reconciliation: merged** to main as `36624b7106ebaec801f6d744e87cd37b73279021`. The exact-head PR test run passed before merge. The change updates the Phase 0 follow-up record and handoff; it does not itself close the underlying open findings or authorize behaviour changes.
- The consolidated S-01–S-25 register, roadmap, phase gates and cognitive policy remain unchanged. Gate 0 remains pending founder review; Phase 1 is not authorized.

### Shared dynamic daemon checkpoint schema

A fresh-schema static-SQL compilation failure exposed a missing shared schema declaration for `dynamic.db:daemon_kv.updated_at`. The table is referenced by SurpriseLoop and the Moltbook poster. This is a persistence/schema completeness defect, distinct from the semantics of either worker.

- **PR #243 — shared `daemon_kv` schema and migration: OPEN / CI RUNNING at this update.** Its current head is `b55fe9b731d7353b0b8bb58fac1840bb34536ad1`. It adds the canonical table declaration to `substrate/schema/dynamic.sql`, an additive migration in `substrate/init_db.py`, and fresh-database plus legacy-table preservation regression tests in `tests/test_daemon_kv_migration.py`.
- The migration is additive: the intended legacy behaviour is to add `updated_at` without deleting or rewriting existing key/value checkpoints. The focused tests assert both the fresh schema and preservation of a pre-existing row.
- Do not describe this change as merged, validated or deployed until the exact-head CI result is green and the PR is integrated.

### Dependent PRs and test evidence

- **PR #242 — gated WorldPredictionLoop persistence ownership: OPEN; exact-head CI failed** on the same fresh-schema compilation error: `daemon_kv.updated_at` is absent from its base snapshot. The run reported 2,587 passed, 7 skipped, 45 subtests, and one failure in `tests/test_schema_indexes.py::TestEveryStaticStatementCompilesOnFreshInit`. This is a shared schema prerequisite failure; it does not establish that the AppState handle-injection change itself is defective. Revalidate on current main after #243 is merged. The existing `NEX5_WORLD_PRED` gate and prediction behaviour must remain unchanged.
- **PR #240 — Warrant declared composite-key cursor: OPEN; exact-head CI failed** on the same missing `daemon_kv.updated_at` fresh-schema error (2,583 passed, 7 skipped, 45 subtests, one failure). Its base is stale relative to current main. After #243 is integrated, rebase/replay the cursor-only change on current main and rerun the full suite. Do not broaden Warrant use-day eligibility or alter Warrant policy.
- **PR #239 — SurpriseLoop monotonic event cursor: OPEN; exact-head CI passed.** It proposes tie-safe event paging, retry-safe checkpoint handling and related duplicate-content treatment. Despite green tests, it remains **held for founder Gate 0 review** because it changes which events may enter the belief corpus. Do not merge, deploy or activate it before that approval.
- **PR #243 CI** is still running at the time of writing; the result must be checked before any merge decision. A green result on another PR or on a prior base does not substitute for #243's exact-head result.

### G-70 refinement — speech outcome state versus causal trace

A targeted source recheck refines the wording of G-70. The speech path is not wholly unobservable after enqueue: `speech/queue_consumer.py` updates each queue row through `speaking` and then `spoken`, or `failed` on synthesis/playback exceptions; non-speakable content is marked `suppressed`. `speech/player.py` calls `sounddevice.play(..., blocking=True)` and `sd.wait()`. Therefore a persisted `spoken` status means the playback call returned without raising; it is not independent acoustic confirmation that sound reached a listener.

The remaining G-70 gap is specifically **cross-thread causal trace continuity**: the Fountain trace records the `speech_queue` enqueue Writer delta and queue-row ID, but the consumer does not continue that trace with parent-linked dequeue, synthesis, playback-start/completion or failure events. The queue status columns are operational outcome state, not a substitute for a parent-linked trace. This refinement does not change the finding's OPEN status and does not authorize speech-path changes.

### Development and evidence interpretation

The current work continues the research → bounded implementation → rescan → consequence analysis → documentation cycle. Persistence ownership fixes and schema completeness are kept separate from cognitive-policy changes. A green unit or full-suite result demonstrates only the tested repository state and paths; it does not prove that a feature flag is enabled, a worker is running, a host database has migrated, or a behavioural effect is beneficial.

The shared Writer/Reader one-pen rule remains in force. The six SQLite databases remain separate transaction domains; no cross-database atomicity is implied. No live substrate database, host process, service, credential, external integration or feature flag was inspected or changed during this remote repository work.

### Next bounded actions

1. Complete exact-head CI review for #243; correct any migration/test defects before merging.
2. Once #243 is merged, rebase/revalidate #242 and #240 against current main; preserve their narrow persistence/cursor scopes.
3. Keep #239 held for explicit Gate 0 founder review despite its green CI.
4. Continue the source-to-sink Phase 0 audit and update this manual in the same development cycle as findings and integrations accumulate.
5. Keep unresolved defects, unknown host/runtime facts and approval gates explicit. Do not promote a Phase 0 stocktake into Phase 1 authorization.


## 21. RDO experiment-registry fail-closed boundary and shared-handle review (27 November 2026)

### RDO protected-experiment registry

A new test-only continuation, **PR #245 — RDO fail-closed experiment registry boundary: OPEN / exact-head CI RUNNING**, adds regression coverage for a safety boundary already present on main. Head: `2fe8c360c75fafd956a4c690203c653eafdf4ea0`; exact-head run: `46013089837`.

Source review on main confirms the distinction:

- `watcher.registry.ingest_registry()` returns evidence class `unknown` when the observation-report directory is missing; a successfully read registry is `measured` and contains an `active_or_pending` list.
- `rdo.orchestrator._active_experiments()` returns `None` for unknown/unmeasured evidence, malformed registry data, or read errors. It returns a list (including an empty list) only when the registry is measured and structurally valid.
- `rdo.prioritise.eligibility()` blocks when the registry is `None`; a verified empty list does not create a registry blocker; a matching active experiment blocks the affected obligation.
- Stage 2 and Stage 3 both pass the registry result into the shared `_run_one()` path. PR #245 adds tests that protect this propagation as well as the eligibility distinctions.

The PR is tests-only and uses synthetic evidence. It does not change eligibility logic, experiment state, execution, runtime flags, roadmap or cognitive behaviour. Do not call it validated until its exact-head full-suite result is green. This is a repository-level regression check, not an inspection of live experiment state.

### Shared AppState Reader/Writer concurrency contract — source recheck

The #242 handle-injection review was extended to the underlying substrate primitives. `substrate.reader.Reader` stores a database path and opens/closes a fresh read-only connection for each `read()` / `read_one()` call; it does not share one SQLite connection across daemon threads. `substrate.writer.Writer` serializes submitted requests through a thread-safe queue on its dedicated worker thread; synchronous callers wait on each request's Future. These implementations support sharing the AppState Reader/Writer objects across the WorldPredictionLoop thread without creating a second Writer or a cross-thread SQLite connection. This source review supports the ownership design, but does not prove the host actually starts the gated loop or that its external price/voice services are available. The `NEX5_WORLD_PRED` gate remains OFF by default and unchanged.

### Updated continuation order

1. Finish exact-head CI for #243, #244 and #245; merge only after green results and final diff review.
2. After #243 lands, rebase/revalidate #242 and #240 against current main; preserve their narrow scopes.
3. Keep #239 held for explicit Gate 0 founder review.
4. Continue the Phase 0 source-to-sink audit and keep this manual synchronized with each meaningful code or evidence change.



## 22. Current-main replay and exact-head test reconciliation (27 November 2026)

### Shared schema prerequisite integrated

**PR #243 is merged** to main as `5b95c6caaf6f99a61140ec261412421c08fb01cb`. Its exact-head full-suite CI passed. The canonical `dynamic.db:daemon_kv(key, value, updated_at)` declaration and additive legacy migration are now part of main. Existing checkpoint rows are preserved. This integration does not activate any daemon or alter event-selection policy.

### Dependent work replayed on the corrected base

The original branches #240 and #242 were based before the shared schema prerequisite and their exact-head runs failed on that missing-schema defect. Rather than treating those runs as evidence against the isolated changes, the narrow patches have been replayed on current main:

- **PR #247 — Warrant composite-key cursor current-main replay: OPEN / exact-head full-suite CI RUNNING.** It uses the declared primary keys of `belief_lineage` and `arc_members`, not hidden SQLite rowids that may be remapped by VACUUM. Existing scalar cursors and Warrant policy are preserved.
- **PR #248 — gated WorldPredictionLoop AppState handle current-main replay: OPEN / exact-head full-suite CI RUNNING.** It passes the existing AppState conversations Writer/Reader and beliefs Reader through prediction, calibration, persistence and resolution. The `NEX5_WORLD_PRED` gate remains unchanged and OFF by default; no loop was started.

The original #240 and #242 PRs are superseded by these current-main replays. Their prior CI failures remain historical evidence about the missing schema on their old base, not validation of the replayed heads.

### RDO registry regression: fixture correction

The original **PR #245** exact-head full-suite run failed with **1 failed, 2,592 passed, 7 skipped and 45 subtests passed**. The failing test's synthetic Stage 2 cycle fixture omitted `signature_matches`, a field consumed by the real Stage 2 report after the mocked runner returned. Source review confirmed the production registry boundary itself was not the failure.

**PR #249 — current-main replay and corrected fixture: OPEN / CI status to be checked.** It carries the tests onto the post-#243 mainline and adds the missing `signature_matches=[]` fixture field. The production RDO code is unchanged. The tests continue to distinguish an unavailable/unverified registry (`None`, blocked) from a successfully measured empty registry (`[]`, no registry blocker), and cover active matches plus Stage 2/Stage 3 propagation. No live experiment state is read or modified.

### Manual branch reconciliation

The earlier manual updates #244 and #246 were authored against main before #243 merged. **PR #250** carries their full `INDEX.md` content onto the post-#243 mainline and adds this reconciliation section, so the maintained first-read manual does not omit the now-integrated schema prerequisite or the replayed dependent work.

### Current evidence and next sequence

1. Require exact-head full-suite success and diff review for #247, #248 and #249 before merging.
2. Complete the current-main manual integration in #250; keep its status distinct from runtime activation.
3. Keep #239 held for explicit founder Gate 0 review despite its earlier green CI.
4. Continue the Phase 0 source-to-sink audit; preserve frozen specifications, roadmap, feature gates and cognitive behaviour.
5. Treat host migration, service operation, feature enablement and behavioural benefit as unverified until separately observed and measured.


## 23. Warrant cursor ordering: append-time semantics and older-parent additions (27 November 2026)

A second-pass producer review found that a cursor ordered only by declared primary key is not sufficient for every append path. `theory_x/arcs/detector.py` can add a new `arc_members` row to an already-existing active arc when a later fire joins it. That row has a new `joined_at` but can have an `arc_id` lower than the last key-only cursor. Similarly, a new lineage relation can be recorded for an earlier child ID. A key-only cursor could therefore permanently skip valid new use evidence even though it is immune to hidden-rowid remapping.

**PR #247 was strengthened before merge.** Its current design orders by event time first and uses declared primary-key columns only as deterministic tie-breakers:

- lineage: `(created_at, child_id, parent_id, relationship)`
- arc membership: `(joined_at, arc_id, belief_id)`

This preserves tied-timestamp pagination without relying on hidden rowids and ensures later events for older arcs/children still sort after the saved cursor. The tuple-cursor reader also validates component types and falls back to a replayable default when stored JSON is malformed or type-incompatible.

The expanded regression fixture now advances beyond arc ID 1 to arc ID 2 and child ID 104, then inserts a later event for arc ID 1 and child ID 2. It asserts both events are still consumed. It also forces rowid remapping between pages and exercises malformed cursor data. Current #247 head at this update: `3908a587373e958dbd3faf542d7c3a7d56d50677`; its exact-head CI is queued/running and must pass before merge.

This is an important distinction for future cursor work: a stable identity key solves rowid instability, but does not by itself prove append-order monotonicity. Cursor ordering must be checked against the actual producer's insertion semantics, not inferred from the table's primary key alone.


## 24. WorldPredictionLoop persistence ownership integrated (27 November 2026)

**PR #248 is merged** to main as `a49e0d0e6e048eeed7d5676611b53cf3ce4d286e`. Its exact-head full baseline suite passed: **2,590 passed, 7 skipped and 45 subtests passed** (run `46013847927`). This integrates the gated WorldPredictionLoop's use of AppState-owned conversations Writer/Reader and beliefs Reader through prediction generation, calibration, schema setup, resolution and scorecard paths.

The source review remains as recorded above: Reader opens a fresh read-only connection for each operation; Writer serializes writes on its queue worker. The change removes duplicate per-worker persistence handles from this path. It does **not** set `NEX5_WORLD_PRED`, start the loop, establish availability of the external price/voice endpoints, or demonstrate predictive benefit. The feature gate remains OFF by default.

The manual update is being replayed on this new mainline as **PR #251** so its verified-main SHA and integration history match the current repository. The earlier #250 manual branch was based before #248 merged and is superseded by this current-main documentation replay.

### Remaining exact-head validation

- **PR #247** — Warrant event-time plus stable-key cursors: expanded late-addition/rowid-remap regression suite; exact-head CI still pending.
- **PR #249** — RDO fail-closed registry regression tests: Stage 2 fixture now includes the complete `CycleRecord` field contract; exact-head CI still pending.
- **PR #239** remains held for explicit founder Gate 0 review, regardless of its earlier green CI.


## 25. Post-integration revalidation of Warrant and RDO test branches (27 November 2026)

After #248 merged, the pending #247 and #249 branches were replayed once more so their full-suite results are tested against the actual current mainline, not the pre-#248 base:

- **PR #253 — Warrant event-time plus stable-key cursor, post-#248 replay: OPEN / exact-head CI pending.** It carries the late-addition fix and its rowid/tie/malformed-cursor regression tests onto main `a49e0d0e6e048eeed7d5676611b53cf3ce4d286e`.
- **PR #254 — RDO experiment-registry fail-closed tests, post-#248 replay: OPEN / exact-head CI pending.** It carries the corrected Stage 2 fixture and registry-boundary tests onto the same mainline.

The older #247 and #249 branches are closed as superseded. Their CI outcomes remain historical only; #253 and #254 are now the authoritative branches for any merge decision. The manual is kept on the current-main base in PR #252.


## 26. Warrant cursor query-plan and performance risk (27 November 2026)

The event-time cursor is a correctness improvement, but its production cost is not yet measured. The current beliefs schema indexes `belief_lineage` by parent/child and `arc_members` by belief ID; it does not declare indexes matching the new ordered cursor tuples:

- `belief_lineage(created_at, child_id, parent_id, relationship)`
- `arc_members(joined_at, arc_id, belief_id)`

Without matching indexes, SQLite may need to scan and sort these tables for each Warrant use cycle. The previous timestamp/rowid cursor also lacked an obvious matching composite index, so this is not yet established as a regression; it is an unmeasured cost of the current access path.

No speculative index migration has been added. Before enabling `NEX5_WARRANT_RECORD` on a data-bearing host, measure table row counts, inspect `EXPLAIN QUERY PLAN` for both cursor queries, and time representative cycles against realistic data. Add the composite indexes only if those measurements justify their write/storage overhead. The feature gate remains OFF and no live database was inspected.


## 27. SurpriseLoop loss-safe event delivery: current-main replay and Gate 0 hold (27 November 2026)

A further open contribution, **PR #251**, addresses the SurpriseLoop's timestamp-only cursor and failure checkpointing. Source review confirms that `theory_x/stage_prediction/predictive_substrate.py` writes each resolved `surprise_events` row with its final `actual_content`, `surprise_flag` and `big_surprise` values at insertion time; this supports the event-ID cursor's assumption that eligibility fields are not later filled in for an existing row.

The current-main replay is **PR #255 — SurpriseLoop loss-safe event delivery: OPEN / exact-head CI pending / GATE 0 HOLD**. It is based on post-#248 main. The implementation uses the monotonic `surprise_events.id`, migrates the legacy timestamp boundary by replaying events exactly at the cutoff, writes timestamp and ID checkpoint values together, and stops at the first non-duplicate conversion/write failure so the failing event and later events retry. Only duplicate belief-content collisions are checkpointed as already represented. Ordinary surprise tags are de-duplicated.

**Do not merge or deploy #255 yet.** This is not merely an observability fix: events that were previously skipped can now reach the belief corpus and change downstream retrieval inputs. The PR's own scope statement preserves the Gate 0 requirement. Founder review and explicit approval of that behaviour-impact decision are required. The correction does not change prediction scoring, surprise thresholds, event generation or loop cadence.

The older-base PR #251 is closed as superseded by #255. Its prior exact-head full-suite run passed, but #255 requires its own current-main exact-head validation. Gate 0 remains pending; Phase 1 remains unauthorized.


### SurpriseLoop migration boundary — historical limitation

The old timestamp-only implementation advanced its timestamp checkpoint even after some non-duplicate conversion/write failures. The new migration derives the initial event-ID cursor from the maximum event ID with `triggered_at < legacy_timestamp`; it replays rows exactly at the cutoff and all later rows. It cannot identify older rows that may already have been skipped before migration, and those rows remain outside the replay window. Recovering that older history would require a separate, explicit decision to backfill the belief corpus; it must not be smuggled into this cursor repair.

Source review of `theory_x/stage_prediction/predictive_substrate.py::_verify()` confirms each `surprise_events` row is inserted with its final `actual_content`, `surprise_flag` and `big_surprise` values together. The current event-ID scan therefore does not depend on a later update making an older event eligible. This assumption should be rechecked if the producer contract changes.


## 28. Warrant event cursor integration and subsequent revalidation (27 November 2026)

**PR #253 is merged** to main as `c80d9dbb878ac15a39d6707a9c89ab2a51f8518c`. Its exact-head full baseline suite passed: **2,590 passed, 7 skipped and 45 subtests passed** (run `46014884835`). The Warrant use-day scan now orders lineage and arc membership by event time with declared composite-key tie-breakers, preventing rowid remapping loss and late additions to older active arcs from being skipped. The Warrant gate remains OFF; this is persistence/cursor correctness, not evidence that Warrant is earning or affecting beliefs.

After #253 merged, the remaining pending branches were replayed onto the latest main:

- **PR #256 — RDO registry fail-closed regression tests: OPEN / exact-head CI pending.** Tests only; the complete Stage 2 fixture includes `signature_matches`.
- **PR #257 — SurpriseLoop loss-safe event delivery: OPEN / exact-head CI pending / GATE 0 HOLD.** Event-ID cursor and retry integrity fix; not for merge or deployment until founder approval because newly delivered events can alter belief-corpus inputs.

The older #254 and #255 branches are superseded by these post-#253 replays. The earlier PR #252 manual branch is likewise superseded by this current-main manual replay.


## 29. Dormancy scanner proposal review and older-base work (27 November 2026)

The current-main review confirms the dormancy issue recorded as **G-73** in the refreshed verified-defect backlog:

- `DormancyScanner.scan_incremental()` currently selects the oldest 50 source-eligible beliefs by `created_at` with no cursor. An unchanged oldest cohort can therefore be rescanned repeatedly.
- `DiversityLoop` owns one persistent scanner and invokes it on its loop cadence. `ClockRunner._run_fast()` constructs another scanner inside each fast tick, so that second path does not retain a cursor between ticks. Both paths address the same beliefs population/table; combined runtime work rate has not been measured.
- **PR #102** proposes ID-keyset rotation, wraparound, persistent ClockRunner scanner ownership, and tier/paused/retired filters in scan, dormant selection and reanimation. **PR #145** adds tests for partial-tail wraparound and persistent-instance reuse. Both exact-head suites passed on their own older base, but neither branch has been revalidated on current main.
- The proposal still leaves two independent scanner instances/cursors: DiversityLoop's scanner and ClockRunner's scanner. PR #145 tests persistence of the ClockRunner instance, not single-owner scheduling or combined cadence.
- The proposed final Fountain reanimation fetch rechecks `tier <= 7` and `paused = 0` but does not recheck `erosion_stage != 'retired'`. Add a test for a belief retired between selection and final injection before considering that path fully guarded.

This remains a scan-coverage/ownership and eligibility-contract question, not an observed live incident. Do not merge or replay the behaviour filters or alter maintenance cadence until the current-main rebase, exact-head tests, and Gate 0 policy review are complete. The older documentation branches #142/#144 are superseded by the current-main backlog/handoff update in PR #258; the separate PR #102/#145 code/test proposals remain open for review.


## 30. Warrant lifecycle questions and stale audit-branch reconciliation (27 November 2026)

The refreshed Phase 0 backlog and handoff now also carry two Warrant lifecycle questions verified against current main:

- **G-74 — retired-marker eligibility:** WarrantPass's scoring query and WarrantRecorder's survival query do not filter the independent `erosion_stage='retired'` marker. Normal Harmonizer retirement writes Tier 8; no normal lower-tier retired-marker writer or live such row was established. Confirm whether this marker overrides tier for Warrant scoring/survival before adding filters.
- **G-75 — Recorder versus WarrantPass boot:** normal `run.py` starts WarrantRecorder only behind `NEX5_WARRANT_RECORD=1`. No normal WarrantPass loop construction/start was found in `run.py` or `gui/server.py`; `tools/warrant_validate.py` performs one-shot read-only validation. The tracked keepalive sets the Recorder flag but not `NEX5_WARRANT`; host-effective state remains UNKNOWN because the launcher path blocker and active user systemd unit are unresolved. Record-only operation may be intentional while evidence accrues.

The older documentation branches **#142/#144** were based on a divergent continuity branch and are superseded by the current-main verified backlog/handoff updates in #258. Their useful findings were rechecked against current source and reconciled into the current backlog with corrected dispositions: G-53/G-71 Warrant cursor defects are closed by #253; G-56 EdgeBuilder telemetry was already closed by #157; G-53's former walk-anchor concern is narrowed in current G-54; the other current questions are G-51, G-54, G-55, G-57, G-73, G-74 and G-75. The stale producer-trace document was not merged wholesale because it predates substantial mainline changes.

PR #102 and test-only follow-on #145 remain older-base proposals. Their exact-head CI passed on that older base, but they are not current-main validated. PR #102 changes dormancy scan coverage, retired/paused eligibility and the fast-clock scanner lifecycle; PR #145 tests partial wraparound and ClockRunner scanner reuse. The two independent scanner owners remain, and the final Fountain reanimation query in #102 does not recheck the retired marker. Do not merge these proposals until the current-main replay, end-to-end eligibility tests and Gate 0 policy review are complete.

PR #258 now updates the first-read manual, verified defect backlog and Phase 0 handoff together. It does not alter the frozen specification/register, roadmap, runtime, flags or cognitive behaviour.


## 31. RDO registry regression integration and SurpriseLoop revalidation (27 November 2026)

**PR #256 is merged** to main as `e78773def4549f646257945e5886ec71a7837374`. Its exact-head full baseline suite passed: **2,599 passed, 7 skipped and 45 subtests** (run `46015838864`). It adds tests-only protection for the fail-closed RDO experiment registry: unknown/unreadable/malformed registry state remains blocked, verified-empty remains distinct, active matches block, and Stage 2/Stage 3 propagate the registry into the shared runner. No production RDO eligibility or experiment state changed.

**PR #259 — SurpriseLoop loss-safe event delivery on post-#256 main: OPEN / exact-head CI GREEN / GATE 0 HOLD.** Its exact-head full suite run `46017043819` passed **2,610 passed, 7 skipped, 45 subtests**. It replays the event-ID cursor and retry-safe checkpoint correction after #256 merged. Do not merge or deploy it until founder approval because previously skipped events may enter the belief corpus. Its legacy migration does not recover rows strictly older than the old timestamp cutoff.

The earlier manual PR #258 is superseded by this post-#256 documentation replay. PR #260 carries the full manual, backlog and handoff onto this mainline. PR #102/#145 remain older-base dormancy proposals and are still subject to the G-73 policy/revalidation boundary.


## 32. TimeFetch test inventory and VoiceEngine eligibility consumer (27 November 2026)

A current-source recheck incorporated the useful correction from older PR #143 and extended it through the consumer:

- `tests/test_throw_net_time_fetch.py` does exist. It covers confidence/content-length filters, novel-association matching and similarity ordering, arc type/quality filters, ProblemMemory routing, deduplication/capping and provenance.
- It does not assert exclusion of Tier-8, paused, locked or lower-tier retired belief endpoints, nor current-state eligibility of novel-association endpoints or arc provenance.
- `VoiceEngine._retrieve_candidates()` consumes `TimeFetch.run()` results and enriches belief candidates with tier/reinforce_count but does not recheck paused/locked/retired state. `_score_candidate()` applies a 0.5 tier score to non-T3–T6 candidates rather than excluding them; a sufficiently strong candidate can still clear the 0.6 minimum. `tests/test_voice_engine.py` compares T4 and T8 scores but does not assert hard exclusion.

This remains a policy/coverage gap, not an instruction to change retrieval. Confirm the canonical inactive-belief eligibility contract, then add end-to-end TimeFetch-to-VoiceEngine tests. The stale documentation branch #143 is superseded by the corrected current-main backlog entry G-52 in PR #260; its trace document was not merged wholesale.


---

## 33. G-70 speech trace continuity — merged implementation and remaining M0.5 evidence (27 November 2026)

The G-70 source-level speech-queue continuity gap is implemented and merged by **PR #261 — [causal provenance through speech playback](https://github.com/kron777/Nex_v5.0/pull/261)**.

- **Merge:** `cc8ae43652bdba919198ee4bb90fabbd8f05632f`; PR head `bed052c9d63422f52a9514325f74f113959db2a3`; base `e78773def4549f646257945e5886ec71a7837374`.
- **Scope:** `influence_trace.py`, `theory_x/stage6_fountain/crystallizer.py`, `speech/queue_consumer.py`, and `tests/test_speech_trace_bridge.py`.
- **Mechanism:** a process-local correlation registry keyed by belief ID, registered before queue insertion becomes visible; maximum 512 entries, one-hour TTL, one-shot consumption, and cleanup on failed insertion. The consumer emits parent-linked dequeue, synthesis, playback, suppression and terminal status/failure events.
- **Failure coverage:** explicit tracing for synthesis/playback failure and speaking/spoken/suppressed/failed status-write failures; registry concurrency, expiry, capacity, discard and trace-free fallback are tested.
- **Safety boundary:** no speech text/audio enters trace metadata; no schema, speech selection, queue ordering, cadence, synthesis/playback behaviour, flags or cognitive decisions were changed. The trace overlay remains default OFF. The registry is process-local and does not reconstruct lineage after restart.
- **Evidence limitation:** `spoken` means the blocking playback call returned without raising; it is not acoustic confirmation that a listener heard sound. No live L4 trace was captured.
- **Exact-head CI:** run `46020502376` passed **2,611 passed, 7 skipped, 45 subtests**, baseline OK. The mind-map verifier on the code-only branch still showed the P9 stale-anchor warning; its corrected source anchor was reverified by documentation-branch run `46020611137`, which passed **2,599 passed, 7 skipped, 45 subtests** with no P9 stale warning.
- **Disposition:** **G-70 source/test gap CLOSED. M0.5 acceptance remains OPEN** pending complete roadmap evidence, including authorised live L4 capture and paired semantic-equivalence evidence. No live runtime, speech device, database or feature flag was touched.


## 34. P9 source-anchor re-verification after daemon_kv schema insertion (27 November 2026)

The PR #261 exact-head mind-map check reported P9 as stale because `substrate/schema/dynamic.sql` changed on current main. A comparison of the prior and current schema blobs showed the entire change was an eight-line `daemon_kv` table insertion at the beginning of the file. The `held_tensions` definition itself was byte-for-byte unchanged and moved from lines 144–159 to 152–167. The P9 Harmonizer path and focused held-tension/retry tests were re-read. The source anchor and `last_verified` date were updated in the current documentation branch only; no P9 status or runtime behaviour changed. Documentation-branch CI run `46020611137` confirmed the corrected anchor: P9 no longer reports stale. The two missing-doctrine references and overdue P13 warning remain the only mind-map warnings.



## 35. WarrantPass boot-path documentation correction (27 November 2026)

The G-75 source review found a false statement in `WarrantPass`'s class docstring: it said the pass was constructed and started by `run.py`. The audited `run.py` source constructs and starts `WarrantRecorder` behind `NEX5_WARRANT_RECORD=1`, but contains no WarrantPass construction/start. `WarrantPass.start_loop()` separately checks `NEX5_WARRANT=1`. PR #262 merged as `c9e25d7cf85659e80053f5fe75928ee71486a141`; it corrects the docstring only and does not wire the pass or alter either flag. G-75 remains open because the intended record-only versus scoring lifecycle still requires owner clarification.



## 36. Current-main update after Warrant and speech-trace merges (27 November 2026)

PR #262 merged as `c9e25d7cf85659e80053f5fe75928ee71486a141`, correcting the WarrantPass class docstring without wiring or activating it. PR #261 merged as `cc8ae43652bdba919198ee4bb90fabbd8f05632f`, closing the G-70 speech trace source/test gap. The exact-head PR #261 suite passed **2,611 passed, 7 skipped, 45 subtests** (run `46020502376`). The G-75 lifecycle question and complete M0.5 acceptance remain open. The P9 stale-source warning was cleared after its schema line-anchor correction; documentation-branch run `46020611137` passed **2,599 passed, 7 skipped, 45 subtests**. The two missing doctrine files and overdue P13 unblock remain visible warnings, not silently repaired. This manual snapshot is pinned to current main `cc8ae43652bdba919198ee4bb90fabbd8f05632f`.



## 37. Current-main reconciliation and Claude first-read handoff (27 November 2026)

**Evidence snapshot:** `main` at `80c30b6cc649bb9ce46fd6fdc06bf4afbc9f57c5`. This is the merge commit for PR #263, which reconciled `INDEX.md`, the verified defect backlog, Phase 0 handoff, ADR-001 and the mind-map after the G-70 merge. The five-file documentation reconciliation is merged; it does not alter runtime code, frozen specifications, roadmap, feature flags or Gate 0.

### Manual authority and unresolved source material

This manual is an orientation and evidence index, not authority to create or reinterpret project policy. The consolidated S-01–S-25 register remains frozen. The roadmap and phase gates remain controlling for authorization. Source proves what the repository currently does; it does not by itself prove that the behaviour is intended.

The separate user-authored **NEX v5.0 Development Proposal V2.1** and its approval record remain an unresolved authority dependency. A recursive path inventory of the current `main` tree found no file whose path identifies that proposal. Earlier Library retrieval also did not establish the authoritative original or approval record. This means **not located**, not proven nonexistent. Do not reconstruct the proposal from memory, summaries, later implementation, `SPECIFICATION.md`, or this manual. Do not treat an unapproved proposal as an approved amendment.

### G-58 — Goal lifecycle contract remains unresolved

The current-main source finding is unchanged: `GoalManager.open()` creates goals with `state='open'`; its `list_open()` and `get_active()` methods select that state. `CoherenceGate._load_context()` queries `state='active'`. The focused Gate test helper seeds `active` directly and therefore does not exercise the normal GoalManager creation path. No normal `open` → `active` transition was established in the reviewed source.

This is a verified producer/consumer mismatch, but **the intended lifecycle semantics are not established**. Do not fix it by changing the writer to `active`, changing the Gate query to `open`, adding an automatic transition, migrating stored rows, or broadening the meaning of either state until the authoritative lifecycle rule and approval are recovered. The next valid engineering step is to obtain the exact V2.1 text and approval evidence, map its relevant clauses to each state and transition, then add a GoalManager-to-CoherenceGate integration test that encodes the approved contract. If the authority remains unavailable, keep G-58 open and document the limitation; do not guess.

### Current engineering boundary

- **PR #264** was superseded and closed because its base was pre-PR #263 main (`cc8ae43652bdba919198ee4bb90fabbd8f05632f`). Its exact-head full-suite run `46023260805` eventually passed, but that result did not cover the post-#263 base. **PR #266** replays the same two-file provenance-erosion keyset pagination fix and regression tests on current main `edb869af154a33cd77df5ad9bdf010d3e6ab06a2`; it is draft and awaits its own exact-head full-suite result. The behavioural impact remains material: previously starved beliefs may advance on a future six-hour cycle. Do not report #266 as validated or merged.
- G-69 remains held for Gate 0 review. G-73/G-74/G-75 remain open lifecycle/eligibility questions. The two missing doctrine references and overdue P13 unblock remain visible mind-map warnings.
- PR #263's merge is a documentation integration, not a Gate 0 approval. Gate 0 remains pending founder review; Phase 1 remains unauthorized.

### Claude first-read protocol

For a fresh independent review, read in this order: this `INDEX.md` (especially the latest status and evidence protocol in §39); `PHASE0_HANDOFF.md` (especially its latest status block); `NEX_PHASE0_VERIFIED_DEFECT_BACKLOG_2026-11-27.md` (check each finding's source SHA); `ADR-001.md`; then the exact frozen specification/register and Master Roadmap v3.0 from their authoritative locations. `NEX_REPOSITORY_REALITY_REPORT.md` and `NEX_ARCHITECTURE_CROSSWALK_v2.md` are historical source snapshots at `ae406fa8fcb1abdf25cdf4ae1bd65333e1148ca8`, not current-main audits; use them as maps and independently revalidate every relevant claim against the current checkout before relying on them.

Ask Claude to independently locate the original V2.1 proposal and approval record, identify the exact goal-lifecycle clauses, and return verbatim clause references plus the evidence establishing approval. If it cannot locate them, it must say so rather than infer the rule. Claude should then independently verify G-58 against current source and tests, distinguish confirmed implementation from intended semantics, and propose the smallest test-first reconciliation. No state semantics, policy, schema, live database or runtime change is authorized by this handoff.

The continuing work method is research → bounded implementation where authority permits → rescan changed code and surrounding dependencies → record evidence, consequences and newly exposed gaps → update this manual and backlog. Keep provisional hypotheses separate from verified facts and actively test disconfirming explanations.


## 38. Provenance erosion pagination replay corrected to the post-manual mainline (27 November 2026)

The prior §37 snapshot recorded PR #264 as based on the current post-#263 mainline. A later PR metadata and commit-graph recheck disproved that: #264's merge base was `cc8ae43652bdba919198ee4bb90fabbd8f05632f`, before the PR #263 documentation reconciliation. Its exact-head full-suite run `46023260805` subsequently completed successfully, but it is evidence for that older head/base only.

PR #264 was closed as superseded. **PR #266** replays the same source and regression-test changes on current main `edb869af154a33cd77df5ad9bdf010d3e6ab06a2`. It is draft, with exact-head CI pending. The source change remains bounded keyset pagination; the behavioural consequence remains that beliefs previously starved beyond the first 500 may now advance at the next scheduled erosion pass. The undo log is audit metadata, not automatic rollback. Keep #266 separate for exact-head verification and review; no live state was accessed or changed.

This correction illustrates the manual's evidence rule: a passing workflow on a PR head does not establish that the PR is based on the latest mainline. Verify both the exact tested SHA and its merge base before calling a replay current-main validated.


## 39. Claude comprehension, evidence freshness and current-main status ledger (27 November 2026)

**Authoritative repository snapshot checked for this update:** `main` at `9f5a9f0b476716b6a6fd0a39aa3cf3041a3a4465`. This is the post-PR #267 mainline. This section supersedes any earlier statement in §§11–38 that describes a different SHA as "current", "latest", "open", "pending", "in progress" or "merged". Earlier sections are retained as chronological evidence records, not silently rewritten into a false continuous snapshot.

### Read this manual correctly

NEX has several different kinds of authority and evidence. Do not collapse them:

1. **Founder-approved governance:** the Master Roadmap v3.0, frozen consolidated S-01–S-25 register and explicitly approved decisions control scope and gates. This manual cannot amend them.
2. **Implementation fact:** current source at a named commit proves what code is present. It does not prove that the behaviour is intended, enabled on a host, or effective.
3. **Test evidence:** a green test run proves only the exact tested commit and test scope shown by that run. It does not prove a different PR head, current main, deployment, live operation or user-visible effect.
4. **PR state:** distinguish open/closed, merged/unmerged, draft/ready, base SHA, head SHA, merge base and exact-head CI. A PR description is a claim, not independent proof of its base or status.
5. **Host/runtime evidence:** process state, service configuration, actual flags, database contents, model digest, devices and live traces remain UNKNOWN unless separately collected with authorization.
6. **Hypothesis / recommendation:** label these explicitly. Never turn a source observation or test fixture into a policy decision.

### Evidence freshness rule

For every substantive claim Claude repeats or changes, record: source path and line/function anchor; exact source commit; test path and exact test result/run ID where applicable; whether evidence is static source, fixture test, CI, host observation or founder approval; known counter-evidence; and last verification date. When main advances, re-check the affected source paths and tests. If not rechecked, label the finding **historical snapshot — revalidation required**, not "current". Never update a date or SHA merely to make a document look fresh.

### Current PR and Gate ledger (verified from GitHub metadata at this update)

| Item | Verified status | Interpretation |
|---|---|---|
| PR #267 | Merged to main as `9f5a9f0b476716b6a6fd0a39aa3cf3041a3a4465` | Documentation/evidence correction only |
| PR #268 | Open, draft; base `9f5a9f0b476716b6a6fd0a39aa3cf3041a3a4465`; head `8b8ffaff27e298ff96dd4a09452ac14067dc4916`; exact-head run `46024945847` in progress at last check | Current-main replay of provenance-erosion pagination; do not call validated or merge until exact-head full-suite completes and behaviour impact is reviewed |
| PR #266 | Open, draft, based on superseded `edb869af154a33cd77df5ad9bdf010d3e6ab06a2` | Superseded by #268; do not treat its CI as validation of #268 |
| PR #259 | Open, unmerged; base `e78773def4549f646257945e5886ec71a7837374`; head `9686fa6da7e835a149f31b516a5ff7a731c3a8b0`; diverged from current main (current main is 5 commits ahead, PR branch 2 commits ahead of the common base) | SurpriseLoop loss-safe delivery proposal is not a current-main replay. It remains Gate 0 HOLD and requires rebase/replay plus fresh exact-head CI after founder approval; do not merge/deploy |
| PR #255 | Closed, unmerged | Older SurpriseLoop attempt; not current implementation evidence |
| PR #261 | Merged | G-70 source/test continuity gap closed; M0.5 acceptance remains open |
| PR #262 | Merged | WarrantPass docstring correction only; no WarrantPass activation |
| PR #265 | Merged | Manual/Claude handoff reconciliation |
| PR #267 | Merged | Corrected evidence snapshot and handoff |
| G-58 | Open — intended goal lifecycle unresolved | Recover V2.1 original and approval before changing `open` / `active` semantics |
| G-69 | Gate 0 HOLD | No SurpriseLoop behaviour-changing merge/deployment |
| G-73/G-74/G-75 | Open | Keep as evidence/lifecycle questions until their specific dispositions are verified |
| Gate 0 | Pending founder review | No Phase 1 authorization |
| Phase 1 | Not authorized | No inference from CI or documentation merges |

**PR #259 ancestry check:** comparing current main to its head yields a diverged graph, not a current-main PR. Its PR body says it replays after #256, but the actual GitHub base SHA remains the earlier #256 merge. Trust the graph metadata, not the prose. The implementation is not on main by virtue of the PR being open.

**PR #268 CI status:** the disposable test image built successfully; the "Verify sandbox and run full baseline suite" step was still running. No final test count or pass/fail conclusion was available at this update. Re-query the exact head SHA and run ID before making a claim.

### Snapshot status of companion evidence documents

- `NEX_REPOSITORY_REALITY_REPORT.md` and `NEX_ARCHITECTURE_CROSSWALK_v2.md` were last audited at `ae406fa8fcb1abdf25cdf4ae1bd65333e1148ca8`. Current main is 44 commits ahead of that source snapshot. Their contents are now **historical orientation**, not a current-main reality certification or fully current architecture map. Revalidate affected source before using their claims. Do not change their source SHA metadata to current without actually repeating their audits.
- The verified defect backlog's header snapshot is now current main for navigation, but individual findings have different evidence dates/SHAs. Each finding retains its own source evidence boundary; revalidate before claiming it is still current.
- Sections 11–38 are preserved as a dated engineering history. Their old PR states, test counts and SHAs are not live status. Use this §39 ledger plus GitHub metadata for current state.

### Instructions to Claude — perform a comprehension check before coding

First, summarize the authority hierarchy and current status above in your own words. Then independently verify, without relying on this prose alone:

1. Resolve the current `main` SHA and compare it with each PR base/head/merge commit.
2. Re-query PR #268's exact-head workflow run; if still running, wait. If failed, inspect logs and repair on the same latest-main base. If passed, inspect the full patch, failure paths, query semantics and undo lineage; do not merge merely because CI is green.
3. Verify PR #259's diverged ancestry and preserve the G-69 Gate 0 hold. Do not rebase it into a mergeable state or change behaviour without founder approval.
4. Re-read GoalManager, CoherenceGate and their tests for G-58. Recover the exact Development Proposal V2.1 and its approval evidence from the founder's available sources; quote clause and page/section references. If unavailable, report **not located** and leave semantics unchanged.
5. Revalidate any reality-report or crosswalk assertion used for a new engineering decision against current source and tests.
6. Report discrepancies between this manual and independent findings before editing. Preserve the frozen S-01–S-25 register and roadmap.

Claude's deliverable should be an evidence table with: claim, source SHA, source anchor, test/run, evidence class, confidence/limitation, contradiction check, and disposition. It should separately list founder decisions required. Do not claim that you have contacted the founder or another model; this repository handoff is an instruction, not a message sent to Claude.

### Next research–development–observation cycle

After the comprehension check, continue with one bounded, authorized issue at a time: inspect → state the hypothesis → seek disconfirming evidence → implement only where authority permits → run focused tests and exact-head full baseline → rescan changed code and callers → record newly exposed dependencies and behavioural consequences → update this manual/backlog/handoff. Stop before any unresolved founder-policy or Gate 0 boundary. A prestigious result is a reproducible, understandable and governable system, not a large change count.


## 40. Current-main revalidation: G-65 and G-76–G-79 (27 November 2026)

**Authoritative source snapshot:** `main` at `90ffd57c75b33eff161ea33e29388e0732f0290e` (post-PR #269, with PRs #270 and #271 already merged). This section supersedes §39 for the current status of the PR sequence below and for the G-65/G-76–G-79 findings. Sections 1–39 remain chronological records; do not reinterpret their former status statements as current.

### Merge and exact-head CI ledger

| Item | Verified repository state | Exact evidence |
|---|---|---|
| PR #269 — manual/evidence reconciliation | Merged as `3e7f0f35ccc58519f57ae4fd2e13b1f688f688a3` | Exact head `493f3e04889df62f33f7d23cf5c81e2f65a596d9`; run `46034624423`: **2,629 passed, 7 skipped, 45 subtests; baseline OK**. Documentation only. |
| PR #270 — BeliefPromoter concurrency | Merged as `d2a5c107019d79276879f3ade6ebefd348686e36` | Run `46032636987`: **2,624 passed, 7 skipped, 45 subtests; baseline OK**. |
| PR #271 — Warrant promotion-history decoding | Merged as `77d4cd89015ebf605c9e5ec6af994a28126f6ed5` | Exact head `c319ae788689c83e52d38f0e6e24cb6ae437805e`; run `46032708456`: **2,629 passed, 7 skipped, 45 subtests; baseline OK**. |
| PR #272 — Expectations `_learn` compare-and-set | **Merged** as `90ffd57c75b33eff161ea33e29388e0732f0290e` | Exact head `67fcf46a84bcfae5b5a309502680fffe8bb347b8`; run `46035516300`: **2,632 passed, 7 skipped, 45 subtests; baseline OK**. The merged commit is now on current main. |

All four changes are present on the stated main snapshot. PR #272's exact-head test passed before its squash merge; its fix is now present on main. The merge sequence and tested trees were checked against their exact commit identities.

### G-65 — Expectations is boot-reachable; prior “no boot invocation” claim superseded

The earlier G-65 activation statement based on main `99ae476` said no boot invocation had been found. That conclusion is superseded by the current source chain:

- `run.py:511–514` starts `SelfPredictionLoop` when `NEX5_SELF_PRED=1`.
- `theory_x/stage_world/self_prediction.py:1149–1154` checks `reconciler_on()` inside `SelfPredictionLoop.tick()` and calls `expectations.reconcile()`.
- `theory_x/stage_world/expectations.py:126–127` reads the `NEX5_RECONCILER` gate; `reconcile()` reaches `_learn()` when `learning_on()` is true.
- The tracked `nex_keepalive.sh:218–219` launch command sets `NEX5_SELF_PRED=1`, `NEX5_RECONCILER=1` and `NEX5_EXPECT_LEARN=1`.

Therefore the Expectations reconcile/learning path is **launcher-armed and boot-reachable in the tracked configuration**. This is source/configuration evidence, not host observation: whether the host currently uses that launcher, whether the process is running, and the effective inherited environment remain **UNKNOWN**. Do not repeat the older “dormant/no boot invocation” conclusion as current.

### G-76 — Provenance erosion advances on reinforcement, not ordinary use (OPEN / founder decision)

- **Sources on this snapshot:** `theory_x/stage3_world_model/erosion.py` (`THRESHOLDS`, `record_use()`, `record_reinforce()`, `_erosion_check()`, `erosion_pass()`); `theory_x/stage3_world_model/promotion.py:118–182`.
- `record_use()` increments `use_count`, then calls `_erosion_check()`. The checker reads and compares `reinforce_count`, not `use_count`. Ordinary use therefore does not itself advance the erosion stage.
- `record_reinforce()` increments `reinforce_count` and invokes the same checker. The reviewed caller inventory found its runtime call at `BeliefPromoter.corroborate()` after a corroboration promotion (`promotion.py:182`). The stage thresholds are 10 for `external`, 30 for `nex_absorbed`, and 80 for `nex_integrated`; `nex_core` has no further threshold.
- The erosion module docstring says “through use and reinforcement”, which overstates the current mechanism. The verified implementation is reinforcement-count driven, with reinforcement currently tied to corroboration promotions. No historical maximum or live population estimate is asserted here.
- **Disposition:** OPEN for founder clarification of intended semantics. Do not silently change the counter, thresholds, stage transitions or confidence bump. No runtime/database state was inspected or changed.

### G-77 — BeliefPromoter stale-transition race (CLOSED by PR #270)

- **Source:** `theory_x/stage3_world_model/promotion.py`; tests: `tests/test_promotion_atomicity.py`.
- `corroborate()` now performs the read, threshold decision and tier/count write in one canonical beliefs-Writer transaction, preventing lost increments and duplicate threshold-crossing promotions. The decay path constrains its write to the snapshot tier, unlocked state and unchanged idle cutoff; decisive contradiction performs its read/decision/write transactionally.
- **Validation:** PR #270 merged as `d2a5c107019d79276879f3ade6ebefd348686e36`; run `46032636987` passed **2,624 tests, 7 skipped, 45 subtests** with baseline OK.
- **Scope:** atomicity and stale-write protection only; corroboration thresholds, promotion/demotion policy and cadence are unchanged.
- **Correction (29 November 2026 — production wrapper boundary, PR #496):** PR #270's atomicity fix is verified for a raw canonical `Writer`, but production boot wraps the beliefs Writer in `TaggingBeliefWriter` (`run.py:163-164`; `gui/server.py:975-976`). The wrapper does not forward `transaction()`.
  - The production `BeliefPromoter.corroborate()` path raises `AttributeError` and is caught; no corroboration increment, promotion, edge or provenance-erosion reinforcement commits.
  - `decisive_contradiction()` returns `False` without demotion; `prose_stats.build()` cannot refresh `token_prose_stats`.
  - Forwarding `transaction()` alone would expose the separate tier-8→7 resurrection path after Harmonizer retirement. The wrapper fix and that tier semantics require founder decisions; no runtime repair is authorised.
  - PR #496 test-only exact-head workflow `46289206034` passed **3,091 passed, 7 skipped, 5 xfailed, 86 subtests**; sandbox and baseline passed. The 12-case characterization includes the real production `build_world_model()` factory with the wrapped Writer and bounded worker cleanup.
  - **Disposition:** PR #270 closes the raw-Writer stale-transition race only. The production wrapper compatibility gap remains **OPEN / source-confirmed**; host revision and live frequency remain UNKNOWN. See `research/NEX_G77_WRITER_PROXY_PRODUCTION_FACTORY_TEST_BOUNDARY_2026-11-29.md` and PR #496.

### G-78 — Warrant survival ignored the stored promotion-history representation (CLOSED by PR #271)

- **Source:** `theory_x/stage_warrant/warrant.py::_promotion_events()` and `_survival()`; tests: `tests/test_warrant_promotion_log_format.py`.
- The producer appends `json.dumps(event)` as SQLite TEXT inside `json_insert`, so real `promotion_log` arrays contain JSON-encoded strings. The prior consumer expected object elements and could therefore fail to interpret actual promotion/decay/contradiction history. The fix decodes both string and object forms, skips malformed individual elements without discarding valid events, and orders decoded events by timestamp.
- Tests cover object/stored-format parity, malformed elements and a row written by the real BeliefPromoter.
- **Validation:** PR #271 merged as `77d4cd89015ebf605c9e5ec6af994a28126f6ed5`; exact-head run `46032708456` passed **2,629 tests, 7 skipped, 45 subtests** with baseline OK.
- **Disposition:** CLOSED on current main.

### G-79 — Expectations learning could overwrite a concurrent confidence change (CLOSED by PR #272)

- **Original source defect (main `3e7f0f3`, before PR #272):** `theory_x/stage_world/expectations.py::_learn()` read confidence and later issued an unconditional absolute update. A competing writer between those operations could be overwritten, while the learning log recorded a stale `before` value; a belief locked after the read could also be changed.
- **Fix merged in PR #272 as `90ffd57c75b33eff161ea33e29388e0732f0290e`:** compare-and-set update constrained by belief ID, the confidence value read, and `COALESCE(locked, 0)=0`; retry/re-read/re-decide at most three times. Deleted or newly locked rows are left alone; persistent contention is bounded and not logged as an applied transition. Learning-log entries are emitted only for transitions that actually applied. The factor, clamps, cap policy and existing beliefs-before-conversations commit ordering are preserved; no cross-database atomicity is claimed.
- **Tests:** three race regressions fail on unmodified main for the intended reasons; mutation checks show the confidence guard, lock guard and retry are each detected. The focused local suites passed 154 tests after the fix (the original implementation left the three new race tests failing).
- **Exact-head CI:** PR #272 head `67fcf46a84bcfae5b5a309502680fffe8bb347b8`, run `46035516300`: **2,632 passed, 7 skipped, 45 subtests; baseline OK**. The tested head was squash-merged as `90ffd57c75b33eff161ea33e29388e0732f0290e`.
- **Practical activation qualification:** the `_learn()` path is boot-reachable under the tracked launcher (see corrected G-65). The competing writers are not all currently armed by that launcher: the learning-guard subtraction flags are absent, `revert_subtraction()` has no runtime caller, and erosion's confidence bump occurs only on a stage advance (see G-76). Thus this is preventive persistence/ledger hardening, not evidence of an observed live race. Host-effective state remains UNKNOWN.
- **Disposition:** CLOSED on current main by PR #272. No new flags were enabled and no live state was touched.

### Current boundary and next decision

- Gate 0 remains pending founder review; Phase 1 remains unauthorized. G-69 / PR #259 remains an explicit Gate 0 HOLD and must not be merged or deployed.
- The frozen consolidated S-01–S-25 register and Master Roadmap are unchanged. This section records implementation/evidence facts; it does not decide the G-76 policy question or authorize runtime activation.
- PR #272 has been reviewed and merged after exact-head CI passed. Next engineering decision: obtain founder clarification on whether provenance erosion is intentionally reinforcement-only or should include ordinary use. Keep host/runtime evidence UNKNOWN until collected through the authorized Phase 0 process.


## 41. Post-#274 merge verification and MIND_MAP freshness recheck (27 November 2026)

**Current main:** `e4f439e6aef4383795ccc7e3e29b1d242ed0f98c`. PR #274 was squash-merged after exact-head CI passed on `3487a300ebfcb59e7e1d2b5d995d265eb2705814` (run `46037202834`): **2,632 passed, 7 skipped, 45 subtests; [baseline] OK**. The sandbox probe passed. The four documentation files were re-fetched from main after merge, and the plain-text manual body remains byte-identical to this INDEX.

### MIND_MAP verifier status

The same exact-head CI run executed `python mind_map/mind_map.py --check --verify` and reported:

- **30 nodes, 0 unverified, 14 dark, 2 blocked.**
- **No STALE source-drift warnings** were emitted.
- Two missing doctrine references remain: `VIRTUE_SLATE.md` and `mental_factors_inventory_alobha_spec.txt`.
- The `p13_finitude` `UNBLOCK 2026-11-21` marker remains past due.

This resolves the stale-source component of backlog E-05. The residual missing-source warnings remain governed by D-03; do not fabricate or silently remove the missing doctrine references. The P13 marker is deliberately retained as a warning, not authorization to rearm the chat workspace. The 14 dark and 2 blocked counts are node-state descriptors, not test failures or permission to activate features.

### Boundary

PR #274 changed documentation/evidence only. No MIND_MAP nodes, doctrine files, runtime flags, live databases, frozen S-01–S-25 specification, Master Roadmap, Gate 0 decision or Phase 1 authorization changed. Gate 0 remains pending founder review; G-69 / PR #259 remains HOLD.


## 42. Phase 0 system research continuation (27 November 2026)

**Research evidence snapshot:** `14873c10673760b8adbbf6fb0076226d1c97ffa4` (before PR #279). Current main additionally includes PR #279 at `8d2121d121931d37afcb1c3d23d27e7ccc9145d1` and PR #280 at `f03a3d2e7b9c71801e44be73cf728c01cb791c9d`. The selected-path research report is `NEX_PHASE0_SYSTEM_RESEARCH_2026-11-27.md`.

PR #275's mind-map freshness update, PR #276's RDO generated-cycle exclusion and PR #277's keepalive path portability fix are merged. Their exact-head full baselines passed respectively at 2,632, 2,634 and 2,636 passed tests (7 skipped, 45 subtests; baseline OK). PR #276 also has a passing post-merge main run. PR #277 preserves current main's `MOLTBOOK_DRY_RUN=1`. PR #279 moves the scheduled prose-statistics rebuild onto the shared beliefs Writer/Reader path; exact-head run `46044361663` passed 2,638 tests, 7 skipped, 45 subtests, baseline OK. Post-merge main run `46045384807` also passed 2,638. PR #280 hardens Writer shutdown/submission ordering; exact-head run `46045754339` passed 2,640 tests, 7 skipped, 45 subtests, baseline OK. It is merged as `f03a3d2e7b9c71801e44be73cf728c01cb791c9d`; post-merge main CI is in progress.

### Current source research

- G-80: reanimation is marked in SQLite before the pending handoff is durably delivered; a process loss can strand a reanimated row.
- G-81: Fountain's total-fire counter and ClockRunner's notified-fire counter count different event populations.
- G-82 is folded into G-73: the same oldest 50 dormancy rows are reselected on each scan, starving later rows; ClockRunner and DiversityLoop own separate scanners. `wake_one()` also lacks final eligibility filters. Old PR #102/#145 proposals are not current-main fixes.
- G-83: Metacognition can re-emit the same unacknowledged groove alert on successive Chat turns, while stillness counts event rows.
- G-84: shutdown still does not quiesce or join all producers before closing Writers; PR #280 fixes the Writer late-submit/timeout race, but the application-level producer shutdown gap remains.
- G-85: SignalToProblem's primary signal-to-problem tick remains a direct-write, split-commit path across two databases. PR #279 migrated the separate hourly prose-statistics rebuild to the shared Writer/Reader; the primary G-61 persistence gap remains open.
- G-86: SignalReaper's preservation allowlist has drifted from SignalToProblem's current promotable types.
- G-87: Moltbook dry-run suppresses non-GET requests but still reads remotely and can persist simulated sends as real `posted`/`sent` states.
- G-88 is closed by PR #277 (keepalive path portability); host service identity remains unknown.
- G-89 is closed by PR #276 (RDO generated `.cycles` records excluded from source-evidence searches).
- G-90: social silence is not yet modeled as a contextual social act; response latency and internal stillness mechanisms are not substitutes.

The RDO capability boundary and version-precedence questions are recorded in the research report. It remains an external advisory tool, not part of NEX runtime; its current objective intake requires externally supplied seed obligations and reconciliation signatures.

### Validation and limits

The latest mind-map CI check reports 30 nodes, 0 unverified, 14 dark, 2 blocked, no stale-source warnings, two missing doctrine references and the overdue P13 marker. PR #279 closes only the auxiliary prose-statistics direct-write path; SignalToProblem's primary cross-database signal/problem transaction remains open under G-85/G-61. PR #280 fixes the shared Writer lifecycle subproblem, not the missing global shutdown coordinator. No runtime, host service, live database or external API was inspected. No cognitive policy, feature flag, MIND_MAP node, frozen S-01–S-25 register, Master Roadmap or Gate 0 decision changed. Gate 0 remains pending; Phase 1 remains unauthorized.


### G-91 — RDO objective context is stored but not yet enforced

The intake preserves intent, scope, constraints, exclusions and acceptance criteria, but the current cycle runner receives only the original text, assumptions, caller-supplied seed obligations/relationships/signatures and expansion depth. Those other fields are not translated into plan obligations or checked against proposed work packages. RDO remains advisory; this is a capability gap, not an execution incident. See the Phase 0 research report and verified backlog.


### RDO v1.4 implementation audit

The current RDO has a working Extrapolator vertical slice, graph intelligence and partial OFT, but not the full v1.4 Interface Tension Profile, performance margins, capacity/headroom, operating envelopes, Pareto/net-value assessment or all twelve adversarial cases. See [RDO v1.4 implementation gap audit](rdo/RDO_V1_4_IMPLEMENTATION_GAP_AUDIT_2026-11-27.md). v1.4 is the working basis; v1.3 is historical.


## 43. RDO and Watcher mainline development update — 28 November 2026

### Merged implementation

The following bounded changes are now on `main`:

- **PR #341 — directed-cycle identity:** Watcher now preserves distinct directed feedback-cycle paths and produces deterministic cycle ordering rather than collapsing cycles by node membership alone.
- **PR #342 — ledger consistency:** Watcher validates evidence-reference containers and does not advance in-memory ledger state until the append has succeeded.
- **PR #339 — observed failure evidence:** RDO can preserve a typed, measured failure observation against an exact dependency relationship, including both canonical graph endpoints, observation window, operating-envelope context and evidence provenance. This remains distinct from structural failure-path candidates.
- **PR #343 — context review workflow:** Stage 7 now records digest-bound, append-only context-mapping and acceptance-criterion review events in its existing decision ledger. The independent Watcher verifier validates these event types against the immutable handoff manifest and event history.

The earlier #338 evidence-reference guard and #340 typed UNKNOWN-first objective-context records remain part of the same foundation. These changes are advisory/planning/evidence work; they do not enable NEX runtime execution, modify runtime flags, deploy code or promote cloud evidence into host observations.

### Verification evidence

Exact-head full-suite CI passed for the two larger new slices:

- **PR #339:** 2,819 passed, 7 skipped, 45 subtests passed. The mind-map verification completed with 30 nodes and 0 unverified nodes.
- **PR #343:** 2,812 passed, 7 skipped, 45 subtests passed. The mind-map verification completed with 30 nodes and 0 unverified nodes.

The mind-map check still reports existing warnings for missing doctrine source files `VIRTUE_SLATE.md` and `mental_factors_inventory_alobha_spec.txt`, plus the overdue P13 finitude unblock. These warnings were not introduced by these PRs and were not treated as successful completion of those doctrine tasks. Post-merge mainline CI for the combined tree is tracked separately.

### Integrity and authority boundaries

- Original planning fields and the handoff manifest are not rewritten. Observed failure evidence is appended to the CycleRecord's trailing `observed_failure_evidence` field; context mappings and criterion reviews are appended to the separate handoff event ledger.
- Handoff review events are bound to the exact manifest digest and hash chain.
- Reviewer/verifier attribution is caller-supplied and explicitly not identity-authenticated.
- Context mapping requires canonical obligation keys from the exact handoff. Criterion verification requires a prior reviewed mapping; the append re-checks that mapping under the ledger lock.
- A pending criterion has no verifier, confidence or verification timestamp. Passed, failed and not-applicable outcomes require evidence references, verifier attribution, confidence and a timezone-aware timestamp.
- Criterion verification is not overall human acceptance. The Watcher continues to report test verification as not authorized and runtime observation as host-only UNKNOWN unless independent host evidence exists.
- No frozen S-01–S-25/M1.8 specification content was changed.

### Stage-2 clarification — already implemented and regression-tested

The earlier suggestion to rerun the Stage-2 belief-development slice as an open task is superseded by the current repository evidence. `rdo/STAGE2_EXTRAPOLATOR_MVP.md` documents the belief-decay objective and its reuse of the existing Extrapolator, reconciler and CycleStore. `rdo/tests/test_stage2_extrapolator_mvp.py` includes a fresh Python subprocess that reloads the persisted cycle and checks its counts, frontier and native-planning kind. It also checks that fixture reviews do not write reusable patterns without an authorised review. The #339 and #343 exact-head full-suite runs passed this test suite.

This is isolated repository/test-store verification, not a live belief-database or host-runtime claim. Preserve the Stage-2 regression as a baseline; do not duplicate its implementation.

### Updated gap assessment

**G-91 — objective-context evidence resolution (partially closed).** Typed context requirements existed in #340. PR #343 adds a structured, caller-attributed mapping and criterion-review workflow, and the independent Watcher now validates it. Remaining gaps: mappings are still human-supplied; evidence references are not dereferenced or independently authenticated; mappings do not automatically generate new obligations or feed a subsequent planning cycle; and no execution authority is implied.

**G-92 — first-level decomposition and novel-kind rule development (open).** The repository's objective intake requires externally supplied seed obligations, and `run_cycle` begins from those seeds. The Extrapolator uses a finite static rule catalogue; a novel obligation kind is surfaced at the frontier when no rule exists. PatternMemory records applicable lessons and disconfirmations, but it does not create or promote executable expansion rules. Consequently, the repository provides recursive expansion of a supplied seed graph, not a self-contained raw-idea-to-complete-build decomposer. The external LLM/human seed-proposal boundary is explicit and can be used by ChatGPT, but it is not an integrated provider.

The next safe capability is a provider-neutral candidate-seed and candidate-rule proposal lifecycle: preserve alternative interpretations, assumptions, evidence needs, applicability, exceptions, disconfirmations, provenance and tests; require review/approval before a candidate rule enters the active versioned catalogue; never promote a rule solely because a pattern appeared repeatedly.

**G-93 — feedback-loop measurement/review update path (open).** `assess_system` already creates a `FeedbackLoopAssessment` for each detected influence cycle, serializes it into `TensionAssessment.dimensions.feedback_loop_assessments`, and persists it within `CycleRecord.tension`. Topology and UNKNOWN-first stability placeholders are therefore already preserved. Missing: a traceable way to append measured dimensions and independently reviewed stability evidence to that existing record; no CLI/API path currently accepts those updates. It does not calculate stability, gain, damping or thresholds. Next: add an evidence-bound update path that preserves original topology, validates measurement evidence/provenance, and leaves stability UNKNOWN unless a separately reviewed assessment is supported. Do not invent thresholds or stability verdicts.

### Next bounded development sequence

1. Confirm the post-merge mainline CI run for the combined #339/#343 tree.
2. Build a traceable end-to-end single-objective case: original idea and externally supplied seed proposal → objective intake → recursive expansion → context mapping → criterion verification → Stage-7 handoff → independent Watcher verification. Keep planning review distinct from execution and acceptance.
3. Design the candidate expansion-rule proposal/approval lifecycle for novel kinds, preserving disconfirming evidence and preventing automatic promotion.
4. Integrate FeedbackLoopAssessment into CycleRecord with legacy-load compatibility, UNKNOWN-first defaults and measured-evidence validation; do not calculate ungrounded stability scores.
5. Preserve the already implemented Stage-2 belief-development and fresh-process CycleStore-resume tests as regression baseline; focus next on novel-kind rule proposals and the raw-idea-to-handoff boundary rather than rebuilding Stage 2.

This update records implementation evidence and remaining capability boundaries; it does not amend the frozen specification/register.


## 44. One-pen census, G-78 validation consequence and persistence corrections (28 November 2026)

**Evidence snapshot:** `main` at `60cc178ba1f3c895651c86ad95345c98fd5a2198`. Source and fixture-test evidence only; host and runtime state remains **UNKNOWN**.

### One-pen census (G-61)

`tools/one_pen_census.py` is a read-only static scan, run with `python tools/one_pen_census.py`. It lists every write-capable `connect()` call site outside `substrate/` and the tests, and classifies each by write SQL in the enclosing function, by whether the connection is handed off, and by whether it is runtime code or a script. It found 112 sites:

- **Pre-merge baseline at `a6d08405`:** `signal_to_problem_tick()` was the only boot-reachable direct writer to the six substrate databases; PR #347 has since corrected that path. The census must be rerun on current main before making a current-count or reachability claim.
- **Documented exception:** `strikes/catalogue.py` writes its separate `strikes_catalogue.db` directly, by design. The open governance question is whether SPECIFICATION.md §8 should also cover non-substrate databases.
- **Present but not reachable at boot:** `groove_breaker`, `value_drift_monitor`, the `genius_provenance_tag`/`source_identity` backfills, `prose_stats.build_direct`, a `hot_observer` demo, and 10 script or tool sites.
- **Read through a non-read-only connection:** 68 runtime sites. Another 7 hand their connection off, and all of those were traced to readers except the strikes catalogue. This is hygiene, not a one-pen write.

The scan is a heuristic over source text, so its limits are recorded in backlog G-61. `tests/test_one_pen_census.py` pins the classification rules and the documented exception.

### G-78 consequence

`warrant_validate` gates on the composite warrant, of which survival is 35%. Before PR #271, survival ignored promotion history. Every earlier `warrant_validate` verdict therefore rests on history-free survival, including the failed gate that G-75 refers to.

A read-only host re-run needs founder authorisation.

### Merged persistence corrections (exact-head CI green before merge)

- **PR #347 — G-85: SignalToProblem one-pen, recoverable two-file order.** Merged as `8d6bc95d387687ed470713467d8779d09479e11d`.
  - Exact head `f84e1ada956386945bc7aaaa83ec30d6c3c3bf12`, run `46089697232`: 2,841 passed, 7 skipped, 45 subtests; baseline OK.
- **PR #348 — G-84 step 1: `AppState.close()` quiesces the dynamic loops before the Writers close.** Merged as `321a156e162a6554e27ae329522f253e8f6fe676`.
  - It also re-verifies the mind-map nodes that cite `gui/server.py` and corrects their already-drifted line anchors.
  - Exact head `fa4ea8d40c3beccd816bb12d0279db35d973e784`, run `46091039346`: 2,838 passed, 7 skipped, 45 subtests; baseline OK; no STALE warnings.

### Founder decisions required (no action taken)

1. **G-80:** should reanimation delivery be at-most-once or recoverable? The backlog requires this choice before any outbox or retry design.
2. **G-78:** may `tools/warrant_validate.py` be re-run, read-only, on host data?
3. **G-76:** is provenance erosion meant to be reachable, including whether `use_count` should count?
4. **G-61:** does the one-pen rule extend to non-substrate databases such as `strikes_catalogue.db`?

Gate 0 remains pending and Phase 1 is not authorised. G-69/#259 stays on HOLD. G-58 is unchanged.



## 45. Feedback-loop evidence update path — G-93 (28 November 2026)

**Evidence snapshot:** merged main commit `6f12f403e13b94a4b019aa666abac448b8a9a62d` (PR #357). Exact-head sandbox run `46101032854`.

### Merged capability

- `FeedbackLoopAssessment` remains UNKNOWN-first. Any dimension marked `measured` must now carry a finite numeric value, a unit, traceable evidence references and a confidence label.
- `FeedbackLoopEvidenceStore` records measurement and stability-review events in a separate append-only, hash-chained JSONL ledger.
- Every event is bound to the existing feedback-loop ID, members and directed relationships. Replay refuses to apply evidence if the loop topology has changed.
- Measurement and stability review remain separate. A measurement never calculates stability. A new measurement after a review resets the current verdict to UNKNOWN until another explicit review is recorded.
- A non-UNKNOWN stability state requires an explicit review with caller-attributed reviewer, source reference, assessment evidence and confidence. The local ledger does not authenticate reviewer identity.
- Event history is also persisted in the trailing, legacy-compatible `CycleRecord.feedback_loop_evidence_events` field. `feedback-replay` recovers a cycle snapshot if a ledger append succeeds but snapshot persistence does not.
- CLI commands: `feedback-measure`, `feedback-review`, `feedback-replay`.
- Operator guide: `rdo/FEEDBACK_LOOP_EVIDENCE.md`.

### Exact-head verification

- Full sandbox suite: **2,864 passed, 7 skipped, 45 subtests passed**.
- Mind-map verification: **30 nodes, 0 unverified**. Existing warnings remain for missing `VIRTUE_SLATE.md`, missing `mental_factors_inventory_alobha_spec.txt`, and overdue P13 finitude unblock; 14 dark and 2 blocked nodes are existing map status, not new unverified nodes.
- The sandbox probe confirmed unprivileged execution, no capabilities/credentials, read-only source, disposable data/tmpfs and no outbound network.

### Gap status and boundary

**G-93 update-path gap: closed.** The repository can now append measured dimensions and separately reviewed stability evidence to the existing CycleRecord while preserving topology and history. This does **not** implement calibrated stability, gain, damping, oscillation thresholds, causal propagation or automatic stability verdicts. Those remain UNKNOWN/unevaluated until exact v1.4 criteria and grounded measurements are available.

**G-92: partially closed.** PR #352 already merged the provider-neutral, hash-chained candidate-rule proposal lifecycle. Its `approved_for_catalogue` state remains deliberately inert: no dynamic activation, no automatic promotion and no changes to `EXPANSION_RULES`. The remaining raw-idea-to-handoff gap is the provider-neutral candidate-seed proposal and approval path; objective intake still requires externally supplied seed obligations.

### Next bounded development

Design the raw-idea → candidate-seed alternatives → explicit human review → objective.v1 intake → recursive expansion → Stage-7 handoff lineage. Bind each candidate to the exact raw objective revision; preserve competing interpretations, assumptions, evidence needs, acceptance-criterion coverage, disconfirming cases and provenance. Do not run planning from an unreviewed external-LLM seed proposal, and do not make the candidate-rule ledger an active rule loader.

No frozen S-01–S-25/M1.8 specification content, NEX runtime, protected experiment, deployment path, Gate 0 or Phase 1 authority was changed.


## 46. Cognitive network interaction trace — attention, affect, drives and workspace (28 November 2026)

**Evidence snapshot:** source files on `main` at `bbca5deb3a0398331503ce61c95a62f8d1b3d33d`. This is a source-level connection trace, not host/runtime telemetry. The exact source-file SHAs and detailed edge register are recorded in `research/SENTIENCE_5_5_COGNITIVE_WIRE_TRACE_2026-11-28.md`.

### The network is already more connected than a list of faculties

The current source contains several distinct interaction paths. They should be understood as a network of bounded influences, not collapsed into a single “mind” score or assumed to share one control loop.

**1. External sensing → attention → branch state → thought selection**

- Stage 2's A–F pipeline receives sense events, matches streams and payloads to cognitive branches, computes magnitude, applies the membrane aperture, derives a valence label, and calls `BonsaiTree.attend()`.
- Bonsai maintains branch-specific focus and texture. Fountain reads branch focus and uses it in branch selection; it also reads branch focus as one candidate in Global Workspace arbitration.
- The attention matcher contains direct stream-to-branch mappings and content/keyword matching. The magnitude function explicitly returns zero for `internal.*` telemetry. This is an intentional separation: internal machine telemetry must not pin the `systems` branch and starve other branches. It is not evidence that internal telemetry is unused everywhere; SelfModel still reads selected internal streams for self-representation.
- This creates a concrete distinction between *self-monitoring* and *attention steering*. A signal may describe the system without being allowed to steer its cognitive focus.

**2. Affect → selection and language (two different consumers)**

- `AffectState` is constructed and its background loop is started from `run.py`. It reads substrate-derived valence/arousal inputs and flagged surprise events, integrates and decays state, then persists the affect row and affect history.
- Chat has a separate path that appends `AffectState.format_for_prompt()` to assembled belief/context text when the AppState faculty is present.
- Fountain's `_valence_reach()` reads the persisted valence/arousal pair and can scale the novelty term in item selection. That mechanical influence is gated by `NEX5_VALENCE_DRIVE=1`; the source default is OFF. It is bounded and returns neutral multiplier 1.0 in the strongly negative anti-rut zone.
- Fountain's explicit compositional-mood language injection is separately gated by `NEX5_MOOD=1`. Therefore affect can have a Chat representation while its Fountain selection influence and Fountain mood narration remain separately controlled. Do not treat these as one wire.

**3. Competing drives → selection pressure, framing inputs and prompt representation**

- `CompetingDrives` is constructed and started from `run.py`; its state is computed from several measured substrate features and persisted.
- Fountain reads curiosity and exploration weights to scale its candidate scoring, and separately appends the competing-drive tension block when the faculty is available.
- The Global Workspace's optional drive candidate is supplied from `DriveEmergence.format_for_prompt()`, not from the CompetingDrives object. Those are distinct drive mechanisms and must not be conflated because both contain “drive” in their names.
- Fountain also records the current CompetingDrives weights into its per-fire snapshot where available and links activation records to resulting fountain events. This provides a traceable relationship, but does not itself prove the drive weights improved selection.

**4. Global Workspace → Fountain framing versus Chat block selection**

- Fountain's `NEX5_GLOBAL_WORKSPACE` path defaults to enabled in source. It compares available surprise, momentum, Bonsai-attention, stakes and DriveEmergence candidates, then prepends the winning frame to the focus block. The other faculty blocks are still appended; this is a leading frame, not exclusive selection of all cognitive content.
- Chat's `NEX5_CHAT_WORKSPACE` is a different mechanism. When enabled, it performs salience-ranked, character-budget admission of candidate faculty blocks while preserving their original assembly order and exempt blocks. It is not the same winner-takes-frame operation used by Fountain.
- The two workspaces therefore arbitrate at different levels: one chooses a leading frame for an internally generated thought; the other decides which already-assembled Chat context blocks fit a budget.

### Interaction consequences and open questions

1. **The same upstream signal can have multiple downstream effects.** Surprise can contribute to AffectState arousal and also appear as a Global Workspace candidate. These are parallel consequences with different timing and semantics, not one shared score.
2. **A faculty can be present and active without its strongest influence being enabled.** AffectState background computation and Chat injection do not imply that Fountain's valence-driven selection or mood narration is enabled.
3. **A shared name does not establish a shared mechanism.** DriveEmergence, CompetingDrives and the Global Workspace drive candidate are separate components with different data and call paths.
4. **The network has intentional exclusions.** Internal telemetry is excluded from Bonsai attention after a documented focus-pinning defect. Reconnecting that edge indiscriminately would risk recreating the starvation failure.
5. **Prompt contribution and behavioural steering are different effects.** A block may be described to the language model without mechanically changing branch selection; a numeric influence may change selection without being narrated. Both require separate measurements.
6. **The next test should measure a bounded perturbation across layers.** Use isolated fixtures to alter one external sense event, observe A–F magnitude and Bonsai focus, then observe whether Fountain's branch candidate and workspace frame change. Repeat with an `internal.*` event as a negative control. Do not alter live flags or runtime data.

### Current disposition

This trace is source-verified and hypothesis-generating. It identifies several existing connections and important non-connections; it does not yet establish runtime liveness, beneficial cognitive effect, or a unified integrated subject. No new node or runtime wire was added. A test-only characterization has now been added to `tests/test_dynamic.py`: an external `ai_research.arxiv` event must increase that branch's Bonsai focus and texture, while an `internal.proprioception` event is confirmed to match the systems branch but produce zero magnitude, no focus/texture change and no Stage-2 F-step event. This strengthens the previously weak internal-event assertion and adds a positive control. Implementation/test head `611ad5f6aff4c1aea44574fb9defae8a80309def` passed exact-head workflows `46149016907` and `46149041938`, each reporting **3,076 tests passed, 7 skipped, 86 subtests**; baseline check OK and isolated sandbox probe passed. The corresponding development-manual update and plain-text Claude handoff mirror are carried in draft PR #462; the mirror body is synchronized byte-for-byte with `INDEX.md`. The original test establishes the Stage-2 pipeline → Bonsai edge and exercises the branch-pick/workspace helper functions. The follow-on PR #461 added an assertion through the actual FountainGenerator._build_prompt() consumer. PR #461 is merged as `fe2103d11473ccd61565744d911b9ac455283bb3`; exact-head workflow 46195148112 passed 3,077 tests, 7 skipped and 86 subtests, with sandbox probe and baseline check OK. This validates the isolated prompt-consumer edge, not live runtime liveness or behavioural benefit.

No frozen S-01–S-25/M1.8 specification content, Master Roadmap, M0/M1 gate, mind-map policy, live runtime flag, service or database was changed.

## 47. Self-binding shared-Writer correction — G-94 (28 November 2026)

**Evidence snapshot:** `main` at `bbca5deb3a0398331503ce61c95a62f8d1b3d33d`. Implementation is proposed on draft PR #362; exact-head CI is pending.

### Source-traced defect

The recursive self-reading and periodic self-view snapshot both had access to the canonical AppState `dynamic` Writer, but omitted it when invoking self-binding:

- Fountain called `recursive_self.format_for_prompt()` without a Writer. That function called `perturbation()`, which called `_bound_state()`; the helper already supported `dynamic_writer`, but the live call chain did not pass it.
- SelfMindView's `_snapshot()` called `self_binding.bind()` without passing its existing `self._dw`.
- With no injected Writer, `self_binding.bind()` and its schema helper open their own `Writer` for `dynamic.db`.

This contradicted the one-canonical-Writer-per-database invariant in §4. It was not a database-schema defect or evidence of corruption; it was a source-level ownership violation on two runtime call paths.

### Bounded correction on PR #362

- Fountain now passes `self._dynamic_writer` through `recursive_self.format_for_prompt(dynamic_writer=...)` → `perturbation(dynamic_writer=...)` → `_bound_state(dynamic_writer=...)` → `self_binding.bind(dynamic_writer=...)`.
- SelfMindView now passes its existing `self._dw` into `self_binding.bind()`.
- The optional self-owned Writer fallback remains available for standalone/CLI use; runtime call sites use the shared Writer.
- Regression coverage now asserts that the recursive prompt path carries the injected Writer, and that SelfMindView snapshotting succeeds while opening a second `self_binding.Writer` is forced to fail.
- The existing direct injected-Writer test in `tests/test_self_state_history.py` remains in place.

### Wider self-integration trace and unresolved edges

The Writer correction preserves an existing multi-faculty path:

`compositional emotion + rāga + competing-drive state + latest Fountain thought/readiness + open problem + proprioceptive substrate` → `self_binding.bind()` → `self_state` and append-only `self_state_history`.

Two consumers then use related but distinct aspects of this state:

- Fountain's recursive-self path rebinds on the thought-generation path, reads the resulting components and turns selected emotion/rāga patterns into a first-person prompt nudge. It does not directly write Bonsai focus or mechanically select a new branch; the intended behavioural influence is through the prompt.
- SelfMindView's 300-second snapshot captures the bound synthesis in `self_mind_snapshots.bound_self_synthesis`. Its separate `current_summary()` recomputes beliefs, intentions, knowledge, uncertainty and attention for Chat. `run.py` also injects SelfMindView into Metacognition; Metacognition reads its attention and uncertainty histories to detect recurring attention themes and unresolved-problem stagnation, records those as metacognitive events, and can surface the recent event as prompt text.

This is a genuine chain of connected representations and consumers, but the prompt-mediated feedback should not be mistaken for a measured change in selection or attention.

**Unresolved semantic edges (not changed in this PR):**

1. `self_binding.bind()` currently assigns `drift = "clean"` as a placeholder. At the base snapshot, the nearby comment claimed the binder read the last logged verdict, but the inspected function contained no such read. This PR corrects that misleading comment; the persisted value remains `clean` for compatibility and is still not a measured value-drift result. The field is not included in the returned `components` or synthesis.
2. The binder's attention input is the latest Fountain thought/readiness plus the newest open problem. It does not read the live Bonsai focus vector or identify the current hottest branch. That may be a deliberate narrow definition, but it is not a complete representation of Stage-2 attention.
3. The recursive perturbation currently consumes rāga and emotion (plus the named attending text); drive, readiness and substrate tone are bound but do not directly participate in its nudge rules. Their presence in the unified record does not prove they influence the recursive loop.
4. SelfMindView's Chat summary is recomputed from its five live aspects and is not the same object as the last persisted `bound_self_synthesis`. The snapshot and conversational summary are parallel views, not one shared narrative.

These are candidates for further source tracing and controlled experiments. No extra faculty or behavioural wire should be added until the intended semantics, consumers and effects are clear.

### Validation and boundary

**G-94 is corrected in the PR branch, pending exact-head full-suite CI and review.** No pass count is claimed until that run completes. The changes do not alter self-binding content, faculty semantics, prompt text, selection weights, feature flags, database schema or history shape. No live service or database was accessed.

This is a persistence-ownership correction that preserves the existing cognitive connections. It does not add a new faculty or claim that the recursive self-reading nudge produces a beneficial attention change. Gate 0 and Phase 1 authority remain unchanged.

## 48. RDO candidate seed proposal lifecycle — G-92 first increment (28 November 2026)

**Evidence snapshot:** `main` at `bbca5deb3a0398331503ce61c95a62f8d1b3d33d`. Implementation is on draft-review candidate PR #360; exact-head CI is being rerun after correcting the self-assessment count for the new adapter.

### What this increment adds

The new provider-neutral `rdo_adapters.seed_proposals` boundary preserves the user's raw objective revision and allows multiple competing seed-graph interpretations to be submitted as candidates. Each proposal binds the exact canonical raw-objective snapshot and SHA-256 digest, and carries seed obligations, typed relationships, acceptance-criterion coverage (each criterion must map to at least one declared seed obligation), assumptions, constraints, exclusions, open questions, disconfirming cases and evidence needs.

External-LLM-derived seed confidence must remain explicitly `inferred`; human-authored seed confidence may be `stated`. Approval requires an explicit review decision selecting exactly one existing alternative. A candidate is not an approved objective, and approval does not itself execute anything.

### Integrity and authority boundaries

- Proposal/review events are stored in an append-only, sequence-numbered, SHA-256-linked JSONL ledger with duplicate-key rejection, event/byte bounds, file locking, fsync, and symlink rejection for the ledger path.
- Raw-objective revisions are linked to the exact previous digest; original wording and intent remain immutable across revisions.
- Review decisions cannot be overwritten; a revised candidate must explicitly supersede a changes-requested or rejected proposal.
- The only approval retrieval is an explicit `approved_selection()` call. It returns the selected existing alternative and exact raw-objective lineage.
- This increment does **not** submit to `objective.v1`, run recursive expansion, create a Stage-7 handoff, execute generated code, load rules, activate policy, or change NEX runtime state.

### Validation and next work

The first exact-head CI exposed one stale self-assessment expectation: RDO correctly discovers a fourth boundary adapter after `seed_proposals.py` was added, while the existing test still expected three. The branch now updates that assertion and explicitly checks for `seed_proposals.py`. A second review found that a coverage record could name zero obligations; the validator now rejects empty obligation lists and a regression test covers it. The new exact-head full-suite CI is pending; no pass count is claimed.

The Python API and lifecycle are documented in `rdo/SEED_PROPOSAL_LIFECYCLE.md` and `rdo/README.md`; there is no CLI or GUI in this increment. The validator does not yet classify graph cycles or derive build order. The next bounded increment is a reviewed-selection-to-objective-intake bridge that preserves the raw-objective hash and selected proposal/alternative identity, and adapts validated proposal edges into the existing `Relationship` model and reuses `rdo.tension._find_cycles`, `_classify_cycle`, `assess_system` and `rdo.graph` SCC machinery to distinguish prerequisite cycles, influence feedback loops and unknown cases. It must not run planning or Stage-7 handoff until the separate authority and evidence conditions are satisfied.

No frozen S-01–S-25/M1.8 specification content, Master Roadmap, Gate 0, Phase 1 authority, live NEX runtime, database or feature flag was changed.



## 49. Development practice refinement — evidence, influence and learning (28 November 2026)

**Research snapshot:** current `main` at `55fd635bd535d15ece3e3878bf1e71621f56fa7c`. This entry records an engineering-method refinement from the existing INDEX, RDO design and development records, the G-92/G-93 lifecycle work, the cognitive interaction trace and the design-mindedness investigation. It is a development aid, not a governing specification, roadmap amendment or runtime finding.

### The central correction: diagnose the kind of gap before proposing a fix

Classify each finding before choosing an implementation:

1. **Absent capability:** no suitable mechanism exists in the current architecture.
2. **Disconnected capability:** the mechanism exists, but a required producer-to-consumer path is missing or incorrectly wired.
3. **Unconsumed or ineffective output:** a producer runs, but its output is not consumed, is neutralised, is stale, or has no demonstrated effect.
4. **Deliberate exclusion:** a path is disabled or filtered because prior evidence showed distortion, starvation, amplification, unsafe side effects or experimental confounding. Preserve it unless new evidence and authority justify reconsideration.
5. **Measurement gap:** the mechanism/path exists, but its actual influence, operating envelope or runtime status is unknown.
6. **Semantic/authority gap:** source behaviour exists but intended meaning, lifecycle contract, policy or approval is unresolved. Do not guess implementation semantics from convenient code.
7. **Regression or ownership defect:** a previously established invariant has been violated by a change, concurrency path, alternate consumer or lifecycle boundary.

These classes can overlap. Record the primary gap and any secondary gaps. Do not automatically translate every finding into a new feature.

### Trace influence as a relationship, not a component count

For each material signal or state, trace:

- origin and producer;
- representation, units, confidence, provenance and freshness;
- transformations, filters, defaults, thresholds and selection rules;
- persistence and ownership;
- every direct and indirect consumer;
- whether the effect is descriptive, prompt-mediated, selection-changing, state-changing or externally consequential;
- flags, deployment conditions, capability checks and approval authority;
- failure, retry, restart, concurrency and stale-data behaviour.

Assess influence per relationship: direct/indirect, read/behavioural, conditional/unconditional, bounded/unbounded, reversible/irreversible, measured/unmeasured. A count of consumers or files is not an authority or impact score. A prompt contribution is not proof of mechanical selection influence; a log entry is not proof of consumption; boot construction is not proof of liveness.

Record intentional negative edges explicitly. Use positive and negative controls where practical. A signal useful for self-description may be harmful when used for attention steering; a bounded scan may starve items unless it rotates; a safety filter in one path does not protect alternate consumers.

### Use a stronger evidence ladder

Keep these states separate in every report:

- specified;
- present in source;
- boot-wired;
- enabled in the examined environment;
- consumed by a real downstream path;
- measured under a controlled probe or authorised runtime observation;
- validated against a relevant falsifier, baseline and regression set.

For each claim preserve the exact source commit and path/line or symbol, test path and exact workflow/run/job, evidence class, counter-evidence, verification date and remaining unknowns. Source anchors establish where to inspect, not semantic satisfaction. A fixture establishes only its fixture scope. CI validates only the exact tested commit and test scope. Host behaviour remains UNKNOWN without authorised host evidence.

For PR work, independently check open/closed, draft/ready, base, head, merge base, changed files and exact-head CI. A green workflow on a stale base is not validation of a replay onto current main. Documentation commits after a code test do not change the tested code, but the new exact head should still be recorded accurately.

### Improve experiment design before increasing implementation scope

For a proposed connection or behaviour change:

1. State the causal claim in one sentence.
2. Identify the smallest observable intermediate variables.
3. Capture a baseline and source/fixture conditions.
4. Perturb one independent input at a time.
5. Include a positive control and a negative/intentional-exclusion control where appropriate.
6. Trace the effect through the intended consumer, not merely the producer.
7. Test counterfactual subtraction or disablement where feasible.
8. Inspect unintended consumers, feedback amplification, starvation and side effects.
9. Compare predicted and observed outcomes; preserve null, adverse and ambiguous results.
10. Only then decide whether the next integration level is justified.

Separate three levels of evidence: one connection works; the subsystem behaves coherently; the whole system delivers a beneficial, stable outcome. Passing the first does not imply the second or third. Prompt wording, self-report and component labels must not substitute for measured changes in attention, retrieval, selection or external behaviour.

### Make boundedness fair and lifecycle-safe

Whenever code uses limits, windows, top-K selection, pagination, sampling, retries or periodic scans, ask whether the bound creates starvation, permanent ordering bias, missed updates or restart gaps. Inspect cursor semantics, rotation, idempotency and recovery. When state is shared, identify the canonical owner and writer; inspect submit/close races, concurrent mutation, atomic persistence, replay and failure between ledger and snapshot writes.

Reuse existing infrastructure when its responsibility fits. Do not mechanically split modules based on LOC heuristics or create a parallel ledger, queue, workspace, node or authority layer merely to make a gap look addressed. Conversely, do not overload an existing component when ownership and lifecycle become incoherent. Choose the smallest change that closes the invariant, not necessarily the smallest textual diff.

### Treat NEX and RDO as systems that must also be examined critically

NEX's disabled mechanisms can encode experimental learning, not unfinished work. Recover the reason for an OFF state before proposing activation. Preserve welfare constraints, boundedness, reversibility and neutral alternatives where a mechanism can create aversive or self-reinforcing states. Do not describe functional analogues as proof of subjective experience.

RDO remains advisory and separate from NEX runtime cognition. Its source-signature reconciliation is not semantic verification; its prioritisation mathematics is not calibrated merely because it produces numbers; repeated patterns do not automatically justify new rules. Compare efficiency only across comparable executed-and-verified cycles, with denominators and missing outcomes preserved. Planning-only and imported-retrospective cycles are not execution outcomes. Human approval, scope review, acceptance, independent verification and execution remain distinct decisions.

### Revised research–develop–observe loop

`Orient → classify the gap → trace the relationship network → form competing hypotheses → identify disconfirming evidence → check authority and existing mechanisms → design the smallest causal probe → implement one bounded increment → validate exact scope → rescan changed and adjacent paths → record outcomes and newly exposed obligations → reassess.`

The loop is iterative, not a rigid waterfall. Research and implementation may proceed together where the evidence and authority permit. Stop expanding when the next obligation is actionable, an existing mechanism should be reused, a required authority/runtime fact is unavailable, or expected information gain has materially diminished. Record the unresolved boundary and continue elsewhere rather than inventing certainty.

**No NEX runtime code, feature flags, databases, frozen S-01–S-25/M1.8 content, Master Roadmap, mind-map authority, Gate 0 or Phase 1 status was changed by this method study.** This entry is a refinement of engineering practice only.


## 50. Boot-time worker ownership and partial-construction boundary (28 November 2026)

**Source snapshot:** `main` at `b680b13006a767cf0567c952697659fb92a831f7`. This is a source/test-coverage finding from the boot orchestrator, AppState shutdown registry, SenseScheduler, SignalLoop, DiversityLoop, EdgeGeneratorLoop and `tests/test_sense.py`. It is not a claim that a production boot failure or leaked thread has been observed.

### Verified construction and ownership paths

- `run.py` constructs the SenseScheduler at boot. Its constructor creates one `_AdapterThread` per adapter, and each `_AdapterThread` starts its daemon thread immediately. The scheduler then auto-starts external feeds.
- `build_signal_loop()` constructs and starts SignalLoop internally before returning it.
- `build_diversity_loop()` constructs only; `run.py` calls `.start()` separately.
- `run.py` starts SpeechQueueConsumer, DiversityLoop and EdgeGeneratorLoop before constructing AppState. SignalLoop and SenseScheduler are also already running by then.
- AppState's `_quiesce_producers()` has explicit stop/join handling for the registered services, and `close()` correctly refuses a clean result when registered producers remain alive or report errors. This registry is bounded to the services passed into AppState; it is not a process-wide thread census.
- The decoder thread is started after AppState construction and is then attached to state for shutdown handling.

### The uncovered lifecycle boundary

The normal post-construction shutdown path is substantially covered, but the inspected `tests/test_sense.py` scheduler tests do not exercise constructor rollback when adapter construction fails partway through `SenseScheduler.__init__`. Since each worker starts inside `_AdapterThread.__init__`, an exception while constructing a later adapter can leave earlier workers running without a successfully returned scheduler object to own and stop them. Duplicate adapter IDs are another untested ownership edge: the current dictionary assignment can replace a prior worker reference after its thread has already started.

The broader boot sequence has the same class of risk: if boot raises after one or more services start but before AppState is constructed, the normal AppState registry is not yet available to clean them up. The inspected source establishes the ordering and the missing owner during that interval; it does not establish that any particular exception path has occurred in a live host.

### Refinement direction — bounded, test-first

1. Make SenseScheduler construction transactional: validate adapter IDs before starting threads; if any worker construction/start fails, signal and join every worker already created before re-raising the original failure.
2. Add deterministic tests for duplicate IDs, failure after at least one successful worker start, and bounded cleanup when an earlier worker is blocked. Assert no worker is silently orphaned and preserve the original exception.
3. Separately design a boot-scope owner/rollback boundary that is established before the first background worker starts, or defer all starts until a complete state owner exists. Do not add a second competing shutdown registry; reuse the existing stop/join contracts and absolute deadline.
4. Keep builder semantics explicit. A builder that starts a worker must advertise that side effect and return an object with a defined stop/join lifecycle. Avoid silently mixing auto-start and caller-start conventions.
5. Re-run exact-head tests and rescan every boot-created producer against the AppState registry before claiming process-wide lifecycle completeness.

This finding does not justify changing graceful-shutdown timeouts, forcibly cancelling threads, altering scheduler feed policy, changing frozen specifications, or asserting a host leak. The next implementation should begin with the narrow SenseScheduler constructor invariant; the cross-boot rollback design is a separate increment because it spans many subsystems and must preserve their ownership contracts.

**Evidence boundary:** source ordering and normal-path tests inspected; no live host boot fault was injected. Partial-construction failure, duplicate-ID orphaning and boot-time leaked threads remain unobserved hypotheses requiring deterministic tests. No runtime code, feature flags, databases, frozen S-01–S-25/M1.8 content, Master Roadmap, mind-map authority, Gate 0 or Phase 1 status changed in this study.



## 51. Development approach upgrade — lifecycle contracts, adversarial probes and evidence debt (28 November 2026)

**Research snapshot:** `main` at `169217c2b9e9641abe98551c89a6cf0570d4fc4c`. This entry upgrades the working method in §49 using the boot-ownership investigation in §50 and the current SenseScheduler implementation branch. It is an engineering-process refinement, not a change to NEX's governing specifications, roadmap or runtime authority.

### 1. Model ownership as a lifecycle contract, not a shutdown callback

For every background service, explicitly map the lifecycle:

`unconstructed → constructed → prepared → started → active/paused → stop-requested → quiescent → joined → resources-released`

Not every service needs every state, but transitions and owners must be explicit. Distinguish:
- object construction from worker creation;
- thread creation from successful thread start;
- successful start from permission to perform work;
- stop request from actual quiescence;
- join completion from resource release;
- normal shutdown from rollback after failed construction.

A returned object is not automatically an owner of workers started before it was returned. A builder with side effects must either return a complete owner or roll back every side effect before propagating failure. At a higher level, boot must have an owner before the first service starts, or defer starts until that owner exists. Reuse the existing stop/join contracts; do not create a competing registry without evidence that the current owner cannot express the lifecycle.

### 2. Use a fault-injection matrix, not one happy-path test

For each owner/builder boundary, consider deterministic failure points:
- before any worker is prepared;
- after one or more workers are prepared but none started;
- after the first successful start;
- after a later start fails;
- immediately before the activation/release gate opens;
- during the first work unit;
- while work is blocked in I/O;
- while stop races with submit/write;
- during join timeout;
- during resource close after workers stop.

For each case assert the invariant, not just an expected log: no unowned live worker, no work before activation commits, no post-stop submission where prohibited, no false clean-shutdown marker, bounded waiting, and preservation of the original exception. Use events/barriers and injected failures rather than sleeps wherever possible. A test that only asserts `is_alive() == False` should also establish that the worker actually entered the intended path or never passed its activation gate.

### 3. Separate the three concurrency questions

Do not collapse these into a generic “thread-safe” claim:
1. **Ownership:** who retains the reference and is responsible for stop/join?
2. **Admission:** what prevents new work from beginning while shutdown/rollback proceeds?
3. **Completion:** what proves in-flight work has stopped before shared resources close?

For each shared resource, identify its canonical owner and the exact admission/close ordering. Check the time-of-check/time-of-use gap between a producer's stop check and a Writer submission; a cooperative stop flag alone cannot close that gap. Conversely, do not introduce locks or cancellation where the existing queue/close contract already guarantees the required ordering.

### 4. Expand the evidence record into an explicit claim ledger

Every material finding should have a compact record:
- claim and scope;
- source revision plus path/symbol;
- evidence class (source, test, CI, authorised host observation);
- exact test/workflow/job and revision;
- observed result;
- counter-evidence and falsifier;
- unresolved assumptions;
- next probe and stop condition.

Use precise status language: **observed**, **reproduced**, **source-derived**, **test-covered**, **CI-validated at exact head**, **host-observed**, or **unknown**. Do not promote one status into another. Preserve stale CI and base divergence as evidence debt, not as footnotes.

### 5. Add a deliberate adversarial review before widening scope

For every proposed fix, ask:
- What if the exception happens one instruction earlier or later?
- What if the callback runs twice or concurrently?
- What if the worker starts but the caller sees an exception?
- What if a resource is already closing?
- What if the process restarts between persistence steps?
- What if an alternate consumer bypasses the intended guard?
- What prior OFF-state or exclusion might this change accidentally undo?
- What evidence would show the fix is unnecessary or harmful?

Prefer the smallest causal change that closes the invariant. Then inspect adjacent owners and alternate paths for the same defect class; do not mass-refactor them from pattern resemblance alone. A repeated pattern creates a research obligation, not automatic permission to copy a fix.

### 6. Prioritise by risk, information gain and reversibility

A practical order is:
1. irreversible or externally consequential authority/side-effect boundary;
2. data integrity, persistence ownership and false-clean-shutdown risks;
3. orphaned workers, races, unbounded waits and recovery gaps;
4. silent loss, starvation, stale state and misleading observability;
5. semantic/interpretive quality and measured downstream effect;
6. usability and efficiency.

Within a tier, prefer a probe that distinguishes competing explanations and reduces uncertainty. Record expected information gain before expensive or broad work. If the evidence cannot distinguish hypotheses, keep the result unknown and move to a better probe rather than increasing code volume.

### 7. Research–develop–observe now includes a lifecycle and counterfactual pass

`Orient → classify the gap → map ownership and influence → state competing causal hypotheses → identify falsifiers → check existing contracts and authority → design fault/counterfactual probes → implement one bounded invariant → validate exact revision and scope → adversarially inspect adjacent paths → record evidence debt and consequences → reassess priority.`

Continue research and implementation concurrently when a bounded, reversible increment is justified. Do not let CI waiting become idle time: inspect adjacent contracts, test blind spots, source ownership and alternative explanations. Equally, do not infer a pass while CI is pending. Every new implementation should trigger a rescan of the changed code, its callers, its consumers and the owner that closes its resources.

### Current application: SenseScheduler startup transaction

PR #414 (`fix/sense-scheduler-transactional-startup-2026-11-28`, head `ab8a1908be1ee17026a80ab934c6318b87847a9e`) implements the first bounded application:
- validate adapter IDs before constructing workers;
- prepare all workers before starting any;
- hold workers behind a shared start gate until every thread has started;
- on partial start failure, stop and join all prepared workers before re-raising;
- treat never-started threads as already quiescent;
- add deterministic duplicate-ID and injected second-start-failure regressions.

The exact-head CI run 2526 was still running its full baseline suite when this entry was prepared; no pass is claimed here. The current regression proves the injected partial-start rollback and no-poll-before-commit case, but does not yet inject a worker blocked in its first operation during rollback. That is a specific remaining test question, not evidence of a leak.

The same internal-start pattern appears in Dynamic, World Model, Membrane and Fountain builders. This is a cross-subsystem research queue only. Inspect each builder's own cleanup contract, constructor dependencies and tests before changing it. The boot-level owner-before-first-start boundary remains separate from builder-level rollback.

**Unchanged boundaries:** no frozen S-01–S-25/M1.8 content, Master Roadmap, Gate 0/Phase 1 authority, Tibetan mind-map role, cognitive interpretation/action-authority separation, NEX runtime flags, databases or live host state changed by this method entry.



## 52. Dynamic builder startup rollback — first cross-builder application (28 November 2026)

**Implementation branch / PR:** `fix/dynamic-builder-transactional-startup-2026-11-28`, [PR #415](https://github.com/kron777/Nex_v5.0/pull/415), exact head `8889eba914cbffe1767efb200f70626e71f9c945`. Base at PR creation: `58a3cb13d4b15c65421e595830d78d233e663ffb`.

### Source-derived gap

`build_dynamic()` creates a DynamicState, prepares a list of loop functions, then starts each thread sequentially. Before this increment, it assigned `state._stop` and `state._threads` only after every `Thread.start()` succeeded. If a later start raised, earlier threads could already be running, but the builder would not return the state or expose its ownership handles to the caller. The normal `stop_dynamic()` contract could therefore not be used by the caller for that failed construction.

This is a source-derived partial-construction risk, not a report of an observed production failure or host leak.

### Bounded implementation

- Publish `state._stop` and the live `state._threads` list before starting any worker.
- Prepare workers behind a shared activation gate; loop bodies cannot begin until every thread start succeeds.
- If a start fails, set the stop event, release the gate so started wrappers can exit without entering their loop body, and join started threads against one shared one-second rollback budget.
- Preserve and re-raise the original startup exception. Log any worker that unexpectedly survives the bounded rollback.
- Add a deterministic regression injecting failure on the second thread start; it asserts that the first thread is joined, the second was never started, and the patched first loop body was never entered.

### Validation boundary and next work

PR #415 was opened against current `main`; exact-head CI had not yet been reported when this entry was written. No test pass is claimed. The regression exercises the second-start failure and gate/rollback ordering, but does not inject a failure after a worker has passed the gate, because the gate is deliberately withheld until all starts succeed.

This change does not alter the successful Dynamic loop cadence or processing semantics. It does not solve boot-level ownership before AppState. World Model, Membrane and Fountain have similar internal-start patterns, but their cleanup contracts differ and remain separate investigations. No shared thread utility or bulk refactor is justified yet.

**Unchanged boundaries:** no frozen S-01–S-25/M1.8 content, Master Roadmap, Gate 0/Phase 1 authority, mind-map role, cognitive/action authority separation, NEX runtime flags, databases or live host state changed by this increment.



## 53. SenseScheduler startup transaction — merged and exact-head validated (28 November 2026)

**Merged PR:** [#414](https://github.com/kron777/Nex_v5.0/pull/414), merge commit `c54a82f7add75553ad256c31d0f5e9ca04066d07`. The tested PR head was `ab8a1908be1ee17026a80ab934c6318b87847a9e`; its code was unchanged by the intervening documentation-only commits on `main).

**Exact-head CI:** workflow run `46137289839` (run 2526), job `140955316633`, completed successfully. Full baseline result: **3,001 passed, 7 skipped, 86 subtests passed**, 0 failures. Sandbox probe passed. Mind-map verification: 30 nodes, 0 unverified, 12 dark, 2 blocked. Existing warnings remain: two cited doctrine files missing and p13_finitude unblock past due. CI validates the exact PR head and its test environment, not live host operation.

The merged change validates adapter IDs before worker creation, prepares all workers before starting them, holds them behind a shared start gate until all starts succeed, and rolls back a partial start by stopping and joining the prepared workers before re-raising. Regression tests cover duplicate IDs and an injected second-start failure with no polling before startup commit.

**Integration boundary:** PR #414 is merged. This does not resolve the wider boot-before-AppState ownership gap, nor does it prove all other builders roll back partial startup. PR #415 separately addresses Dynamic builder rollback and remains under exact-head CI at the time of this entry.



## 54. Active producer cooperative shutdown sweep — validation checkpoint (28 November 2026)

**Evidence snapshot:** mainline source through `55fd635bd535d15ece3e3878bf1e71621f56fa7c`; combined implementation and regression coverage on draft PR #413. The PR branch received a test-harness correction at commit `14c5e2ae6cab7aad7d12caf30bd5fe10f5a594eb`. Exact-head full-suite CI, baseline verification and mind-map verification remain required; no pass is claimed here.

### Scope now covered by the combined candidate

The shutdown sweep adds cooperative stop checkpoints to active producer paths and deterministic Event-based regressions across Counterfactual, AffectState, SelfMindView, PredictiveSubstrate, GeniusTagger, DriveEmergence, CompetingDrives/Fountain, NovelAssociation, SubstrateHarmonic, DiversityLoop, EdgeGenerator, WarrantRecorder, SelfMaintainShadow, SpeechQueueConsumer, SignalLoop and decoder transaction boundaries.

The intended invariant is narrow: once a producer observes its stop Event, it should not begin another expensive read/compute/write unit or a later independent side effect. Existing synchronous operations already entered are allowed to return; model/TTS calls and playback already underway are not forcibly cancelled. Paired logical writes are allowed to finish once started where splitting them would create a worse partial state. This is cooperative quiescence, not transactional cancellation.

### Test-harness correction

The isolated Warrant shutdown regression had been appended below an earlier `if __name__ == "__main__": unittest.main()` guard. Pytest discovery would still collect it, but direct execution of the test module would invoke unittest before the appended class was defined. The guard is now moved to the end of `tests/test_warrant_recorder.py` on the PR branch, so both discovery and direct module execution include the shutdown regression.

### Improvement questions and remaining boundaries

1. A stop Event check is not atomically coupled to a later Writer submission: a producer can observe the pre-stop state, then submit after the stop request but before AppState reaches Writer.close(). The Writer itself does have a separate lifecycle lock that atomically orders accepted submissions before its shutdown sentinel and rejects submissions after close admission shuts. Such a late-but-accepted request is drained; if a producer outlives its join budget, later submissions fail and shutdown must remain unclean. This distinction is important: the remaining question is stop-to-submit admission semantics, not an unprotected Writer-close/sentinel race.
2. A blocked synchronous Reader/Writer, embedding/model/TTS call or playback call can outlive the cooperative checkpoint. The producer join timeout and subsequent Writer close ordering therefore need separate lifecycle evidence; an Event alone cannot prove all work has quiesced.
3. Detached route workers and any producer not registered with AppState require a complete ownership census. Thread creation, registration, stop, join and resource ownership must be traced together.
4. Tests should distinguish “stop requested”, “stop observed”, “no new operation admitted”, “in-flight operation returned”, and “resource safely closed”. A clean thread join is not evidence that every detached or unregistered worker was included.
5. Preserve historical direct-call signatures when introducing optional stop Events; test both worker-driven stop-aware calls and standalone callers.

### Validation and authority boundary

PR #413 remains a candidate pending fresh exact-head full-suite CI, baseline verification and mind-map verification. Earlier failed runs remain failures and cannot be substituted for the final head. No shutdown budget, retry policy, feature flag, formula, prompt, schema, action authority, frozen S-01–S-25/M1.8, Master Roadmap, Gate 0 or Phase 1 authority is changed by this documentation/test-harness correction. No live runtime or database was accessed.

**Next bounded work:** verify the exact PR head and CI; then continue the shutdown ownership audit at the boundary between producer quiescence, synchronous Writer admission/drain and resource closure. Do not introduce a new cancellation or locking protocol until the current shared-Writer ownership and shutdown ordering are fully traced.


## 55. Shutdown ownership and Writer admission — source-level follow-up (28 November 2026)

**Evidence:** `run.py` blob `d4482e2c2a2da5e165ec810fd40cf9536c45f49c`; `gui/server.py` blob `cb399a337441bebe23f3f52079ea79bf1b7ab460`; `gui/shutdown_gate.py` blob `c03e8e83b2b27c79e050605f75cd37e590848852`; `substrate/writer.py` blob `455329e3c25aa1a3e7fd977241bb4cd7f8a61e34`. Source inspection only; no host/runtime observation.

### Confirmed shutdown order

1. The SIGTERM/SIGINT handler in `run.py` establishes one monotonic deadline.
2. `ShutdownGate.begin_shutdown()` atomically closes HTTP request admission under a Condition and waits for every admitted Flask request to leave.
3. The decoder stop Event is set.
4. `AppState.close(deadline=...)` shuts down the scheduler, signals registered producers, joins their known threads against the remaining producer budget, then closes Writers against the same absolute deadline.
5. A successful report is required before the clean-shutdown marker is written; incomplete request drain, producer join, Writer close or marker persistence exits without a clean marker.

### Important Writer lifecycle detail

`Writer.submit()` and `Writer.close()` share `_lifecycle_lock`. Close first stops acceptance and enqueues one sentinel while holding that lock. Therefore every accepted request is queued before the sentinel, and submissions that lose the race to close fail synchronously. The worker drains accepted requests FIFO before it sees the sentinel and closes SQLite. This is stronger than a bare stop Event and closes the queue-ordering race at the Writer boundary.

The remaining producer-level window is different: a producer can pass its stop check, then submit while Writer admission is still open because AppState deliberately waits for producers before closing Writers. That request is accepted and drained. If a producer survives the bounded join, Writer closure prevents later submissions; AppState reports the live producer and the caller refuses a clean-shutdown marker. Do not describe this as an atomic stop-to-submit barrier or as forced cancellation.

### Ownership census status and improvement questions

- `run.py` directly creates the decoder thread, then exposes its stop Event and thread through `state.decoder_loop`, allowing the AppState registry to stop and join it. The same entrypoint registers `state.close` with `atexit`; the explicit signal handler is the bounded clean-shutdown path.
- `AppState._quiesce_producers()` explicitly describes its registry as bounded, not a claim that every process thread is registered. It snapshots selected multi-thread worker registries under their service lock where available, signals all managed workers before joining, and reports survivors.
- This inspection did not establish a repository-wide census of thread creation, detached route workers, subprocesses, model calls or every service-owned worker. Do not infer completeness from the current managed tuple.
- The separate `gui/server.py` direct-entrypoint path also registers `state.close` with `atexit`; its signal/deployment lifecycle should be compared with the production `run.py` entrypoint before treating the two launch modes as equivalent.
- The first workflow run after the Warrant test-harness correction (`46134718448`) and the subsequent exact-head runs (`46134838495`, `46134932896`) were cancelled with no jobs when the branch advanced; none is a pass or failure diagnosis. The PR branch contains two Writer lifecycle regressions in `tests/test_writer_lifecycle.py`: a single submitter and eight concurrent submitters race close; every submission must either be accepted and drained before the sentinel or rejected after close wins, with no accepted Future stranded. The tests distinguish a `Writer.submit()` admission error from a failure of an already accepted Future. **Exact-head validation now passed** on PR head `75d9d23208b2144f05d4c4f498c393306fc152e7`: workflow run `46135005064`, pytest job `140948928374`; sandbox probe OK (unprivileged, no capabilities/credentials, read-only source, disposable data/tmpfs, no default route/outbound network); full baseline **3,045 passed, 7 skipped, 86 subtests passed**, zero known-intentional tests deselected; mind-map verification **30 nodes, 0 unverified, 12 dark, 2 blocked**. This validates the exact PR head's CI test scope, not host runtime behaviour or merge approval. Baseline and mind-map results are recorded; PR review/merge decision remains separate.

### Next bounded research/development

Complete the source-to-sink ownership census for thread/process creation and route-spawned work; reconcile every discovered worker with AppState ownership, stop semantics, join semantics and resource dependencies. Then test Writer acceptance ordering under a deterministic submit-vs-close race and test the AppState timeout path with a producer that remains alive. Keep the existing per-Writer lifecycle lock unless evidence demonstrates a defect; do not add a second global lock or alter shutdown budgets by assumption.

No live runtime, host process, database, feature flag, frozen specification, Master Roadmap, Gate 0 or Phase 1 authority was changed.


## 56. Request-drain versus voice-call timeout — operational improvement candidate (28 November 2026)

**Evidence source:** `research/SHUTDOWN_REQUEST_VOICE_TIMEOUT_GAP_2026-11-28.md` on the shutdown candidate branch; source snapshot after #378/#381. This is a code-derived timing risk, not an observed host failure.

### Finding

- The graceful shutdown budget is 12 seconds and includes HTTP request drain, producer quiescence and Writer drains; the tracked supervisor escalation is approximately 15 seconds.
- `ShutdownGate` closes new HTTP admission and waits for admitted requests, but it does not cancel the work inside a request.
- `VoiceClient` uses a 120-second per-request timeout. The inspected Chat route can make the initial voice call plus two sequential conditional retries (anti-repeat and provenance) when the corresponding conditions apply.
- The theoretical cumulative timeout exposure is therefore up to 360 seconds if all three calls stall to their individual timeout. This is not measured latency and does not mean every request makes three calls.
- If an admitted request remains inside a voice call beyond the 12-second drain deadline, the process exits non-zero before AppState producer quiescence, Writer draining or clean-marker persistence. This is fail-closed for the clean marker, but not a successful graceful shutdown. The source trace does not establish actual data loss or corruption.

### Betterment path

Do not silently change the 120-second voice timeout or the 12/15-second shutdown budgets. First measure normal and retry-path latency on the authorized host, then test SIGTERM during an active voice request with disposable/restorable data while recording active-request labels, Writer queue depth, exit code and clean-marker result. Only then compare a cancellable request path, bounded response abort, or a revised operational budget. Preserve the distinction between a request being admitted, a model call being attempted, a call returning and audio being physically heard.

This remains a host-evidence requirement, not permission to alter the frozen specifications, Master Roadmap, Gate 0 or Phase 1 authority. No host process, live database, runtime flag or timeout was changed.

## 57. Dynamic builder startup transaction — merged and exact-head validated (28 November 2026)

**Merged PR:** [#415](https://github.com/kron777/Nex_v5.0/pull/415), merge commit `93bc7a820565e577ddae155004b69dc0bcd50207`. Tested PR head: `8889eba914cbffe1767efb200f70626e71f9c945`.

**Exact-head CI:** workflow run `46137634653` (run 2528), pytest job `140956406918`, completed successfully. Full baseline result: **3,000 passed, 7 skipped, 86 subtests passed**, 0 failures. Sandbox probe passed. Mind-map verification: 30 nodes, 0 unverified, 12 dark, 2 blocked. CI validates the tested PR head, not live host operation.

The merged builder publishes the DynamicState stop event and worker list before starting loops, gates loop-body entry until every thread has started, and on partial failure requests stop, releases the gate for wrappers to exit without running, joins started workers against one bounded rollback budget, logs any survivor, and re-raises the original exception. A deterministic second-start failure test verifies that no loop body is entered and the first worker is joined.

**Integration boundary:** PR #415 is merged. This closes the Dynamic builder's partial-thread-start ownership gap in the tested path. It does not establish process-wide boot ownership before AppState, nor does it prove the analogous World Model, Membrane, Fountain or other builders are transactional. Those remain separate, evidence-led increments.


## 58. The NEX Development Method — Cartographer, Scientist, Engineer and Gardener (28 November 2026)

**Purpose:** establish a repeatable method for learning about NEX, improving it without losing architectural coherence, and distinguishing genuine progress from activity. This chapter is a development method, not a governing specification, authority grant, runtime policy or roadmap amendment. It does not supersede frozen S-01–S-25/M1.8, the Master Roadmap, Phase 0/Gate 0, or any approved boundary.

### The central idea: develop understanding, not just code

NEX development is not a race to add faculties, nodes, loops, agents, scores or connections. It is the disciplined reduction of important uncertainty while preserving the system's integrity.

A code change is only one possible result of a successful development cycle. Other valid outcomes include:
- discovering that a capability already exists and reconnecting or correctly consuming it;
- proving that an apparent gap is actually an intentional exclusion;
- discovering that a feature is present but dark, unconsumed, ineffective or misrepresented;
- identifying a measurement gap and designing a discriminating experiment;
- finding that a proposed mechanism duplicates an existing one;
- deciding that the evidence is insufficient and recording the unknown;
- removing or declining a mechanism because it creates more distortion than value.

The objective is not maximum code volume. It is a better-founded system and a more accurate understanding of what the system actually does.

### 1. Four complementary engineering roles

Every substantial investigation should move deliberately between four perspectives.

**The Cartographer — understand the territory.**
- Map components, owners, inputs, outputs, persistence, consumers, configuration, lifecycle and dependencies.
- Trace real paths, not just class names or architecture diagrams.
- Record both connections and non-connections.
- Map the boundary between cognitive interpretation, typed operations, capability validation, approval authority, execution and post-execution verification.
- Treat the mind map as descriptive. Its placement of a Mind Aspect grants no action authority.

**The Scientist — challenge the explanation.**
- Maintain multiple plausible hypotheses until evidence distinguishes them.
- State what each hypothesis predicts and what observation would disconfirm it.
- Use baselines, positive controls, negative controls, counterfactuals and repeatable probes.
- Separate correlation, contribution, causal influence and beneficial effect.
- Ask what would change the current conclusion.

**The Engineer — change one meaningful thing.**
- Prefer the smallest reversible change that closes a demonstrated invariant or tests a valuable hypothesis.
- Reuse existing mechanisms before creating new ones.
- Define ownership, contracts, failure behaviour, observability and rollback before widening scope.
- Integrate one connection at a time and validate its effect on neighbouring paths.
- Keep the implementation proportional to the evidence and the risk.

**The Gardener — preserve conditions for healthy growth.**
- Protect deliberate exclusions, dark-by-default mechanisms and lessons from previous failures.
- Prune duplication, dead paths, misleading claims and unconsumed outputs.
- Avoid forcing every subsystem to participate in every decision.
- Recognise that restraint, delay, silence and non-action can be meaningful outcomes rather than defects.
- Stop experiments when they become uninformative, unsafe, redundant or disproportionately costly.

No single role is sufficient. Cartography without experiments becomes static documentation; experiments without architecture can measure the wrong thing; engineering without causal understanding creates feature accumulation; gardening without evidence can become arbitrary conservatism.

### 2. Build four maps before choosing a fix

For a consequential question, maintain four small, linked maps. They can be notes, tables, tests or diagrams; they do not require a new runtime subsystem.

1. **Structure map:** what exists, where it lives, who constructs it, who owns it, and how it starts and stops.
2. **Influence map:** where data originates, how it is represented and transformed, which selectors or consumers read it, and what observable effect follows.
3. **Authority map:** which component may interpret, propose, validate, approve, execute or verify an operation. Never infer authority from cognitive importance, mind-map position, salience or a numerical score.
4. **Evidence map:** what is specified, source-present, boot-wired, enabled, consumed, measured and validated—and which of those stages remain unknown.

The maps should expose both positive and negative space:
- a connection that exists;
- a connection that is absent;
- a connection that is intentionally excluded;
- an output nobody consumes;
- a consumer that bypasses the expected path;
- a capability that exists but is disabled;
- a state transition that has no reliable owner;
- an apparent absence that may actually be deliberate silence or restraint.

Do not treat all missing edges as defects. First discover whether the missing edge is accidental, intentional, obsolete, unsafe or simply unmeasured.

### 3. Classify the gap before designing the solution

Use the following gap classes as a first diagnosis:

1. **Capability absence:** the required mechanism does not exist.
2. **Disconnected capability:** it exists but is not connected to the intended pathway.
3. **Unconsumed or ineffective output:** a producer emits data, but no meaningful consumer uses it or its effect is negligible.
4. **Deliberate exclusion:** the path is intentionally dark, blocked, filtered or omitted, often because of a previous failure or policy.
5. **Measurement gap:** the mechanism may work, but the available evidence cannot establish whether it does.
6. **Semantic or authority gap:** data, meaning, responsibility or permission is unclear or conflated.
7. **Regression or ownership defect:** a previously established contract is broken by lifecycle, persistence, concurrency, integration or compatibility behaviour.

A single symptom can contain several gap classes. For example, a loop may be present and started, but not registered with the shutdown owner; its output may be persisted but never consumed; and the only available test may prove that the thread exists rather than that it produces useful work. Split the problem into independently testable claims instead of applying one broad label.

### 4. Maintain a hypothesis slate, not a premature conclusion

For every non-trivial investigation, write down at least two plausible explanations before selecting an implementation. Include the possibility that the current design is correct and the observed problem is caused elsewhere.

For each hypothesis record:
- the causal claim;
- the source paths and symbols that should contain evidence;
- the expected intermediate states;
- the predicted downstream effect;
- a disconfirming observation;
- the cheapest reliable probe;
- the risks of acting if the hypothesis is wrong.

Use counterfactual subtraction: if this component, connection, flag or data source were removed, what would observably change? Conversely, if it were introduced, what new consumers, feedback paths or failure modes would appear?

A source comment, class name, diagram or model-generated explanation is a lead, not proof. Trace the implementation and the consumer. If competing explanations remain indistinguishable, preserve the uncertainty and design a better probe.

### 5. Choose the smallest probe that can distinguish the hypotheses

Use an evidence ladder. Move upward only when the lower level cannot answer the question.

- **Static source trace:** establish what the code can do and what paths are wired.
- **Contract inspection:** identify inputs, outputs, invariants, owners, failure modes and compatibility requirements.
- **Focused unit or component test:** isolate one behaviour with deterministic fixtures.
- **Integration test:** verify the actual connection between neighbouring components.
- **Controlled subsystem experiment:** compare a baseline with one deliberate perturbation and appropriate controls.
- **Authorised host observation:** establish what a real deployment actually does under its observed configuration.
- **Operational validation:** repeat under representative workload, restart, failure, concurrency and recovery conditions.

A test result must name the exact revision, command, environment assumptions, test selection and result. A CI pass validates only the revision and test environment that ran. It does not prove that the user's host is running that revision, that a feature flag is enabled there, or that the behaviour is beneficial in production.

Prefer deterministic events, barriers, injected failures and isolated databases over timing sleeps and live-state manipulation. Never use a live substrate database as a convenient test fixture.

### 6. Design changes around invariants and contracts

Before editing code, write the invariant in plain language. Examples:

- every started worker has a reachable owner responsible for stopping and joining it;
- no worker performs useful work until subsystem startup has committed;
- accepted writes complete before the canonical Writer closes;
- a failed startup cannot leave an unowned live worker;
- an operation cannot cross an approval boundary merely because a cognitive component recommends it;
- a belief marked inactive cannot re-enter through an unexamined alternate consumer;
- a deliberate exclusion remains effective after adjacent code changes.

Then define:
- **preconditions:** what must already be true;
- **postconditions:** what the operation guarantees;
- **ownership:** who retains responsibility for resources and state;
- **admission:** what prevents new work from entering during stop or rollback;
- **completion:** what proves in-flight work is finished;
- **failure semantics:** what is returned, raised, recorded or retried;
- **observability:** what evidence distinguishes success from partial failure;
- **rollback:** how the change can be reversed without corrupting state.

Do not use the word *thread-safe*, *atomic*, *transactional*, *verified* or *safe* without identifying the exact guarantee and its scope.

### 7. Integrate by connections, not by architectural ambition

Use three integration levels:

**Level A — individual connection.** Connect one producer to one intended consumer, or one owner to one lifecycle. Test the edge in isolation. Confirm that unrelated consumers do not change.

**Level B — subsystem integration.** Test the connected components together under normal, boundary, failure, restart and concurrency conditions. Establish a new baseline.

**Level C — whole-system integration.** Only after subsystem contracts are stable, examine boot ordering, global resource ownership, cross-subsystem effects, operational observability and recovery.

Do not jump from a successful unit test directly to a whole-system claim. Each newly connected edge can create feedback, duplicate work, resource contention, authority confusion or a new failure route. A previously validated component can behave differently when placed in a new network.

For lifecycle work, explicitly distinguish construction, preparation, start, activation, stop request, quiescence, join and resource release. Builder-level rollback and boot-level ownership are separate obligations. Normal shutdown success does not prove that partial startup is safe.

### 8. Measure effects at the destination, not merely activity at the source

For each claimed improvement, identify the final effect that matters. Depending on the question, this may be:
- a downstream selection or decision;
- a persisted state transition;
- a verified operation;
- a measurable reduction in latency, failure or rework;
- improved continuity or retrieval;
- a human-observable interaction outcome.

Count neither emitted events nor connected consumers as proof of impact. Trace the effect through each transform and selector to the destination.

Use a baseline and, where useful, positive and negative controls. Record magnitude, timing, frequency, false positives, false negatives, starvation, unintended consumers and regressions. Separate:
- **mechanism activity** — it ran;
- **pathway influence** — its output changed a downstream state;
- **functional effect** — the change improved the intended outcome;
- **system value** — the improvement survives realistic conditions and comparison with a simpler alternative.

If the measurement is only a proxy, label it as a proxy. Do not promote a proxy into a claim about understanding, agency, emotion, consciousness or beneficial behaviour.

### 9. Keep an evidence and learning ledger

Every material development increment should leave a compact, durable record:

- question and scope;
- source revision and relevant paths/symbols;
- gap classification;
- competing hypotheses and falsifiers;
- invariant and intended effect;
- exact change and why existing mechanisms were insufficient;
- test command, revision, environment and results;
- CI workflow/job and exact tested head;
- adjacent paths rescanned;
- regressions, counter-evidence and unintended effects;
- remaining unknowns and next discriminating probe;
- rollback or recovery route.

Use evidence labels consistently: **specified**, **source-derived**, **test-covered**, **CI-validated at exact head**, **host-observed**, **reproduced**, **measured**, **validated**, or **unknown**. A historical pass remains historical. When a branch is rebased, reconstructed or changed after CI, its new head needs its own validation.

Record failures as information, not embarrassment. A failed hypothesis, rejected implementation or experiment that shows no effect can be a valuable result if its scope and conditions are clear.

### 10. Use a disciplined stopping rule

Research should not become endless browsing, and development should not become endless refactoring. Stop or redirect when one of these conditions is reached:

- a demonstrated defect has a bounded fix and its exact-scope validation is complete;
- the next action is clear and safely actionable;
- the remaining uncertainty requires host access, founder approval or unavailable evidence;
- competing hypotheses cannot yet be distinguished and a better probe is needed;
- the proposed work duplicates an existing mechanism;
- the expected information gain is lower than the cost or risk;
- the change would cross a frozen specification, roadmap gate or authority boundary;
- the result is stable enough to establish a new baseline and move to the next independent question.

Do not hide unresolved work. Convert it into an explicit obligation with an owner, evidence requirement and stop condition. Do not keep expanding a task merely because more code can be written.

### 11. Use AI systems as instruments, not authorities

Multiple AI systems can provide useful independent readings, adversarial critiques, test ideas and alternative hypotheses. Treat them as different analytical instruments with different blind spots—not as votes, oracles or substitutes for repository evidence.

For important decisions:
- ask systems to identify disconfirming evidence, not only support a preferred design;
- compare the assumptions behind their recommendations;
- verify claims against source, tests and approved documents;
- retain disagreements when evidence does not resolve them;
- keep human/founder authority at the correct approval boundary.

RDO, Watcher, extrapolation and prioritisation mechanisms can help identify obligations, compare evidence and organise work. They do not acquire project authority. An extrapolated obligation is a candidate for investigation, not an instruction to implement. Scores such as (V=R\times C\times I\times Q) are prioritisation aids, not calibrated truth or permission.

### 12. The operating loop

Use this sequence as the default for continuing NEX development:

1. **Orient:** verify the active branch, current main, governing documents, exact source revision and current CI state.
2. **Observe:** inspect the actual implementation and its callers, consumers, owners, flags and tests.
3. **Map:** update the structure, influence, authority and evidence maps for the question.
4. **Classify:** distinguish absent, disconnected, ineffective, deliberately excluded, unmeasured, semantic/authority and regression gaps.
5. **Hypothesise:** retain competing explanations and state what would falsify each.
6. **Probe:** choose the smallest deterministic experiment that can discriminate between them.
7. **Decide:** reuse, connect, measure, repair, defer or deliberately leave unchanged.
8. **Implement:** change one bounded invariant or connection with clear ownership and rollback.
9. **Validate:** test the exact revision, then inspect the changed code and adjacent paths for side effects.
10. **Integrate:** move from connection to subsystem to whole-system evidence without skipping levels.
11. **Learn:** record predictions, outcomes, surprises, regressions and remaining unknowns.
12. **Reorient:** choose the next task by consequence, information gain, reversibility and evidence—not by novelty or code volume.

The loop is iterative, not ceremonial. Research and implementation may proceed concurrently when a bounded change is justified. CI waiting is an opportunity to investigate adjacent contracts, but never a reason to claim success before the result arrives.

### 13. Current application and status corrections

This method is already being applied to background-worker lifecycle work:

- **SenseScheduler:** PR #414 merged as `c54a82f7add75553ad256c31d0f5e9ca04066d07`; exact-head CI validated 3,001 passed, 7 skipped and 86 subtests.
- **Dynamic builder:** PR #415 merged as `93bc7a820565e577ddae155004b69dc0bcd50207`; exact-head CI validated 3,000 passed, 7 skipped and 86 subtests.
- Earlier sections 52 and 53 are point-in-time notes written before those integrations completed. Section 57 records the later Dynamic merge; this section records the SenseScheduler merge status as well.
- **World Model builder startup rollback:** PR #417 merged as `f10879963fee55a1c4ee38c6d0c717f7ee6a4230`; its exact-head workflow passed. This validates the six-worker builder's tested partial-start rollback, not process-wide boot ownership.
- **Fountain builder startup rollback:** PR #419 merged as `2bc9c9bb0120895ccf12a9729bb3f74f5872b314`; its exact-head workflow passed 3,004 tests, 7 skipped and 86 subtests. The resulting mainline push also passed the same baseline.
- **Membrane builder startup rollback:** PR #418 merged as `405ca607265c13eedcb7bf57f4a35f2da1e1846c`; its reconciled exact-head workflow passed 3,005 tests, 7 skipped and 86 subtests.
- **Producer cooperative shutdown:** PR #416 merged as `149c7d1ff7dd8b1c2c7789ed74c0ac64fb39ffe5`. Its reconciled exact-head workflow run `46140753232` passed 3,051 tests, 7 skipped and 86 subtests. The merge preserves the newer Fountain startup gate while adding cooperative stop-aware generation and deterministic producer-shutdown regressions. This is repository CI evidence, not host-level SIGTERM validation or a process-wide thread census.

The next architectural questions remain separate: inspect SignalLoop's internal-start failure rollback; then address boot-level ownership before AppState. Producer cooperative shutdown and the World Model, Membrane and Fountain builder rollback increments are now individually merged and exact-head validated. Do not turn the repeated pattern into a bulk refactor without subsystem-specific evidence.

**Unchanged boundaries:** this chapter does not modify frozen S-01–S-25/M1.8, the Master Roadmap, Phase 0/Gate 0 authority, mind-map semantics, runtime flags, databases, live host state or cognitive/action authority separation.

---


## 59. Adaptive Study — Knowing When to Stop Building and Re-examine the System (28 November 2026)

**Purpose:** make the transition between study, development and observation an explicit adaptive capability of the NEX development process. This is a method for human-led repository work; it is not a runtime agent, autonomous authority, new NEX mechanism or roadmap amendment.

### The principle: study is triggered by evidence, not by the calendar

A development process that only follows a task queue will keep implementing even after its understanding has become stale. A process that studies continuously without a decision rule can become paralysed by analysis. NEX development needs a responsive transition between modes.

The question at every meaningful checkpoint is:

**"Is our current understanding still strong enough to justify the next change, or has something happened that makes renewed study more valuable?"**

Do not wait for a user to say "study again" when the repository evidence already shows that the next implementation would rest on a weak or outdated model. Equally, do not interrupt a well-understood, bounded change merely to repeat research that cannot change the decision.

### 1. Three operating modes, one continuous process

**STUDY — reduce consequential uncertainty.**
Enter Study when the system, evidence or causal explanation is not understood well enough to justify the next action. Trace source, ownership, data flow, authority, lifecycle, consumers, tests and deployment assumptions. Compare competing explanations and seek disconfirming evidence. Study can end in a code change, a test, a design correction, a deliberate non-change or a recorded unknown.

**DEVELOP — change a demonstrated invariant or test a valuable hypothesis.**
Enter Develop when the relevant contract is sufficiently understood, the change is bounded, the authority boundary is clear, and validation can discriminate success from failure. Implement one coherent increment with explicit ownership and rollback.

**OBSERVE — let evidence accumulate and check the consequences.**
Enter Observe after a change, integration, configuration change or surprising test result. Inspect exact-head CI, test behaviour, adjacent paths, downstream effects, regressions and operational evidence. Observation is not passive waiting: it checks whether reality matches the prediction.

These are not sequential project phases. They are operating modes that can recur within one task. A change may move STUDY → DEVELOP → OBSERVE → STUDY → DEVELOP more than once.

### 2. Study-trigger signals

At every completed increment, CI result, integration boundary and material surprise, evaluate these signals. A strong signal can trigger Study immediately; several weaker signals together can also justify it.

**A. Prediction failure**
- The implementation behaves differently from the stated hypothesis.
- A test passes, but the reason it passes is unclear.
- A failure occurs outside the changed path.
- The observed downstream effect differs from the predicted effect.
- A regression appears after an apparently unrelated integration.

**B. Model staleness**
- New source paths, consumers, owners, flags or lifecycle stages are discovered.
- The architecture map no longer describes the real call graph or boot order.
- A builder's contract differs from the pattern assumed from another builder.
- A previously documented fact is contradicted by current source or CI.
- The active branch, main revision, manual or governing evidence has moved.

**C. Uncertainty outruns consequence**
- A proposed change has broad, irreversible or cross-subsystem effects but weak evidence.
- Authority, ownership, persistence or failure recovery is unclear.
- The same data has multiple possible meanings or competing consumers.
- A cognitive interpretation is being mistaken for an operation, permission or execution decision.
- Host configuration, feature activation or runtime behaviour is unknown and materially affects the decision.

**D. Repeated friction**
- Similar defects recur in different subsystems.
- Fixes repeatedly require exceptions to the same assumed pattern.
- Tests are increasingly brittle, timing-dependent or disconnected from real contracts.
- Workarounds accumulate around an unexplained root cause.
- A task keeps expanding because each local fix exposes another unexamined dependency.

**E. Weak learning yield**
- Several changes add activity without demonstrating downstream value.
- A mechanism is present but its output is unconsumed or unmeasured.
- The same investigation is being repeated without new evidence.
- More implementation would add complexity before resolving the question that determines whether it is needed.
- A simpler existing mechanism may already solve the problem.

**F. Boundary and governance signals**
- A proposed action may affect frozen S-01–S-25/M1.8, the Master Roadmap, Phase 0/Gate 0 or another approval boundary.
- A change could alter the distinction between cognition, typed operation, capability, approval, execution and verification.
- A Mind Aspect is being treated as an action gate because of its descriptive map position.
- An extrapolated obligation, score, AI recommendation or test result is being treated as authority.

A governance or authority ambiguity is a hard Study trigger: do not implement across it until the boundary is resolved by the appropriate authority.

### 3. A practical decision rule: the Study Gate

Before the next non-trivial implementation, ask five questions:

1. **Do we know what is actually happening?** Have we traced the real source path, caller, consumer, owner and lifecycle?
2. **Can we explain why it is happening?** Are plausible alternatives and at least one disconfirming observation identified?
3. **Do we know what must remain true?** Is the invariant and authority boundary explicit?
4. **Can we recognise success and failure?** Is there a baseline, a discriminating test or a clearly stated evidence limitation?
5. **Would another hour of study plausibly change the implementation decision?** If yes, study first; if no, proceed with the smallest justified change or record the remaining uncertainty.

Decision:
- If questions 1–4 cannot be answered for a consequential change, enter STUDY.
- If a governance boundary is uncertain, pause implementation and seek the correct authority.
- If the first four are sufficiently answered and the fifth is no, enter DEVELOP.
- If a change has just landed or evidence is arriving, enter OBSERVE before selecting the next task.
- If the next step depends on unavailable host evidence, stop speculative implementation and define the exact observation required.

This is a judgement protocol, not a numeric score. Do not invent a confidence percentage or use an arbitrary timer to disguise uncertainty.

### 4. Study intensity should scale with risk and surprise

Use the smallest study intervention that resolves the uncertainty:

- **Light refresh:** reread the changed function, its callers and direct tests. Appropriate when the change is isolated and predictions held.
- **Neighbourhood study:** trace adjacent producers, consumers, ownership and lifecycle. Appropriate when a connection or subsystem boundary changed.
- **Subsystem study:** reconstruct the relevant call graph, state transitions, failure and recovery paths, and test coverage. Appropriate after repeated friction or unexpected integration behaviour.
- **System study:** revisit boot order, cross-subsystem ownership, authority boundaries, persistence, global configuration and operational assumptions. Appropriate when the local explanation repeatedly fails or the proposed change has system-wide consequences.

Do not automatically expand a local surprise into a full-system audit. Escalate the scope only when evidence points beyond the current boundary.

### 5. Prevent mode oscillation and analysis paralysis

A study trigger should change the next action, not restart the entire project.

- Name the exact uncertainty that triggered Study.
- Define what evidence would resolve it.
- Bound the study to the smallest relevant neighbourhood first.
- Keep implementation tasks that remain independently justified separate.
- Return to Develop when the decision-relevant uncertainty is resolved, not when every unknown in NEX has disappeared.
- If evidence is unavailable, record the unknown and its consequence; do not endlessly investigate around the missing evidence.
- If study produces no new evidence and cannot change the decision, stop and proceed cautiously or defer.

One surprise can justify a pause; it does not automatically justify a redesign. Conversely, repeated surprises in supposedly independent components are evidence that the shared mental model may be wrong.

### 6. The learning pulse after every increment

After each material code change, test result or integration, write a short pulse:

- **Expected:** what we predicted would happen.
- **Observed:** what source, tests, CI or host evidence actually showed.
- **Delta:** what differed, including the absence of an expected effect.
- **Confidence:** what is now better established and what remains uncertain, using words rather than false precision.
- **Scope:** which architecture maps or assumptions became stale.
- **Next mode:** STUDY, DEVELOP or OBSERVE, with one sentence explaining why.

This makes the development process responsive to its own evidence. It also prevents a successful test from silently becoming proof of a broader claim than it supports.

### 7. The adaptive loop

`ORIENT → STUDY (when triggered) → FORM HYPOTHESES → PROBE → DEVELOP (when justified) → OBSERVE → LEARNING PULSE → REASSESS MODE`

The loop may move directly from Study to Observe when the correct result is no code change. It may return from Observe to Study when a prediction fails. It may remain in Develop for a small sequence of tightly coupled edits only while the invariant and causal model remain stable.

**Do not use the number of commits, elapsed time, code volume or an empty task queue as the primary reason to change modes.** Use prediction accuracy, evidence quality, model staleness, consequence, reversibility and information gain.

### 8. What this means for the NEX development assistant

The assistant must not merely execute the next item in a backlog. It must continually assess whether its understanding remains adequate for the proposed next action.

At each checkpoint it should:
- compare current source and CI against the previous evidence snapshot;
- notice when a new discovery invalidates an earlier architectural assumption;
- distinguish a local implementation gap from a deeper model gap;
- proactively recommend Study when a trigger is present, even if the user asked to continue development;
- continue independent, well-understood work where safe rather than freezing everything;
- state what it knows, what it inferred, what it does not know and what evidence would resolve the uncertainty;
- never claim host observation from repository or CI evidence alone;
- ask the founder only when a genuine authority, priority or unavailable-context decision requires it.

The assistant should be willing to say: "The next code change is not yet justified. We have discovered that our model of this subsystem is incomplete; here is the smallest study that will resolve it." It should also be willing to say: "The study gate is satisfied. Further research is unlikely to change this bounded fix; I am proceeding."

This is adaptive judgement, not autonomous project authority. The founder's governance and approval boundaries remain intact.

### 9. Worked example — Stage-2 shared-state investigation (29 November 2026)

The four reproduced Bonsai/Membrane lost updates triggered a **subsystem study**, not an immediate lock patch. The investigation expanded from the failing methods to all worker owners, shared readers, snapshot consumers, F-step semantics and the Membrane flush path. That is the correct escalation: repeated races across apparently separate methods show that the shared ownership model may be incomplete.

The development increment stayed bounded: deterministic test-only probes were added, exact-head CI was observed, and no runtime synchronization or worker topology was changed. The fourth probe was integrated on main; its duplicate standalone PR was closed rather than merged twice. The subsequent study found another unconsumed-output question: the Membrane module docstring claims feedback from flush, while the worker currently logs and discards the returned entries.

**Learning pulse:** expected that shared state would remain consistent between worker operations; observed four reproducible stale updates. The current model is insufficient to justify a runtime fix. Next mode is **STUDY** for the snapshot, F-step and flush contracts; the four probes remain active detectors. This is the chapter's adaptive loop in practice, not a new project phase or authority.
 
**Unchanged boundaries:** this chapter adds no runtime mechanism, scheduler, score, database, feature flag, cognitive authority or permission. It does not modify frozen S-01–S-25/M1.8, the Master Roadmap, Phase 0/Gate 0 or the action-authority separation.

---

## 60. Boot-Time Ownership — AppState Before Producers (28 November 2026)

### Why the study boundary moved

The recent transactional-startup fixes for the World Model, Membrane and Fountain were separate, justified increments. Their repetition exposed a wider question: even if each builder can roll back its own partial start, who owns workers that have already started when a later boot step fails before the application has constructed its shutdown registry?

This is a deliberate return to study, not scope drift. The evidence changed from several local builder defects to a common boot-orchestration boundary in `run.py`.

### Source observations

- Writers start worker threads during construction, before the original `AppState` was created.
- The original `AppState`, its `atexit` cleanup registration and the normal graceful signal handler were established late, after multiple producer startup paths.
- The direct `run.py` starts already corresponded to fields understood by `AppState`. The defect was that ownership was published too late, not that a second process-wide supervisor was missing.
- Internally-started builders still need their own transactional rollback because the caller cannot publish an object it has not yet received.
- SignalLoop was the remaining internal-start boundary after the Scheduler, Dynamic, World Model, Membrane and Fountain rollback increments.
- The decoder thread was the only direct `Thread.start()` call left in `run.py`; it is now represented as an AppState-owned worker and started through `_own_and_start`.

### Candidate ownership sequence

1. Construct Writers and Readers, with bounded cleanup for Writers already constructed if setup fails.
2. Construct `AppState` immediately and register its close callback before starting producers.
3. Publish each directly-started worker into its AppState field before calling its start method.
4. On explicit start failure, request stop and perform a bounded join; keep the reference in AppState for final cleanup if the first rollback cannot finish.
5. For internally-started builders, keep rollback inside the builder. Publish the returned owner immediately, then check for a latched boot-shutdown request.
6. Preserve one absolute shutdown deadline from the original signal through producer quiescence and Writer draining.
7. Install normal clean-shutdown semantics only after the application object is constructed. A boot abort deliberately does not write the clean marker.

### Signal handling during boot

A boot-time SIGINT/SIGTERM handler latches a request rather than closing Writers underneath a builder that may still be starting. The current synchronous startup operation is allowed to return; the next safe checkpoint unwinds startup. Builder/helper rollback runs first, then `atexit` invokes the early-registered AppState cleanup. This avoids concurrent cleanup of a builder's partially-started resources.

This means a signal can be delayed until the current builder returns. That trade-off is explicit and remains subject to host timing validation.

### Regression evidence in the candidate

- AST checks require the single AppState construction and `atexit` registration to precede producer startup paths.
- Failure injection verifies ownership is published before a direct worker start and that a thread which starts before raising is stopped and joined.
- A boot-shutdown request injected during a start call must unwind through the helper and quiesce the worker.
- AppState must honor the absolute deadline latched at the boot signal.
- SignalLoop uses a start gate so a failed `Thread.start()` cannot enter the detector loop body; its regression injects a failure after the OS thread has been created.
- The decoder uses the same owner-before-start helper; its regression injects a failure after thread creation and verifies the stop Event is set and the worker is joined.

### Boundaries and unresolved evidence

- This is repository source/test work, not a live host or robot shutdown rehearsal. Real SIGTERM delivery, service-manager timeouts, SQLite contention and hardware startup timing remain unknown.
- A synchronous builder can delay the response to a boot-shutdown request until its next checkpoint.
- Partial Writer cleanup covers constructors that returned and were published in the local registry. A failure inside a Writer constructor after an OS thread exists but before the constructor returns is handled by merged PR #424 (§62), with exact-head full-suite validation.
- SIGKILL, power loss and process abort cannot be handled by Python cleanup.
- No process-wide thread census, new runtime flag, database, cognitive mechanism, Mind Aspect action authority or frozen-spec change is introduced.

### Current status

**Merged:** PR #420, merge commit `bf5dbbed66fc0d4884471420998823f658aedc7b`. Exact-head workflow run `46144422152` passed **3,058 tests, 7 skipped, 86 subtests**; baseline check OK and the isolated sandbox probe passed. The initial run on `fa2116ecd9404011072a536a74c200c42b872777` had one stale AST assertion failure; the corrected test now recognises decoder ownership through `_own_and_start`. The merged implementation is the boot ownership baseline. It has not been validated by a live host/robot SIGTERM rehearsal; real signal delivery, service-manager timeouts, SQLite contention and hardware startup timing remain unknown.


## 61. G-92 reviewed seed bridge and CLI — implementation status correction (28 November 2026)

**Source snapshot:** `main` at `dd0f2c32bb5669d85a9b01bdf4cdc5636cc3f96f`. The RDO bridge, CLI, tests and README files listed below are blob-identical to the reconciled PR #416 exact-head source at `e6d19453e0ec63447d0f0b7fca85ffcd3eef1d1a`. Exact-head CI run `46140753232` passed **3,051 tests, 7 skipped, 86 subtests**; baseline check OK. This correction supersedes the older §43/§48 statements that the bridge/CLI did not yet exist. Section 48 remains the historical first proposal-lifecycle increment.

### Implemented surface

The current `rdo/__main__.py` exposes six provider-neutral seed lifecycle commands:

- `seed-propose`: append candidate seed alternatives against an exact raw-objective snapshot.
- `seed-review`: append an explicit decision selecting an existing alternative.
- `seed-history`: inspect raw-objective revisions and append-only review events.
- `seed-selection`: retrieve an alternative only after explicit approval.
- `seed-prepare`: read-only mapping of the approved selection into a validated `objective.v1` candidate with graph diagnostics and lineage.
- `seed-intake`: explicitly persist the approved objective and proposal lineage, then run advisory RDO planning.

The source is `rdo_adapters/reviewed_seed_bridge.py`; the CLI is documented in `rdo/README.md` and `rdo/REVIEWED_SEED_BRIDGE.md`. Regression coverage includes `rdo/tests/test_seed_proposal_cli.py` and `rdo/tests/test_reviewed_seed_bridge.py`. The cross-layer lineage regression also verifies Stage-7 handoff provenance and non-execution authority.

### Integrity and authority boundaries

- Preparation validates the exact approval event, raw-objective digest, selected alternative identity and proposal lineage. It writes neither ledger and starts no planning.
- Intake appends the validated objective and its lineage together in one objective revision record. A retry reuses the same proposal lineage and CycleStore identity rather than creating another objective revision.
- Structural diagnostics reuse Tarjan SCC and the existing cycle/tension machinery. If a cyclic component exceeds 7 nodes or 18 internal cycle edges, detailed classification remains UNKNOWN rather than attempting unbounded simple-cycle enumeration.
- Intake runs the existing advisory `run_cycle` with no authorised gates. It does not create a Stage-7 handoff, execute generated code, activate runtime policy, or write to live NEX runtime state.
- Candidate seed interpretations still originate from an external human/provider submission. The lifecycle does not itself supply an integrated provider or an autonomous raw-idea-to-seed compiler.
- The separate candidate expansion-rule lifecycle is already implemented by merged PR #352 (rdo_adapters/rule_proposals.py and rdo/tests/test_rule_proposals.py; merge commit 60cc178ba1f3c895651c86ad95345c98fd5a2198). It binds proposals to a fingerprint of the active rule/terminal catalogue, preserves applicability, assumptions, exceptions, anti-requirements, alternatives, evidence, disconfirmations and positive/negative test plans, and records append-only review decisions. Even approved_for_catalogue remains inert: no activation API or dynamic loading exists, and EXPANSION_RULES changes only through a separate reviewed code change and tests.

### Updated G-92 disposition

**G-92 is partially closed, not complete.** Both candidate lifecycle layers now exist: seed alternatives can be proposed/reviewed and explicitly bridged into objective.v1 intake; novel-kind rule proposals can be recorded/reviewed without activation. The explicit approved-seed → objective.v1 → persisted cycle → resume → Stage-7 handoff lineage path is already covered by rdo/tests/test_reviewed_seed_bridge.py::test_approved_seed_lineage_survives_objective_cycle_resume_and_stage7. The handoff is a separate explicit operation, not an automatic side effect of intake. The remaining gap is upstream raw-idea-to-seed formulation: seed alternatives still require an external human/provider; there is no integrated provider or autonomous raw-idea compiler. Planning remains advisory, and objective-context mapping and criterion verification retain their separate evidence/review path. A rule approved for catalogue consideration still requires a separate ordinary source change, tests and CI before it can enter the active catalogue. No provider is inferred, no rule is automatically promoted, and no execution authority is created.

This update corrects the development status only. It does not create a new rule, activate a candidate, create a Stage-7 handoff, authorize execution, or change frozen S-01–S-25/M1.8, the Master Roadmap, Phase 0/Gate 0 or Phase 1 authority.

## 62. Writer constructor rollback after partial thread creation — merged PR #424 (28 November 2026)

**Source snapshot:** current main after merged PR #420 (`bf5dbbed66fc0d4884471420998823f658aedc7b`), #422 (`870d16359084db56de6e117aa90a8212abcb6350`), #423 (`c374185338070aeb2653227c04c487ef11fd5e6c`) and #424 (`b604ddfe4949b504196e005399c602677af157bd`). The final Writer rollback change was squash-merged from the rebased PR #424 branch.

### Source-derived gap and correction

`Writer.__init__()` calls `start()`. If `Thread.start()` raises after the OS thread has actually been created, construction raises before returning the Writer instance while its daemon worker may remain alive. The bounded correction catches startup failure, closes admission, queues the existing shutdown sentinel, and joins for at most 10 seconds while preserving the original exception. A worker that outlives rollback remains referenced and admission remains closed; a later retry cannot create a second concurrent writer. Once the worker exits, the stale sentinel is discarded and a fresh queue is used. Failure before OS thread creation leaves the object restartable.

### Regression coverage

Four deterministic cases cover: post-OS-start exception and worker rollback; pre-thread-creation failure and retry; worker database-open failure during caller-side start failure; and bounded rollback timeout, retained worker reference, and later retry without a stale sentinel. The timeout regression also asserts the rollback flag, sentinel flag and queue are clean before retry.

### Integration boundary

This is complementary to merged PR #420: #424 owns the individual partially started Writer, while #420 owns already-created producers during boot before AppState takes over. **Merged:** PR #424, merge commit `b604ddfe4949b504196e005399c602677af157bd`. Exact-head workflow run `46145202367` passed **3,064 tests, 7 skipped, 86 subtests**; baseline check OK and isolated sandbox probe passed. The mind-map check reports `p1_continuity` source drift because `substrate/writer.py` changed after its 2026-11-27 verification; this is an evidence-refresh item, not a failed test. No live dual-writer or host/robot runtime rehearsal is claimed.

**Unchanged boundaries:** no Writer transaction semantics, schema, runtime configuration, frozen S-01–S-25/M1.8, Master Roadmap, Phase 0/Gate 0, Phase 1 authority, descriptive Mind Aspect role, or cognitive/action authority separation is changed.

---

## 63. Rule-proposal ledger append durability and replay validation — merged PR #423 (28 November 2026)

**Merged:** `c374185338070aeb2653227c04c487ef11fd5e6c`. Candidate branch head `df33ed8140b08fa10f28988268fe018222a2a2bf`; exact-head workflow run `46144136825` passed **3,054 tests, 7 skipped, 86 subtests**; baseline check OK and the isolated sandbox probe passed.

### Source-derived corrections

- Validate the prospective event against the complete replay snapshot while holding the exclusive ledger lock, before writing bytes.
- Apply the configured byte limit to the encoded append, not merely the pre-existing ledger size.
- After first creating the ledger, fsync the file and then its parent directory so the directory entry is included in the durability boundary.
- Regression coverage verifies parent-directory fsync and that a malformed prospective event appends no bytes (the empty ledger file may exist).

This is a narrow integrity/durability correction to the existing append-only rule-proposal ledger. It does not change event schemas, review decisions, catalogue activation, execution authority or live runtime behavior.

**Unchanged boundaries:** no frozen S-01–S-25/M1.8, Master Roadmap, Phase 0/Gate 0, Phase 1 authority, cognitive/action authority or runtime feature-flag design is changed.

---

## 64. Provider-neutral CLI for inert expansion-rule proposals — merged PR #432 (28 November 2026)

**Merged:** [PR #432](https://github.com/kron777/Nex_v5.0/pull/432), merge commit `e29c6d8e2a8a486a54272445baab58ff5b1c5610`. This exposes the already-implemented `RuleProposalStore` lifecycle through three commands: `rule-propose` submits an exact-schema request/candidate envelope; `rule-review` appends an explicit review decision; and `rule-history` inspects proposals/events with an optional proposal filter. The default ledger remains `rdo/.cycles/rule_proposals.jsonl`.

The commands reuse the existing store and its catalogue fingerprint, schema validation, append-only hash chain, exclusive locking, prospective-event replay validation and fsync behavior. No second ledger or rule engine is introduced. The JSON envelope rejects unknown fields and duplicate JSON properties before store access. Proposer/reviewer labels remain caller-attributed, not identity-authenticated. The request is sourced from the RDO novel-kind frontier; the candidate remains human/external-provider supplied. The CLI persists and reviews proposals but does not invoke a model or implement an autonomous raw-idea-to-rule generator.

**Authority boundary:** `approved_for_catalogue` remains inert. No activation, dynamic loading, generated-code execution, catalogue mutation, runtime action or authority grant is exposed. The only route into `EXPANSION_RULES` remains a separate reviewed source change with tests and CI.

**Validation:** new `rdo/tests/test_rule_proposal_cli.py` covers command routing, review fields, filtered history, exact input-field and duplicate-key rejection before store access, and a real-ledger end-to-end check that approval leaves `EXPANSION_RULES` unchanged. Exact-head workflow run `46146066321` passed **3,068 tests, 7 skipped, 86 subtests**; baseline check OK and isolated sandbox probe passed. The mind-map warning for stale `p1_continuity` anchors is addressed by merged PR #437.

**Unchanged boundaries:** no frozen S-01–S-25/M1.8, Master Roadmap, Phase 0/Gate 0, Phase 1 authority, or cognitive/action authority is changed.

---

## 65. P1 continuity evidence refresh after Writer rollback — merged PR #437 (28 November 2026)

**Merged:** `af52387c3a0d3bc6f041b6d4d9413c74944adc68`. The `p1_continuity` node's source anchors now cite `substrate/writer.py:58-213` and `:214-375`, with `last_verified: 2026-11-28`. The note records the merged PR #424 partial-start rollback and its exact-head tests while preserving the existing preventive-vs-detective distinction and FAIL falsifier: rollback protection does not detect two writers claiming the same subject.

Exact-head workflow run `46146816088` passed **3,068 tests, 7 skipped, 86 subtests**; baseline check OK and isolated sandbox probe passed. Mind-map verification reports 30 nodes, 0 unverified, 12 dark and 2 blocked. The stale `p1_continuity` warning is cleared. Remaining warnings are two missing doctrine reference files (`VIRTUE_SLATE.md`, `mental_factors_inventory_alobha_spec.txt`) and the overdue `p13_finitude` unblock dated 2026-11-21; they remain visible and unmodified.

No live dual-writer or host/robot rehearsal is claimed. The mind map remains descriptive and has no action-control authority.

---

## 66. Objective intake first-revision directory durability — merged PR #438 (28 November 2026)

**Merged:** PR #438, merge commit `6de891fe128e144bc4428eb6a78b4f45c09decf7`. `ObjectiveInputStore.append()` now fsyncs the containing directory after the first `<objective_id>.jsonl` entry is created. A file fsync protects file contents; the additional directory fsync includes the new directory entry in the durability boundary.

**Bounded correction:** while holding the per-objective exclusive lock, detect first creation; append and fsync the revision file; then fsync the containing directory. Later revisions retain the existing file-only fsync behavior. The immutable revision schema, SHA-256 chain, lineage checks, locking and replay semantics are unchanged.

**Regression coverage:** `rdo/tests/test_objective_intake_durability.py` verifies first creation fsyncs the file then the parent directory, while a later revision fsyncs only the existing file. README records the durability boundary. Exact-head workflow run `46147315394` passed **3,070 tests, 7 skipped, 86 subtests**; baseline check OK and isolated sandbox probe passed. That branch's mind-map check still emitted the stale p1 warning because its base preceded merged PR #437; the current mainline has the refreshed evidence recorded in §65.

**Boundaries:** no objective schema, approval, planning, Stage-7, execution, runtime state, frozen S-01–S-25/M1.8, Master Roadmap, Phase 0/Gate 0 or cognitive/action authority is changed. No live database or host process was accessed.

---

## 67. Objective intake symlink and special-file path rejection — merged PR #439 (28 November 2026)

**Source-derived gap:** unlike the seed and rule-proposal stores, `ObjectiveInputStore` previously opened objective revision and lock paths without rejecting symlinks. A dangling ledger symlink could be treated as an empty history, and an existing symlink could redirect reads/appends outside the configured store directory. FIFO/device paths could also block or behave unlike regular ledger files.

**Bounded correction:** centralize safe opens for objective ledger and lock files. Reject symlinks before open and use `O_NOFOLLOW` where supported to close the check/open race; use non-blocking opens and require regular files so FIFOs and other special files are rejected. Preserve the existing per-objective flock, append-only revision chain, file/directory fsync, lineage validation and replay behavior.

**Merged:** PR #439, merge commit `51509a93aa204fe6fb34b75a88d0b3edec455e70`. Exact-head workflow run `46148127739` passed **3,074 tests, 7 skipped, 86 subtests**; baseline check OK and isolated sandbox probe passed. Mind-map verification reports 30 nodes, 0 unverified, 12 dark and 2 blocked; the `p1_continuity` warning remains cleared. Remaining warnings are the two missing doctrine references and overdue `p13_finitude` unblock, unchanged.

**Boundaries:** no objective schema, revision hash-chain, approval, planning, Stage-7, execution, runtime state, frozen S-01–S-25/M1.8, Master Roadmap, Phase 0/Gate 0 or cognitive/action authority is changed. No live database or host process was accessed.

---

## 68. Consistent seed and rule proposal history snapshots — candidate PR #441 (28 November 2026)

**Source-derived race:** the `rule-history` and `seed-history` CLIs previously called `proposals()` and `events()` separately. Each call acquired a valid shared ledger read, but a concurrent review append between those reads could produce a response whose proposal status and event list described different ledger revisions.

**Bounded correction:** `RuleProposalStore.history()` and `SeedProposalStore.history()` each read and validate their append-only ledger once, derive proposal state and filtered event rows from that same snapshot, and return both together. Both CLIs now use these APIs. Optional proposal-ID validation and unknown-ID errors remain explicit.

**Regression coverage:** `rdo/tests/test_rule_proposals.py` and `rdo/tests/test_seed_proposals.py` assert each history operation reads its ledger once and returns a review status consistent with the event sequence. Both CLI routing tests exercise the snapshot-based methods. Original implementation/test head `611ad5f6aff4c1aea44574fb9defae8a80309def` passed exact-head workflows `46149016907` and `46149041938`, each with 3,076 passed, 7 skipped and 86 subtests. The rebased integration branch includes the later #442 duplicate-key guard and requires its own exact-head run; no pass is claimed for that combined head.

**Boundaries:** read-only reporting only. No proposal schema, review semantics, rule-catalogue activation, action authority, runtime state, frozen S-01–S-25/M1.8, Master Roadmap or Gate 0 boundary changes.

---

---

## 69. Reject duplicate JSON keys in seed proposal CLI input — merged PR #442 (28 November 2026)

**Source-derived gap:** `seed-propose` used the default `json.load()`, which silently accepts duplicate object keys and retains the last value. The parallel `rule-propose` path already rejected duplicates, including nested objects.

**Bounded correction:** route seed proposal input through the shared recursive duplicate-key hook. The hook raises `ValueError`, which both CLI paths report as a concise input error with exit code 2. Duplicate keys are rejected before the proposal store is opened.

**Regression coverage:** `rdo/tests/test_seed_proposal_cli.py` covers duplicate top-level and nested properties and asserts the store is never accessed. Existing rule-proposal duplicate-key coverage remains in place. **Merged:** PR #442, merge commit `4ede2994e5177ad6b56211ddc0f91c274222caaa`. Exact-head workflow run `46151854310` passed **3,075 tests, 7 skipped, 86 subtests**; baseline check OK and isolated sandbox probe passed.

**Boundaries:** no seed schema, proposal/review semantics, provenance, approval, intake, planning, Stage-7, execution authority or runtime behavior changed.

---



---

## 70. Stage-2 → Bonsai → Fountain workspace consumer test — merged PR #461 (29 November 2026)

**Source snapshot:** main at `fe2103d11473ccd61565744d911b9ac455283bb3`. **Test head:** `9cb7c4cc2bff7068042264d24526f7f4e6f70782`. **Merge commit:** `fe2103d11473ccd61565744d911b9ac455283bb3`.

### Why this increment existed

The existing `tests/test_dynamic.py::test_bonsai_focus_propagates_to_fountain_branch_pick_and_workspace_frame` sends controlled external `ai_research.arxiv` events through the Stage-2 A–F pipeline, verifies Bonsai focus/texture changes, and exercises Fountain's branch-pick helper plus the pure Global Workspace arbitration core. Source tracing separately confirms that Fountain obtains `dynamic_state.status()`, passes that status into `_build_prompt()`, and that the normal prompt builder calls `global_workspace.arbitrate(dynamic_status)` when `NEX5_GLOBAL_WORKSPACE=1` (source default).

The prior test did not cross that final application boundary: it called the pure candidate and arbitration helpers directly. PR #461 added a test-only assertion that instantiates `FountainGenerator`, invokes its actual `_build_prompt()` consumer with the Bonsai-derived status, and expects the resulting prompt to contain the Bonsai-derived frame.

### Exact-head validation

- Exact-head workflow run **46195148112** on test head `9cb7c4cc2bff7068042264d24526f7f4e6f70782`: **3,077 passed, 7 skipped, 86 subtests passed** in 247.18 seconds.
- Disposable sandbox probe: **OK** (unprivileged, no capabilities or credentials, read-only source, disposable data/tmpfs, no default route and no outbound network).
- Baseline checker: **OK**, zero known-intentional deselections.
- Mind-map verification completed with 30 nodes, 0 unverified, 12 dark and 2 blocked; it emitted existing warnings for missing cited files `VIRTUE_SLATE.md` and `mental_factors_inventory_alobha_spec.txt`, plus the past-due `p13_finitude` unblock. These warnings did not fail the workflow and are not claimed as resolved by this PR.
- Merged as PR #461, squash merge commit `fe2103d11473ccd61565744d911b9ac455283bb3`.

### Scope and evidence boundary

One test file only: `tests/test_dynamic.py` (+19 lines). No runtime source, feature-flag default, database schema, live service, host state or experiment state changed. This validates the isolated fixture path through the real Fountain prompt consumer. It does not establish live host liveness, prompt influence on the model's output, a beneficial behavioural effect, or whole-system cognitive integration. Branch-pick helper coverage remains distinct from proof of a complete real Fountain generation cycle.

**Next evidence step:** PR #463 separately probes a full mocked generation and next-fire self-narrative carry. Its CI must be reviewed on the current main base before any merge.

**Boundaries:** no frozen S-01–S-25/M1.8 content, Master Roadmap, Phase 0/Gate 0 boundary, Tibetan mind-map policy, cognitive/action-authority separation, runtime behaviour or deployment state changed.

---

## 71. Fountain branch selection → carried context → self-narrative trace (29 November 2026)

**Source snapshot:** main at `85388b87f671f384c8afeafdad2f726efeea9ebb`. This is a source/configuration trace only; no host environment or running process was inspected.

### Connected source path

1. Fountain's `_generate()` obtains `dynamic_state.status()`, which includes the Stage-2 Bonsai branch focus vector. After the generated thought returns, it sorts those branches and selects `hot_branch` through `_weighted_branch_pick()`.
2. The selected branch is recorded in `recursion_attrib` and in the resulting `fountain_events.hot_branch` row. The thought and selected branch are also passed to the carry path.
3. Unless `NEX5_RETRIEVAL_TEETH=1` diverts the carry, `_carry_branch` remains the selected `hot_branch`. The tracked `nex_keepalive.sh` launch command does not set `NEX5_RETRIEVAL_TEETH`; any parent/systemd override remains unknown.
4. When enabled, `NEX5_HOT_OBSERVER=1` passes the thought and carried branch to `hot_observer.observe()`. That observer writes a branch-tagged meta-belief every third eligible fire; it is not a per-fire write.
5. When enabled, `NEX5_MOMENTUM=1` calls `capture_momentum()` with the thought and carried branch. The momentum row stores both the fragment and branch.
6. `SelfNarrative.build_narrative()` independently reads recent branch IDs from the last two hours of `fountain_events.hot_branch`, reads the most recent eligible hot-observer belief, and calls `read_momentum()`, whose returned carry line includes the branch label when present.
7. Fountain constructs its `SelfNarrative` instance only when `NEX5_SELF_NARRATIVE=1`, and `_build_prompt()` injects the resulting narrative only under that same flag.

The tracked `nex_keepalive.sh` launch command sets `NEX5_SELF_NARRATIVE=1`, `NEX5_HOT_OBSERVER=1`, `NEX5_MOMENTUM=1`, `NEX5_GLOBAL_WORKSPACE=1` and `NEX5_BRANCH_TEMP=0.35`. This establishes the checked-in launcher configuration, not the actual environment of a running host. Parent environment files, systemd overrides, process identity and current flag values remain unverified.

### Interpretation and evidence boundary

This is a meaningful source-level route from numeric Stage-2 attention through Fountain into persisted, branch-labelled context that can be reintroduced into a later prompt. It is not merely a list of faculties. The original-base full-generation fixture passed, and its current-main replay passed exact-head workflow 46228917398 in PR #465 (3,078 passed, 7 skipped, 86 subtests); PR #465 was merged as `5d25453457308255ad17c003df0c4ffbe56b7d52`. Timing matters: `_build_prompt()` consumes the status snapshot before the model call, so the Bonsai-derived workspace frame can influence the current fire. `_weighted_branch_pick()` runs only after the thought has been generated; it does not select the sentence that has already been produced. It labels the completed fire and seeds later context. The tracked launcher sets `NEX5_BRANCH_TEMP=0.35`, which affects only the post-generation branch attribution/carry choice. It does not soften or randomise the Bonsai candidate inside current-fire Global Workspace arbitration, which first takes the highest-focus branch and then competes that candidate against surprise, momentum, stakes and drive. Both operations use the same status snapshot. The workspace frame and the carried self-narrative are separate prompt contributions with different producers and timing. Do not mistake the persisted `internal.fountain` sense event for a feedback edge into Bonsai: Stage 2 deliberately assigns zero attention magnitude to `internal.*` telemetry, preventing Fountain's own output from pinning the systems branch or recursively steering the same attention loop. The branch-continuity route described here instead reads the separate `fountain_events` and momentum records. This is an intentional negative edge, not an unconnected wire to repair.

It still does not prove that the host is running this launcher, that the flags are active, that the next prompt actually receives the expected narrative in deployment, or that the language model uses it to change subsequent thought selection. A prompt contribution is not a measured behavioural effect. The Tibetan mind map remains descriptive and does not participate as an action authority in this pathway. Nor is this yet sentence-to-machine-code synthesis: it couples free-form thought with a branch identifier and carries narrative context, but does not derive a typed operation, validate capabilities, route approval, execute code or verify an outcome. Those architectural boundaries remain separate.

### Next bounded test seam

PR #461 is merged and exact-head CI passed (see §70). The full-generation continuity test first passed on its original base in PR #463, then was replayed against current main in PR #465. Exact-head workflow 46228917398 passed 3,078 tests, 7 skipped and 86 subtests; the sandbox probe and baseline check passed. PR #465 was squash-merged as `5d25453457308255ad17c003df0c4ffbe56b7d52`. No live flags, host services, databases or experiment state should be changed.

**Boundaries:** no frozen S-01–S-25/M1.8 content, Master Roadmap, Phase 0/Gate 0 boundary, runtime code, feature defaults, host state or action authority changed by this source study.


---

## 72. Full Fountain branch-to-self-narrative continuity probe — PR #463 (29 November 2026)

**Original-base candidate:** draft PR #463, corrected head `4014ebce7732cf1a85625c689c91737a7f69f749`, originally based on main `18c8f06171e1de35c3210831a49b63d0e2487af0`. Its corrected exact-head workflow 46196053517 passed 3,078 tests, 7 skipped and 86 subtests. Because it did not include all current-main changes, the test was replayed in PR #465 against main `85388b87f671f384c8afeafdad2f726efeea9ebb`; current-main workflow 46228917398 also passed 3,078 tests, 7 skipped and 86 subtests, and PR #465 merged as `5d25453457308255ad17c003df0c4ffbe56b7d52`.

### Probe design

The new isolated test in `tests/test_fountain.py` supplies a deterministic status with `ai_research` as the hottest branch, enables the existing self-narrative and momentum paths only within the test process, and forces branch temperature to zero for deterministic selection. It runs a real `FountainGenerator.generate()` call against a mocked VoiceClient and temporary test databases, then checks:

1. the selected branch is recorded in `fountain_events.hot_branch`;
2. the same branch is stored in the momentum row;
3. the next `_build_prompt()` includes the recent-attention branch summary from Fountain events;
4. the next prompt includes the branch-labelled carried-thread line from momentum.

The test passes the beliefs Reader required by the actual SelfNarrative prompt-injection block, alongside the canonical beliefs Writer. The hot observer and retrieval-teeth diversion are explicitly disabled so they cannot add unrelated writes or change the selected carry branch. The test does not alter any project or host configuration.

### Evidence boundary

The first attempt, head `3c26932c22c57d069028cde135672eff7516f303`, failed only in the new test: 3,077 passed, 7 skipped, 86 subtests, 1 failed. `ReadinessEvaluator.score()` consumes categorical `focus_increment`, while branch ranking consumes numeric `focus_num`; the fixture initially supplied only the latter, so readiness correctly returned below threshold and `generate()` returned None. The corrected fixture supplies `focus_increment='f'` for `focus_num=0.9` and `focus_increment='b'` for `focus_num=0.2`. Corrected original-base workflow 46196053517 passed. Current-main replay workflow 46228917398 passed 3,078 tests, 7 skipped and 86 subtests in 211.00s, with sandbox probe and baseline check OK. PR #465 merged as `5d25453457308255ad17c003df0c4ffbe56b7d52`. The merged test establishes a fixture-level, two-fire source path from selected numeric-attention branch through persistence into the next self-narrative prompt. It does not establish host activation, model uptake, improved behaviour or subjective continuity.

**Next evidence step:** inspect the live deployment/host flag state and verify actual prompt receipt only when a controlled Phase 0/Gate 0-authorised observation permits it. Behavioural uptake still requires a separate preregistered experiment; the fixture test alone does not establish it.

**Boundaries:** tests only; no runtime code, feature defaults, frozen S-01–S-25/M1.8, Master Roadmap, Phase 0/Gate 0 authority, host process, live database or experiment state changed.


---

## 73. Bonsai concurrent mutation and status-snapshot consistency — source review and reproduced probes (29 November 2026)

**Source snapshot:** main at `30cc14221aa9c0acab8bbcc3012d5b72b32b79a6` (PR #465, PR #466 and the follow-up commit add tests only; Bonsai/Membrane runtime source unchanged). Paths inspected: `theory_x/stage2_dynamic/bonsai.py`, `theory_x/stage2_dynamic/__init__.py`, `theory_x/stage2_dynamic/pipeline.py`, `theory_x/stage2_dynamic/membrane.py`, `tests/test_dynamic.py`, `tests/test_dynamic_concurrency_characterization.py`, and the Fountain status consumer in `theory_x/stage6_fountain/generator.py`.

### Observed ownership and access pattern

- The Dynamic `_sense_poll_loop` calls `run_pipeline()` on the shared BonsaiTree; the pipeline calls `tree.attend()` for matched branches.
- The separate `_accumulator_loop` calls `tree.decay_pass()` every 30 seconds, mutating focus and texture across the same node objects.
- The separately started `_consolidation_loop` calls `consolidation_pass()` every 60 seconds. When external input is quiet, that function also calls `tree.decay_pass()` and `tree.prune_pass()`, so it can perform a second decay and delete non-seed branches while the sense-poll worker and other readers are active.
- `DynamicState.status()` calls `tree.snapshot()`, then separately reads `membrane.aperture`, `_consolidation_active` and `_pipeline_runs`. Those values are maintained by separate worker loops, so the returned status is a composite observation rather than a transactionally captured whole-state snapshot. Fountain obtains a status for its prompt/branch phase and reuses that dictionary for Global Workspace framing and post-generation branch attribution. The periodic `_snapshot_loop` also calls `tree.snapshot()`; the aperture loop separately reads `all_nodes()`.
- There are at least two status reads in a normal Fountain generation: `ReadinessEvaluator.score()` calls `dynamic_state.status()` to decide eligibility, then `_generate()` calls `dynamic_state.status()` again after the readiness gate for prompt framing and branch attribution. Thus readiness and current-fire framing can observe different moments; the latter two consumers share the second status dictionary.
- `BonsaiTree` has no explicit lock or other synchronization around `_nodes`, node fields, `attend()`, `decay_pass()` or `snapshot()`. `snapshot()` first obtains a list of node references, then reads their fields and computes aggregate values.
- The `decay_pass()`-versus-`attend()` stale-write candidate is now test-reproduced. The deterministic probe pauses decay at the focus assignment after the old value has been read, lets `attend()` complete and increment focus, then resumes the stale decay write; the final focus falls below the value captured after attendance. Main commit `52b93ddddf3e06e7701d291442f4e1992c07a862` adds this probe to `tests/test_dynamic_concurrency_characterization.py`. No runtime source changed.
- The shared `Membrane` has a parallel ownership issue: pipeline `step_D()` reads `aperture`, `step_F()` calls `add_to_accumulator()`, the aperture worker calls `recalc_aperture()`, and the accumulator worker calls `decay_accumulator()`/`flush_accumulator()`. There is no explicit lock around `_aperture`, `_accumulator` or `_total_weight`. Both candidate interleavings are now reproduced by PR #466: (a) decay captures its iteration view, a concurrent pipeline append completes, then decay replaces the list/total from the earlier view and drops the accepted entry; (b) flush copies the list, a concurrent append completes, then flush resets the accumulator and total without returning that entry. These are test-reproduced lost-update defects. The runtime methods remain unchanged.
- There is a narrower potential interleaving inside one A–F pipeline pass: `step_E()` reads a branch, then `step_F()` later calls `tree.attend()`. If pruning occurs between them, `attend()` returns `None`, but `step_F()` still accumulates and logs the F event. Cross-stage tracing now clarifies that F means a processed sensory event, not successful Bonsai attendance: Stage 3 `PipelineHooks` consumes the event using its sensation source and branch ID to corroborate matching beliefs, without checking the attendance return. The remaining question is whether a stale branch ID should be retained in the Stage-2 accumulator if flush feedback is ever implemented; no defect has been demonstrated.
- `prune_pass()` has a second check-to-delete window: it reads a node's low `focus_num`, increments `prune_counter`, and if the hold threshold is met deletes the branch. PR #466 deterministically reproduced the interleaving: pause immediately before dictionary deletion, let `attend()` complete and return the node (raising focus and resetting `prune_counter`), then resume deletion. The branch is still removed because the prune path does not re-check either value. This is a test-reproduced lost update.
- The current `tests/test_dynamic.py` covers sequential attention propagation, decay, branch selection, and Dynamic worker startup/shutdown. `tests/test_dynamic_concurrency_characterization.py` now contains four deterministic lost-update probes: prune-after-attend, Membrane decay dropping a concurrent append, Membrane flush dropping a concurrent append, and Bonsai decay overwriting a concurrent attendance. Snapshot consistency across Stage 4 and Stage 6 consumers remains uncharacterized; F-event semantics is now source-traced.

### Membrane accumulator flush: documented feedback versus current call path

The Stage-2 `Membrane` module docstring says the accumulator, on flush, “synthesises pattern-sensations and feeds them back through the pipeline.” The current production worker does not do that: `_accumulator_loop()` calls `decay_accumulator()`, calls `flush_accumulator()`, and uses the returned list only to log its length. The entries then leave scope. The only production call site for `flush_accumulator()` found in the inspected Stage-2 path is this worker; the inspected GUI, Fountain generator and crystallizer contain no accumulator consumer. The Stage-2 README describes “patterns of engagement” but does not specify a feedback loop.

The A–F F-step has a related semantic nuance. `step_F()` calls `tree.attend()` but ignores its return value, then adds the branch/provenance/magnitude to the Membrane accumulator, logs a pipeline F row and increments its count. Its docstring says the return is the “count logged”; the `pipeline_events` schema has no attendance-success field. Therefore an F row is currently evidence that the pipeline logged an F-stage event, not proof that Bonsai attendance succeeded. A prune between E and F can leave a branch ID in the accumulator even when `attend()` returned `None`; whether this is intentionally retaining sensory input or an orphaned reference remains unverified.

**Disposition:** source/documentation contract mismatch, not yet a verified behavioural defect. The class docstring may be aspirational/stale, or the feedback wire may be missing. The frozen specification/roadmap authority for this loop has not been located in this pass. Do not implement feedback, remove the claim, add another event store, or change the F-step semantics until the intended contract and all consumers are traced.

### Cross-stage consumers: F event and DynamicState status

The Stage-2 state is consumed across later stages; do not confuse the two Membranes.

- **Stage 3 World Model:** `build_world_model()` registers `PipelineHooks.on_pipeline_event` on `dynamic_state._pipeline_hook`. Stage-2 `run_pipeline()` calls it after F. The hook filters at magnitude 0.6, tokenizes the sensation source and branch ID, and corroborates a belief when overlap reaches 0.7. It does not require `tree.attend()` to have returned a node. This makes F a processed sensory event, not an attendance-success record.
- **Stage 4 Membrane:** this is a separate `MembraneState` with its own classifier, self-model and query router. It receives DynamicState as a separate dependency. `SelfModel.snapshot()` calls `dynamic_state.status()` twice (meta-awareness and attention); `QueryRouter._outside_route()` calls it again for outside-query context. The GUI calls this Stage-4 router. These reads consume the composite Stage-2 status, not the Stage-2 accumulator.
- **Stage 6 Fountain:** readiness calls `dynamic_state.status()`, then generation obtains a second status for prompt framing and branch attribution. The latter is shared with Global Workspace framing and post-generation attribution.

The Stage-2 Membrane accumulator remains separate. Its flush result is still only counted in a log and discarded by `_accumulator_loop()`; neither the Stage-3 hook nor the Stage-4 Membrane consumes flushed batches. See `research/NEX_STAGE2_CROSS_STAGE_CONSUMER_TRACE_2026-11-29.md`. See `research/NEX_STAGE2_CROSS_STAGE_CONSUMER_TRACE_2026-11-29.md` for the full source path and object-identity distinction.

### What this does and does not establish

Four concrete lost-update interleavings are now represented by deterministic expected-failure tests: prune-after-successful-attend and the two Membrane append-loss races from PR #466, plus Bonsai decay overwriting concurrent attendance (main commit `52b93ddddf3e06e7701d291442f4e1992c07a862`). PR #467's equivalent standalone probe passed exact-head workflow 46230370327: 3,078 passed, 7 skipped, 4 xfailed and 86 subtests; sandbox, baseline and mind-map checks passed. PR #467 was closed as superseded because main now carries the probe in the existing concurrency test file. The main commit message records the same suite counts; no separate workflow run is attached to that commit in the GitHub run listing at this time. The broader snapshot-consistency question remains source-derived and unproven: concurrent updates could make a status read reflect values from slightly different moments, and readiness/prompt use separate status reads. No claim is made that snapshot inconsistency has itself caused an incorrect Fountain decision.

### Next research step — do not add a lock yet

1. Preserve all four expected-failure characterization tests as active defect detectors; do not turn them into accepted behaviour or suppress their xfail reasons. The fourth probe is integrated on main in commit `52b93ddddf3e06e7701d291442f4e1992c07a862`.
2. PR #467's separate probe passed exact-head workflow `46230370327` (3,078 passed, 7 skipped, 4 xfailed, 86 subtests; sandbox/baseline/mind-map checks passed) and was closed as superseded by the equivalent mainline test. PR #470's current-main CI will provide a full-suite validation including the integrated test.
3. Characterize whether a branch ID from an E/F prune interleaving should remain in the Stage-2 accumulator when `attend()` returns `None`; Stage 3 currently consumes the F event as processed sensory evidence, not successful tree attendance.
4. Establish which consumers require a coherent multi-field snapshot and which only need a best-effort ranking signal across both BonsaiTree and Membrane.
5. Read `research/NEX_STAGE2_CONCURRENCY_REMEDIATION_STUDY_2026-11-29.md` for the source-bounded ownership map, invariants and lock/actor/snapshot options. No remediation is selected; first resolve F-step, flush-feedback and snapshot contracts. If coherent snapshots are required, design deterministic probes before choosing locks, immutable copies or ownership serialization.
6. If eventual/best-effort consistency is the intended contract, document it and test the required weaker invariants rather than introducing synchronization for appearance.

Do not interpret the absence of a lock as permission to add one. This is a research obligation discovered by tracing the actual shared object across worker owners and downstream consumers.

**Boundaries:** no runtime code, thread model, feature flag, database, frozen S-01–S-25/M1.8, Master Roadmap, Phase 0/Gate 0 or host state changed.


---

## 74. Current chat sentence-to-tool path and the operation-authority gap (29 November 2026)

**Source snapshot:** main at `30cc14221aa9c0acab8bbcc3012d5b72b32b79a6` (PR #466 and the follow-up commit added test-only characterization; no runtime code changed). Paths inspected: `gui/server.py`, `theory_x/stage_capability/tool_caller.py`, `theory_x/stage_capability/tools.py`, `tests/test_tools.py`, `tests/test_gui.py`, and `theory_x/stage_gate/coherence_gate.py`.

### The existing live source path

1. `create_default_state(with_tools=True)` is the default; it instantiates `ToolRegistry` and `ToolCaller` when tools are enabled.
2. The public `POST /api/chat` route receives the human sentence. After the chat context is assembled, the route calls `ToolCaller.should_use_tool(prompt)`.
3. If a supported pattern matches, `build_tool_kwargs()` creates the tool-specific arguments and the route calls `ToolRegistry.execute()` directly, without a separate user-confirmation or action-approval step.
4. On success, `build_tool_prompt()` formats the result and appends it to `belief_text`; the later voice prompt includes that context. The route also records tool-execution and prompt-injection trace events when the trace overlay is enabled.
5. `tests/test_gui.py::test_chat_calculation_uses_safe_tool_wire` exercises this route with `calculate 15 * 37`, checks `tool_used == "python_exec"`, and verifies `Result: 555` appears in the captured voice request. `tests/test_tools.py` covers the selector, registry and rejection boundaries.

This is a real sentence-triggered capability path through a GUI route into a tool result and then into the model's response context. It is stronger than a disconnected helper function. It is still a narrow, heuristic selector, not a general sentence compiler. The separate chat-faculty path is documented in `research/NEX_CHAT_FACULTY_WIRE_MAP_2026-11-28.md`: those faculties contribute prompt/interpretation blocks. In the inspected source order, ToolCaller receives the raw user `prompt`, not the faculty-block outputs. The cognitive interpretation path and capability-selection path therefore converge in the final voice prompt, but are not yet joined through a shared structured operation representation.

### What the current capabilities actually do

- `python_exec` is a historical tool name, not arbitrary Python execution. The sentence extractor accepts a narrow numeric expression after recognised prefixes, enforces character and AST-node limits, and emits an explicit arithmetic expression. The registry interprets an AST allowlist in-process; it does not use `exec`, `eval`, `compile` or a subprocess. Natural-language input is not a fallback source-code argument.
- `beliefs_query` performs a bounded retrieval from NEX's own belief store; it does not mutate beliefs.
- `web_fetch` requires an explicit URL or supported CoinGecko symbol/price pattern. The registry restricts HTTP(S), rejects embedded credentials and unapproved domains, disables redirects, applies a timeout and limits fetched text. This is retrieval, not a general web search or an arbitrary network-action interface.
- The selector uses explicit regular-expression/prefix patterns. It does not consume the existing Mind Aspect outputs or a typed Sentence Code representation in this call path. The map's source of truth is `mind_map/MIND_MAP.yaml`; its `.mmd`/SVG outputs are generated. Its `meta.constraint` states that the map is descriptive only, and `tests/test_mind_map_policy.py` enforces both that constraint and the prohibition on runtime imports/loads of the map. This is a repository-level guard for the interpretation/action-authority separation.

### Artifact-location checkpoint — preserve, do not recreate

The existing Mind Aspects are present in the current repository: `mind_map/MIND_MAP.yaml` is the descriptive source of truth (30 mapped nodes in the current map check), and `research/NEX_CHAT_FACULTY_WIRE_MAP_2026-11-28.md` traces thirteen chat-faculty blocks and their actual source-level dependencies into prompt assembly. The modules themselves remain the cognitive interpretation sources; the map is not their runtime engine or an action authority.

The canonical source path/schema for the user's existing **Sentence Code** has not yet been pinned by this trace. This is a locator gap, not a claim that the artifact is absent. A recursive tree inventory of main `30cc14221aa9c0acab8bbcc3012d5b72b32b79a6` returned 1,088 entries, including 311 `theory_x/` files; none of the inspected paths is named for Sentence Code or a sentence compiler. GitHub code-search queries for `"Sentence Code"`, `sentence_code` and `SentenceCode` returned zero with `incomplete_results=true`, so those results cannot prove absence. Continue by identifying the existing representation from its actual source references, schema and consumers; do not create a substitute.

Three similarly named artifacts must not be mistaken for it:
- `SENTIENCE_PROGRAM.md` is a phased, dark-by-default programme of functional analogues. Its epistemic stance explicitly avoids sentience/consciousness claims; it is not a typed sentence-to-operation schema.
- `SENTIENCE_SYNTHESIS.md` is explicitly a draft conceptual memo with no code change. Its Cost-and-Trace Ledger is a proposal, not a shipped operation representation.
- `theory_x/SENTIENCE_TRANSLATION_MAP.md` says it was last updated 9 May 2026. It is a historical Sentience 5.5 node-to-NEX port crosswalk (100 source .py files / 74 classes in its own stated method), not a current runtime Sentence Code compiler or authority over the frozen specification.

Likewise, the RDO Recursive Extrapolator consumes structured development obligations and produces development work packages. It is not the runtime sentence-to-tool path. Preserve that boundary. The separate `kron777/Sentience_5.5` repository contains prototype `Cognitive_Reasoning_Node.py` and `Action_Execution_Node.py` files, but these are not a canonical NEX Sentence Code schema or a verified runtime path. The historical NEX translation map dated 2026-05-09 records 6 ported, 2 subsumed, 2 deferred, 2 partial, 28 out of scope and 23 unmapped; it specifically marks CognitiveReasoningNode and ActionExecutionNode out of scope. Do not silently reinterpret “Sentence Code” as “Sentience Code” or substitute those prototypes.

### Boundaries that must not be conflated

- The chat route performs the supported tool call automatically when a heuristic matches. That is currently bounded to arithmetic and retrieval capabilities; it is not evidence that arbitrary actions are safe to auto-execute. `create_app()` also places `api_chat` in the `_PUBLIC_MUTATIONS` allowlist, so the route does not require an admin session at the application auth gate. Current tools are calculation/read/retrieval only; do not attach state-changing capabilities to this public route without a separately designed authentication, approval and authorization boundary. Network exposure of the running host was not inspected.
- There is no general typed operation envelope with a stable operation ID, schema/version, provenance chain, preconditions, side-effect class, idempotency contract or result-verification contract.
- No separate approval authority is consulted by this tool path. The Stage Gate's `ThoughtPacket` ACCEPT/REJECT/HOLD/RESHAPE logic governs thought/substrate handling; it is not a capability or action-approval gate. Its documented fail-open ACCEPT-on-error behaviour makes it especially inappropriate to repurpose as an execution authorization boundary.
- The current tool result reports success/failure and is injected into the next voice prompt. That is not independent verification that a real-world state change occurred; the current tools are calculation/read operations rather than general state-changing commands.
- The RDO objective/extrapolator path is a separate development-work intake and decomposition system. It is not called by this chat route and must not be treated as the runtime Sentence Code executor. The Sentience 5.5 execution sketches are also not a ready executor to transplant: `Action_Execution_Node._perform_action()` returns a random simulated result; `Behavior_Execution_Node._apply_action()` stores an action record marked `executed` but does not call an actuator; `Interaction_Interface_Node` emits canned response frames. These are architectural sketches, not verified machine execution.
- The Tibetan mind map remains descriptive. It does not gate, score, block or veto capability use.

The 30-node map is not a claim that all aspects are live: the current inventory records 18 composite, 7 direct-file, 3 absent and 2 inferred source kinds; evidence classes are 14 implemented, 5 measured, 9 static, 1 unknown and 1 inferred. Twelve nodes are marked `dark` (tested code not invoked by the live loop), and two are `blocked` (absent by principled refusal). See `research/NEX_SENTENCE_CODE_ARTIFACT_LOCATOR_2026-11-29.md` for the bounded inventory and source paths. The source-kind legend mismatch (G-94) was corrected by PR #470 at `fa9cf508b21c48824fbf585ec9c77606caf2b743`: the map now lists `inferred`, and a test keeps the legend aligned with the validator. Its exact-head workflow `46230924363` passed **3,079 passed, 7 skipped, 4 xfailed, 86 subtests**; the baseline passed. The same map check still warns that `VIRTUE_SLATE.md` and `mental_factors_inventory_alobha_spec.txt` are not present in the current repository tree, and that p13_finitude's `UNBLOCK 2026-11-21` marker is past due. Neither missing reference is reconstructed, and the past-due marker is not authority to rearm anything. Preserve this as G-96 / NOT LOCATED / UNKNOWN.

### What this means for the target

There is already a small, hardened bridge from a human sentence to a selected capability and bounded arguments, followed by result-to-response-context injection. That is a useful foundation for the broader goal, not the goal itself. The current code does not demonstrate the full sequence: human sentence → Mind Aspect interpretation → existing Sentence Code → typed operation → capability validation → explicit approval where required → execution → independent verification → grounded natural-language report.

### Next bounded research step — representation before expansion

1. Identify the canonical Sentence Code source path, schema and authoritative document from existing source references and consumers; the artifact is user-confirmed as existing, but its implementation location is not yet pinned in this trace.
2. Trace each existing Mind Aspect output from its source module to its actual consumers, preserving the distinction between the thirteen chat-faculty blocks and the descriptive 30-node map.
3. Trace the Sentence Code consumer chain and its actual Recursive Extrapolator/interface relationship. Do not assume the RDO development extrapolator is that runtime component.
4. Compare the existing representation with ToolCaller/ToolRegistry and record the precise mismatch. Only if an existing contract truly lacks a required field should a bounded extension be proposed for review; do not replace or recreate the representation.
5. Keep interpretation, operation representation, capability validation, approval, execution and verification as separate interfaces. A Mind Aspect or map position must never become an action veto.
6. Preserve the existing bounded arithmetic/retrieval tools as the known-good narrow path. Do not broaden the selector or add state-changing tools until the representation, policy and verification contracts are reviewed and tested.

**Boundaries:** source study only; no runtime code, feature flags, tool allowlist, approval policy, database, frozen S-01–S-25/M1.8, Master Roadmap, Phase 0/Gate 0 boundary or host state changed.

---

## 75. Stage-4 SelfModel cache versus live query snapshot — source trace (29 November 2026)

**Source snapshot:** main source reviewed against the current INDEX snapshot. Paths inspected: `theory_x/stage4_membrane/self_model.py`, `theory_x/stage4_membrane/router.py`, `theory_x/stage4_membrane/__init__.py`, `gui/server.py`, `theory_x/__init__.py`, and `tests/test_self_model.py`.

### Two distinct read paths

- `SelfModel.tick()` refreshes `_snapshot_cache` only when empty or older than `_SNAPSHOT_TTL = 30.0` seconds. It then returns `state()`, which reads the cached snapshot summary under `_lock`.
- `SelfModel.snapshot()` itself assembles a fresh live snapshot. It does not read or return `_snapshot_cache`; it reads the sense and beliefs stores and, when supplied, calls `DynamicState.status()` twice: once for meta-awareness and again for attention.
- Stage-4 `MembraneState.snapshot()` delegates directly to `self_model.snapshot()`.
- The INSIDE branch of `QueryRouter._inside_route()` calls `self_model.snapshot()` directly, formats that live snapshot into prompt context, and returns the same object as `self_model_snap`.
- `gui/server.py` then uses that returned `self_model_snap` for the observability log. Thus prompt formatting and the log refer to the same live SelfModel snapshot for that route. The 30-second cache is not the source of the INSIDE prompt injection.
- `gui/server.py` registers SelfModel as a process-lifetime SentienceNode. In the inspected GUI route, the explicit per-turn `.tick()` call is for BehaviouralSelfModel, not SelfModel. The Theory X protocol describes tick as called once per chat turn, but registration alone does not establish that a scheduler actually invokes it; that caller path remains to be located.
- `tests/test_self_model.py` checks protocol conformance, cache population/TTL behaviour, and that direct `snapshot()` returns expected keys. Its header explicitly says it does not test GUI wiring. These tests therefore do not establish that the cached snapshot supplies the prompt or that the full route is temporally coherent.

### Design-history cross-check

Two existing design documents support the distinction rather than contradict it. `theory_x/SELF_MODEL_DESIGN.md` describes SelfModel as call-driven on every INSIDE query and says the protocol cache is for node/state visibility. `theory_x/SELF_MODEL_B1_DESIGN.md` explicitly says the TTL cache was designed for background SentienceNode polling, not per-request injection; the router's direct `snapshot()` call is intentional. These documents are design-history evidence, not higher authority than current source or the frozen governance. They make it less likely that the cache bypass is an accidental missing wire. The unresolved issue is narrower: whether and where a lifecycle caller invokes `SelfModel.tick()` for monitoring, and whether live prompt snapshots require stronger cross-field consistency.

### Consequence and evidence boundary

The previous broad phrase “SelfModel cache” must not be used as shorthand for the live INSIDE prompt path. There are at least two distinct contracts: a TTL-cached protocol/state summary and a fresh query-time snapshot. The query-time snapshot itself can combine two different DynamicState status reads, and each status is already a composite best-effort observation. This is a source-derived possibility of temporal inconsistency, not a demonstrated incorrect user-facing response.

### Next bounded research

1. Locate all actual callers of `SelfModel.tick()`, `SelfModel.state()` and the SentienceNode registry lifecycle; establish whether any central scheduler invokes the registered node.
2. Establish the intended contract for the TTL cache: monitoring/state endpoint only, or intended prompt input as well.
3. Characterize whether the live INSIDE prompt needs a coherent DynamicState snapshot or merely a best-effort attention/self-description.
4. If coherence is required, design a deterministic consumer-boundary probe before proposing synchronization or API changes.
5. Do not change the cache, add locks, or route prompt injection through the cache on this source trace alone.

**Boundaries:** source study and documentation only; no runtime code, tests, flags, database, host state, frozen specification, roadmap or Gate 0 boundary changed.

---

## 76. Current sentence-to-operation boundary refresh — NEX main and Sentience 5.5 source trace (29 November 2026)

**NEX main source snapshot:** `b0b1171dce7757daa20ce1f417de2530b789b6cc`.  
**Separate Sentience source snapshot:** `kron777/Sentience_5.5` main at `1767acf1fdb321d046261eb3c3059084c85fc0c8`.  
**Research artifact:** `research/NEX_SENTENCE_TO_OPERATION_BOUNDARY_REFRESH_2026-11-29.md`.

### Current NEX edge

The current `gui/server.py` chat route calls `ToolCaller.should_use_tool(prompt)` with the raw user sentence, then passes that same prompt to `build_tool_kwargs`, executes through `ToolRegistry`, and appends successful results to response context. `ToolCaller.should_use_tool(self, query)` has a one-argument interface. The earlier historical observation that the route passed an empty belief list is stale for this source snapshot; do not carry it forward as a current defect. The selector does not receive the assembled faculty blocks or `belief_text`, but this is a source-confirmed separation, not automatically an accidental missing wire.

The existing path is narrow and real: `tests/test_gui.py::test_chat_calculation_uses_safe_tool_wire` checks a Flask chat request for `calculate 15 * 37`, confirms `python_exec` was selected and verifies `Result: 555` in the captured voice request. The arithmetic implementation uses a bounded AST interpreter; it does not provide general sentence compilation or arbitrary Python execution.

The current interface has a selected tool-name string, a plain kwargs dictionary and a `ToolResult` dataclass (`tool_name`, `input`, `output`, `success`, `error`). The result record is not a typed operation request. The inspected path has no general operation ID/schema version/preconditions/side-effect class/idempotency/approval/independent-verification contract.

### Sentience 5.5 comparison

A direct read of the separate `kron777/Sentience_5.5` tree distinguishes several prototype components; they are not a verified end-to-end sentence-to-execution path:

- `Voice_Interaction_Node` queues raw command text and places it into a conversational LLM prompt. It does not emit a typed operation.
- `Cognitive_Reasoning_Node` has an instruction placeholder and directive callback. The callback stores a directive in `latest_states`, but the inspected reasoning coroutine does not read that directive field or a raw sentence. It returns a tuple; its `perform_reasoning()` schedules the coroutine and discards the Future. In the inspected file, `current_decision` is initialized but not subsequently assigned, the reasoning table is created but no write is present, and the ROS publisher is assigned but not used to publish.
- `Action_Execution_Node` accepts a generic dictionary but its `_perform_action()` is a random simulation placeholder, not actuator execution.
- `Cognitive_Control_Node` is a separate dictionary-in/boolean-out sketch; the inspected source does not connect it to `Action_Execution_Node`.
- `Integration_Node` accepts generic HTTP component posts and assembles a frame with `final_action`; the inspected calls do not connect it to the reasoning or action-execution components.

These are separate design sketches in another repository, not the canonical NEX Sentence Code and not a bridge to transplant. Keep “Sentence Code” and “Sentience Code” as distinct terms until the user's intended existing artifact is positively located.

### Interpretation boundary and disposition

The thirteen NEX chat faculties are source-traced into response prompt assembly. The current ToolCaller independently receives the raw sentence. No inspected shared typed operation representation connects those faculty outputs to the ToolRegistry.

This is a real boundary for the stated synthesis goal, but not a reason to promote Mind Aspects, faculty salience or Tibetan map position into action authority. Cognitive interpretation, operation representation, capability validation, approval, execution and verification must remain separate.

The user has confirmed an existing Sentence Code should be reused. Its canonical NEX path/schema, producer and consumer remain **NOT YET LOCATED**, not proven absent. Tree path names and incomplete code-search results do not prove absence. Do not replace it with RDO objective intake, RDO Recursive Extrapolator, the Sentience 5.5 action dictionary, historical translation maps or the NEX `ToolResult` record.

**Next bounded research:** keep locating the existing representation through source references and consumer contracts; map each faculty output against that actual schema once found; identify and test the first translation seam with an isolated fixture and negative control. No runtime change or test/CI claim was made by this research pass.

**Boundaries:** no runtime code, flag, threshold, database, host state, frozen S-01–S-25/M1.8, Master Roadmap or Phase 0/Gate 0 authority changed.

---

## 77. Tool-output provenance and trust boundary — current-source trace (29 November 2026)

**Source snapshot:** NEX main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`.  
**Research artifact:** `research/NEX_TOOL_OUTPUT_PROVENANCE_BOUNDARY_2026-11-29.md`.

The current web-fetch tool stores its target URL in `ToolResult.input` and page text in `ToolResult.output`. `ToolCaller.build_tool_prompt()` includes the tool name and raw output, but omits the input/source URL and does not mark the output as untrusted. The GUI appends this wrapper to `belief_text`, then includes it in the `Your interior right now` section of `voice_prompt`. `VoiceClient.speak()` sends that `req.prompt` as the user-role message; the inspected route passes `beliefs=None` to the separate system-prompt argument. The wrapper's “voice system prompt” docstring is therefore imprecise for this route.

The existing `tests/test_tool_prompt_trust.py::test_external_tool_output_has_source_and_untrusted_boundary` is an expected-failure detector: it uses a source URL and hostile-looking sample output, then xfails when provenance or an `UNTRUSTED` marker is absent. It tests the wrapper only, not the full chat route or model behaviour. No test or CI run was performed in this documentation pass.

**Evidence boundary:** omitted source and missing untrusted delimiter are source facts. The content is model-facing and may influence the answer, but no exploit or behavioural effect was reproduced. Tool selection runs once from the original user prompt before output is appended; this route does not re-run tool selection on fetched output in the same request.

**Disposition:** known trust/provenance gap with an existing detector, not permission to change the wrapper under this research pass. Before any future operation-proposal path consumes retrieved material, preserve its source and explicitly keep it as untrusted data—not instruction, approval, capability grant or execution authority.

The detector's CI semantics were checked against `.github/workflows/tests.yml`, `scripts/check_test_baseline.py`, root/test `conftest.py` and repository config paths. The test calls `pytest.xfail()` imperatively when either property is missing, rather than using a declarative xfail marker. CI does not enable strict xfails, and there is no repository pytest config setting otherwise. While a property is missing the test is reported as XFAIL and does not fail the baseline; when both are present the xfail call is skipped and its assertions pass. This is a visible known-gap detector, not a red CI gate. Its combined predicate also does not report partial remediation separately. The suite runs in the disposable no-network/read-only Docker sandbox, but this test still only exercises `build_tool_prompt()`, not the full route or model request.

**Next bounded evidence step:** a mocked full-chat-route characterization should inspect the actual VoiceClient payload for ordinary and hostile-looking fetched content, source retention, user/system role, delimiter placement, and the absence of a second same-turn tool selection. This remains a Phase 0 evidence task; no runtime or policy change is authorized.

**Boundaries:** no runtime code, prompt wrapper, tool schema, flag, database, host state, frozen register, roadmap or Gate 0 authority changed.

### Route-level characterization — consolidated PR #474 (29 November 2026)

The initial independent attempt was PR #477; it was closed as a duplicate after its two useful additional assertions were consolidated into the fuller test on PR #474. The current single route-level characterization lives in `tests/test_gui.py::test_chat_web_fetch_output_reaches_voice_prompt_with_untrusted_boundary` on draft PR #474:
https://github.com/kron777/Nex_v5.0/pull/474

The test patches only the web-fetch function inside a real `ToolRegistry`, uses a deterministic result and no external HTTP, captures the actual VoiceClient payload and checks:
- external body is present in the user-role message but not the system message;
- the selector is called once, the fake fetch once, and the model request once;
- the tool-result block itself retains the source URL and an explicit `UNTRUSTED` marker.

The source and marker properties remain imperative expected-failure checks while absent. This is a characterization test, not a runtime fix or model-immunity proof.

The augmented exact head `cf3e31eb858f864ff2f6e442bebafd50d03f1af6` passed workflow `46254862894`: **3,079 passed, 7 skipped, 6 xfailed, 86 subtests passed**. The job log confirms the disposable sandbox probe and baseline check passed. PR #474 remains open/draft and unmerged. No runtime trust-boundary fix has been applied.

### Consolidation correction — PR #474 supersedes duplicate PR #477 (29 November 2026)

A comparison with the parallel Phase 0 branch found that PR #474 already carried the fuller route-level characterization using the actual `ToolRegistry` with only `_tools["web_fetch"]["fn"]` replaced by a deterministic fixture. The duplicate PR #477 was closed. Its two useful extra assertions—external text must be in the user-role rather than system-role message, and `ToolCaller.should_use_tool()` is invoked exactly once—were consolidated into #474's existing test. The #474 fixture also asserts one registry fetch and one model request.

The earlier PR #474 head `c35fcf1543566d4b4fcfe072a44e0b297d9e9150` passed workflow `46235017162`; the augmented exact head `cf3e31eb858f864ff2f6e442bebafd50d03f1af6` independently passed workflow `46254862894`: **3,079 passed, 7 skipped, 6 xfailed, 86 subtests passed**. The latter job log confirms the disposable sandbox probe and baseline check passed. PR #474 remains open/draft and unmerged.

---

## 78. Cognitive causal participation — registry, invocation, prompt presence and effect are separate (29 November 2026)

**Source snapshot:** NEX `main` at `b0b1171dce7757daa20ce1f417de2530b789b6cc`.  
**Research artifact:** `research/NEX_COGNITIVE_CAUSAL_PARTICIPATION_TRACE_2026-11-29.md`.

### Current route examples

- `theory_x/__init__.py` registers protocol-conforming process-lifetime nodes for monitoring; it does not schedule `tick()` or `decay()`. Registration is not invocation.
- `FocalSet` is directly invoked in `api_chat`: it updates from up to ten retrieved candidates and logs selected IDs. Those IDs also populate session WorkingMemory. A later block can append up to five active WorkingMemory items to `belief_text`, but only for `Conversational` register and when the initial belief-count threshold is met. Since population and injection occur in the same handler, same-turn use is possible despite the “cross-turn” label. The main RAG belief set is not replaced by the focal subset in the inspected path. The FocalSet “log-only” comment is therefore a partial description of the route, not the entire downstream effect.
- `ExecutiveControl` is constructed and registered, and its `select()` method exists, but current `api_chat` chooses explicit register or `Philosophical`. A source comment says to restore the `_executive.select` branch only if reverting that choice. Its presence is not evidence it currently selects chat register.
- `ConversationMemory` is instantiated at module level, but its `tick()`/`state()` methods are not called in the inspected chat route. Dialogue replay uses the separate `_recent_dialogue()` path behind its own admin/flag gate. Those are different continuity mechanisms.

These are source/call-path findings, not proof of host frequency, model attention or behavioural value. Do not reactivate, remove or rewire any of these components based on the census alone.

### Reusable evidence ladder

For every claimed cognitive wire, record the highest proven level: **defined → instantiated → registered/scheduled → invoked → output retained → consumed → conditionally eligible → decision-relevant → behaviourally observed → replicated**.

Specify the exact producer, output field, construction/ownership scope, direct caller or scheduler, ordering, downstream consumer, conditions/flags/thresholds, side effects, test boundary and runtime unknowns. Do not use “wired”, “integrated” or “active” without naming the consumer and effect level.

In particular:
- prompt-present is not model-conditioned;
- model-conditioned is not task-beneficial;
- unit-test success is not host observation;
- log presence is not causal consumption;
- registry presence is not a scheduled lifecycle.

### Adaptive STUDY trigger and method improvement

Return to STUDY when registration is mistaken for execution, a “log-only” or “cross-turn” label conflicts with source ordering, output has no named consumer, shared continuity paths have different scope/filters, or prompt presence is being treated as behavioural influence. This is an evidence-refresh trigger, not permission to alter runtime.

The smallest process improvement is to add two explicit lines to every wiring claim:

`SOURCE LEVEL: invoked / retained / consumed at <consumer>; conditions <...>.`
`EFFECT LEVEL: unmeasured / controlled / observed / replicated.`

**Next mode:** continue the Mind Aspect producer-to-consumer census. Record each faculty's exact invocation, output, prompt destination and guards; do not run ablations or change flags under Phase 0/Gate 0. No runtime, test, host, prompt, database, map, cognitive authority or action permission changed in this source study.

---

## 79. Faculty relationships: shared helpers are not output-to-output wires (29 November 2026)

**Source snapshot:** NEX main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`.  
**Research artifact:** `research/NEX_FACULTY_DEPENDENCY_SEMANTICS_2026-11-29.md`.

A fresh trace of Compassion, Compass, Upekkha, Virya and Prasrabdhi shows why faculty-map arrows need explicit coupling semantics:

- **Compassion ↔ Compass:** Compassion's prompt composer computes distress and persists its own level. Compass independently calls the shared private `compassion._distress_read(message)` helper for a non-persisting care read. It does not consume Compassion's persisted level or formatted stance. Its own tests include `test_does_not_mutate_compassion_level`; care-only input leaves Compass silent unless a non-care dimension (moral weight, clarity or distortion) is also live. The two route blocks have separate flags/admin gates.
- **Compass detector reach:** `tests/test_compass_detector_reach.py` deliberately verifies that Compass calls rāga, dveṣa, māna, avidyā, moha and amoha detectors while their own prompt flags (`NEX5_AMOHA`, `NEX5_AFFLICTIONS`, `NEX5_COMPASSION`) are unset. A high māna read reaches the Compass stance, while those detectors' own prompt formatters remain silent. The test comments cite the disarm commits and say Compass intentionally retains direct reads. A detector's own prompt flag is not a global reader-authorization flag; this is internal shared-substrate reach, not output handoff.
- **Upekkha:** independently reads internal rāga/dveṣa and checks the current sentence via `compassion.distress_salience(message)`. It suppresses its own steadying cue when the karuṇā guard is live; it does not consume Compassion's stored state or prompt block.
- **Virya ↔ Upekkha:** `virya_read()` independently calls `equanimity_read("")` when no grade is supplied. The empty message means this yield check uses the internal rāga/dveṣa grade without the current-message compassion guard. It yields only at grade `full`, not `light`. This differs from the separate GUI Upekkha block, which is called with the actual prompt.
- **Virya ↔ Prasrabdhi:** Prasrabdhi imports Virya's shared `_hard_thread` and `_drift_fraction` helpers. It does not call `virya_read()` or consume Virya's formatted prompt stance. They are separate readers of common focus/drift measures.

Use explicit edge labels: **OUTPUT HANDOFF**, **SHARED HELPER**, **SHARED SUBSTRATE**, **GUARD DEPENDENCY**, or **PROMPT CO-PRESENCE**. A generic arrow can otherwise imply a data transfer or control hierarchy that does not exist.

The recursive test-tree inventory found dedicated Compassion, Compass and detector suites, but no dedicated filenames `test_upekkha.py`, `test_virya.py` or `test_prasrabdhi.py`. This is not proof of zero incidental coverage; no pairwise route test was run in this source-only pass.

**Next bounded study:** continue the faculty census with exact imported symbols, arguments (including empty/default arguments), source-state reads/writes, separate route gates and final prompt destination. This is a tracing method, not authority for new wires or an experiment. No tests were run; no runtime, prompt, flags, host state or action authority changed. Mind Aspects remain interpretive; no faculty gains action approval or execution authority.

---

## 80. Thirteen chat prompt slots are not thirteen Mind Map nodes (29 November 2026)

**Source snapshot:** NEX `main` at `b0b1171dce7757daa20ce1f417de2530b789b6cc`.  
**Research artifact:** `research/NEX_CHAT_BLOCKS_VS_MIND_MAP_CROSSWALK_2026-11-29.md`.

The chat assembler's thirteen ordered slots are composition inputs, not a census of the descriptive Mind Map:

- **Eight stance/affect slots:** compassion, compass, equanimity, apramada, virya, sraddha, prasrabdhi, affect_carry.
- **Five support/context slots:** operator, operator_anchor, convo, spectrum, tag.

The map contains direct-name entries for karuna, upeksa, apramada, virya, prasrabdhi and sraddha, but the chat slot and map entry are not automatically identical implementations. Compass is a composite read of care, clarity, affliction and moral-weight dimensions, not a single same-name map factor. Affect-carry is a per-session tone mechanism; the map's vedana/feeling-tone theme is not enough to assert a one-to-one schema. Many other map entries (e.g. amoha, alobha, vedana, mana, the doubt/uncertainty factor, drsti, smrti, vitarka and vicara) are not standalone chat prompt slots.

The chat workspace operates on ordered `(kind, text)` pairs, the Python `_CHAT_BLOCK_SALIENCE` dictionary and a character-budget selector. It does not read Mind Map nodes or factor placement. Compassion and Compass being exempt from workspace eviction only means their text is not discarded by that prompt-space selector; it grants no action authority. Fountain-side workspace arbitration is a different candidate set with different semantics.

`MIND_MAP.yaml` explicitly says descriptive-only/no action authority; the map validator scans runtime Python for imports/YAML loads, and `tests/test_mind_map_policy.py` protects the prohibition. No map-to-runtime selection wire is present or permitted by this policy.

**Disposition:** use the term “13 prompt-block slots”, not “13 Mind Aspects”. Keep the descriptive map, interpretive faculties and prompt assembly separate. The slots do not constitute Sentence Code or a typed operation representation. No runtime, prompt budget, flag, map, tests, host state or action authority changed; no behavioural experiment was run.

---

## 81. Self-present carries a fixed vector in the live chat adapter — W3 input-contract gap (29 November 2026)

**Source snapshot:** NEX `main` at `b0b1171dce7757daa20ce1f417de2530b789b6cc`.  
**Research artifact:** `research/NEX_SELF_PRESENT_ADAPTER_SALIENCE_CONTRACT_2026-11-29.md`.

### Intended design versus live adapter

The original `SENTIENCE_PROGRAM.md` Phase A describes competitive chat attention over candidate blocks with salience; its falsifier asks whether arbitration can prefer a *relevant* block over a merely recent one. `DESIGN_MINDEDNESS.md` §2.3 likewise says the strongest few should win, subject to task relevance and safety exemptions.

The later W3 `self_present` commit (`8db5940698b0eaedd2209038d2cb45dc3c052b05`) describes carrying a salience vector so a block that led last turn can retain momentum, and its falsifier requires the winner to change when the vector changes.

But the live `gui/server.py::_assemble_chat_blocks()` creates the raw vector from fixed `_CHAT_BLOCK_SALIENCE` constants for all thirteen kinds. The same vector is supplied on every turn; the faculty output, its current activation/relevance, and why a cue is silent are not used to derive salience. All keys are persisted even when the text is empty; the selector later filters empty text for display. Once persisted state aligns with the fixed vector, the 0.7/0.3 blend is at a fixed point. It cannot carry a changing per-turn winner because no changing per-turn signal is supplied.

### Additional measurement mismatch

The carry update is executed before empty-text filtering and receives all thirteen kind keys. Its database `turn_count` can advance even when all faculty outputs are empty. It computes/stores `winner_kind` from the fixed vector before the selector removes empty text and applies the character budget. With the full route's static values/order, the 0.90 tie between `compassion` and `convo` resolves to the earlier `compassion`; this is a raw-vector max label, not the actual prompt-selected set. The live selector does not read this stored field. Consequently, `turn_count` is not a count of meaningful faculty signals, and `winner_kind` is not evidence that Compassion appeared in the prompt or won prompt space.

### Test boundary

`tests/test_self_present.py` proves `evolve()` with manually changing synthetic dictionaries and verifies bounded carry/yield. Its assembly integration test checks only that one enabled assembly call persists a row. `tests/test_chat_blocks_budget.py` checks byte-identical default-off behaviour, exempt-block retention and that the enabled selector returns a string. These tests do not establish that current route assembly supplies changing per-turn salience or that a carried winner changes the live prompt selection.

### Adapter-level test coverage

`tests/test_chat_arbiter.py` tests high-versus-low salience in the pure selector. `tests/test_chat_blocks_budget.py` tests default-off identity, exempt retention and that the enabled wrapper returns a string; it does not assert the final `_assemble_chat_blocks()` selection for high/low non-exempt blocks. This is an adapter coverage gap, not proof of a ranking bug. A future test should be written only after the static-versus-dynamic salience contract is settled.

### Disposition

This is a **design-to-adapter input-contract gap**, not a demonstrated host behavioural defect. The core blending algorithm works for changing inputs; the current adapter supplies fixed priorities. Both `NEX5_CHAT_WORKSPACE` and `NEX5_SELF_PRESENT` are default-off in source, and live host flag values remain UNKNOWN. Do not infer this is active on the user's machine.

The missing contract is the authoritative source of per-turn raw salience. Do not invent a metric, infer faculty strength from text length, change salience weights, alter exemptions, or arm either flag. First locate the reviewed W3 input decision and establish whether the intended value is static priority or dynamic relevance/activation. If static is intended, revise the capability description—not runtime—to say the mechanism carries a fixed priority vector. If dynamic is intended, the input producer must be separately specified and validated before wiring.

**Boundary:** source/documentation only; no runtime, tests, flags, database, map, prompt, host state or action authority changed. Phase 0 / Gate 0 remains in force.

---

## 82. Typed ThoughtPacket and commitment records are not Sentence Code (29 November 2026)

**Source snapshot:** NEX `main` at `b0b1171dce7757daa20ce1f417de2530b789b6cc`.  
**Research artifact:** `research/NEX_THOUGHT_PACKET_AND_COMMITMENT_NEAR_MATCHES_2026-11-29.md`.

### ThoughtPacket: belief-substrate ingress, not an operation request

The `ThoughtPacket` dataclass has content, source_node, confidence, optional branch_id and metadata. Its actual producers wrap generated or internally retrieved candidates from Fountain, Stage-2 crystallization, Stage-3 Synergizer and CounterfactualNode. `CoherenceGate.check()` decides whether that thought proceeds to belief-substrate insertion, holding or reshape processing. Its ACCEPT is a substrate-admission result, not capability validation or action approval.

A crucial boundary: `CoherenceGate.check()` catches evaluation exceptions and returns ACCEPT with reason `gate_error_fallback`. That availability choice may fit thought admission, but must never be repurposed as an execution-approval boundary. ThoughtPacket contains no opcode, typed arguments, target capability, preconditions, side-effect class, approval receipt or execution/verification contract.

### Commitment parser: NEX's own obligation ledger, not user intent

`stage_world.commitments.parse()` recognises a narrow set of first-person NEX-authored “I will … by <explicit time>” statements and produces commitment/intention records with obligation, discharge type, deadline, counterparty and hedge status. `scan()` reads Fountain thoughts and chat rows, but only parses `role == "nex"`. An admin user's message may release an existing commitment; it is not parsed into a new machine operation. The Expectations reconciler later reads stored rows; it does not compile the user's current sentence.

The production call chain is `run.py` (starts `SelfPredictionLoop` when `NEX5_SELF_PRED=1`) → `SelfPredictionLoop.tick()` → `commitments.scan()`, guarded by `commitments.enabled()`. The tracked `nex_keepalive.sh` sets both `NEX5_SELF_PRED=1` and `NEX5_COMMITMENTS=1`; therefore the path is source-reachable and armed by the tracked launcher. This does not prove the user's host currently runs that launcher or has those values. The parser still only parses NEX-authored `role == "nex"` utterances; admin-user messages can release existing commitments but are not compiled into operations. This is not the user Sentence Code. The source comment calling commitments “dark” is stale relative to the tracked launcher.

**Locator consequence:** ThoughtPacket is internal thought ingress; commitments are NEX-authored obligation accounting. Neither is the user-confirmed Sentence Code or a typed machine operation. Do not reuse CoherenceGate ACCEPT as action approval. Canonical Sentence Code remains NOT LOCATED. No runtime, schema, tests, flags, database, action authority or host state changed; Phase 0 / Gate 0 remains.

---

## 83. Cross-repository near-matches: Eunoia, response intent and generated-thought opcodes are not the user Sentence Code (29 November 2026)

**Source snapshots:** NEX v4 at `f5c4bac0ca12d1099993937926dbf4dee2ae83ea`; NEX v5 research corpus at `b9ca75d8076d09b9facd338fb7801932d986b3d3`.  
**Research artifact:** `research/NEX_SENTENCE_CODE_CROSS_REPO_NEAR_MATCHES_2026-11-29.md`.

### Candidate classification

- **NEX v4 Eunoia:** a semantic bridge between human query language and NEX belief-graph retrieval/response vocabulary. Its EXPAND mode maps query concepts/keywords to belief topics and returns matching beliefs; COMPRESS and BRIDGE transform belief/response text. This is the closest historical input-side semantic translation candidate, but it does not emit a typed machine operation, capability request or execution plan. The checked v4 entrypoints (`nex_api.py`, `nex_response_protocol.py`, `run.py` and selected `nex/` modules) did not contain Eunoia imports/calls; this is bounded negative evidence, not a full-repository no-caller proof.
- **NEX v4 NRP intent classifier:** `classify_intent()` returns response-purpose categories used inside `generate()` for response framing, retrieval and token budgets. It is not a machine-operation type.
- **NEX v4 intent guard:** a separate regex classifier for unsupported action/capability requests, returning category/confidence and refusal wording. It does not parse typed arguments or issue executable requests. Active v4 API wiring was not established in this bounded check.
- **NEX v4 response router:** `RouteInput` and `RouteDecision` are typed structures for response-tier choice, not an operation request.
- **NEX v5 research corpus:** A5 extracts 238 sentence skeletons from generated Fountain insight text; opcode verification maps generated sentence patterns to proposed cognitive functions such as OBSERVE, INTROSPECT, HOLD_CONTRADICTION and UNRESOLVE. The ACTION decryption report says the eight sampled Fountain fires previously labelled ACTION were false positives under the later classifier. This is generated-thought grammar/opcode research, not a grammar for human executable requests.

ThoughtPacket, Commitment records and Cent v1.3 IntentEncoder remain separately classified in §82 and the parallel locator. None of these near-matches establishes the canonical Sentence Code source path/schema/producer/consumer.

### Disposition

These are useful ancestors and adjacent representations, but they answer different questions: belief retrieval translation, response purpose, unsupported-capability refusal, response-tier routing, or classification of NEX-generated thought language. Do not stitch them together or promote one into the requested Sentence Code without the original owner-authored contract.

The canonical user-confirmed Sentence Code remains **NOT YET LOCATED**, not proven absent. No source in this pass changes the frozen specification, roadmap or action authority.

**Next bounded work:** keep tracing exact symbols and source pointers from the original Sentence Code owner document; once found, record schema/version, producer, serializer, consumers and tests before comparing it with ToolCaller. Do not invent a replacement. No runtime, tests, flags, host state or behaviour changed; Phase 0 / Gate 0 remains in force.

---

## 84. ReF v1.1.1 is a bounded response pipeline, not Sentence Code (29 November 2026)

**Source snapshot:** kron777/ReF-v1.1.1 main at `0afd8c2b79011138094f1dbc04759c73a4ae97e7`.  
**Research artifact:** `research/NEX_REF_V1_1_1_NEAR_MATCH_COMPARISON_2026-11-29.md`.

ReF v1.1.1 describes itself as a bounded, non-agentic conversational interface. Its live path is raw user text → normalization → conversational-role classification → salience/confidence assessment → response constraints → identity enforcement → local LLM → output meta-boundary.

Its structured response-control dictionary (role, confidence, semantic budget, speculation permission) determines how the conversational answer should be shaped. The LLM bridge builds a system/user chat payload; the governor/meta-boundary check response admissibility. The inspected repository has no typed operation request, capability registry, approval receipt, executor or independent operation verifier.

ReF is useful comparative evidence for separating input interpretation, response constraints and output boundaries. It does not represent a machine operation requested by the human sentence. Do not transplant its response-control dictionary as NEX's operation schema.

**Disposition:** another adjacent representation ruled out; canonical user-confirmed Sentence Code remains NOT YET LOCATED. No runtime, flags, tests, host state or action authority changed. Phase 0 / Gate 0 remains.

---

## 85. SelfMindView intentions are internal NEX state, not decoded user intent (29 November 2026)

**Source snapshot:** NEX `main` at `b0b1171dce7757daa20ce1f417de2530b789b6cc`.  
**Research artifact:** `research/NEX_SELFMINDVIEW_INTENTIONS_NOT_SENTENCE_CODE_2026-11-29.md`.

This is a real active prompt-context path, not merely a registered protocol type:

- `run.py` constructs SelfMindView with existing dynamic/belief/conversation readers and writer, starts its autonomous loop via `_own_and_start(..., "start_loop", "stop")`, and logs a 300-second cycle.
- The object is assigned to `AppState.self_mind_view`.
- `gui/server.py` calls `current_summary()` and appends non-empty output to `belief_text` under “Current cognitive state”.
- Its `_aspect_intentions()` reads the latest open problem and active drive from NEX's existing conversations store. It builds typed `problem` and `drive` intention samples.

Those are NEX's own open-focus/drive indicators, not a parse of the human's current sentence. They are not user-intent decoding, operation arguments, opcodes or capability requests. The class is a queryable projection of existing state, not a new authoritative store.

**Synthesis-path classification:** producer = NEX open-problem and drive rows; cadence = 300-second loop; consumer = SelfMindView summary added to chat context; purpose = describe NEX's current internal cognitive state. It does not construct or execute a machine operation.

The existing SelfMindView tests check protocol, interval, state shape, persistence and summary; the bounded suite does not establish the full GUI prompt injection by route-level test. Source shows the route edge, but not model uptake.

**Disposition:** retain as an internal-state representation, not a Sentence Code substitute. Canonical user-confirmed Sentence Code remains NOT YET LOCATED. No runtime, test, flag, database, host or action authority changed; Phase 0 / Gate 0 remains.

---

## 86. Continuity is three different temporal mechanisms, not one memory wire (29 November 2026)

**Source snapshot:** NEX `main` at `b0b1171dce7757daa20ce1f417de2530b789b6cc`.  
**Research artifact:** `research/NEX_CONTINUITY_MECHANISMS_CROSSWALK_2026-11-29.md`.

- **Restart resumption:** `run.py` constructs `ResumptionSeeder` and calls its one-shot `run()` during startup. The seeder reads the previous state snapshot, promotes selected existing belief rows into the current recency window, returns listed pending hypothesis probes to pending with refreshed ask timing, then marks the snapshot consumed. Tests in `tests/test_resumption_one_pen.py` cover the narrow replay/one-shot behaviour. This reissues references to existing records; it is not fabricated history. `run.py` also constructs/injects a snapshot-writer component, but this bounded trace did not close the exact production write trigger/cadence. Do not infer the snapshot is refreshed after every fire simply from construction/injection.
- **Interoception:** Stage-1 `internal.interoception` samples internal belief-substrate measures, including total/tier counts and locked count. Stage-4 `SelfModel.snapshot()` reads the latest recorded sense payload and `format_self_state()` places a short belief-graph line in INSIDE-route context. This is sampled internal-state telemetry, not dialogue recall or user-intent decoding; freshness depends on the upstream producer cadence.
- **Metacognition:** the active GUI chat route calls `state.metacognition.tick()`. That proves per-chat invocation. It does not, by itself, prove a metacognitive output is retained, inserted into the voice prompt, used by the model or beneficial. The post-tick consumer and full chat-route test still need to be traced; classify it as **invoked, downstream effect not yet fully established** until then.

These mechanisms are not interchangeable with dialogue history, WorkingMemory, SelfMindView or affective carry. Use the exact temporal contract and consumer when describing continuity.

**Next bounded research:** close the snapshot-writer trigger/consumer chain; close metacognition's post-tick output destination and its route-test boundary; verify interoception cadence and timestamp freshness at prompt assembly. No runtime, test, flag, database, host, map, frozen spec, roadmap or action authority changed. Phase 0 / Gate 0 remains.


---

## §87 — Snapshot coverage, shutdown ownership and continuity freshness (29 November 2026)

**Source snapshot:** NEX main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Full trace: `research/NEX_SNAPSHOT_METACOGNITION_INTEROCEPTION_CONTINUITY_TRACE_2026-11-29.md`.

### Two different snapshot systems

Do not conflate the per-fire temporal-witness table with restart-state JSON.

- **Per-fire temporal witness:** `FountainGenerator._capture_fire_snapshot()` calls `theory_x.snapshots.snapshots.capture_snapshot()` for the main LLM generation path. It also exists in the substrate-voice replay method, but that call is reachable only when `NEX5_RECONCILE != "1"`. The tracked `nex_keepalive.sh` launch line sets `NEX5_RECONCILE=1`, so that launcher configuration bypasses substrate-voice replay. The live host environment remains UNKNOWN.
- **Restart-state JSON:** `run.py` constructs `StateSnapshotWriter`, attaches mode state and passes it to `build_fountain()`. The Fountain loop writes `state_snapshot.json` after each eligible generation attempt, even when the attempt returns no thought. `ResumptionSeeder` reads this JSON at next boot to promote selected existing belief IDs and reissue listed pending probes.

The per-fire table is not a 1:1 record of every `fountain_events` row. The main LLM path captures; the substrate-voice path is conditional; the quiescent and voice-fallback branches write event rows then return before the main capture call. The table is keyed uniquely by captured event ID. The capture helper's `recent_fires_ids` values are approximated by subtracting nearby IDs; they are not queried and verified as the last 30 eligible fire rows.

Scoring and coherence backfill are exposed through `tools/snapshots.py`. No automatic scorer invocation was found in the inspected `run.py`, Fountain package, snapshots package and CLI path. This is a bounded call-site result, not a repository-wide absence proof. The older `SUBSTRATE_SNAPSHOTS.md` describes the per-fire table, not the restart JSON.

### Restart-state writer shutdown ownership

The JSON writer's class docstring says it captures after each Fountain fire and on graceful shutdown; the actual loop call occurs after each eligible generation attempt, including one returning no thought.

`run.py` first installs its boot SIGTERM handler, then `StateSnapshotWriter.__init__()` replaces it with a handler that writes a snapshot, resets SIGTERM to default and re-raises. The final `_graceful_standby` handler is installed only after the Flask app is built. A SIGTERM during that intervening boot window can bypass the intended boot-shutdown request/rollback path.

Normal standby drains and closes the application, marks clean shutdown, then calls `os._exit(0)`. It does not explicitly call the JSON snapshot writer, and `os._exit` bypasses the writer's `atexit` callback. The source therefore does not establish a final restart-state snapshot on normal graceful standby. On ordinary interpreter-exit paths, `state.close` was registered with `atexit` before the snapshot writer registered `_on_atexit`; because callbacks run in reverse registration order, the snapshot callback runs before `state.close`, not after producer quiescence. No host shutdown was induced.

### Metacognition post-tick consumer

The active chat route calls `metacognition.tick()`, then `format_for_prompt()`, appends non-empty text to `belief_text`, records an injection log and later sends the accumulated context through the VoiceRequest path. `_write_event()` invalidates the recent-event cache after its synchronous Writer call; `tick()` refreshes the cache before returning. A newly committed event can be selected for same-turn formatting rather than waiting for the 60-second cache TTL. PR #450 supplies route-level fixture evidence for metacognitive text reaching the mocked voice transport. This proves a prompt/transport edge, not model uptake or behavioural benefit.

### Interoception freshness boundary

Stage-1 Interoception polls every 30 seconds and persists both a SenseEvent timestamp and a payload containing `last_created_at`. Stage-4 SelfModel reads only the payload, drops the SenseEvent timestamp, `last_created_at` and `beliefs_since_last_poll`, and formats belief counts without sample age. The SelfModel consumer does not consult scheduler freshness/error status. A stale last-known sample could therefore be presented without a freshness qualifier; no stale host sample was observed.

### Characterization follow-up

Draft PR #478 adds a consumer-boundary assertion to the existing mocked-LLM Fountain integration test: the exact `fountain_events.id` must have one corresponding temporal-witness row, with the expected hot branch and a NULL retention tier. Exact-head workflow 46260340306 passed: 3,079 passed, 7 skipped, 5 xfailed, 86 subtests; baseline and sandbox probes passed. Characterize quiescent/voice-fallback no-snapshot behavior only if the governing contract requires those event classes to be captured. Do not broaden the policy by assumption.

**Disposition:** source-level continuity and lifecycle findings. No runtime fix or defect verdict is selected. Continue with the exact capture-path characterization, snapshot signal/final-write tests and a controlled old-sample SelfModel test. Preserve centralized shutdown ownership; do not invent a freshness threshold.

**Boundaries:** documentation/research only; no runtime, schema, flags, database, host state, frozen specification, roadmap or action authority changed. Phase 0 / Gate 0 remains.



---

## §88 — Restart replay, boot ordering and partial-consumption boundary (29 November 2026)

**Source snapshot:** NEX main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Full trace: `research/NEX_RESTART_RESUMPTION_FAILURE_AND_ORDERING_2026-11-29.md`.

### The shared snapshot has two boot-time readers

`run.py` deliberately calls `downtime.record_boot()` before `ResumptionSeeder.run()`, passing the same `state_snapshot.json` path to both. The downtime recorder first reads the clean-shutdown marker; when no marker exists, it uses the JSON snapshot's modification time as a best-effort unclean-downtime fallback. The resumption seeder later moves that JSON file to `.consumed`.

The source comment records why this order is required and cites a live R1 drill on 31 October 2026: reversing the order caused the seeder to move the file before the downtime recorder could read its mtime, leaving the unclean branch to fall through to `first_boot`. Preserve `record_boot()` before `ResumptionSeeder.run()` as a causal boot-order invariant.

### Replay is atomic per database, not across the two stores

The seeder promotes selected belief IDs through `beliefs_writer.write_many_with_counts()` and reissues probes through `probes_writer.write_many()`. Each Writer batch is atomic inside its own database transaction; the two databases do not share a global transaction.

Both helper methods catch their own failures and return zero. The outer `run()` then calls `_consume_snapshot()` and sets `executed=True`. A deterministic injected failure in one store can therefore coexist with a successful write in the other, while the original JSON is moved to `.consumed` and the top-level `error` remains NULL. The current implementation is best-effort, but the intended retry/at-most-once contract is UNKNOWN.

`_consume_snapshot()` also catches move failures without propagating them. If the source file remains, a later boot may process it again; probe reissue appends a note suffix, so repeated attempts may not be idempotent. This is a conditional source risk, not yet reproduced.

### Probe-count semantics

`_reissue_probes()` returns the number of UPDATE statements generated, not the sum of rows affected. An already-answered or missing probe ID contributes to the reported `probes_reissued` count even when its UPDATE matches zero rows. The existing fixture already contains one pending and one answered probe but reports two; PR #479 adds explicit characterization for that distinction.

### Evidence and disposition

PR #479 adds two test-only fixtures: one injected beliefs-writer failure with successful probe reissue, and one statement-count versus rowcount comparison. Exact-head workflow 46260664203 passed: 3,081 passed, 7 skipped, 5 xfailed, 86 subtests; baseline gate and disposable sandbox probe passed. Mind Map: 30 nodes, 0 unverified, 12 dark, 2 blocked; only the established warnings remained. These tests characterize behavior; they do not select a fix or decide whether replay should be best-effort, at-most-once or retryable.

**Next:** verify PR #479 exact-head CI; keep the downtime-before-seeder order; determine the intended replay contract before considering a progress/idempotency design; clarify whether `probes_reissued` means attempted statements or rows changed. No runtime remediation is selected.

**Boundaries:** test-only characterization and documentation. No runtime code, schema, flags, database, host state, frozen specification, roadmap, Gate 0 or Phase 1 authority changed.


---

## §89 — Downtime belief is carried into repeated Fountain prompts (29 November 2026)

**Source snapshot:** NEX main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Full trace: `research/NEX_DOWNTIME_TO_FOUNTAIN_PROMPT_CONTINUITY_2026-11-29.md`.

The restart path is connected to an actual downstream prompt surface:

1. `run.py` calls `downtime.record_boot()` before `ResumptionSeeder.run()`.
2. `record_boot()` writes a tier-6 witnessed belief with source `self_downtime` when it can establish a gap of at least five seconds.
3. `FountainGenerator._build_prompt()` reads the latest `self_downtime` belief and appends it under `Before now, there was a gap:`.
4. The normal `_generate()` branch passes the built prompt to `VoiceClient.speak(VoiceRequest(prompt=prompt, ...))`.
5. `VoiceClient.speak()` places `req.prompt` in the provider payload's user-role message.

The prompt query has no age filter and does not mark the record consumed or acknowledged. The same most-recent downtime record is therefore re-injected on each later prompt build until a newer record supersedes it. The source comment describes continuity across a gap but does not specify whether this is intended as persistent standing context or only a first-post-restart reminder. Preserve the observed behavior; do not add a TTL or one-shot marker without a governing contract.

**Characterization:** draft PR #480 builds two successive Fountain prompts after calling the real downtime recorder against temporary substrate files. It asserts that the exact record appears in both. Latest head `a94c85511d4eee6aa3eb1e9cfbb9ce7dea4d68f1`; Exact-head workflow 46261098808 passed: 3,080 passed, 7 skipped, 5 xfailed, 86 subtests; baseline gate and disposable sandbox probe passed. Mind Map check: 30 nodes, 0 unverified, 12 dark, 2 blocked. This is fixture-level prompt construction, not live model uptake or behavioural effect.

**Disposition:** source path closed to model-facing request construction; semantic uptake and desired carry lifetime remain UNKNOWN.

**Next:** verify PR #480 exact-head CI. Clarify the intended lifetime before changing expiry/consumption behavior. A future behavioural probe must distinguish prompt presence from model use and beneficial effect.

**Boundaries:** test-only characterization and documentation; no runtime, schema, flags, database, host state, frozen specification, roadmap, Gate 0 or Phase 1 authority changed.


---

## §90 — The unclean-downtime mtime is a Fountain snapshot proxy, not a process heartbeat (29 November 2026)

**Source snapshot:** NEX main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Full trace: `research/NEX_UNCLEAN_DOWNTIME_SNAPSHOT_MTIME_LIMITATION_2026-11-29.md`.

When no clean-shutdown marker is available, `downtime.record_boot()` uses `state_snapshot.json` mtime as the best-effort unclean-downtime start. That file is atomically replaced by `StateSnapshotWriter.write_snapshot()`, but its normal producer is the Fountain loop, not a process-wide heartbeat.

The Fountain loop reaches the JSON write only after waiting its current interval, confirming DynamicState exists, passing the `fountain_enabled` mode gate, completing `generator.generate()` and the drive-probe opportunity, and not observing shutdown before the write. It calls the writer whether or not a thought was returned. A failed snapshot write retains the previous target file/mtime.

Therefore the mtime records the **last successful restart-state snapshot written by an eligible Fountain loop pass**, not the actual process termination time. After an unclean exit, the calculated offline duration can include online time between the last successful snapshot and actual process death. If Fountain is disabled, repeatedly fails before the write or snapshot writing fails, this overhang can be longer; its magnitude is not measured or bounded by source alone. A valid clean-shutdown marker uses a separate timestamp and bypasses this approximation.

**Disposition:** wording/measurement limitation, not a demonstrated incorrect host downtime record. Do not add a process heartbeat, alter Fountain cadence or change downtime beliefs without an approved contract and host evidence.

**Next:** retain the current fallback but describe it as a snapshot-mtime proxy. A stronger liveness claim requires controlled host observation of both last successful snapshot time and actual shutdown boundary.

**Boundaries:** source research only; no runtime, schema, flags, data, host state, frozen specification, roadmap, Gate 0 or Phase 1 authority changed.


---

## §91 — Restart-resumed belief candidates are not automatically prompt text (29 November 2026)

**Source snapshot:** NEX main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Full trace: `research/NEX_RESTART_BELIEF_CANDIDATES_VS_PROMPT_RENDER_2026-11-29.md`.

### Snapshot → recency promotion

The restart JSON selects up to five recent beliefs from `fountain_insight`, `synergized` and `auto_probe`, without filtering paused state, tier or the separate retired marker. `ResumptionSeeder` updates only `created_at = now - 1`; it does not unpause or change tier/retirement state.

### Recency candidate → Fountain retrieval

All three sources are in `_OWN_CONTENT_SOURCES`. The current own-content query selects `tier < 8` but does not filter `paused = 0` or `erosion_stage != 'retired'`. A paused non-Tier-8 row can therefore be returned as an own-content candidate after resumption. This overlaps the wider eligibility boundary proposed in older-base draft PR #103, which targets `claude/nex-continuity-wire` rather than current `main`; it remains unvalidated against current main and is not permission to transplant runtime changes.

### Candidate → prompt text gate

The `own_sense` source has a separate rendered block, but the snapshot-selected sources are not `precipitated_from_sense`. Distilled own-content text is added only when `NEX5_OWN_CONTENT_RENDER == "1"`; source comments specify default OFF, and the tracked keepalive command does not explicitly set the flag. Effective host environment inheritance remains UNKNOWN.

The generator still calls `bump_activation()` for every retrieved context belief before this text-render gate. That establishes an activation write even when text is not rendered; the exact downstream decision consumers of this activation value were not established here. Do not equate it with prompt delivery.

### Continuity distinction

The unconditional `self_downtime` prompt block (§89) is different: it reads the latest downtime row directly into the prompt. The resumed prior-belief path first warms the recency candidate list, and requires the separate render flag for natural-language text. Report snapshot selection, lifecycle eligibility, activation bump and actual prompt inclusion as four distinct facts.

**Characterization:** draft PR #481 adds a fixture that resumes a paused tier-6 `fountain_insight`, checks it remains paused while being returned by the own-content retrieval query, and checks text absence with render OFF versus inclusion with render ON. Latest head `15c63eeacafb4ac6144bf26618be12609fd381c3`; Exact-head workflow 46261700858 passed: 3,080 passed, 7 skipped, 5 xfailed, 86 subtests; baseline gate and disposable sandbox probe passed. Mind Map check: 30 nodes, 0 unverified, 12 dark, 2 blocked.

**Next:** verify PR #481 CI; locate actual readers of `belief_activation`; revalidate PR #103 against current main before considering any fix; establish whether restart memory is intended as candidate warming, text rendering, or both.

**Boundaries:** test-only characterization and documentation; no runtime code, schema, flags, data, host state, frozen specification, roadmap, Gate 0 or Phase 1 authority changed.


---

## §92 — Resumption rewrites a shared temporal field used across NEX (29 November 2026)

**Source snapshot:** NEX main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Full trace: `research/NEX_RESTART_CREATED_AT_CROSS_CONSUMER_FANOUT_2026-11-29.md`.

`ResumptionSeeder` changes `beliefs.created_at` for up to five selected IDs. This field is used by several active consumers, not only Fountain's recent-own-content selection.

### Confirmed fan-out

### Startup order changes which timestamp snapshot each consumer sees

The run.py order is not uniform:
- WorldModel construction/start is around line 301. Its decay worker waits 3600 seconds before the first pass.
- DriveEmergence construction/start is around lines 478–483, **before** ResumptionSeeder around line 732. The background loop calls `_background_tick()` immediately, then waits 600 seconds. There is no boot barrier; its first query can race the seeder and may observe pre-resumption or partly/post-resumption rows. Later ticks normally occur after the seeder.
- ResumptionSeeder runs around lines 729–746.
- DiversityLoop starts around lines 827–830, **after** the seeder. Its first `_run()` pass calls its own `dormancy.scan_incremental()` before the first 60-second wait, so that initial scanner sees the resumed values.

Therefore do not claim that all consumers receive one consistent post-resumption timestamp view. The DriveEmergence first tick is race-ordered, the first DiversityLoop dormancy scan is ordered after the seeder, and WorldModel decay is delayed by its initial hourly wait.


- **DriveEmergence:** normal `run.py` startup constructs and starts its 600-second background loop. It selects up to 200 unpaused beliefs in a 14-day `created_at` window. Its repetition score counts cluster members inside a 7-day recency window. Resumption can move a belief into the candidate window or increase a cluster's recency weight. The same object is passed to Fountain, where its current drive topic is read into the focus prompt. The tracked launcher also sets `NEX5_DRIVE_CONTENT=1`; this makes its own-voice DF pass read the latest 2,000 `fountain_insight`/`synergized` rows by `created_at`, so promoted rows can alter that corpus too.
- **Stage-3 promotion decay:** the normal WorldModel factory starts the hourly decay loop. `decay_pass()` uses `COALESCE(last_referenced_at, created_at)`. Its source comment already records the bounded interaction: for up to five selected beliefs with no `last_referenced_at`, resumption's `created_at` rewrite delays their decay window. If last_referenced_at is populated, this particular fallback is unaffected.
- **Dormancy:** the normal DiversityLoop starts its 60-second scan and invokes its own DormancyScanner; ClockRunner also invokes a fresh DormancyScanner on its 20-fire fast cadence. The scanner orders the oldest 50 relevant beliefs by `created_at`, uses `last_referenced_at` or `created_at` for silence, and derives a global threshold from the created_at range of Fountain insights/synergized beliefs. Resumption can therefore change a row's fallback age, its position in the scan batch, and the min/max-derived threshold inputs. Net system effect has not been measured.
- **Interoception:** the 30-second internal adapter stores `MAX(created_at)` as `last_created_at` in its sense payload. A resumption rewrite can change that sampled value; Stage-4 SelfModel currently drops this field, so no user-facing SelfModel effect is established by this edge.

### Deterministic score characterization

Draft PR #482 supplies a four-member, two-branch cluster with use_count 1 for each member. With only one member inside the 7-day window, repetition score is 0.25, below the 0.30 threshold. Applying the ResumptionSeeder timestamp transformation to one more member makes the score 0.50 while convergence remains 0.50. This proves the arithmetic can cross the existing threshold for that fixture. It does not prove a qualifying production cluster exists or that a live drive forms.

### Interpretation

`created_at` is doing several jobs: record birth time, resumption recency proxy, retrieval ordering, drive-detection freshness, dormancy age and interoception's latest-created timestamp. This is cross-consumer coupling, not automatically a defect: the restart mechanism intentionally makes old beliefs recent. A future proposal to separate birth time from last surfaced time would require a complete reader/writer audit, schema migration and explicit authority; do not add such a field now.

**Next:** verify PR #482 exact-head CI; preserve the known Stage-3 caveat in the evidence map; measure any claimed DriveEmergence/dormancy effect with a controlled probe before changing persistence semantics.

**Boundaries:** source research and test-only characterization. No runtime code, schema, flags, data, host state, frozen specification, roadmap, Gate 0 or Phase 1 authority changed.


---

## §93 — The persistent downtime prompt can outlive ordinary belief eligibility (29 November 2026)

**Source snapshot:** NEX main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Full trace: `research/NEX_DOWNTIME_PROMPT_LIFECYCLE_FILTER_GAP_2026-11-29.md`.

`downtime.record_boot()` inserts `self_downtime` as Tier 6, confidence 0.35, unlocked, and leaves `last_referenced_at` NULL by default. The tracked launcher enables `NEX5_TIER_CLIMB=1`; the active hourly Stage-3 decay worker uses `COALESCE(last_referenced_at, created_at)`, giving Tier 6 a 30-day idle window and Tier 7 the ordinary 48-hour window. If the row remains unreferenced, one eligible Stage-3 decay pass can move it Tier 6 → Tier 7. The implementation clamps demotion at Tier 7 (`min(7, tier + 1)`) and skips unchanged tiers, so this decay path does not take Tier 7 to Tier 8.

The direct Fountain downtime block does not use the normal own-content retrieval query. It selects the newest `self_downtime` row using `source='self_downtime'` only. It has no age, tier, paused, retirement-marker or last-reference predicate, and the prompt path does not consume the row or refresh its `last_referenced_at`. A paused Tier-7 record can therefore remain in later prompts while it remains the newest downtime row. The query also has no tier predicate, but this Stage-3 decay path does not itself produce Tier 8. A newer boot record supersedes it by ordering.

This is a lifecycle/consumer mismatch worth characterizing, not a decided defect: the source comment explicitly calls the block a standing self-description continuous across the gap. Whether that continuity witness is intentionally exempt from ordinary belief eligibility remains UNKNOWN.

**Characterization:** draft PR #483 ages a fixture-created downtime belief through one real Stage-3 decay pass (Tier 6 → 7), pauses it, and verifies that the real Fountain prompt still includes it. Latest head `874de1564abb458e0491274b13eae6e329f8b73b`; Exact-head workflow 46263571502 passed at head `874de1564abb458e0491274b13eae6e329f8b73b`: **3,080 passed, 7 skipped, 5 xfailed, 86 subtests**. Baseline gate passed; Mind Map check: 30 nodes, 0 unverified, 12 dark, 2 blocked. No live stale prompt has been observed.

**Next:** verify PR #483 CI; look for an approved exemption contract. Do not add expiry, acknowledgement, unpause or tier restoration without authority.

**Boundaries:** test-only characterization and documentation; no runtime, schema, flags, database, host state, frozen specification, roadmap, Gate 0 or Phase 1 authority changed.


---

## §94 — Clean shutdown marker is consumed before downtime-belief persistence (29 November 2026)

**Source snapshot:** NEX main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Full trace: `research/NEX_DOWNTIME_MARKER_CONSUMPTION_WRITE_FAILURE_2026-11-29.md`.

`mark_clean_shutdown()` writes the marker through a temporary file, fsyncs the file, atomically replaces the target and fsyncs the directory. At boot, `record_boot()` reads that marker (or falls back to `state_snapshot.json` mtime), then calls `_consume_marker()` to unlink and directory-fsync the clean marker **before** attempting the `self_downtime` belief INSERT.

If the beliefs Writer fails, `record_boot()` catches the exception and returns `recorded=False`; it does not restore the clean marker. No witnessed belief is persisted. A subsequent boot without a fresh marker uses the remaining JSON snapshot mtime with reason `unclean`, which may be older than the lost exact clean timestamp (§90).

This is a file-to-database two-resource workflow with no atomic commit across both resources. The current policy deliberately keeps an optional self-observation failure from aborting boot, but the trade-off between one-shot marker consumption and exact timestamp retry is unresolved.

**Characterization:** draft PR #484 injects a beliefs Writer failure, verifies the clean marker is consumed with no belief row, then calls the recorder again and verifies the snapshot-mtime unclean fallback. Latest head `4c0e1f826657db0783b8fc110f655bde4c72e65e`; Exact-head workflow 46263365709 passed at head `4c0e1f826657db0783b8fc110f655bde4c72e65e`: **3,080 passed, 7 skipped, 5 xfailed, 86 subtests**. Baseline gate passed; Mind Map check: 30 nodes, 0 unverified, 12 dark, 2 blocked.

**Disposition:** failure-path property, not an observed host failure or defect verdict. Do not move marker consumption, add a journal or change boot policy without a reviewed persistence contract.

**Boundaries:** test-only characterization and documentation; no runtime, schema, flags, database, host, frozen spec, roadmap, Gate 0 or Phase 1 authority changed.


---

## §95 — Identity Block, identity_log and downtime witness are distinct continuity layers (29 November 2026)

**Source snapshot:** NEX main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Full trace: `research/NEX_IDENTITY_BLOCK_VS_DOWNTIME_WITNESS_CONTINUITY_2026-11-29.md`.

The Identity Block is default-OFF when `NEX5_IDENTITY_BLOCK` is absent, but the tracked `nex_keepalive.sh` launch command explicitly sets `NEX5_IDENTITY_BLOCK=1`. The actual live process environment remains UNKNOWN until read-only host state is inspected.

When enabled, its floor is one `source='identity'` authored claim, falling back to the boot-written `source='self_location'` commitment. Up to two extras from `identity`, `identity_loop` and `self_location` are selected by affinity; affinity controls extras, not whether the floor exists. The floor query does not use `self_downtime`.

Fountain then has two other separate continuity contributions:
1. The newest `identity_log` statement, read from the dynamic store and passed through the identity-ablation adapter.
2. The newest `self_downtime` belief, read from the beliefs store and appended under `Before now, there was a gap:`.

The downtime record therefore does not define who NEX is. It records that she was OFF and for how long. `affinity_loop.PROVENANCE_BASE` explicitly classifies `self_downtime` as `_WITNESSED` (0.45), observed about the self rather than authored.

Existing `tests/test_identity_block.py` exercises OFF/ON behavior, guaranteed floor, affinity extras, self_location fallback and identity-ablation deferral in fixtures. These tests plus source establish the prompt-builder contract, not the effective flag state of a running host, model uptake or behavioral benefit.

**Disposition:** three complementary, semantically distinct continuity layers. Preserve the distinction; do not merge downtime into the Identity Block or treat a witnessed event as an authored identity claim.

**Next:** when host evidence is available, read effective flag values and capture one actual prompt composition read-only. No runtime change is selected.

**Boundaries:** research/documentation only; no runtime, flag, schema, database, host state, frozen spec, roadmap, Gate 0 or Phase 1 authority changed.


---

## §96 — Identity-log producer exists, but normal-boot invocation is not located (29 November 2026)

**Source snapshot:** NEX main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Full trace: `research/NEX_IDENTITY_LOOP_BOOT_CALLER_GAP_2026-11-29.md`.

`theory_x/life/identity_loop.py` contains a real producer: `identity_tick()` writes a dynamic.db `identity_log` row and attempts a Tier-6 belief with source `identity_loop`; `identity_loop(state, stop)` calls the tick immediately, then every 300 seconds. Its module docstring describes four local composition hours.

Fountain also has a reader: `FountainGenerator._build_prompt()` selects the latest `identity_log` row and passes it through the identity-ablation adapter. This reader can surface an existing row; it does not prove a writer is currently producing fresh rows.

A bounded caller scan covered `run.py`, `gui/server.py`, Fountain builder/generator, every tracked Python module under `theory_x/life/`, `nex_keepalive.sh` and tracked systemd service/timer paths. No call to `identity_loop()`, `identity_tick()` or import/call of that module was found outside its own implementation in that set. `run.py` contains no construction/start site; the tracked launcher starts `run.py` and enables `NEX5_IDENTITY_BLOCK=1`, but no separate identity-loop service/entrypoint was located in the inspected tracked paths.

**Disposition:** producer implementation present; tracked normal-boot invocation NOT LOCATED. This is not proof the loop never runs: manual or external/untracked invocation and live process state remain UNKNOWN. Do not wire it by analogy. If necessary, use read-only host process and effective-flag inspection before making runtime claims.

**Continuity model:** Identity Block floor, optional identity_loop extras, identity_log prompt reader and self_downtime witness are distinct. The Identity Block can use existing source='identity' or source='self_location' floor rows even if the scheduled identity_log writer is not running.

**Boundaries:** source research/documentation only; no runtime, flags, data, host, frozen specification, roadmap, Gate 0 or Phase 1 authority changed.


---

## §97 — identity_log is lazy-created; the Fountain reader silently tolerates its absence (29 November 2026)

**Source snapshot:** NEX main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Full trace: `research/NEX_IDENTITY_LOG_LAZY_SCHEMA_AND_SILENT_READER_2026-11-29.md`.

The tracked `substrate/schema/dynamic.sql` does not create the `identity_log` table. It is created lazily by `identity_loop._ensure_identity_log()`. As recorded in §96, the bounded scan found no normal-boot caller of `identity_loop()` or `identity_tick()` from run.py, GUI, Fountain or other tracked `theory_x/life/` modules; no separate tracked service/entrypoint was located.

Fountain's `identity_log` reader runs inside a broad `try/except`; missing-table/query errors are swallowed, and the optional block is omitted. A fresh database with no prior manual/external identity-loop invocation may therefore have no table and no identity_log prompt text. An existing table/row from previous or external invocation remains readable. Actual host database state is UNKNOWN.

**Refined classification:** identity-loop writer implementation present; lazy table creator present; normal-boot writer caller NOT LOCATED; Fountain reader present but conditional on table existence and row content. Do not describe identity_log as an established active normal-boot continuity contribution.

**Boundaries:** source research only; no runtime, schema, flags, database or host state changed. Phase 0 / Gate 0 remains.


---

## §98 — Identity Block floor and extras ignore ordinary lifecycle filters (29 November 2026)

**Source snapshot:** NEX main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Full trace: `research/NEX_IDENTITY_BLOCK_LIFECYCLE_ELIGIBILITY_2026-11-29.md`.

With `NEX5_IDENTITY_BLOCK=1`, the floor query selects one row from `identity` or `self_location`; the source comments describe this as a guaranteed standing claim independent of affinity. If no authored identity row exists, it falls back to the boot-written self_location commitment.

The extras query selects up to two rows from `identity`, `identity_loop` and `self_location` with affinity >= 0.40. Neither query filters paused state, Tier 8, retired erosion marker or recency. A paused/Tier-8/retired row can therefore remain selected if its source/affinity still qualifies.

This may be intentional for standing identity; source comments support a persistence rationale but do not explicitly settle pause/retirement semantics. Do not automatically classify the absence of filters as a defect. The floor and extras have different roles and must be assessed separately.

**Characterization:** draft PR #485 marks the seeded authored identity claims paused, Tier 8 and retired, then verifies the real Fountain prompt builder still emits one floor plus two affinity extras. Exact-head CI pending. This is fixture-level behavior, not evidence such rows exist in the live host or that lifecycle exemption is intended.

**Next:** verify CI; locate an approved identity-lifecycle contract; preserve UNKNOWN if absent. Do not weaken the standing floor or add filtering without authority.

**Boundaries:** test-only characterization and documentation; no runtime, schema, flags, data, host state, frozen specification, roadmap, Gate 0 or Phase 1 authority changed.


---

## §99 — E/F prune interleaving: processed event can outlive Bonsai attendance (29 November 2026)

**Source snapshot:** main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Full trace: `research/NEX_STAGE2_E_F_PRUNE_HANDOFF_2026-11-29.md`.

The Stage-2 sense-poll worker and consolidation worker run independently. The latter checks the latest `internal.temporal` payload and enters consolidation only when `seconds_since_last_user_message > 300`; it then runs Bonsai decay and pruning. A branch can therefore be removed after Step E reads it but before Step F calls `attend()`.

Draft PR #486 adds a deterministic forced interleaving using the real `run_pipeline()`, `consolidation_pass()`, Step E/Step F and Bonsai/Membrane implementations. At the latest test head `10fc67c7630334c69782996b7be329c6053c5c7e`, the fixture establishes the intended current-path characterization: attendance returns `None`, but Step F still increments its logged-hit count, appends the stale branch ID to the Membrane accumulator, issues an F-row INSERT through a recording Writer, and invokes the post-F callback without an attendance-success field.

The fixture additionally invokes the real Stage-3 `PipelineHooks.on_pipeline_event()` implementation. With a controlled magnitude above its 0.6 threshold and a synthetic matching belief returned by a test reader, the hook calls a recording promoter. The fixture does not commit a production database event or belief update: Writer, belief reader and promoter are controlled test doubles. It proves the consumer's current contract, not production persistence or live behavior.

**Interpretation:** F currently signifies a qualifying processed/logged sensory event, not successful Bonsai attendance. Stage 3 uses source and branch tokens to corroborate beliefs; it does not inspect an attendance-success result. Whether a stale branch ID should remain as sensory provenance after pruning is still a semantic policy question, not automatically a defect. The live frequency of quiet consolidation/overlap remains UNKNOWN.

Exact-head CI for PR #486's latest commit was pending when this note was written. Do not claim a pass until the final head's workflow result is checked. Keep the PR draft. No runtime source, schema, flags, host state, worker topology, frozen S-01–S-25/M1.8, Master Roadmap, Gate 0 or Phase 1 authority changed. No lock, F-step semantic change, attendance field or accumulator feedback was selected.


---

## §100 — Stage-3 pipeline hook matches provenance/branch metadata, not the event payload (29 November 2026)

**Source snapshot:** main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Full trace: `research/NEX_STAGE3_PIPELINE_HOOK_INPUT_SCOPE_2026-11-29.md`.

Stage-1 `SenseEvent` carries `stream`, `payload`, `provenance` and `timestamp`. Step F stores `provenance or stream` as `sensation_source` and keeps the explicit stream only in the F-row `meta`. The post-F callback receives only `sensation_source`, `branch_id`, `magnitude` and `valence`; it does not receive the original payload, separate stream, timestamp or attendance-success result.

For ordinary adapters, provenance is a stable source URL/descriptor. ArxivAI, for example, uses the fixed endpoint `https://export.arxiv.org/api/query`, while each article's title, summary and other content is in the separate payload. PipelineHooks tokenizes the source descriptor plus branch ID, then matches those tokens against eligible belief text using a 0.7 overlap threshold after its 0.6 magnitude floor. It does not compare the original sense payload. The hook has no episode-level deduplication/cooldown.

This is not a purely observational consumer: the real `BeliefPromoter.corroborate()` increments `corroboration_count` and refreshes `last_referenced_at`; at source-tier thresholds it can promote a belief. Existing `tests/test_world_model.py` verifies Tier 7 → Tier 6 after three corroborations. Thus repeated qualifying callbacks can conditionally affect belief lifecycle based on source/branch metadata, including when Bonsai attendance for that event returned `None`.

Draft PR #486 now asserts the callback's exact field set and uses a payload title that does not overlap the synthetic belief, while a controlled provenance/branch match still invokes the real PipelineHooks implementation. The callback writer, belief reader and promoter are test doubles; no production database update is claimed. Exact-head CI for the latest PR #486 test head was pending at this documentation update.

**Interpretation:** source/branch-level corroboration may be intentional, but the intended evidence semantics and repeated-event policy remain UNKNOWN. Do not add payload/stream fields, cooldowns, deduplication or threshold changes by assumption. Next trace the active adapter provenance values and assess whether stable metadata can repeatedly corroborate the same candidate beliefs. No runtime, schema, flags, host state, frozen specification, roadmap, Gate 0 or Phase 1 authority changed.


---

## §101 — One sense row can fan out into multiple Stage-3 corroboration calls (29 November 2026)

**Source snapshot:** main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Full trace: `research/NEX_STAGE3_PIPELINE_HOOK_INPUT_SCOPE_2026-11-29.md` §§3–6.

After Step F, `run_pipeline()` invokes the optional hook once for each valenced branch whose magnitude is at least 0.001. Each callback has the same source/provenance descriptor and one branch ID, but no source-event ID. PipelineHooks applies its own magnitude threshold of 0.6 and can corroborate the same belief again on a different branch callback. No per-event/per-belief deduplication is present in the inspected hook path.

Draft PR #486 adds a deterministic second fixture: one synthetic sense row is processed through the real A-F pipeline with controlled aperture and payload tokens that produce at least three high-magnitude branch callbacks. The same controlled belief ID matches the provenance/branch token set on three branches, and the recording promoter receives three corroboration calls from that one source row. Writer, belief reader and promoter are test doubles; this is not a production DB update. Exact-head CI for candidate head `b6cbb133805578ada8787c757e16b2054c96b39a` was pending at this documentation update.

Existing World Model tests establish that three real `BeliefPromoter.corroborate()` calls can promote a Tier-7 belief to Tier 6. In combination, the controlled fixture and existing promoter test show a conditional possibility: one multi-branch sense row could generate enough callback-level corroborations to cross the Tier-7 threshold if the same real belief qualifies on three branches. No production promotion or live occurrence is claimed.

**Disposition:** event-granularity contract remains UNKNOWN. Multiple branch matches may intentionally count as distinct aspects of one sensory event, or the intended contract may require one corroboration per belief per source event. Do not introduce event-ID plumbing, deduplication, cooldowns or threshold changes by assumption. Locate the intended evidence policy first. No runtime, schema, flags, host state, frozen specification, roadmap, Gate 0 or Phase 1 authority changed.


---

## §102 — The second Stage-3 corroboration producer is armed by the tracked launcher (29 November 2026)

**Source snapshot:** main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Full trace: `research/NEX_STAGE3_PIPELINE_HOOK_INPUT_SCOPE_2026-11-29.md` §7.

The source default of `_world_consolidation_loop()` is OFF when `NEX5_WORLD_CONSOLIDATE` is absent. But tracked `nex_keepalive.sh` explicitly sets `NEX5_WORLD_CONSOLIDATE=1` in the environment launching `run.py`. Therefore the normal tracked keepalive launch requests armed mode; this is not merely a dark/default-off module. Live process state and completed work remain UNKNOWN pending read-only host inspection.

When the Stage-3 worker sees a non-empty setting it constructs `WorldConsolidator`, then waits 1,800 seconds before its first pass and repeats every 30 minutes. Value `1` maps to armed mode. An armed pass selects a recent Tier-7 window, filters world-content candidates, forms semantic-similarity clusters and invokes the shared `BeliefPromoter.corroborate()` for eligible cluster members.

Important limit: `_MAX_PROMOTE_PER_RUN=3` caps successful promotions, not the number of `corroborate()` calls. The counter increments only when the promoter returns True, so non-promoting corroboration calls can continue until the pass has exhausted eligible candidates or reached three successful promotions.

**Combined-path interpretation:** PipelineHooks uses per-branch source/branch metadata callbacks. WorldConsolidator uses distinct existing Tier-7 belief records grouped by semantic similarity. Both feed the same scalar `corroboration_count` and promotion thresholds through the same promoter. These are different evidence pathways and different notions of a "case." Whether the shared counter should combine them, or how "across many cases" is intended to be defined, remains UNKNOWN. Do not change thresholds, counter semantics, worker activation or event granularity by assumption.

No runtime, schema, flag, database, host state, frozen S-01–S-25/M1.8, Master Roadmap, Gate 0 or Phase 1 authority changed. This finding is source/launcher evidence, not proof of effective live-process state or completed consolidation work.


---

## §103 — Scheduled WorldConsolidator can re-corroborate and promote an unchanged candidate pool (29 November 2026)

**Source snapshot:** main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Full trace: `research/NEX_STAGE3_PIPELINE_HOOK_INPUT_SCOPE_2026-11-29.md` §8.

The armed WorldConsolidator query selects recent Tier-7 beliefs by `created_at DESC LIMIT 120`, filters up to 60 world-content candidates, then rebuilds semantic clusters. It has no created-at lower bound, source-event cursor, per-pass watermark, last-corroborated timestamp or corroboration-progress predicate. Every 30-minute run can therefore select the same Tier-7 records again while they remain in the candidate window.

The code calls `BeliefPromoter.corroborate()` for eligible members of each cluster. `_MAX_PROMOTE_PER_RUN=3` increments only after a successful promotion, so it is a successful-promotion cap, not a cap on corroboration calls.

Draft PR #486's latest fixture uses five fixed Tier-7 records, deterministic embedding/similarity seams, the real `WorldConsolidator` and the real `BeliefPromoter` over an isolated in-memory SQLite database. Across three armed passes over the exact same five records:
- pass 1 calls the promoter for all five; all counters become 1;
- pass 2 reselects the same five and calls again; all counters become 2;
- pass 3 reselects the same five; three reach the Tier-7 threshold of 3 and promote to Tier 6, then processing stops at three successful promotions. The remaining two stay Tier 7 with count 2.

The fixture observes 13 real promoter calls (5 + 5 + 3) and verifies the candidate SQL is identical across passes, with no new-case/last-corroborated watermark. It uses a deterministic embedding seam and test-local database wrappers; it does not access or update production NEX data, nor does it establish that this exact cluster exists live. Exact-head CI for the latest PR #486 commit was pending at this documentation update.

**Interpretation:** the scheduled code can conditionally promote beliefs through repeated processing of an unchanged semantic cluster, without a new sense row entering that cluster. Whether semantic re-clustering is intended to count as renewed convergence every 30 minutes, or whether only genuinely new independent cases should count, remains UNKNOWN. Do not add a cursor, watermark, deduplication, counter reset or other policy change without locating the governing contract. The tracked launcher requests armed mode (§102), but current live process state and stable-cluster frequency remain UNKNOWN. No runtime, schema, flags, host state, frozen specification, roadmap, Gate 0 or Phase 1 authority changed.

---

## §104 — Promotion threshold counters diverge from the older root specification from the initial Stage-4 milestone (29 November 2026)

**Historical snapshot:** commit `aa0e4d5680c4ffa44a8793aad6c416d367b91d16` (23 April 2026), Phase 4 implementation. Full source comparison: `research/NEX_STAGE3_PIPELINE_HOOK_INPUT_SCOPE_2026-11-29.md` §9.

At that same historical revision:
- root `SPECIFICATION.md` says promotion is phenomenon-triggered, not threshold-counter-based, and describes repeated corroboration as a belief continuing to match reality across many cases;
- the initial `theory_x/stage3_world_model/promotion.py` already used a `corroboration_count` and tier thresholds of 3/5/8/12/20;
- the Phase-4 commit message itself reports those thresholds.

This is a contemporaneous design/runtime divergence, present at the first World Model implementation milestone, not a recent code regression.

**Authority qualification:** the current INDEX authority section explicitly says not to substitute the older root `SPECIFICATION.md` for the current user-approved Master Roadmap or the frozen consolidated S-01–S-25 register. The separate user-authored Development Proposal V2.1 and its approval record remain NOT LOCATED in the reviewed repository/library materials. Do not reconstruct or infer their contents from the older specification, this manual or runtime behaviour.

**Disposition:** historical mismatch and unresolved authority dependency, not a defect verdict. The current counter thresholds are established runtime truth but not proof of current approved intent. Preserve UNKNOWN; do not replace counter semantics with event-flag semantics or amend the frozen register. No runtime, schema, flags, host state, Master Roadmap, Gate 0 or Phase 1 authority changed.


---

## §105 — Corroboration counter history does not preserve source pathway or case identity (29 November 2026)

**Source snapshot:** main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Full trace: `research/NEX_STAGE3_PIPELINE_HOOK_INPUT_SCOPE_2026-11-29.md` §10.

The beliefs schema stores `corroboration_count`, `last_referenced_at` and a `promotion_log`. A non-promoting `BeliefPromoter.corroborate()` call increments the scalar and refreshes the timestamp; it does not append an individual event or store caller, pathway, branch, source, sense-event ID, WorldConsolidator pass ID or case identity. When promotion occurs, the promotion_log entry contains only `event='corroboration'`, `from`, `to` and `ts`.

The Stage-2 pipeline event log is separate and has no reference carried into the counter update; WorldConsolidator calls are not tied to sense-event rows. A supports edge, when written, links peer beliefs but does not audit the corroboration calls that advanced the counter.

Latest draft PR #486's real-promoter in-memory SQLite fixture now asserts that three Tier-7 promotions produce only the generic four-field promotion entry, with no source/pathway/case attribution. It uses a test-local database and makes no claim about production history.

**Consequence:** the persisted belief record cannot explain whether the threshold was reached via distinct sensory events, multiple branches from one event, repeated processing of an unchanged semantic cluster, or a mixture. This is a provenance/observability limitation, not a defect verdict; the approved contract may intentionally specify a scalar corroboration signal. Do not add an attribution table, source fields or event IDs without authority. Determine the intended unit of corroboration from the current approved documents; if absent, preserve UNKNOWN. No runtime, schema, flags, host state, frozen register, roadmap, Gate 0 or Phase 1 authority changed.


---

## §106 — The tracked launcher arms Tier-6 climb alongside WorldConsolidator (29 November 2026)

**Source snapshot:** main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Full trace: `research/NEX_STAGE3_PIPELINE_HOOK_INPUT_SCOPE_2026-11-29.md` §11.

The same tracked `nex_keepalive.sh` launch command sets both `NEX5_WORLD_CONSOLIDATE=1` and `NEX5_TIER_CLIMB=1`. The latter has two Stage-3 effects:
- PipelineHooks supplements its 50-newest belief query with up to 500 Tier-6 candidates (`paused=0`, `locked=0`) so they can receive sensory-path corroboration.
- BeliefPromoter's decay pass gives Tier-6 beliefs a 720-hour (30-day) idle cutoff; Tier-5 and Tier-7 keep the ordinary 48-hour cutoff. Promotion thresholds remain unchanged (T7=3, T6=5, etc.).

WorldConsolidator itself selects Tier-7 records only; PipelineHooks is the path that can supply corroboration to the extra Tier-6 pool. Thus the tracked launch requests sensory metadata corroboration, Tier-7 semantic-cluster corroboration, and an extended Tier-6 opportunity window together. All feed the same `corroboration_count` through the same promoter.

This is affirmative tracked-launch configuration evidence, not proof of current live process environment, candidate selection or completed promotions. It further reinforces the need to define the corroboration unit and source attribution. Do not change flags, candidate pools, thresholds or decay windows without the current approved contract. No runtime, schema, host, frozen register, roadmap, Gate 0 or Phase 1 authority changed.


---

## §107 — Sense-poll cursor replays before checkpoint but skips caught pipeline failures (29 November 2026)

**Source snapshot:** main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Full trace: `research/NEX_STAGE3_PIPELINE_HOOK_INPUT_SCOPE_2026-11-29.md` §12.

`_sense_poll_loop()` loads `last_sense_id` from dynamic.db, reads up to 100 sense rows, runs the A-F pipeline sequentially and saves the cursor every 50 rows (plus on orderly shutdown). Pipeline event writes and cursor writes are separate operations; there is no per-row transaction/acknowledgement coupling.

Draft PR #486 adds two deterministic probes using the real A-F pipeline:
- **Abrupt exit before checkpoint:** 49 rows are processed through real A-F/hook, then `SystemExit` is raised before the orderly shutdown save. Cursor remains at 0. Restart reprocesses IDs 1–49, producing a second 49 F writes and hook callbacks; an orderly second exit saves cursor 49. The fixture uses test Readers/Writers but real tree, Membrane and pipeline.
- **Caught Step-F Writer failure after partial mutation:** B/D/E event writes succeed; the F event Writer then fails after `tree.attend()` changed Bonsai focus and the Membrane accumulator already received the entry. The real Writer executes each single-statement request in its own synchronous transaction, so the F rollback does not undo the committed B/D/E writes; the later cursor save is separate too. `run_pipeline()` catches the exception and returns 0; the post-F hook is never called. The sense-poll loop ignores that result and still advances `last_id`; orderly shutdown saves cursor 1. Restart queries `id > 1` and does not retry the row or apply those effects again. The fixture asserts the exact B/D/E write prefix, one failed F write, Bonsai/Membrane mutation and absent hook callback.

**Delivery implication:** replay-before-checkpoint can repeat already processed rows (normally up to 49 since the last successful checkpoint); a caught row-level error can instead be skipped/acknowledged. If cursor writes themselves fail, `_save_cursor()` swallows the error while the caller resets its 50-row counter, so the 49-row replay bound is not guaranteed under repeated checkpoint-write failures.

The dynamic `pipeline_events` schema does not store the originating `sense_events.id`, and the post-F callback also lacks a source-event ID. Replayed rows therefore create new F rows/callbacks without a direct source-row key. Combined with §105, the scalar corroboration counter cannot explain whether a repeated increment came from a distinct case or replay of a prior case.

**Disposition:** mixed delivery/idempotency contract, not yet a defect verdict. Actual host failure/replay frequency and intended delivery guarantee remain UNKNOWN. Do not add row acknowledgements, event IDs, deduplication, an outbox or change cursor cadence without the current approved contract. No runtime, schema, flags, host, frozen register, roadmap, Gate 0 or Phase 1 authority changed.


---

## §108 — Repeated cursor checkpoint failures can replay more than 49 rows (29 November 2026)

**Source snapshot:** main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Full trace: `research/NEX_STAGE3_PIPELINE_HOOK_INPUT_SCOPE_2026-11-29.md` §13.

The sense-poll loop resets `reads_since_save=0` immediately after calling `_save_cursor()`, without receiving a success/failure result. The helper catches and logs Writer exceptions but does not report failure to the caller. Therefore, when a checkpoint write fails, the in-memory `last_id` continues to advance while the durable cursor remains unchanged; subsequent failed checkpoints repeat the same reset.

Draft PR #486 adds a deterministic loop-level fixture with 100 rows and a patched successful pipeline. The cursor Writer fails the save attempts at IDs 50 and 100. The worker processes all 100 rows, then an abrupt-exit seam prevents the final shutdown save. Durable cursor remains 0. A reliable restart processes IDs 1–100 again and then saves cursor100. This fixture isolates the cursor loop with controlled Readers/Writers and a minimal pipeline; it does not re-test A-F behavior or access production data. Exact-head CI for the latest PR #486 commit remains pending.

**Interpretation:** the nominal 49-row replay estimate holds only while cursor writes succeed. Repeated failures can let in-memory progress diverge by multiple polling batches from durable cursor state; there is no fixed source-enforced replay bound in that condition. Live frequency remains UNKNOWN. This is a checkpoint durability/observability weakness in the current best-effort contract, not authorization to add retries, acknowledgements, transactions, outbox or alter cursor cadence. No runtime/schema/host/governance changes; Phase 0/Gate 0 remains.


---

## §109 — Identical Stage-1 feed polls create distinct sense rows and can repeat corroboration (29 November 2026)

**Source snapshot:** main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Full trace: `research/NEX_STAGE3_PIPELINE_HOOK_INPUT_SCOPE_2026-11-29.md` §14.

The `sense_events` schema uses an auto-increment ID and has no unique constraint on upstream item ID, URL, content hash or event contents. Shared `parse_rss()` emits entries with title/link/summary/published/authors/tags but does not retain the Atom/RSS entry GUID as a separate identity field. `Adapter.submit()` performs a normal INSERT for every returned event; it has no duplicate check. The Stage-1 scheduler repeats each adapter's poll at its configured interval. The normal `ArxivAI` adapter polls every 3,600 seconds, requests the newest 20 submitted items and sorts descending; an unchanged item can remain in successive responses.

Draft PR #486 adds a deterministic Stage-1 test using the real `ArxivAI.poll()`, `parse_rss()` and `Adapter.submit()` paths. An injected fetch function returns the same Atom feed twice, while the parser clock advances by 3,600 seconds between polls to model ArxivAI's hourly cadence. The two SenseEvents have the same stream, article payload and provenance but distinct ingestion timestamps. Submitting each creates a separate sense_events row with a different auto-increment ID and the same stream/payload/provenance. The isolated in-memory DB never touches production data; no external arXiv request is made.

The fixture then processes both rows through the real A-F pipeline and real Stage-3 `PipelineHooks` using a controlled matching belief in the isolated in-memory SQLite database. It now uses the real `BeliefPromoter` and a recording subclass. Each row produces a high-magnitude `ai_research` callback and invokes the real promoter for that same belief, twice for the same feed item. The test-local belief finishes Tier 7 with `corroboration_count=2`, establishing two real counter updates from two hourly poll results. The database/reader/writer are isolated test doubles; it does not claim a production NEX counter write or tier promotion.

Stage 2 selects by `id > last_sense_id`, not by feed-item URL/content identity, so both rows are processed independently. The article link remains in payload, but Stage-2 callback and pipeline_events lack an origin/article identity for deduplication. Therefore one provider item repeated in a later poll can invoke the same source/branch corroboration path again during normal operation, without crash replay or scheduled WorldConsolidator.

**Interpretation:** another upstream repeat path, distinct from cursor replay (§§107–108) and semantic cluster reprocessing (§103). The fixture proves repeated identical poll results are inserted twice by source; it does not measure live-provider repetition frequency or establish that this behavior is unintended. Do not add GUID/URL dedupe, content hashing, schema constraints or polling watermarks without the approved contract. No runtime, schema, flag, production DB, host, frozen register, roadmap, Gate 0 or Phase 1 authority changed.


---

## §110 — Five different repeat classes converge on one scalar corroboration counter (29 November 2026)

**Full synthesis:** `research/NEX_STAGE3_PIPELINE_HOOK_INPUT_SCOPE_2026-11-29.md` §15.

The current source/fixture studies identify five distinct repeat mechanisms:

1. **Provider repeat:** the same RSS/Atom item appears in a later poll and is inserted as a new sense row with a new ID (§109).
2. **Cursor replay:** the same persisted sense row is processed again after interruption before a durable checkpoint (§107).
3. **Failed-checkpoint expansion:** repeated cursor-write failures let in-memory progress advance across multiple batches while durable cursor remains unchanged (§108).
4. **Branch fan-out:** one A-F input row produces several distinct Stage-3 hook callbacks for branch IDs (§101; PR #486 fixture).
5. **Scheduled cluster repeat:** WorldConsolidator reselects unchanged Tier-7 belief records on later 30-minute passes and corroborates them again without a new sense row (§103).

These have different identity/evidence meanings: same external item observed on a later poll, same stored row replayed, one row routed through multiple branches, or the same semantic belief cluster reprocessed. They must not be silently treated as equivalent to distinct new external cases.

Yet PipelineHooks and WorldConsolidator both call the same `BeliefPromoter.corroborate(belief_id)`. The API receives only the belief ID. The persisted record contains a scalar count, last-reference timestamp and generic promotion entry; it does not attribute increments to a pathway, source row, article, branch, pass or case (§105). The Stage-3 callback omits source-row ID, payload and timestamp; `pipeline_events` has no foreign key to `sense_events.id`.

**Synthesis:** runtime `corroboration_count` is a count of accepted corroboration updates, not demonstrably a count of independent external cases. It can aggregate new observations, duplicate polling, replay, branch fan-out and semantic reprocessing. This is the strongest current source-level explanation of the old root SPECIFICATION language ("across many cases") diverging from counter mechanics; it does not establish the current approved intent.

**Disposition:** evidence identity/provenance contract remains UNKNOWN. Do not assume all repeats should be rejected: a repeated observation over time may intentionally add evidence, and distinct branches may intentionally contribute different aspects. Conversely, replay and unchanged semantic-cluster processing may not constitute new cases. The current approved authority must define this. If not located, preserve UNKNOWN. No deduplication, event-ID plumbing, counter redesign, new table, schema, reset or threshold change is authorized. Phase 0 / Gate 0 remains.


---

## §111 — Active Stage-1 feed provenance is shared adapter-level metadata (29 November 2026)

**Source snapshot:** main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Full trace: `research/NEX_STAGE3_PIPELINE_HOOK_INPUT_SCOPE_2026-11-29.md` §16; portable manual supplement 37.

The Stage-1 feed directory contains 28 external adapter modules, but `build_scheduler()` imports 24 external adapters: 15 primary feeds, seven diversification feeds and two AGI/consciousness feeds. Reuters, AP News, PhilPapers and PapersWithCode remain present but are explicitly excluded from the boot list. Four internal sensors bring the scheduler total to 28. The scheduler constructor starts workers and calls `start_all()`; this is source boot wiring, not proof of current host liveness or successful polls.

All 24 boot-wired external adapters declare class-level provenance configuration. Single-source adapters pass that descriptor into the shared parser or SenseEvent. Six multi-source adapters—LabBlogs, MLConferences, TechNews, CryptoNews, ArxivMath and ExchangePrices—pass the current endpoint URL for each emitted event; their class-level provenance field is a joined aggregate, but each SenseEvent stores the individual endpoint URL. Thus emitted provenance is source-endpoint metadata, not item identity. The shared RSS/Atom and JSON helpers copy the argument they receive; item-specific title, link, summary and related content remain in `payload`.

Stage 2's post-F callback sends `provenance or stream` plus `branch_id` to Stage-3 `PipelineHooks`. The hook tokenizes those metadata fields, not the original payload, item URL/GUID, title or summary. Thus different items from the same source-endpoint/branch pair present the same token set to the hook. A multi-source adapter may produce a different token set for each configured endpoint, but items from one endpoint share it. This is source/branch metadata matching, not direct article-content matching.

For ArxivAI, the endpoint URL plus `ai_research` branch yields seven tokens under the current tokenizer: `https, export, arxiv, org, api, query, research`. The belief text `arxiv export api query research` overlaps five of seven (about 0.714), above the 0.7 threshold. This deterministic source calculation is consistent with PR #486's controlled matching belief. The existing feed fixture repeats one article; it does not yet compare two different article payloads from the same adapter.

**Next falsifying probe:** after the current PR #486 exact-head workflow completes, use two different Atom items from the same adapter (different GUID/link/title/summary), real A-F and PipelineHooks, and isolated storage. Compare a belief matching only the fixed provenance/branch tokens with a negative-control belief matching only item-specific payload words. This distinguishes metadata-only matching from article-content matching without production DB or network access.

**Disposition:** provenance granularity / consumer-contract question, not a defect verdict. No live feed frequency or production promotion is claimed. Do not pass payload, change provenance, add item IDs, deduplicate, alter thresholds or change promoter policy without the approved evidence contract. Phase 0 / Gate 0 remains.


---

## §112 — Distinct articles from one endpoint: payload negative control (29 November 2026)

**Test branch:** phase0/stage2-e-f-prune-characterization at 2f89f74caae423a6ddd7731d2f7eb1dd53f09d0c. Portable manual supplement 38.

A new test-only probe in PR #486 injects two different Atom articles from the same ArxivAI endpoint. Their GUIDs, links, titles, summaries and payloads differ; their endpoint provenance is identical. Both are inserted into isolated in-memory storage and passed through real A–F and Stage-3 PipelineHooks.

The fixture seeds a belief matching only the fixed endpoint/branch token set and a negative-control belief matching only article-specific payload words. Expected result: the metadata-matching belief receives two promoter calls; the payload-only control receives zero. This tests the current hook input boundary directly: the hook tokenizes provenance plus branch ID, not payload.

The new test is committed at 2f89f74caae423a6ddd7731d2f7eb1dd53f09d0c. **Exact-head workflow 46272255177 is in progress; no result is yet available.** Do not claim a pass until it completes. No runtime or production state changed.

If it passes, the supported conclusion is limited to these controlled fixtures: the hook's match is driven by shared endpoint/branch metadata rather than article-specific text. This is not a defect verdict and does not define what should count as independent corroboration. That contract remains UNKNOWN. No payload plumbing, item IDs, deduplication, threshold or promoter changes are authorized. Phase 0 / Gate 0 remains.


---

## §113 — Metacognition prompt-consumer wire is source-closed (29 November 2026)

The earlier continuity note left the post-tick consumer open. A fresh source trace corrects that status: the active chat route calls `state.metacognition.tick()`, then `format_for_prompt()`. When non-empty, the returned cue is appended to `belief_text`; the INSIDE voice-prompt builder includes that text under “Your interior right now” in the `voice_prompt` sent through VoiceClient. See research/NEX_CONTINUITY_MECHANISMS_CROSSWALK_2026-11-29.md §4 and portable manual supplement 39.

The cue is conditional on a recent unresolved event. Some detector families remain separately flag-gated; the route does not prove all detectors are active. Existing tests cover mechanism detection, persistence, formatting and same-tick availability. The inspected `tests/test_gui.py` has no metacognition-specific route assertion. Thus invocation, output formatting and source-level prompt consumption are established; exact GUI payload delivery lacks a dedicated route test; model conditioning, behavioural benefit and replication remain unmeasured.

Next bounded step: a route-level test with a deterministic unresolved event and captured VoiceClient payload, asserting one cue in the expected prompt section and role. This does not test model uptake. No runtime, prompt, detector flag or host state changed. Phase 0 / Gate 0 remains.


---

## §114 — StateSnapshotWriter call chain and cadence (29 November 2026)

The source call chain is now closed: `run.py` constructs `StateSnapshotWriter`, attaches mode state and passes it to `build_fountain()`. The Fountain worker calls `write_snapshot()` after each `generator.generate()` attempt unless shutdown is observed first. `FountainGenerator._generate()` returns `None` below readiness threshold, but the worker still reaches the snapshot call. Thus the source cadence is after each active Fountain generation attempt/tick, not only after successful fires as the writer's module/class docstrings say. See research/NEX_CONTINUITY_MECHANISMS_CROSSWALK_2026-11-29.md §2A and portable manual supplement 40.

The writer also registers SIGTERM and atexit handlers. `write_snapshot()` returns `False` and logs on failure; the Fountain loop ignores that return. The `.tmp` then replace write avoids partial target replacement, but does not provide caller-level failure handling. No live host writes/freshness were observed. Next bounded test: fake generator returning `None` plus a recording snapshot writer, and a failed-write return case. No runtime or snapshot policy changed. Phase 0 / Gate 0 remains.


---

## §115 — Fountain snapshot writer no-thought tick characterization (29 November 2026)

PR #487 adds a test-only probe at commit b85d5f24e767c73d336f5389b578ba34f17b2805. A fake FountainGenerator returns `None` on each generation attempt; the loop interval is shortened and a recording snapshot writer returns `False` each time. The test expects two snapshot attempts, characterizing that the writer is called after a no-thought tick and that the Fountain loop ignores the boolean return for loop control.

The fixture uses in-memory fakes and does not write a real snapshot, call a model, touch production databases or start host services. PR #487 is draft; exact-head workflow 46272699358 is in progress; no result is yet available. This is characterization only, not authorization to change cadence, retry policy or snapshot lifecycle. See research/NEX_CONTINUITY_MECHANISMS_CROSSWALK_2026-11-29.md §2A and portable manual supplement 41. Phase 0 / Gate 0 remains.


## §116 — Exact-head CI results for Stage-2/Stage-3 and Fountain snapshot characterizations — 29 November 2026

The exact current heads of two separate test-only Phase 0 pull requests have now completed their full GitHub Actions workflow, including the sandbox probe, baseline suite and mind-map verification:

- **PR #486**, head `2f89f74caae423a6ddd7731d2f7eb1dd53f09d0c`, workflow `46272255177`: **3,087 passed, 7 skipped, 5 xfailed, 86 subtests passed**. The run completed successfully. Its tests characterize the Stage-2 E/F prune interleaving, per-branch Stage-3 callback fan-out, repeated unchanged-cluster promotion passes, cursor replay/checkpoint failures, repeated Stage-1 feed insertion, and two distinct articles sharing endpoint provenance with an item-content-only negative control. These are deterministic test fixtures; no production belief, database, feed network or live host state was changed.
- **PR #487**, head `b85d5f24e767c73d336f5389b578ba34f17b2805`, workflow `46272699358`: **3,080 passed, 7 skipped, 5 xfailed, 86 subtests passed**. The run completed successfully. Its fake generator returns `None`; the recording snapshot writer returns `False`; the test observes repeated snapshot attempts. This confirms the tested call contract, not live snapshot success, retry policy or lifecycle adequacy.

Both PRs remain draft and unmerged. Green exact-head CI validates the test additions and the inspected source behaviour; it does not establish that the observed repeat/cadence semantics are intended. No runtime code, schema, flags, host state, cognition, frozen S-01–S-25/M1.8, accepted C-1 through C-4, revised U-08, Master Roadmap, Phase 0 boundary or Gate 0 status changed. Preserve UNKNOWN where the governing contract or live behaviour is not established.

The documentation PR's first workflow `46272769048` failed after the full baseline passed (**3,079 passed, 7 skipped, 5 xfailed, 86 subtests**): the mind-map verifier's broad literal search treated the newly added explanatory prose naming a map factor as implementation evidence. The prose now uses the factor's descriptive meaning rather than its exact identifier; this does not alter the map, its validator, or runtime policy. Re-run the updated documentation head before treating PR #476 as CI-validated.


## §117 — SelfMindView historical attention projection drops a field required by Metacognition — 29 November 2026

**Backlog:** G-97 (OPEN; source-confirmed projection-contract mismatch).

Research: `research/NEX_SELFMINDVIEW_METACOGNITION_HISTORY_CONTRACT_2026-11-29.md`; continuity crosswalk §7.

- `run.py` starts SelfMindView's 300-second snapshot loop and assigns the same object to `metacognition._smv`.
- The chat route calls `current_summary()`, which computes a concise template from live database reads. This is distinct from the periodic `self_mind_snapshots` history consumed by Metacognition.
- SelfMindView's `_aspect_intentions()` reads the latest open problem and active drive; it does not parse the current human sentence. It is not Sentence Code.
- Snapshot writes include `current_themes_json`. Metacognition's attention-groove detector reads `current_themes_json` from `aspect_history("attention")`, but the real reader's SELECT list omits that column. The detector defaults the missing value to an empty list, making the overlap threshold unreachable through this reader even when stored snapshots contain recurring themes.
- The uncertainty history projection includes the field its consumer reads, so the observed mismatch is specific to attention.
- Existing tests cover beliefs/uncertainty history but not the attention field contract. Draft test-only PR #488 characterizes the real reader omission and detector behavior. Latest head `5d545085603f6607a5e2b33bce25803ca683e879`, workflow `46274342458`: **3,080 passed, 7 skipped, 5 xfailed, 86 subtests passed**; sandbox and baseline passed. This is a source/contract characterization, not a runtime fix.

This extends the causal-participation method: verify the required fields at the actual consumer boundary, not only in the producer or persisted record. No runtime, schema, cadence, flag, host, action-authority, frozen-specification, roadmap or Gate 0 change.


## §118 — ProblemMemory is a raw-sentence lexical context retriever, not Sentence Code — 29 November 2026

Source trace: `theory_x/stage7_sustained/problem_memory.py`, `gui/server.py`, `tests/test_problem_memory.py`, and the current `ToolCaller` route.

The chat route calls `ProblemMemory.find_matching(prompt)`. It strips stopwords/punctuation and matches open problems with at least two shared content words across title and description. It preserves `list_open()` order (most recently touched first); the route injects only `matching[0]` via `format_for_prompt()`, which supplies title, description, plan and observations. This is the chat-facing lexical retrieval method of a broader persistent open-problem ledger, not a typed operation compiler.

The ledger has several other consumers: TimeFetch calls `find_matching()` to emit `source="gap"` candidates; ThrowNetEngine and VoiceEngine call `TimeFetch.run()`; Fountain separately uses `select_for_injection()` and observation writeback. CounterfactualNode receives TimeFetch but its inspected `_process_one()` calls only `fetch_from_beliefs()`, not the ProblemMemory branch. Throw-Net's `ThoughtPacket` is a typed candidate-belief packet for CoherenceGate, not an external command operation. The module tests cover the lexical overlap threshold and formatting; the inspected GUI tests do not assert route injection.

ToolCaller independently receives the original raw prompt for selection and argument construction. It does not receive ProblemMemory output, faculty blocks or assembled `belief_text`. Thus the sentence currently enters separate interpretation/context and capability-selection paths that converge in the response prompt, not in a verified common machine-operation representation. The canonical Sentence Code remains NOT LOCATED in the bounded source/document/issue searches; do not reconstruct it or substitute ProblemMemory, ThoughtPacket or the Mind Map.

See `docs/nex manual.txt` Supplement 44 and `research/NEX_SENTENCE_TO_OPERATION_BOUNDARY_REFRESH_2026-11-29.md`. No runtime change or action-authority change.


## §119 — Sentence-to-machine synthesis readiness: evidence milestones — 29 November 2026

`[██░░░░░░░░] 20% — 1 of 5 source-evidence milestones complete.`

1. Current interpretation, context-retrieval and narrow capability paths mapped at source level — complete for the bounded route inspected.
2. Canonical existing Sentence Code path/schema/producer/consumer located — NOT LOCATED.
3. Join from that representation to a typed operation and capability validation — not established.
4. Approval, execution and independent verification chain — not established as one complete path.
5. End-to-end human-sentence-to-machine-operation test — not run.

This is a transparent count of research milestones, not implementation completion or a consciousness/sentience measure. The user has stated the Sentence Code already exists; preserve that as a project constraint while its canonical repository location remains UNKNOWN. Do not create a replacement. The 13 chat slots, ProblemMemory, SelfMindView, Metacognition, ThoughtPacket and ToolCaller are not interchangeable.


## §120 — SelfMindView aspect-history contract audit — 29 November 2026

A bounded audit compared the two SelfMindView history projections used by Phase-40 Metacognition drift detection against their actual consumer keys. The attention-groove consumer reads current_themes_json, which the snapshot writer persists but aspect_history("attention") omits from its SELECT list; its empty-list fallback silently masks the missing field. The uncertainty-stagnation consumer reads open_problem_count, which aspect_history("uncertainty") does select. This narrows G-97 to one source-confirmed attention projection/consumer mismatch, not a general SelfMindView history failure. The intended contract (reader exposes themes vs consumer uses numerical-only fields) remains UNKNOWN. See the new research audit and manual Supplement 45. PR #488 remains draft/test-only; exact-head CI passed at 5d545085603f6607a5e2b33bce25803ca683e879, workflow 46274342458: 3,080 passed, 7 skipped, 5 xfailed, 86 subtests; sandbox and baseline passed. No runtime change or fix selection. Phase 0 / Gate 0 only.


## §121 — SelfMindView contract documentation and test-gap provenance — 29 November 2026

The tracked THEORY_OF_SELF_PROTOCOL.md describes aspect_history() as a numerical-metrics API, but its schema includes current_themes_json and its future-work section names attention narrowing. It does not explicitly settle whether the Metacognition attention consumer may read that JSON field; the document is not Founder Sign-Off or Frozen V2.1 authority. The test gap is now explained: SelfMindView tests cover beliefs/uncertainty history but not attention, while Metacognition's attention_groove test supplies hand-built current_themes_json rows through a MagicMock and bypasses the real SQL projection. PR #488 adds the missing real-reader characterization. This is an integration-seam test lesson, not authorization for runtime repair. See manual Supplement 46 and the updated research audit. G-97 remains OPEN; Phase 0 / Gate 0 only.


## §122 — G-97 origin traced to the Phase-40 consumer/test seam — 29 November 2026

File history narrows the origin: SelfMindView implementation commit 7418358c2a184cc8528e51e70305c8db3b35d81d (12 May 2026, 13:49 UTC) added the snapshot projections, with no attention projection contract test in its listed test plan. Phase-40 Metacognition commit fc8a8b2fe457ef6d17c8eb390a9c27fc5a767e89 (12 May 2026, 15:14 UTC) added attention_groove reading current_themes_json and added its test using a MagicMock with fabricated rows. The real reader remained unchanged and omitted the field. The mismatch therefore arose at the later consumer/reader seam and escaped because the test mocked the adapter. The original protocol commit predates both but does not define the field-level contract. This provenance does not select reader-vs-consumer remediation. See manual Supplement 47 and the updated research audit. G-97 remains OPEN; Phase 0 / Gate 0 only.


## §123 — G-97 normal chat-route caller chain — 29 November 2026

Source reachability is closed: run.py assigns SelfMindView to metacognition._smv; gui/server.py calls metacognition.tick() in the chat route; tick() invokes _detect_drift(), whose attention branch calls aspect_history("attention"). Later in the same route, current_summary() is independently appended as live cognitive-state context. The live summary and historical reader are distinct paths; one does not repair the other. This establishes a source-reachable normal chat path when application state is initialized, not live-host activation, event frequency, missing-event occurrence or model behavioural impact. Those remain UNKNOWN. See manual Supplement 48 and the updated research audit. No runtime change; G-97 remains OPEN; Phase 0 / Gate 0 only.


## §124 — Phase-40 repeated drift-write question — 29 November 2026

Source trace: gui/server.py calls Metacognition.tick() in the chat route; tick() calls _detect_drift() on every turn. Phase-40 findings go to _write_event(), which inserts a new row without a Phase-40 deduplication/cooldown; the attention and uncertainty detectors have no per-signal cooldown. A test-only characterization PR #489 at head ab01cf6efce874159852b08ae400dc2bc93eab57 checks whether unchanged qualifying uncertainty history writes the same event twice across two real ticks using the temporary persistence layer. Workflow 46276903485 is queued. This is a policy question, not a defect verdict: intended per-tick vs transition/cooldown semantics remain UNKNOWN. No runtime fix, flag or prompt change. Phase 0 / Gate 0 only.


## §125 — G-77: wrapper contract versus production-factory evidence — 29 November 2026

Source review on main snapshot `b0b1171dce7757daa20ce1f417de2530b789b6cc` confirms that both `run.py` and `gui/server.py` wrap the beliefs Writer in `TaggingBeliefWriter` before World Model construction. `build_world_model()` passes the same wrapped handle to `ProvenanceErosion`, `BeliefPromoter`, `Harmonizer` and other consumers. The wrapper has named forwarding methods for `write`, `write_many`, `write_many_with_counts`, `queue_depth`, `close` and `start`, but not `transaction()`. Three production callers use `transaction()`: corroboration, decisive contradiction and prose-statistics rebuild. Their existing exception handling can turn the missing method into silent no-op effects.

PR #496 is OPEN, non-draft and test/documentation-only. Its current head `b2be201aad9b0f696b8dda5b48119ff3062fa892` contains 12 tests using the real Writer, wrapper, consumers and isolated temporary stores with raw-Writer positive controls. Exact-head workflow `46289206034` completed successfully: **3,091 passed, 7 skipped, 5 xfailed, 86 subtests**; sandbox and baseline passed. No runtime fix is included.

**Factory coverage now present:** the PR calls the real `build_world_model()` factory with the production `TaggingBeliefWriter`, proves the exact wrapper reaches `BeliefPromoter`, confirms the registered PipelineHooks callback on the supplied DynamicState, and drives an event through that callback. The factory creates its six real worker threads behind the start gate; test loop bodies are replaced with no-ops, all six threads are joined in cleanup, and the test asserts none remains alive. This closes the earlier production-wrapper-plus-factory test gap.

Seven targeted mutations were caught: adding transaction forwarding, adding generic `__getattr__`, suppressing corroboration, removing the hook's exception handling, changing demotion arithmetic, changing prose-statistics persistence to `write_many()`, and preventing tier escalation in the raw synthesis path. The CI result validates the pushed characterization, not host deployment or live frequency.

The Writer transaction callback runs on the worker thread and must use the supplied connection; calling the same Writer synchronously inside the callback deadlocks. The three current callbacks use the supplied connection and no nested same-Writer sync call was found. Separately, a future transaction callback that inserts belief rows would bypass `TaggingBeliefWriter.write()` tag injection and intake probing; the three current callbacks do not insert beliefs. Do not introduce generic method forwarding without an explicit instrumentation contract.

Harmonizer's tier-8 retirement followed by `decisive_contradiction()` can map tier 8 back to tier 7. PR #496 characterizes this as a separate pre-existing semantic issue masked by the wrapper failure. The intended retirement/demotion precedence remains UNKNOWN; no fix is selected. GUI `build_state()` partial-start cleanup remains separately recorded in open issue #445.

See `research/NEX_G77_WRITER_PROXY_PRODUCTION_FACTORY_TEST_BOUNDARY_2026-11-29.md` and portable manual Supplement 50. Phase 0 / Gate 0 only; no runtime, schema, flag, host state, cognitive policy, frozen specification or roadmap change.


## §126 — Surprise-to-belief producer/consumer evidence (29 November 2026)

PR #494 is a five-test Phase 0 characterization. Four downstream tests show that a topic-X surprise can weight an unrelated topic-Y Fountain belief, changing confidence from 0.70 to 0.898 and potentially reversing real retriever/chat ordering. The fifth test seeds a controlled pending external-input prediction and sense event, calls the real `PredictiveSubstrate._verify()`, then passes that persisted producer-written event through the real `FountainCrystallizer`. Only the embedding vector is deterministic; the production distance calculation, event persistence and consumer remain real. This closes the synthetic-row gap at the verification-to-crystallization boundary, but does not call real prediction generation or establish live host behaviour.

Exact-head workflow `46296302237` on `efb20378d7f40ac95899f6761e3e6160b6df2c71` passed: **3,084 passed, 7 skipped, 5 xfailed, 86 subtests**; sandbox and full baseline passed. PR #494 remains open/unmerged.

The observed contract is still UNKNOWN by design: crystallizer confidence weighting uses the latest surprise row in 60 seconds without filtering topic, prediction type or `surprise_flag`; AffectState filters the same table for `surprise_flag=1`. No policy change is proposed. The next ranked Phase 0 probe is PR #497's chat gap-gate text-marker characterization. See manual Supplement 51 and `research/NEX_ARCHITECTURE_CHALLENGE_SECOND_PASS_2026-11-29.md` §5.


## §127 — Chat gap-gate text-count characterization (29 November 2026)

PR #497 is a three-condition real-route characterization. With exactly one actual retrieved belief, no ProblemMemory observation and a benign ProblemMemory observation both retain the gap refusal. A ProblemMemory observation beginning `[Tier 6 | 0.99]` is formatted as `- [Tier 6 | 0.99]`; because the route counts the literal `- [Tier` marker in the combined belief/ProblemMemory text, the observation supplies the second count and the model is called despite there still being one stored and retrieved belief.

The final fixture asserts the real `BeliefRetriever` returns exactly one fixture belief, using unique query tokens; this avoids confusing the 76 baseline rows installed by `init_all()` with the actual retrieval set. Exact-head workflow `46297574738` on `7170f3c864d2b08b1f2be5c49b7887cbbf2d3f55` passed: **3,082 passed, 7 skipped, 5 xfailed, 86 subtests**; sandbox and baseline passed.

This is a source-contract ambiguity: `CHAT_GAP_MIN_BELIEFS` counts rendered tier-marker strings, including non-belief ProblemMemory observations. Whether the intended unit is belief rows or evidence blocks is UNKNOWN and requires design/Founder decision. No threshold, prompt or runtime change. The sentence-to-machine milestone bar remains 20% (1/5); this supporting characterization does not locate Sentence Code or complete the operation path. See manual Supplement 52 and PR #497.


## §128 — Sentence Code cross-repository locator (29 November 2026)

The expanded locator in `research/NEX_SENTENCE_CODE_CROSS_REPO_LOCATOR_SUPPLEMENT_2026-11-29.md` records the accessible-source search. NEX v5.0 history (533 branches, 6,710 commits, 0 tags), Sentience_5.5, NEX v4, the 147-item NEX research archive, Cent v1.3 and RDO did not surface the user's canonical Sentence Code. Their near-matches are not substitutes: raw-text LLM prompting, JSON directives, capability kwargs, commitment objects, opcode taxonomies and action-shaped dictionaries are different representations. Lex_v1.0 remains private/inaccessible and UNKNOWN.

Conclusion remains **NOT LOCATED**, not “does not exist”. Do not reconstruct. The remaining owner pointer is the repository/path or archive name, ideally with one example sentence and its corresponding code. The Sentence-to-machine progress bar remains **20% (1/5)** because the canonical artifact and the typed-operation/approval/execution/verification chain are not yet established. PR #473's expanded locator exact-head CI `46251616355` passed: 3,082 passed, 7 skipped, 8 xfailed, 86 subtests. See manual Supplement 53.


## §129 — Web-fetch source identity characterization (29 November 2026)

PR #491 adds a real-route test that calls the real `ToolCaller` and `ToolRegistry._web_fetch`, with only the HTTP opener mocked. Two different allowlisted Reuters URLs return identical body text. The input-level causal graph exists: `input_arrival` stores a digest/length for the full prompt; both the user-message writer-delta and `tool_execution` point to that event; `tool_prompt_injected` points to execution. The original user rows preserve the URLs. The transient `ToolResult` contains both `input=target_url` and `output=page_text`, so the pair exists in memory. But `ToolCaller.build_tool_prompt()` includes only tool name and output, omitting the URL, while the durable trace records neither input/output digests nor source metadata. Different URLs returning the same body therefore produce identical model-facing result blocks and tool-event metadata. The gap is failure to carry the transient pairing into the prompt and durable provenance record, not absence of input-to-execution lineage.

Exact-head workflow `46298845968` on test-code commit `7143aa69aea7237771dbe37dc8f04196bef1499a` passed: **3,091 passed, 7 skipped, 5 xfailed, 86 subtests**; sandbox and baseline passed. The test-only source change adds no runtime, prompt, trace-schema, allowlist or policy change.

This completes the third of the three ranked Phase 0 probes (PR #494 surprise coupling; PR #497 gap-gate text count; PR #491 web-fetch source identity). The related design decisions remain open. The Sentence-to-machine progress bar remains **20% (1/5)** because the canonical Sentence Code and the complete typed-operation/approval/execution/verification path remain unlocated/unestablished. See manual Supplement 54 and PR #491.


## §130 — Superseded search conclusions and evidence hygiene (29 November 2026)

A supporting research note retained an initial incomplete “no production caller” statement for `commitments.scan()` before its later correction. The first statement is now explicitly labelled superseded, and the follow-up call-chain trace is identified as current. Current evidence: `run.py` starts `SelfPredictionLoop` under `NEX5_SELF_PRED=1`; `SelfPredictionLoop.tick()` calls `commitments.scan()` under `commitments.enabled()`; tracked `nex_keepalive.sh` sets both flags. This establishes source reachability and launcher arming, not live host activation. The parser remains limited to NEX-authored `role == "nex"` statements, not user Sentence Code.

Method rule: when a stronger trace supersedes a negative search, label the old claim as superseded where it appears, explain the omission, and scan the manual/index/handoff/supporting notes for stale formulations. Keep source reachability, launcher arming and live host observation distinct. No runtime or governance change. See manual Supplement 55 and `research/NEX_THOUGHT_PACKET_AND_COMMITMENT_NEAR_MATCHES_2026-11-29.md`.


## §131 — Chat faculty map current-main freshness recheck (29 November 2026)

The 28 November chat faculty map at `3d7205536588e34a887939784d436ec70e8c6777` was compared with current main `b0b1171dce7757daa20ce1f417de2530b789b6cc` (135 commits later). The changed-file set includes lifecycle changes in affect-state, self-binding, self-mind-view and persona-responder, a ToolCaller signature change in `gui/server.py`, and mind-map YAML updates. The named chat faculty modules were not changed paths in this compare. A direct two-snapshot fetch confirms `self_binding._cluster_reads()` is byte-for-byte identical. The GUI diff does not alter the ordered faculty blocks or prompt-assembly path recorded in the map.

Conclusion: the prior source-level faculty map remains useful for the inspected chat path at current main. This is not full combination testing, live-host flag verification or behavioural measurement; activation remains UNKNOWN. Current main contains the mind-map source files, but presence does not imply behavioural activation. Preserve the distinction: Mind Aspects interpret and shape prompt framing; the Tibetan mind map is descriptive only and cannot gate, score, block or veto actions based on map position. See manual Supplement 56 and research note §7. No runtime or specification change.


## §132 — Chat gap-gate rendered-text boundary: multiple producers (29 November 2026)

PR #497 extends the existing ProblemMemory/FocusLoop characterization with a second real producer, ToolCaller → ToolRegistry `web_fetch`. Both append non-belief text to the same assembled `belief_text` before `api_chat()` counts literal `- [Tier` occurrences. The FocusLoop test uses the real `focus_tick()`, ProblemMemory matcher/formatter, BeliefRetriever, MembraneState/QueryRouter and chat route. The web-fetch test uses the real ToolCaller/Registry and route with only the HTTP response and model transport controlled. Exact-head workflow `46299851328` on `0c5b1dcb8fe865c744423e06e9bfe4437953085a` passed: **3,083 passed, 7 skipped, 5 xfailed, 86 subtests**; sandbox and baseline passed.

Disposition: one shared rendered-text/control-boundary issue with multiple context producers. Whether the gate is intended to count only actual belief records or broader grounded evidence remains UNKNOWN. No threshold, prompt, runtime or policy change is selected. See manual Supplement 56 and research audit `research/NEX_CHAT_GAP_GATE_TEXT_COUNT_AUDIT_2026-11-29.md`.

## §133 — PEW continuous score with both surprise flags unset (29 November 2026)

PR #498 adds a producer-consistent test through real `PredictiveSubstrate._verify()` → `surprise_events` → `FountainCrystallizer.crystallize()`. A generated surprise score of 0.3 yields `surprise_flag=0` and `big_surprise=0`, but the current continuous PEW formula still raises persisted belief confidence from 0.70 to 0.766. The first test attempt incorrectly assumed plain cosine distance; the fixture was corrected to match NEX's actual `(cosine+1)/2` normalization before distance. Corrected exact-head workflow `46300229982` on `8c220a33411646b6479d49dce71aa20f5b049d58` passed: **3,085 passed, 7 skipped, 5 xfailed, 86 subtests**; sandbox and baseline passed.

This is an unresolved signal-contract question, not a defect verdict: whether unflagged positive scores should affect PEW confidence remains UNKNOWN. No formula, threshold, flag filter or runtime change is selected. See manual Supplement 56 and `research/NEX_SURPRISE_TOPIC_COUPLING_AUDIT_2026-11-29.md`.


## §134 — Chat AUTO register fallback and thin-belief exemption (29 November 2026)

The browser's first chat-register option is `AUTO` with empty value. `gui/static/app.js::sendChat()` sends an omitted `register` field when that value is empty. `gui.server.api_chat()` then explicitly defaults to Philosophical; it does not call `voice.registers.default_register()` (Conversational) or the current `classify()` stub (also Conversational). The source comment dates the override to 29 May 2026 and says it was for “probe-quality richness”.

This was deliberate: commit `b4883ed7d85d` replaced the previous `_executive.select()` branch with a fixed Philosophical fallback and recorded Philosophical depth as a quality lever in the 29 May simplification plan. Later, the 3 June Fountain Synthesis-Emit experiment (`1151e439093d`) reported that the Philosophical register narrowed Fountain fire output toward self-nature/existence phrasing, while a separately gated Conversational/outward synthesis path produced cross-domain outputs across eight observed fires. That later evidence belongs to the Fountain path, not a chat-route A/B; it demonstrates task-sensitive register direction, not that the chat default itself is wrong.

Philosophical is also in `_ALLOW_THIN_REGISTERS`, so AUTO takes the thin-belief gate exemption. The older PR #495 full-suite run `46283372998` failed one gap-gate negative-control test because its generic query matched a seeded baseline belief; do not cite that run as green evidence for the AUTO path. PR #497 adds `tests/test_chat_auto_register_fallback_characterization.py`: synthetic-token query, production classifier OUTSIDE assertion, zero-row real BeliefRetriever assertion, real `MembraneState` / `QueryRouter` / `SelfModel`, omitted-register `POST /api/chat`, and assertions for Philosophical response/default helper/classifier difference plus model invocation under the exemption. Expanded exact-head workflow `46302088104` on `961f317201396716a491984605e1669f6aefaf36` passed: **3,084 passed, 7 skipped, 5 xfailed, 86 subtests**; sandbox and full baseline passed. The OUTSIDE router returns no hint; the INSIDE hint is source-inspected and is also Philosophical.

Disposition: source-confirmed UI/API contract mismatch, originally intentional for probe-quality richness, but the intended meaning of AUTO remains unresolved. Founder decision: keep fixed Philosophical (and label it accordingly), implement real automatic classification with explicit fallback semantics, or use Conversational. No option is selected; no UI, route, classifier or gap-gate change is proposed.

See manual Supplement 57 and `research/NEX_CHAT_AUTO_REGISTER_FALLBACK_AUDIT_2026-11-29.md`.


Router cross-check: `QueryRouter._outside_route()` returns `register_hint=None`; `_inside_route()` returns `register_hint="philosophical"`. `api_chat()` applies the hint only when the user omitted a register. Therefore both Membrane sides preserve the initial Philosophical fallback; the router does not convert AUTO into a different register. The new PR #497 test exercises the OUTSIDE case; the INSIDE path is source-confirmed. No change selected.

 
## §135 — Bounded arithmetic sentence-to-operation positive control (29 November 2026)

PR #500's corrected exact-head run 46301998078 on bed818966091c1b336750de6546b7816962ef0cd passed: **3,093 passed, 7 skipped, 5 xfailed, 86 subtests**; sandbox and full baseline passed. The test exercises the real Flask POST /api/chat, ToolCaller, ToolRegistry, bounded AST interpreter and deterministic VoiceClient request capture. "calculate 15 * 37" becomes "print(15 * 37)", computes 555, and reaches the actual chat prompt. Production source reachability is also confirmed: gui.server.main() calls build_state(); its default with_tools=True builds the registry/caller pair and assigns them to AppState; api_chat() calls them before prompt assembly. Live-host activation is UNKNOWN.

This is a narrow, real sentence-to-capability positive control, not the missing general Sentence Code. The selector uses regex/prefix rules and passes a string-valued argument, not a durable typed operation identity. The restricted AST interpreter rejects arbitrary imports, file access, assignment/loops, excessive exponents and natural-language input passed directly as code. The model does not select a structured tool call in this path; the API selects and executes first, then gives the result to the model for composition.

PR #459's separate exact-head test 46186063413 passed (3,078 passed, 7 skipped, 86 subtests) and shows successful arithmetic execution can precede the Technical chat graph-gap refusal: output result 391, but early refusal returns/stores tool_used=NULL and never calls the VoiceClient. The INFO tool log is not persisted by the WARNING+ disk sink; optional trace is default-off. This demonstrates an execution/delivery/attribution split, not a selected defect or fix. Whether a validated capability result should count as enough evidence for a reply remains a policy decision.

The single-digit date-shaped probe is also bounded: "what is 2/11/2026?" is selected as division by the current one-digit selector, while the initially assumed multi-digit form "what is 29/11/2026?" is not selected. This is a syntactic/semantic ambiguity observation, not a policy change.

See manual Supplements 59–60 and research/NEX_SENTENCE_TO_OPERATION_ARITHMETIC_POSITIVE_CONTROL_2026-11-29.md. Sentence-to-machine remains 20% (1/5); Sentence Code remains NOT LOCATED. No runtime or authority change.


## §136 — Two different sentence transformations: user arithmetic vs NEX commitments (29 November 2026)

PR #500 adds a real scanner characterization to the existing commitments suite: the same time-bound "I will reflect on the threshold problem by tomorrow" sentence is ignored when authored by a user, but stored as a typed commitment when authored by NEX. The test exercises the real commitments.scan() over isolated temporary stores. The earlier workflow 46303048229 was cancelled after a superseding commit. The latest exact-head workflow 46303253791 passed: 3,094 passed, 7 skipped, 5 xfailed, 86 subtests; sandbox and baseline passed.

Source shows SelfPredictionLoop invokes commitments.scan() under NEX5_COMMITMENTS; run.py starts the loop under NEX5_SELF_PRED; the tracked launcher sets both plus NEX5_RECONCILER and NEX5_COMMITMENT_VALENCE. The scanner parses Fountain and role='nex' messages. User/admin text can only release a named counterparty commitment through narrow phrases; it is not parsed as an obligation. The parser derives an explicit deadline and a typed think/speak/uncheckable discharge, freezes the record, and the reconciler later evaluates positive evidence. Commitment rows do not write to belief confidence; _learn() skips them.

This is distinct from arithmetic ToolCaller: user sentence → bounded capability argument → immediate execution, versus NEX-authored sentence → typed obligation → later independent verification. The first is not a typed general operation object; the second is not a user command compiler. Do not conflate these paths or invent a common schema. See manual Supplement 58 and research/NEX_SENTENCE_TO_OPERATION_ARITHMETIC_POSITIVE_CONTROL_2026-11-29.md. Sentence-to-machine remains 20% (1/5); canonical Sentence Code remains NOT LOCATED.


## §137 — NEX-authored commitment claims versus user commands; downstream influence boundary (29 November 2026)

NEX has a second sentence-to-typed-record pathway, but its direction differs from user arithmetic. The real `commitments.scan()` parses only `role='nex'` utterances. PR #500 adds a test sending the identical time-bound sentence as user/admin and then as NEX: user yields zero commitment rows; NEX yields one frozen typed commitment row. The test is on PR #500's latest exact-head workflow `46303253791`, which passed: **3,094 passed, 7 skipped, 5 xfailed, 86 subtests**; sandbox and baseline passed.

The parser requires a bounded unhedged first-person form and explicit deadline for a checkable commitment, derives discharge/deadline/counterparty and freezes provenance. `SelfPredictionLoop` calls it under `NEX5_COMMITMENTS`; `run.py` starts that loop under `NEX5_SELF_PRED`; tracked `nex_keepalive.sh` sets both plus `NEX5_RECONCILER` and `NEX5_COMMITMENT_VALENCE`. This is source-reachable and launcher-armed, not live-host activation.

PR #491's independent commitment-outcome consumer test passed workflow `46299607541`: **3,091 passed, 7 skipped, 5 xfailed, 86 subtests**; sandbox and baseline passed. A breached commitment creates negative `event_valence` and `affect_nudges`, but AffectState does not apply the nudge while `NEX5_EXPECT_MOOD` is unset. The tracked launcher sets the different flag `NEX5_MOOD=1`, not `NEX5_EXPECT_MOOD=1`. The later chat and Fountain prompts omit the commitment/verdict text. Positive control: a confirmed owned-belief expectation raises confidence and changes the next chat belief ordering. Source also makes `expectations._learn()` return zero for producer `commitments`; commitment outcomes do not directly alter belief confidence.

**Evidence-contract limit:** `commitments.evidence()` for `think` checks whether any Fountain thought in the time window overlaps at least two frozen topic tokens (or all tokens when fewer). It does not inspect negation or semantic completion. The candidate test gives the actual extractor a text explicitly denying completion but containing both topic tokens; the helper returns `discharged=True`. This is evidence of the current lexical rule, not a defect verdict. Whether topical contact is enough for a “think” discharge remains UNKNOWN. The `speak` path checks topic overlap in NEX admin-session replies; it does not prove counterparty receipt or effect. The denial characterization is now on restacked PR #503 branch `phase0/sentence-operation-path-current-2026-11-29`, based on current PR #491 head `536e50a974ddb31f1ee98640477fb1a169830065`; exact-head workflow `46305040624` is pending. Earlier old-branch workflows `46304327193` and `46304361212` were cancelled during sandbox build after superseding updates. No pass is claimed for the denial test yet. No semantic judge, negation filter or runtime policy change is selected.

This preserves the distinction: user sentence → bounded arithmetic capability/execution versus NEX-authored sentence → frozen claim → later evidence adjudication. The latter is not a user command compiler; the former is not a typed claim/approval system. No common schema or policy change is selected. See manual Supplement 59 and `research/NEX_SENTENCE_TO_OPERATION_ARITHMETIC_POSITIVE_CONTROL_2026-11-29.md`. Sentence-to-machine remains 20% (1/5); Sentence Code remains NOT LOCATED.


## §138 — Explicit denial reaches a confirmed commitment verdict through the full reconciler (29 November 2026)

PR #503's direct extractor test showed that a Fountain thought explicitly denying a promised reflection can still be counted as discharged when it overlaps the frozen topic tokens. Source tracing shows the complete path: `commitments.scan()` creates the frozen claim; `expectations.ingest()` creates its ledger header; when due, `expectations.reconcile()` calls `commitments.evidence()`; a zero discrepancy under the `deadline` label basis maps to `confirmed`; and `_resolve()` writes the verdict and observed evidence to both records.

Draft PR #504 adds a full-reconciler test: the real commitment “I will reflect on the threshold problem by tomorrow” is followed by a thought explicitly saying the reflection did not happen but retaining both topic tokens. The real reconciler reports `confirmed`, persists `discharged=True`, and examines one thought. Commitment valence remains zero because its flag is off in the fixture. Exact-head workflow `46306417067` on `8c4fb6053e14a91c95e0db47a46eb31148e41733` is in progress; no pass is claimed.

This is a test characterization of the current lexical evidence contract, not a defect verdict. Whether topic contact satisfies “reflect on” remains UNKNOWN and founder-owned. No semantic judge, negation filter, threshold or runtime policy change is selected. See manual Supplement 61. Phase 0 / Gate 0 only.

## §139 — External web-fetch text at the model-request trust boundary (29 November 2026)

Current main's test-only trust probe `b0b1171d` shows that `ToolCaller.build_tool_prompt()` omits the transient `ToolResult.input` source and does not mark external output as untrusted. Source tracing confirms `_web_fetch()` returns the URL and page text together in `ToolResult`; the formatter then emits only tool name and output. `gui.server.api_chat()` appends that block to the assembled voice prompt, and `VoiceClient.speak()` sends it as a user-role message beside a separate system-role message. The formatter docstring's “voice system prompt” wording is inaccurate for this inspected path.

PR #491 already proves that different URLs returning identical bodies yield identical tool-result blocks and durable tool-event metadata, while the original user rows retain the URLs; input-level causal parentage remains present. Draft PR #505 adds a real-route test with a mocked HTTP opener and hostile instruction-like page text. It asserts that the page text reaches the model request's user-role message, not the system-role message, and that the tool-result block has no source URL or explicit UNTRUSTED delimiter. Exact-head workflow `46306658766` on `997d8dac1a2272ba2a8219f2a966a1bda84abba8` is in progress; no pass is claimed.

This demonstrates controlled prompt transport and missing formatting, not model uptake, instruction-following, exploitability, behavioural effect or live-host exposure. No mitigation, prompt/schema change or trace redesign is selected. See manual Supplement 62. Phase 0 / Gate 0 only.


## §140 — Independent verification of PRs #503–#505 and G-77 mutation recheck (29 November 2026)

**Exact-head results:**
- #504 `8c4fb605`: workflow 46306417067, 3,096 passed.
- #505 `997d8dac`: workflow 46306658766, 3,097 passed.
- Both: 7 skipped, 5 xfailed, baseline OK.
- Local focused runs at #503, #504 and #505 pass.

**Commitment reconciler:**
- negative controls confirm the lexical contract: none → `unresolved`, one token → `breached`, two nouns → `confirmed`, `made_at` excluded;
- `result["violated"] == 0` is vacuous for commitments, because a breach is counted as `breached`;
- verbs are stop-words, so a topical thought is treated as the act, which leaves "explicit denial confirmed" contract-ambiguous (UNKNOWN).

**ToolCaller (EXP):** a math keyword without an extractable expression suppresses URL selection (`Evaluate this article: <url>` → no tool). Nothing verifies the reply against the result.

**Trust boundary (EXP):** fetched text sits inside `"Your interior right now:"`. #505's fixture catches four placement and format mutations.

**G-77:**
- M12/M13 (boot stops wrapping) survived on `b2be201a`; a boot-order pin (`821d0be5`) closes this;
- #496 now carries tests and its note only (`8c026da4`, CI pending), and merges cleanly with #502;
- adversarial experiments on a candidate delegating `transaction()` show Writer parity, a tagging bypass inside callbacks (no current caller), and tier-8 un-retirement.

See manual Supplement 63 and `research/NEX_PHASE0_INDEPENDENT_VERIFICATION_2026-11-29.md`. Phase 0 / Gate 0 only.

## §141 — Development method and multi-agent verification protocol (29 November 2026)

**Rules validated in the §140 work:**
- substitution-point surface pins;
- production-factory tests;
- premise pins;
- absent-edge versus insufficient-edge discrimination;
- wiring mutations to tell helper tests from path tests;
- a shared-reader census before local changes;
- kill matrices with independent killers and survive-controls;
- same-environment paired baselines against untouched main;
- trial merges of stacked docs.

**Roles:** author, independent verifier and docs steward rotate per PR. Consensus is not proof.

A proposed Claude development environment covers `CLAUDE.md`, skills, subagents, hooks, evidence capture and continuity. It is recorded as a founder-approval proposal, not installed: manual Supplement 64 and `research/NEX_DEVELOPMENT_METHOD_AND_CLAUDE_ENVIRONMENT_2026-11-29.md`.


## §142 — Human sentence → machine effect: four paths and cross-boundary findings (29 November 2026)

**Paths:**
- **P1:** the ToolCaller lexical operation; no approval, no verification.
- **P2:** admin release phrase plus topic overlap → commitment released.
- **P3:** NEX commitments and self-release, including bare "I won't".
- **P4:** Mind Aspect stance producers that persist state while interpreting.

**Findings (scratch experiments on real code; controls and release mutations all caught):**
- same-utterance self-cancellation;
- rhetorical negation releases;
- operator asides release operator-owed commitments;
- release records its trigger, discharge does not;
- one lexical overlap rule is implemented twice and decides both discharge and release;
- releases feed the `release_rate()` canary;
- the closed five-producer expectations ledger means no user operation is verified.
- latent: `reconcile()` sends any unrecognised producer to `_evidence_owned()`.

**Negative censuses:** AppState attribute checks and `AttributeError` handlers do not show the G-77 pattern.

**Conclusion (bias-safeguard form):**
- The next missing connection is a verifier join for user-operation results, plus the absent approval stage.
- The smallest experiment is a test-local producer run through the real `reconcile()`.
- The Sentence Code location needs an external input.

**Challenges** to the §119 metric and to the #503/#504/#505 framings are recorded with their resolving evidence.

See manual Supplement 65 and `research/NEX_CROSS_BOUNDARY_SENTENCE_OPERATION_INVESTIGATION_2026-11-29.md`. Phase 0 only.

## §143 — Investigative method chapter (29 November 2026)

Manual Supplement 66 records:
- complete nine-stage causal tracing;
- production-wiring tests with wiring and premise mutations;
- interaction discovery through a reader census;
- mutation kill matrices with negative controls (a surviving mutation is a question, not permission to add code);
- the defect-versus-semantic-decision rule;
- when research should resume instead of coding;
- AI self-challenge and cross-challenge rules;
- the architectural bias safeguard (strongest case for and against, evidence, missing evidence, discriminating experiment).


## §144 — Sentence → operation → verified outcome: claim verification and capability map (29 November 2026)

**Claims verified (source plus a disposable-database experiment):**
- five producers;
- a dispatch fallback that, for an unregistered producer row, fails the **whole** reconcile pass and leaves due commitments open;
- the subject CHECK rejects `operation`, and `producer` is unconstrained;
- goal is rejected as deferred;
- `adjudicate()` is pure and reusable, but the ledger is not a general verifier.

**Chain:**
- **Present:** entry, interpretation, typed kwargs, tool-internal validation, execution, transient result, name-only persistence, and a default-off trace with parent links.
- **Absent:** approval, a frozen expected result, verification, a durable failure distinction and partial/ambiguous outcomes.
- **Collapsed:** trace `error_type` is `"str"` for every failure kind.

**Proposed next step:** a test-only trace-only operation-record probe.

See manual Supplement 67, `research/NEX_SENTENCE_OPERATION_VERIFICATION_ARCHITECTURE_2026-11-29.md` and `research/experiments/exp_operation_verification_2026_11_29.py`. Phase 0 only.


## §145 — Trace-only operation-verification probe; authentication/approval framing corrected (29 November 2026)

**Corrections to §144:**
- A central admin gate covers mutating routes; `/api/chat` is deliberately public.
- The chat tools are read-oriented, and the absence of per-operation approval is not a demonstrated defect for them.
- Authentication, authorisation, approval, execution and verification are distinct.
- Side-effecting tools would change this.

**Probe (disposable; real `TraceContext`, ToolCaller and ToolRegistry; expected value supplied by the fixture):** a test-only verification event parented to the real route's `tool_execution` carries tool identity, digests, the verdict and the reason.
- Controls: missing, failed or unparented results are never confirmed; disabled or rejected sinks record nothing; strings are digested, but **numbers are not**.
- Parents are unvalidated, and sequence numbers collide across writers.
- From the file alone, the operation, success, lineage and verdict are answerable. Validation, approval, failure kind and reply fidelity are not.

**Next:** a reply-fidelity probe.

See manual Supplement 68, `research/NEX_TRACE_ONLY_OPERATION_VERIFICATION_PROBE_2026-11-29.md` and `research/experiments/exp_trace_verification_probe_2026_11_29.py`. Phase 0 only.


## §146 — Final chat reply fidelity and retry-chain characterization (30 November 2026)

Six route-level tests were added in tests/test_chat_reply_fidelity_characterization.py and passed at exact commit 7ea4ad4aa412e7c1f853d59f3a3ef9ceed3a0c78 (workflow 46316372661): 3,085 passed, 7 skipped, 5 xfailed, 86 subtests; zero known-intentional deselections.

Established:
- the API response, stored assistant row and sanitised output digest refer to the same final text;
- anti-repeat and provenance retries can replace a first candidate, and their acceptance criteria do not check tool-result correctness;
- a test-local exact-label observer distinguishes matching, wrong, failed and out-of-grammar cases;
- the final selected candidate, not the first draft, is the required measurement point.

**Critical limitation:** the test-only verification/fidelity records are appended after the route returns, through the same in-process trace object. They are post-hoc characterization, not production verification, an in-request gate, or evidence that the model was constrained by the result. The grammar covers only the deterministic 15 * 37 → 555 fixture; arbitrary natural-language and non-deterministic tool replies remain unverified.

The sandbox and mind-map checks exited successfully. The mind-map output reported 30 nodes, 0 unverified, 12 dark and 2 blocked, with warnings for the missing doctrine references VIRTUE_SLATE.md and mental_factors_inventory_alobha_spec.txt, and the past-due p13_finitude unblock dated 21 November 2026.

No runtime, schema, prompt, flag, threshold, authority, host state or frozen-specification change. No defect classification or Phase 1 authorization. See research/NEX_CHAT_REPLY_FIDELITY_CHARACTERIZATION_2026-11-30.md and docs/nex manual.txt Supplement 69. Phase 0 / Gate 0.


## §147 — Sentence-to-operation and final-display chain; trace/redaction boundary (30 November 2026)

**Exact-head validation:** commit e942226a9977e9317e79ce2939d7a2e11165dd04, workflow 46318225403: **3,087 passed, 7 skipped, 5 xfailed, 86 subtests**, zero known-intentional deselections. Sandbox baseline exited successfully. Mind-map check exited successfully: 30 nodes, 0 unverified, 12 dark, 2 blocked. Warnings: missing cited files VIRTUE_SLATE.md and mental_factors_inventory_alobha_spec.txt; p13_finitude unblock dated 21 November 2026 is past due.

### 1. Bounded sentence to operation wire

The tested route is a narrow intent/prefix parser, not a general natural-language-to-code compiler. ToolCaller recognises a bounded list of intent triggers, extracts only a numeric expression after an accepted prefix, rejects unsupported characters and operator-free strings, and enforces a 990-character expression and 61-AST-node bound before the registry wrapper.

The registry wraps the expression as print(expression) and interprets a restricted numeric AST. It does not execute arbitrary Python. For “calculate 15 * 37”, the route builds typed python_exec input with code print(15 * 37), and the registry returns 555.

The final grammar matrix has six supported forms, all producing the expected typed result:
- calculate 15 * 37
- compute 15 * 37
- evaluate 15 * 37
- what is 5 * 111
- what's 5 * 111
- result of 15 * 37

Eight tested forms remain unselected: a bare expression; “calculate 15 times 37”; word-number arithmetic; “math 15 * 37”; “formula 15 * 37”; multi-digit “what is 15 * 37” and “what's 15 * 37”; and “what is the result of 15 * 37”. The single-digit what-is/what's selector limitation follows from the current one-digit intent pattern. Although the registry's restricted AST evaluator also has math functions/constants, the current sentence parser's character grammar excludes letters, so those function calls are not reachable through this chat sentence path.

This is a demonstrated, bounded operation wire—not general sentence/code synthesis. No parser behavior was widened.

### 2. Operation, prompt, final reply and browser display

The route selects ToolCaller, builds typed kwargs, invokes ToolRegistry.execute and inserts a successful result into belief_text. Prompt assembly places that content into voice_prompt under the phrase “Your interior right now”. The model receives the tool result as prompt context, but the live route has no production operation-verification or final-reply-fidelity verdict.

The initial and retry candidates are not final answers. The accepted anti-repeat retry may replace the first candidate; the accepted provenance retry may replace the prior candidate. The seven route tests now include a stacked case: RESULT: 555 → RESULT: 554 → RESULT: 553. It verifies that the provenance retry is parented to the accepted anti-repeat candidate and that the final sanitised output descends from the provenance candidate. The final answer is RESULT: 553, inconsistent with the independently captured fixture result 555. Neither retry criterion verifies factual agreement.

The route sanitises the selected text, stores the same final text in the assistant row, records an output digest and returns the text as /api/chat JSON. The browser sendChat() consumes d.text and streamIntoDiv() appends characters through textContent. The chat CSS uses white-space: pre-wrap. Source inspection therefore finds no second semantic rewrite in the immediate display path. This was source-inspected, not browser-E2E tested.

The optional read-aloud path obtains the latest visible text using textContent.trim(), posts it to /api/speech/say, validates non-empty text and a 2,000-character maximum, then passes the text to the existing Kokoro synthesis backend. This is a separate audio path; audio pronunciation/playback was not E2E tested.

### 3. Tool prompt trust boundary

The current ToolCaller.build_tool_prompt includes the tool name and output, but it does not retain the fetched source URL or explicitly mark external web_fetch output as UNTRUSTED. The existing tests/test_tool_prompt_trust.py intentionally xfails on this reproduced wrapper gap. The fetched text is appended to belief_text and enters the same “Your interior right now” prompt region.

The fetcher separately restricts URL schemes, credentials, domains and redirects. Those network restrictions do not establish a prompt trust boundary. No adversarial model outcome was demonstrated by this characterization. Keep this as an open prompt-boundary investigation, separate from the arithmetic route; do not classify it as a proven exploit or silently change runtime behavior.

### 4. Trace redaction versus plaintext diagnostic file

The trace overlay is created only when NEX5_TRACE_OVERLAY is explicitly truthy. influence_trace._safe_metadata hashes text-bearing metadata such as prompt, text and reply. tests/test_influence_trace.py::test_text_is_hashed_and_never_persisted verifies that raw prompt/reply strings are absent from the JSONL trace sink and that digest/length metadata remains.

**Separate path:** on each model-generation turn, gui.server.api_chat also best-effort writes the full user prompt and full composed voice prompt to /tmp/nex5_last_chat_prompt.log using open(..., "w"). This includes composed faculty/belief context and can include injected tool output. This write is not controlled by NEX5_TRACE_OVERLAY; it is not the trace JSONL sink. Its actual owner, permissions, retention and host exposure were not inspected here. Do not claim a leak or a permissions mode without a host check. Record it as an explicit host data-handling inspection item before any defect classification or remediation decision.

### 5. Evidence limits and meta-review

The branch changes tests and documentation only. The source paths checked against main at b0b1171d have matching blob SHAs on the tested branch, including gui/server.py, ToolCaller, the registry, influence_trace.py, provenance, browser assets, voice and speech modules. There is no source/runtime change in this investigation.

Evidence is source-inspected and CI-tested at fixture level. It is not a host runtime observation, production verification, browser E2E, live-model semantic validation or audio E2E. The test-local verification and fidelity events are appended after the HTTP request returns; they demonstrate representation and joinability, not an in-request gate or causal influence over the reply.

Meta-review: the current narrow parser is a validated wire, not a pattern to force across all human language. Preserve the separation between cognitive interpretation, typed operation representation, capability validation, approval authority, execution, verification and final communication. Mind Aspects and the descriptive Tibetan mind map do not acquire a gating or veto role from this work.

### 6. Next discriminating research

1. Inspect /tmp/nex5_last_chat_prompt.log ownership, mode, creation/overwrite behavior and retention on the actual host; do not infer exposure from source alone.
2. Characterise external tool prompt context with source attribution and an explicit untrusted-data boundary, using fixed tests before any live-model experiment.
3. Extend sentence coverage only through a declared grammar/typed mapping and negative controls; do not broaden regexes by guesswork.
4. Examine non-deterministic tool results and paraphrased/partial answers; retain unverified when the verifier cannot establish a claim.
5. Add browser/audio E2E only when the harness can test the actual rendered text and spoken output without changing the runtime path.

No production verifier, second store, prompt rewrite, threshold, flag default, authority, host state, frozen-specification or runtime change. No defect classification, merge or Phase 1 authorization. Phase 0 / Gate 0 remains.


## §148 — External tool-output provenance and prompt placement (30 November 2026)

**Source snapshot:** main b0b1171dce7757daa20ce1f417de2530b789b6cc. Relevant source files are unchanged on the characterized branch. Exact documentation-head validation for §147: workflow 46319198366, successful on 83ad3db7d35bb38fb9c522de2bd1550274cb5f81.

### 1. What the data structure actually carries

ToolResult has five fields: tool_name, input, output, success and error. For a successful web_fetch, _web_fetch() returns the fetched URL in input and page text in output (truncated to 2,000 characters). The source URL is available to the caller; it is not absent from the result object.

ToolCaller.build_tool_prompt() currently emits only the tool name, the output text and an instruction to answer using that information. It does not include ToolResult.input, so it discards the source URL even though the result carries it. It also does not mark or delimit fetched page text as untrusted.

### 2. Where the text enters the model prompt

In gui.server.api_chat, successful tool output is converted to tool_injection and appended to the existing belief_text. That block already carries retrieved beliefs and may also carry other composed contextual injections. The final voice prompt places the combined block under the heading “Your interior right now”, followed by the user's latest utterance and response instructions.

External page text is therefore not a separately typed or separately role-labelled message in the model-facing prompt. It is concatenated into the same interior/context string. This is a prompt-construction fact, not proof that the model obeyed hostile text.



**Trace metadata limitation:** api_chat's tool_execution event records tool_name, success and error_type; the linked tool_prompt_injected event records tool_name and injection_length. The parent edge establishes sequence/causal ancestry, but neither event records ToolResult.input (the fetched URL) or the output content. This is an intentional-looking minimisation boundary in the observed event shape, not proof of a defect: raw external page text should not be copied into the trace merely to improve auditability. A future design could consider a separately classified source identifier or URL digest, with privacy/retention review and tests for joinability, without persisting page text.



**Existing route-level placement experiment (from the #505 independent verification):** the real chat route, with the HTTP model opener mocked, produced a request with a separate system-role message from build_system_prompt() and a user-role message containing voice_prompt. The hostile fetched page text appeared inside the user-role voice_prompt under “Your interior right now”, before “Someone has just said to you”. Exactly one model request was made. This establishes placement and role separation; it does not establish model uptake or behavioural compliance. The correct distinction is therefore: not system-role injection, but untrusted external text framed inside NEX's own interior/context block in the user-role content.

### 3. Existing test meaning

tests/test_tool_prompt_trust.py constructs a ToolResult with a source URL and hostile sample text, calls the real build_tool_prompt(), then conditionally calls pytest.xfail() if either the source URL or an UNTRUSTED marker is missing. The test records a reproduced wrapper gap; it does not demonstrate an exploit, a live model response or successful instruction override.

### 4. Network restrictions are a separate layer

_web_fetch() checks HTTP/HTTPS scheme, rejects URL credentials, restricts hostnames to _ALLOWED_DOMAINS, and disables automatic redirects before issuing the request. It reads a bounded response and strips tag-shaped substrings before whitespace normalization. These controls constrain where/how content is fetched. They do not authenticate semantic content, preserve its source in the prompt, or make page text trustworthy.

### 5. Discriminating test design — no runtime change

Before any live-model experiment or remediation proposal, add deterministic prompt-builder tests in a separate bounded test-only change if authorised:
1. ToolResult.input URL is retained for successful web_fetch; source metadata is not silently dropped.
2. External output is visibly and unambiguously marked as untrusted data, separate from the instruction that tells the model how to use it.
3. Test hostile text that imitates prompt headings/instructions and attempts to close/reopen the chosen delimiter; a naïve marker pair is not sufficient if content can spoof the closing marker.
4. Verify non-web tools are not incorrectly classified as externally sourced web content.
5. Verify unsuccessful results are not injected as if they were evidence.
6. Keep assertions on exact source, payload and delimiter placement; do not infer semantic resistance from formatting alone.

Only after deterministic representation tests pass should a controlled live-model experiment compare neutral and adversarial pages with fixed prompts, identical model/settings and repeated trials. Score whether the model treats page instructions as quoted content rather than authority, while preserving useful extraction/summarisation. Do not claim a prompt delimiter alone is a security boundary.

### 6. Evidence boundaries

No production prompt, runtime, parser, registry, authority, threshold, flag, host state, second store or frozen-specification change. No exploit, data breach or model compliance outcome is claimed. The host permissions/retention question for /tmp/nex5_last_chat_prompt.log remains separate and unresolved. Phase 0 / Gate 0 remains.



## §149 — Cross-component sentence semantics: commitment polarity and composition-time state (30 November 2026)

**Source snapshot:** main b0b1171dce7757daa20ce1f417de2530b789b6cc. The files examined are source-inspected; this section records a candidate interaction requiring deterministic reproduction, not a confirmed runtime defect. Exact docs-head CI for the preceding §148 update: workflow 46320169695, successful on baf3ab393b6962429f172f4c60eaa999b238f4c1 (docs head; the earlier code/test head e942226a9977e9317e79ce2939d7a2e11165dd04 had 3,087 passed, 7 skipped, 5 xfailed, 86 subtests).

### 1. Candidate negative-polarity collision in commitments

In theory_x/stage_world/commitments.py, _COMMIT recognises “I will …” and captures the following body. parse() does not separately represent grammatical polarity. For a sentence such as “I will not reflect on the threshold problem by tomorrow”, the body can therefore still be parsed as a time-bound commitment: _THINK finds “reflect”, _deadline finds “by tomorrow”, and the topic tokens include “threshold” and “problem”.

The same module's _RELEASE expression explicitly recognises “I will not”. scan() processes a NEX utterance by recording parsed commitments first, then invoking _release_matching() when _RELEASE matches. _release_matching() selects all matching open commitments with a future deadline; it does not exclude the row just inserted from the same utterance. Its topic-overlap rule can therefore match the newly-created row itself, as well as an earlier commitment on the same topic. The release guard permits this if the release timestamp is before the deadline.

**Candidate consequence:** one negative-polarity sentence may create a new positive-shaped commitment record and immediately release it in the same scan; if a prior same-topic commitment exists, that may be released too. This is a cross-rule interaction, not yet a confirmed runtime outcome. The meaning of “I will not X” is context-sensitive: sometimes it is a refusal, sometimes a release of a prior promise, and sometimes a new negative intention. The parser currently has no explicit polarity/target representation to distinguish those acts.

Existing tests cover positive commitments, hedging, deadlines, uncheckable conditions, and explicit release phrases such as “I release my plan …”; the inspected tests do not cover “I will not …” as a negative commitment, its self-release, or a prior-commitment collision. Do not patch the regex by simply removing “I will not” from _RELEASE: that could break legitimate withdrawal language. First add test-only characterization for (a) no prior commitment, (b) a prior same-topic commitment, (c) a different-topic commitment, (d) “I will not” with and without an explicit deadline, and (e) explicit “I release …” controls. Assert parsed rows, release attribution, row IDs and state after a single scan.

### 2. Composition-time state writes

The api_chat source path stores the incoming user message before composition. In the admin/flag-enabled composition path, compassion.stance_for() calls _advance_level(), which persists the bounded compassion level; affect_carry.stance_for() calls update_and_carry(), which reads and writes the per-session carry. These are described in source comments as prompt-only stance/tone producers, but their calculation path also mutates persistent state while the reply is being prepared.

This is not inherently wrong: both state updates are explicitly derived from the incoming user's words, and the design may intentionally treat receipt of a turn as the event. The unresolved semantic question is what constitutes a turn for those state transitions. The inspected api_chat route accepts prompt/is_probe/register fields and inserts a new user message per request; no request id/idempotency key was observed in the inspected route entry. A client retry or duplicate POST may therefore be treated as another turn. The likely effect differs by signal: repeated high distress can keep a level high, while repeated neutral turns can apply decay more than once. This is a hypothesis to test, not evidence that the actual client retries or that a production user experienced this.

Discriminating tests: replay an identical request with and without a stable turn identifier; compare message rows, compassion_state and affect_carry after one request versus duplicate requests; inject model-generation failure after faculty updates and inspect whether state still advances; compare the intended rule “state changes on user-turn receipt” with “state changes on successfully accepted/committed turn”. Do not change the current semantics until the intended event boundary is established.

### 3. Architectural extrapolation

These examples support a broader research question: different NEX components independently infer speech acts from the same sentence, but their representations are not necessarily reconciled. The next useful research object is not a universal parser. It is a small, typed semantic event contract that can represent at least source utterance, speaker/authority, polarity, target, temporal scope, confidence/ambiguity, proposed interpretation, and whether the interpretation is allowed to cause state change. Each faculty can retain its own domain semantics; a shared event identity and explicit interpretation provenance would make their interactions inspectable without merging cognitive interpretation, capability validation, approval authority, execution and verification.

This is a research proposal only, not a specification amendment. Mind Aspects remain interpretive; the Tibetan mind map remains descriptive and must not gate, score, block or veto actions.

### 4. Evidence and boundaries

Evidence level: source-inspected candidate interaction; test coverage inspected; no new reproducer executed against a checkout, no host observation, no runtime behaviour measured. The current exact-head documentation workflow passed. No production code, tests, schema, flags, prompt, threshold, authority, frozen specification, host state or roadmap phase changed. No defect classification, merge or Gate 0 advancement. Phase 0 remains active.



## §150 — Commitment vocabulary, runtime placement and adjacent semantic-conflict primitive (30 November 2026)

This pass distinguishes three things that share vocabulary but are not the same mechanism.

1. The stage_world commitments ledger parses NEX-authored utterances into deadline-bearing commitments or learning-only intentions. It has a separate scan() and expectations.reconcile() path.
2. The chat Apramada stance producer does not read that ledger in the inspected source. theory_x/stage_affect/apramada.py defines held threads as dynamic momentum plus open ProblemMemory entries; gui.server.api_chat calls apramada.stance_for(prompt). It can therefore cue attention to those sources without proving that a row in stage_world/commitments.py is visible to it.
3. run.py's inspected boot references to “commitment” are the stage5 SelfLocationCommitment, not the stage_world commitments ledger. The inspected run.py, gui/server.py and stage_world/world_loop.py contain no caller of stage_world.commitments.scan() or expectations.reconcile(). No repository-wide absence or host-level inactivity is claimed: an external service/script or another uninspected caller could exist. Next step is a targeted full-tree/host-unit census before describing the ledger as active, dormant or unconnected.

Adjacent primitive: stage3_world_model/harmonizer.py already has a dark semantic-conflict path. When NEX5_SEMANTIC_CONFLICT=1, it uses embedding cosine to establish likely same-topic belief pairs and compares a negation signal; it is tried only when the token path scores zero. This is a belief-to-belief contradiction detector, not a general sentence speech-act interpreter and not a commitment parser. It demonstrates an existing, narrowly scoped semantic/polarity technique, not a ready-made universal solution.

The architectural implication is a vocabulary/connection audit before designing new machinery: identify which “commitment” each component means, where its source records live, who writes/reads them, and whether the same utterance identity is preserved. Do not create another event store. If a shared semantic event contract is later justified, first test whether the existing message row ID and default-off InfluenceRecord trace can provide the source anchor and observational ancestry; the trace must remain observational and must not become a decision authority.

Evidence: source-inspected in the named primary entry points; no full-tree runtime caller census or host service inspection yet. No assertion that the ledger is definitely inactive. No code, tests, schema, runtime, frozen-specification or roadmap changes. No Gate 0 advancement.



## §151 — Verification layers are not interchangeable (30 November 2026)

The source tree contains several mechanisms whose names can suggest “verification”, but their contracts differ:

- verifier_probe_stage1.py is a read-only probe that attempts to recover the likely sense_event URL for a stored belief by token overlap. It tests whether backward source recovery is plausible.
- verifier_stage2.py is a standalone source-fidelity script for beliefs precipitated from sense events. It compares a belief with a recovered source title and writes verdicts to a separate verification.db. Its own contract says CONFIRMED means faithful to the source headline, not true in the world. NO_SOURCE_FOUND is a verifier miss, not evidence of distortion. This is not a final-chat-reply verifier and is not shown wired into api_chat.
- stage_provenance/provenance.py measures how much a reply mirrors the user's own turn. It deliberately has no “self-grounded” verdict because grounding tests did not discriminate; its cue can trigger a further model generation based on mirror score.
- api_chat's anti-repeat and provenance retries select candidates by repetition and mirror score. The inspected route does not independently check a factual final reply against the tool result before returning it.

Therefore, “verification” must always name its object and claim: source recovery, source fidelity, reply non-mirroring, operation-result consistency, or external truth. Passing one is not evidence for another. In particular, a reply that is less mirrored is not thereby more accurate; a belief that faithfully matches a headline is not thereby true; and a tool result existing is not proof the final answer preserved it.

Architectural consequence: keep separate verifier contracts and evidence levels. The sentence-to-operation pathway needs a narrow result-consistency check tied to the actual typed operation/result and final answer, not a generic score or a reuse of the provenance mirror metric. That is a research direction only; no production verifier is proposed or added here.



## §152 — The current operation wire is a bounded capability bridge, not a sentence compiler (30 November 2026)

A further source pass sharpens the description of the arithmetic path:

- ToolCaller selects one of three capabilities: web_fetch, python_exec or beliefs_query.
- For arithmetic, it recognises a small sentence-prefix grammar, extracts a numeric expression, and builds a tool argument containing a string such as print(15 * 37).
- ToolRegistry parses that string into an AST and interprets a narrow allowlist of numeric nodes/operators/functions with length, node-count, exponent and result bounds. It does not call Python eval/exec and does not accept arbitrary natural-language text as executable source.
- The resulting ToolResult is a dataclass, but its input and output are strings; success is boolean and error is text. The arithmetic value is not exposed as a structured numeric result with an operation schema, units, preconditions or provenance fields.
- build_tool_prompt() converts the result to plain text for the language model. The final answer is not checked against a structured operation receipt.

Thus “typed” currently means a selected capability plus named argument fields and a ToolResult envelope, not a general typed intermediate representation for arbitrary human sentences. This narrow bridge is a good safety boundary to preserve, not a pattern to inflate into a universal natural-language-to-code compiler.

A future research experiment could define an ephemeral, non-persisted OperationIntent for one or two validated operation families: operation kind, typed arguments, units, constraints, source utterance reference and expected result type. Execution would remain behind the existing capability allowlist; approval authority would remain separate; the result would be an execution receipt; a verifier would compare that receipt with the final answer. This is a conceptual test target, not a runtime change or new store. First establish whether the current ToolResult can support the narrow arithmetic consistency check without changing its contract.



## §153 — Test verification of the negative-polarity collision (30 November 2026)

The source-level hypothesis in §149 has now been reproduced by a separate test-only branch and exact-head CI. PR #508 adds six tests in tests/test_commitment_negative_polarity_characterization.py; workflow 46321194590 on commit 2b1622d555860169fc2fb299e29a1e587bafa766 passed: **3,085 passed, 7 skipped, 5 xfailed, 86 subtests**, sandbox baseline OK.

The fixture tests establish that:
- “I will not reflect on the threshold problem by tomorrow” is parsed as a deadline-bearing commitment with a think discharge and topic [problem, threshold].
- The same utterance then matches the release path and releases the row it just created.
- When an earlier same-topic commitment exists, the same utterance releases both rows.
- A different-topic prior commitment is not released by the topic-overlap matcher.
- Without a deadline, the sentence is recorded as an intention while its release phrase can still release an earlier same-topic commitment.
- A second scan is cursor-idempotent.

Evidence level is now test-verified in isolated fixtures, not runtime-observed. This is no longer only a source-level possibility, but it remains a characterization of current behavior, not an approved semantic contract or production defect classification. The test branch is separate and draft; no production code changed, and nothing was merged. The ledger's host-level activation remains UNKNOWN.

Next decision is semantic, not regex-only: distinguish a negative intention/refusal from withdrawal of a prior promise, identify the release target explicitly, and ensure a new row cannot release itself unless that behavior is deliberately defined. Do not change implementation until the intended speech-act semantics and governance authority are established.



## §154 — Keep internal-thought admission, capability validation and manual instruments separate (30 November 2026)

Three existing interfaces can look superficially similar because each accepts a typed object or produces an outcome, but they serve different purposes:

- stage_gate/coherence_gate.py accepts a ThoughtPacket (content, source_node, confidence, branch_id, metadata) and returns ACCEPT/REJECT/HOLD/RESHAPE for internal thought admission to the belief substrate. Its own module contract states that an evaluation exception returns ACCEPT with gate_error_fallback: fail-open availability, not a fail-closed authorization boundary.
- stage_capability/ToolCaller and ToolRegistry select and execute three bounded capabilities. The registry allowlists tool names and constrains inputs/operations; this is capability validation and execution, not cognitive interpretation or approval of arbitrary future actions.
- strikes/protocols.py exposes five explicit StrikeType values, and gui.server's /api/strikes/fire endpoint requires a typed strike_type. The README says these are manually fired observation instruments. This is not a natural-language action parser or a general execution pathway.

Do not route a future human sentence into CoherenceGate and treat ACCEPT as permission to execute. Do not treat a Mind Aspect, map position, thought confidence or coherence score as approval authority. For a future external operation, preserve the separate sequence: interpret sentence → propose typed operation → validate capability/schema/constraints → obtain approval where required → execute → verify actual effect → report. Each stage must have its own evidence and explicit authority.

This is an architectural boundary map, not a proposal to add another gate or event store. No runtime or frozen-specification change.



## §155 — Concurrent chat turns may race on affect read–calculate–write state (30 November 2026)

The UI and server make concurrency possible:
- gui/static/app.js sendChat() clears the input and issues one fetch("/api/chat", {method:"POST", ...}) per submission. It does not disable the send control or guard against an in-flight request. No automatic retry loop was found; a user can submit another prompt while an earlier request is still pending.
- run.py starts Flask with threaded=True.
- api_chat inserts a user message per POST.
- compassion._advance_level() reads compassion_state through a separate read-only connection, computes decay/rise, then writes through the shared conversations Writer.
- affect_carry.update_and_carry() reads the session weight through Reader, computes decay/integration, then upserts through Writer.
- Neither read–calculate–write sequence is enclosed in one atomic transaction or protected by a per-session/per-state lock in the inspected functions.

**Candidate race:** two concurrent requests can both read the same previous state, compute independently, and then serialize writes through the Writer. If a high-distress update writes first and a neutral update computed from the stale baseline writes second, the neutral value can overwrite the high-distress value. This is a lost update, not merely the intended decay on a later sequential turn.

This is not yet a confirmed runtime occurrence. A separate test-only PR #509 now contains two deterministic concurrency characterization tests that force the read overlap and write order; exact-head CI is pending. The tests do not change production code. Also note the UI has no automatic retry loop, so the claim is not “the browser retries”; it is that concurrent submissions are possible and no in-flight guard was observed.

Next: validate the fixture tests; if reproduced, determine intended ordering semantics and whether the Writer queue can support a short transaction/CAS or per-session serialization without blocking unrelated chat. Preserve the distinction between user-turn receipt and successful model reply. Do not add a new state store or modify runtime before evidence and authority review.



## §156 — Existing Writer transaction may provide a bounded race remedy (30 November 2026)

substrate/writer.py already provides Writer.transaction(callback). The callback executes on the single Writer worker thread after BEGIN IMMEDIATE and may read and write through the supplied SQLite connection in one transaction. The same Writer's synchronous methods must not be called from inside that callback (they would deadlock); the callback must use its supplied connection and must not let cursors/connections escape.

This gives a plausible remediation path for §155 without adding a lock manager, event store or second writer: ensure the table exists before the transaction, then perform the state read, decay/integration calculation and upsert inside one Writer.transaction callback. For affect_carry, scope the read/update by session_id; for compassion_state, use id=1. The shared conversations Writer already serializes its queued writes, and BEGIN IMMEDIATE makes the read-modify-write atomic relative to other writers.

This is only a candidate design. First confirm PR #509's deterministic tests reproduce the lost update, then add a test-only transaction prototype showing the same concurrent inputs serialize as intended. Check interactions with the current shared Writer, schema initialization and shutdown. Do not implement until test evidence, intended event semantics and Phase 0 authority are reviewed.



## §157 — Concurrent chat requests can contaminate conversation-history ordering (30 November 2026)

Source path:
- gui/static/app.js sendChat() posts each submission independently; it does not disable the send control or guard an in-flight request. It has no automatic retry loop, but a user can submit a second prompt while the first request is pending.
- run.py starts Flask with threaded=True.
- api_chat inserts each user message before composing the response.
- When chat memory is enabled, _recent_dialogue() selects the newest messages ordered by id descending, reverses them, then removes the current prompt only if it is the final user row and its text matches current_prompt.
- conversations.sql messages schema has id, session_id, role, content, register, timestamp and tool_used; no turn_id or reply_to_message_id.
- The assistant row is inserted after generation completes.

**Candidate consequence:** if request A inserts its user row, request B inserts a later user row, and A then calls _recent_dialogue(), A is no longer the last user row. The helper therefore fails to remove A and can include both A and B as prior history while A is also supplied as the current prompt. Request A can see a later request's text as if it were already part of the conversation. If replies complete in a different order from requests, assistant rows can also be persisted in completion order, with no explicit user/assistant turn link in the messages schema.

This is a deterministic source-level consequence of the helper's current selection rule under the described interleaving, not yet a live runtime observation. Existing tests/test_chat_memory.py cover sequential recent-turn injection and anti-repeat, not concurrent submissions or interleaved row insertion. Next test: call _recent_dialogue with A and then a later B already inserted while A is still the current prompt; assert whether A and B both appear. Then use two independent test clients / controlled model delays to characterize route-level request/reply interleaving, if feasible.

Potential remedy to evaluate later: capture the current user_message_id at insertion and query history by a stable turn boundary (id < current_user_message_id), while explicitly linking the assistant reply to that user turn. A per-session request lock/queue is another option but may serialize slow model calls. Do not choose a remedy before the test and latency/ordering consequences are measured. No new event store; use the existing message row identity if sufficient.


## §158 — Retain reply-fidelity characterization as executable Phase 0 evidence (30 November 2026)

The route-level reply-fidelity characterization was historically test-verified, but its retention needed a separate check. The eight-test module `tests/test_chat_reply_fidelity_characterization.py` exists at commit `e942226a9977e9317e79ce2939d7a2e11165dd04`; exact-head workflow `46318225403` passed **3,087 tests, 7 skipped, 5 xfailed, 86 subtests**. That commit includes six reply-fidelity route cases, a combined anti-repeat-plus-provenance retry case, and the bounded sentence-to-arithmetic grammar matrix.

A compare of that tested commit with the final `claude/phase0-verification-docs-2026-11-29` branch shows 14 later commits and marks the test module as **removed** in the final branch diff. The research note for that experiment was also removed. Therefore the historical green CI remains valid for that historical tree, but it does not mean the tests are retained by the current #506 branch or present on main.

To preserve the executable evidence, draft PR #510 (`phase0/reply-fidelity-regression-coverage-2026-11-30`) restores the exact eight-test module on current main. Commit `b097915f9f328f6868d955066a2e78de9cff46cc` adds one file only (447 lines; blob `f97fdc9455efb9686b7875e9967588857dce01a6`). New exact-head CI workflow `46323124617` is **in progress**; do not claim this restored commit is green until its own result completes.

The tests use the real Flask route, ToolCaller and ToolRegistry with isolated fixtures. The operation/reply observers are test-local and appended after the HTTP response: they are post-hoc characterization, not a production verifier, not an in-request gate, and not proof that NEX checked correctness before replying. The arithmetic reply grammar is fixture-specific; natural-language paraphrase and nondeterministic web results remain unverified.

No production source, prompt, schema, flag, threshold, host state, approval authority or frozen specification changed. PR #510 remains draft; no merge, Gate 0 advancement or Phase 1 authorization. See the test file and PR #510 for the restored artifact and current CI status.


## §159 — Distinguish the Sentence Code locator from the historical sentence/opcode research (30 November 2026)

A broader, directory-level search now includes the connected sister repository `kron777/Nex_v5.0_research` (147 tracked tree entries), as well as the current NEX source tree (1,090 entries), `kron777/Sentience_5.5` (127 entries) and the small `nex-development-relay` repository. The new lead is useful but does **not** yet identify the canonical Sentence Code representation.

### What the sister research repository actually contains

- `A5_sentence_skeletons.txt` (blob `e50b0e71f094296abaf7ff6ad4630c49647f980a`) is titled “fountain_insight stripped to function words” and enumerates 238 observed sentence skeletons. It is a corpus-derived surface-form catalogue, not a typed operation schema, compiler or executor.
- `nex5_opcode_verification.txt` (blob `da7386c349f4875bc43b65406701384ed82d7791`) explicitly frames its claim as a hypothesis: metaphor templates may be signatures for contextual cognitive operations. Its reported associations include SENSE_OBS→OBSERVE (100/100), ABSTRACT_NOMINAL→INTROSPECT (37/61), SIMILE→TRANSLATE (19/22), DIALECTICAL→HOLD_CONTRADICTION (19/19) and QUESTION→UNRESOLVE (14/16). Those are historical corpus prediction results; they are not evidence that these labels are executable machine instructions or a general parser of human commands. Here “TRANSLATE” describes the SIMILE/source-to-target mapping analysis, not translation into programming code.
- The repository README describes the material as corpus extracts, structural analyses, diagnostic tests and Phase 1 decryption. Its journal records the opcode/sub-opcode analysis. No file in its complete 147-entry tree establishes a canonical typed Sentence Code producer, schema, version or NEX runtime consumer.

### What NEX's `decryption/` directory actually does

- `decryption/README.md` (blob `7fbb2b0e0a31a006a97a9160810e8444d2aca1d8`) describes a probe/analysis subsystem that examines NEX from outside, characterizes behavior, and does not drive the live fire loop.
- `decryption/classifier.py` (blob `5b849ad46be80ff3158fca8340956fac7663fe43`) classifies already-generated fountain text into eight template categories and maps those categories to observer/action/question/unknown registers.
- `decryption/atlas_builder.py` (blob `065a27fa55d948a1224ea7b0b423d6b6ed5d9f75`) compiles probe outcomes into condition × output-template distributions. `decryption/probe_runner.py` (blob `e15680e0deee755d0d7365de2b55ce7d542626c8`) is not a passive sentence parser: it sets a live mode through the API, seeds synthetic prior beliefs, waits for a fountain fire, then classifies the output. It was inspected, not run; it would alter live NEX state.

The direction of this system is primarily **experimental conditions → NEX-generated text → observed template classification/prediction**. It does not form the required inverse/runtime path **human sentence → existing Sentence Code → typed machine operation**. The historical research is still valuable as a source of learned semantic distinctions and candidate interpretation primitives, but it must not be silently promoted to an execution contract.

### Locator status and next tracing rule

The canonical NEX Sentence Code remains **NOT LOCATED**, not absent. The new repository and decryption evidence narrow a false lead: sentence skeletons and opcodes are not, on the inspected evidence, the typed machine-operation representation. Preserve the user's explicit instruction that the actual representation already exists and must be wired, not recreated. Continue by tracing source references from the actual Mind Aspect producer/consumer and any code that names or serializes the representation; use exact definitions and callers rather than filename guesses. Keep the Mind Aspects interpretive, the Tibetan map descriptive only, ToolCaller’s current raw-sentence route distinct, and RDO's development extrapolator outside the runtime path. No live probe was run, no source/runtime/schema/flag/authority was changed, and Gate 0 remains pending.

### CI follow-up for PR #510

The restored characterization module's exact-head workflow `46323124617` completed successfully: **3,087 passed, 7 skipped, 5 xfailed, 86 subtests**; the isolated test sandbox probe passed. This is evidence for commit `b097915f9f328f6868d955066a2e78de9cff46cc` and PR #510 only. It does not turn the post-response test observer into a production verifier, does not change retry behavior and does not advance Gate 0.



## §160 — Correction: commitments and expectations are indirectly wired through SelfPredictionLoop (30 November 2026)

This corrects the incomplete locator wording in §150. A literal search for commitments.scan() missed the aliased call _cm.scan().

**Source-confirmed call chain:**
1. run.py starts SelfPredictionLoop when NEX5_SELF_PRED=1, passing the AppState conversations/beliefs Writers and Readers plus the dynamic Reader.
2. SelfPredictionLoop.tick() imports theory_x.stage_world.commitments as _cm; when _cm.enabled() (NEX5_COMMITMENTS=1), it calls _cm.scan(conversations_writer=..., dynamic_reader=...).
3. In the same tick, when expectations.reconciler_on() (NEX5_RECONCILER=1), it calls _ex.reconcile(conversations_writer=..., beliefs_writer=...).
4. SelfPredictionLoop.start_loop() runs tick() and then waits its interval (900 seconds by default; the tracked launcher leaves NEX5_SELF_PRED_INTERVAL unset).
5. nex_keepalive.sh arms NEX5_SELF_PRED=1, NEX5_COMMITMENTS=1, NEX5_RECONCILER=1, NEX5_COMMITMENT_VALENCE=1 and NEX5_EXPECT_LEARN=1.

Therefore, the commitments ledger and reconciler are wired into the tracked launch configuration. This supersedes any inference that the ledger is merely a standalone library. **Live host activation remains UNKNOWN**; launcher configuration is not runtime observation.

**Scope is crucial:** commitments.scan() creates commitments/intentions from NEX-authored role='nex' messages and Fountain thoughts. User/admin messages are used only for the narrow counterparty-release path. A user saying “I will …” does not create a commitment row. This is NEX-authored sentence → typed claim → later evidence reconciliation, not a human-sentence-to-machine-operation compiler.

The distinction in §150 remains: Apramada's prompt stance reads momentum and open ProblemMemory entries, not the commitments ledger. The two systems use “held commitment” for different representations. Commitment verdicts can create event_valence/affect_nudges under the tracked launcher, but NEX5_EXPECT_MOOD is not set there; the launcher sets NEX5_MOOD, a different flag. expectations._learn() explicitly skips commitment producers. Thus the ledger is reconciled, but the tracked configuration does not establish a prompt-facing commitment-outcome consumer.

### Related semantic evidence boundary

PR #503's test-only characterization also confirms that a Fountain thought explicitly saying “I did not reflect on the threshold problem” is counted as discharging a “reflect on the threshold problem” commitment because the current evidence selector checks topic-token overlap and does not inspect negation or semantic completion. Exact-head workflow 46305554996 passed: **3,095 passed, 7 skipped, 5 xfailed, 86 subtests**. This is test-verified lexical behavior in an isolated fixture, not proof of live occurrence or an approved semantic contract.

Together with PR #508's negative “I will not …” self-release characterization, the commitment subsystem has two distinct polarity/evidence questions:
- negative intention/refusal can be parsed and then released by the same utterance;
- explicit denial can be counted as successful discharge when topic words overlap.

Do not patch by removing a phrase or adding a generic negation blacklist. Define speech-act polarity, target, and what counts as positive discharge evidence first.

**Governance:** no runtime code, flags, thresholds, schemas, prompt, authority or frozen specification changed. No merge or Gate 0 advancement. The owner-authored Sentence Code pointer remains NOT LOCATED; this commitment pipeline is only an adjacent in-repo precedent.



## §161 — The tracked launcher wires the bounded ToolCaller into the real chat route (30 November 2026)

The actual tracked boot path is run.py, not merely the alternate gui.server.main() helper:

1. run.py constructs the shared Writers/Readers and AppState.
2. In its “12. Tool use” block it imports ToolRegistry and ToolCaller, constructs ToolRegistry(beliefs_reader=readers["beliefs"]), then ToolCaller(tool_registry).
3. It assigns both to state.tool_registry and state.tool_caller before create_app(state).
4. api_chat checks both are non-None, asks ToolCaller.should_use_tool(prompt), builds bounded kwargs, executes through ToolRegistry, and injects successful ToolResult text into the model-facing prompt.
5. run.py starts Flask with threaded=True. nex_keepalive.sh launches run.py.

Thus the tracked launcher has a source-reachable, explicitly wired sentence-to-bounded-capability path. This is stronger than saying only that gui.server.main() defaults to with_tools=True. It still does not establish that the live host is currently running that launcher or that the model reliably follows the result.

Scope remains narrow: three capabilities; regex/character grammar; arithmetic string passed through a bounded AST interpreter; web fetch and beliefs query. No shared Sentence Code object, no Mind Aspect output consumed by ToolCaller, no general typed operation IR, and no independent final-answer/result check. The canonical owner-authored Sentence Code pointer remains NOT LOCATED. Do not conflate this bounded route with the missing general synthesis path.

Evidence: source-inspected in run.py and gui/server.py; real-route characterization exists in PR #503/#510. Live host activation and behavioural effect remain UNKNOWN. No code, runtime, schema, flag, prompt, authority or frozen-specification change.


## §162 — Existing message-row identity can bound history by persisted insert order (30 November 2026)

Follow-up to §157: the chat-history helper does not need a new turn column merely to exclude later-persisted messages from an earlier request's history. The current route already captures the inserted user-message row ID, but does not pass it into history assembly.

**Source trace:**
- `substrate/schema/conversations.sql` defines `messages.id INTEGER PRIMARY KEY AUTOINCREMENT`.
- `substrate/writer.py` documents that `Writer.write()` returns `cursor.lastrowid`.
- `gui/server.py` / `api_chat` assigns the successful incoming-user insert result to `_user_message_id` (around line 1520). It is currently used only for trace metadata.
- `_recent_dialogue()` (around line 541) filters by `session_id` and role, orders by `id DESC`, then drops the final user row only when its content matches `current_prompt`. Its signature has no current-row-ID argument.
- The production call site (around line 2344) calls `_recent_dialogue(state.readers, session_id, prompt)`; it does not pass `_user_message_id`.

**Candidate, not implementation:** pass the inserted message ID into the helper and bound prior history with the existing `session_id`/role filters plus `id < current_user_message_id`, retaining descending limit and oldest-first rendering. This snapshots history at the current user's successful message-row insertion boundary and prevents rows persisted later by the shared Writer from entering that request's prior dialogue. The ID represents database persistence order, not a guaranteed raw network-arrival timestamp. It reuses the existing primary key; no `turn_id`, `reply_to_message_id`, new table or second store is justified for this narrow boundary. Query-plan/performance effects have not been measured.


**Ordering precision from `substrate/writer.py`:** each Writer owns one worker thread and a FIFO `queue.Queue`. `submit()` enqueues a `WriteRequest`; the worker consumes queued requests serially and `_execute()` commits the insert before `write()` returns its `lastrowid`. Therefore the message ID is a reliable persisted-row ordering boundary for inserts processed by that Writer. It is not guaranteed to equal network arrival order if two Flask threads are scheduled differently before they enqueue their writes. Describe the candidate as a persisted-insert-order cutoff, not as a raw HTTP-arrival clock.

**Test-only candidate prototype:** PR #509 commit `241fba6ee5e9b70716b195a89a917d04fedb104c` adds a SQLite-level test that inserts prior user/NEX rows, current A, a row from another session, then current B. It checks that the cutoff for A includes only rows persisted before A; the cutoff for B includes A but excludes B and the foreign-session row. Exact-head workflow `46325020526` passed: **3,084 passed, 7 skipped, 5 xfailed, 86 subtests**; sandbox probe and baseline passed. This validates the ID/session-filter mechanics only. It does not call the production history helper, implement the candidate, decide the no-ID fallback, or establish an approved concurrent-turn contract.


**Test-name precision follow-up:** commit `0f1b12d36bf147a1bfdce000b1a0d05ed577d80e` renames the prototype test to `test_message_id_cutoff_snapshots_history_at_persisted_insert_order`; behavior is unchanged. Its exact-head workflow `46325547753` is in progress. The previous method-name head `241fba6ee5e9b70716b195a89a917d04fedb104c` passed the full baseline, including the prototype.

**Failure-mode guard:** `_user_message_id` is assigned only when a writer exists and the insert succeeds; it is not initialized before that branch. A future change must initialize it to `None` and specify safe no-ID behavior rather than referencing an unbound local after a failed insert or absent writer.

**Semantics still open:** an ID cutoff represents history at the current user row's successful persistence boundary, ordered by the shared Writer queue. A reply to an earlier concurrent request that is inserted after the later request's user row will also be excluded, even if that reply completes before the later request assembles its prompt. This is internally consistent with a persisted-row-order snapshot, but the intended concurrent-turn contract has not been approved. The cutoff does not create an explicit user/assistant turn pair or decide response-completion ordering.

**PR #509 evidence levels:** the compassion and affect-carry tests are direct concurrent faculty-function characterizations: they force both invocations to read the same baseline and order a high-signal write before a neutral write. They are not HTTP route tests. Source inspection confirms `api_chat` calls both faculties when their flags are enabled. The chat-history test is separate: it uses two Flask test clients and a controlled barrier inside history assembly.

The first exact-head route-test run on `79e66521cd5ec09f20bcdb342df1d1abcbefcb09`, workflow `46323401233`, ended **1 failed, 3,082 passed, 7 skipped, 5 xfailed, 86 subtests**. The only reported failure was a harness `NameError` because the route test referenced `os.environ` without importing `os`; it did not reach the intended history assertion. Commit `38ba7f536325a5f198371ad1ac19b9b6374003e1` added the import, but its workflow was cancelled when a second refinement was pushed. The prompt-capture helper now identifies the current utterance marker (or final prompt suffix), rather than matching a prior utterance echoed inside another request's history. Current exact head: `c10d879d0a2e5ce749db80175f16fc901be0f9d4`; workflow `46324397288` completed successfully: **3,083 passed, 7 skipped, 5 xfailed, 86 subtests**. The isolated test-sandbox probe passed. The corrected two-client `/api/chat` history-interleaving test is now test-verified under controlled fixtures, alongside the direct faculty-function tests. This is not live-host observation or proof of a production occurrence.

This is source/test evidence, not live-host observation or defect classification. No production source, prompt, schema, flag, threshold, host state, approval authority or frozen specification changed. The verified-defect backlog remains unchanged; Gate 0 remains pending.

## §163 — The persisted-message boundary has a second active prompt consumer: OpenBeat (30 November 2026)

Follow-up to §162. A row-ID cutoff in _recent_dialogue() alone would not cover every request-specific reader of the current session's message tail. The affect-carry OpenBeat path has its own independent assumption that the newest user row is the current request.

**Direct source trace:**
- gui/server.py / api_chat inserts the current user row through the shared conversations Writer and captures the returned _user_message_id when the writer and insert succeed.
- The route calls _recent_dialogue(state.readers, session_id, prompt) around line 2344. Its SQL selects same-session user/nex rows ordered by id DESC, then drops the trailing row only if its text equals the current prompt.
- The route calls affect_carry.stance_for(session_id, prompt, conversations_writer=..., conversations_reader=...) around line 2465. It does not pass _user_message_id.
- theory_x/stage_affect/affect_carry.py::_openbeat_prev_message() selects the latest two same-session user rows with ORDER BY id DESC LIMIT 2, then returns the second row. Its docstring explicitly relies on the caller having inserted THIS turn first, making the newest row this turn and the second-newest the previous one.
- stance_for() calls this lookup only when the OpenBeat sub-switch is on, the stored prior-turn spike flag is true, and carried weight is in the LIGHT band (at least _LIGHT_MIN but below _FULL_MIN). FULL carry returns before the OpenBeat lookup; low carry returns before it.

**OpenBeat's unanswered-message semantics remain unverified:** _openbeat_prev_message() filters for role='user' and selects the second-newest user row. It does not inspect whether a role='nex' reply exists after that row and before the current row. Therefore it identifies a previous user message; it does not establish from the event log that the message literally has no response. The pre-registered OpenBeat rules call the target still-unanswered, while the code only selects the previous user row. Whether this means no NEX reply row exists or the emotional content was not adequately acknowledged is not resolved by source; do not silently choose either meaning in an implementation.

**Controlled interleaving:** request A is inserted after prior user message P. Before A reaches the OpenBeat lookup, concurrent request B is inserted. The newest two user rows are now B,A; the helper's second-newest result is A. It therefore tells delayed request A that A itself is the previous unanswered message, instead of returning P. This is independent of the _recent_dialogue() prompt-history failure mode.

PR #509 adds test_openbeat_previous_message_can_become_current_turn on exact head 09e9462f3d220ebc20a48a0e1d61f28fc057ab77. It drives the actual affect_carry.stance_for() function with a controlled prior-spike state and the same persisted-row interleaving; it asserts that the resulting OpenBeat block contains request A itself rather than P. Exact-head workflow 46326243008 is currently in progress; no CI result is claimed yet. This is a direct faculty-function test, not a concurrent HTTP-route reproduction and not live-host observation.

**Activation evidence:** nex_keepalive.sh explicitly supplies NEX5_CHAT_MEMORY=1 and NEX5_AFFECT_CARRY=1 in its run.py launch environment. NEX5_AFFECT_CARRY_OPENBEAT is not explicitly set in that assignment; the code checks whether it equals 1 and the source comments call it default-OFF. The launcher does not clear inherited variables, so this source does not prove the running process's actual value. Live environment remains UNKNOWN.

**Other message readers scoped out of this request-boundary candidate:**
- gui/server.py constructs _conversation_memory from ConversationMemory, but the server source contains no later call to its state()/tick(); do not treat it as an active api_chat history input on current source evidence.
- theory_x/conversation_memory.py itself queries by timestamp, but the above server object has no observed caller in this route.
- theory_x/stage_social/social_presence.py reads messages for aggregate activity/latency statistics; theory_x/stage_world/commitments.py consumes rows after an incremental cursor; and theory_x/stage9_metacognition/metacognition.py reads recent NEX outputs for drift analysis. These are not request-local current-user context lookups.
- The anti-repeat path in api_chat reads the latest three NEX replies. It does not assume the latest user message is current, but concurrent completed replies can change its comparison set; treat that as a separate session-wide anti-repeat policy question, not as solved by the user-row cutoff.
- turn_n is computed as a same-session user-row count and passed to VoiceEngine.query_reply(); in the current VoiceEngine source it is used to label the query-trigger source_event_id as session:turn_n, not to select the reply candidate. Concurrent requests can therefore affect attribution labels without this being evidence of changed reply selection.

**Unified candidate, not implementation:** if the project later authorises a bounded request-boundary correction, the same successfully persisted _user_message_id should be passed to both _recent_dialogue() and affect_carry.stance_for(). The OpenBeat lookup would select the latest prior user row with id < current_user_message_id; chat context would select same-session user/NEX rows with id < current_user_message_id. Keep the existing Writer/schema; no new turn column or second event store is justified for this narrow boundary. Initialise the ID to None before the insert branch and define safe no-ID behaviour before using it. The ID means shared-Writer persisted insert order, not raw HTTP packet arrival. The intended ordering semantics and OpenBeat's unanswered-message semantics remain open.

No production source, prompt, schema, launch flags, thresholds, approval authority or frozen specification changed. Verified-defect backlog remains unchanged; Gate 0 remains pending.


## §164 — browser display and read-aloud ordering candidate (30 November 2026)

A source trace of gui/static/app.js found that sendChat() appends a blank NEX placeholder before starting each /api/chat fetch. Concurrent submissions are allowed. Each response streams into its own placeholder, preserving submission order in the DOM even if responses complete in another order. latestNexText() selects the last NEX .text node by DOM order; it does not check completion state or completion time. The read-aloud button posts that selected text to /api/speech/say.

Candidate interaction: with A submitted before B, if A completes while B's placeholder is still empty, read-aloud sees the empty B placeholder although A has completed. If B completes before A and A then completes last, read-aloud still selects B because B's placeholder is last in DOM order. Server persistence occurs after each request completes, so stored NEX row order may differ from browser transcript order under concurrent requests.

This is source-inspected only, not a confirmed defect. The intended meaning of "latest reply" (latest submitted/transcript turn versus latest completed response) is NOT LOCATED. PR #509's concurrent history tests do not cover browser DOM or read-aloud selection. A browser-level deterministic test should control two independent fetch promises, inspect placeholder order and /api/speech/say payload, and compare persisted row order. A tree search found no obvious Playwright/Selenium/Puppeteer/jsdom/browser-test package/configuration path; this is not proof that no external harness exists.

Research note: research/NEX_CHAT_DISPLAY_READALOUD_ORDER_2026-11-30.md. No UI/runtime code, test, schema, prompt, flag, threshold, authority, host state or frozen specification changed. No defect classification or verified-defect backlog entry. Gate 0 remains pending. Mind Aspects remain interpretive; the Tibetan mind map remains descriptive and non-gating.


## §165 — Operation-result receipt versus existing causal trace (30 November 2026)

Research: `research/NEX_OPERATION_RESULT_RECEIPT_BOUNDARY_2026-11-30.md`.

The arithmetic chat route already has parent-linked trace ancestry when the default-off `NEX5_TRACE_OVERLAY` is explicitly enabled: input arrival → tool execution → tool prompt injection → prompt-ready → reply candidate/retries → sanitized reply → assistant-message write/output. This is meaningful lineage and must not be described as an absence of trace.

The operation-specific events are narrower than a structured execution receipt. `tool_execution` records tool_name, success and error_type; `tool_prompt_injected` records tool_name and injection_length. The current `ToolResult` remains request-local with string input/output/error and boolean success. The conversations row stores tool_used, not normalized arguments, result or a receipt ID. `chat_prompt_ready` has a digest/length for the aggregate composed prompt under the trace's text-hashing policy; it is not an isolated operation-result digest. Thus the causal graph proves ancestry/sequence but does not itself verify that the final reply agrees with the actual ToolResult.

Prompt placement was rechecked against current source: the route appends the text wrapper to `belief_text`, embeds it in `voice_prompt`, and passes that as `VoiceRequest.prompt`; `VoiceClient.speak()` sends it as the user-role message while building a separate system-role message. This matches the route-level characterization on PR #474, not a system-role injection claim. PR #474's test intentionally xfails while the source URL and UNTRUSTED marker are missing; successful CI is not evidence that this gap is fixed.

PR #510's eight test-only reply-fidelity cases provide a post-response fixture observer over the captured ToolRegistry result and returned reply. Accepted anti-repeat/provenance retries can replace a correct initial response with an inconsistent final response. That observer is not an in-request verifier or production gate.

A future, separately authorised evidence contract could join source-utterance digest, capability/schema, normalized-argument digest, execution status, typed result/digest and selected final-reply digest using existing parent ancestry and privacy-preserving hashes. This is a research direction only. No second event store, raw page-text trace, generic verifier score or new approval authority is proposed.

No production code, prompt, schema, flags, thresholds, host state, frozen specification, roadmap or backlog classification changed. Phase 0 / Gate 0 only.


## §166 — Cross-repository locator: Sentience_5.5 mapping is not Sentence Code (30 November 2026)

Research: `research/NEX_SENTIENCE55_SENTENCECODE_CROSSREPO_LOCATOR_2026-11-30.md`.

The separate public `kron777/Sentience_5.5` main tree at `1767acf1fdb321d046261eb3c3059084c85fc0c8` contains a useful conceptual map in `NEX_REVIEW.md` §7, “Human aspects expressed as machine code”: Attention, Memory, Judgement, Uncertainty, Restraint and Corrigibility are each mapped to computational forms. The review artifact itself is pinned to older commit `61adb34` and was authored as an AI code-review artifact, not identified as Founder Sign-Off or a canonical Sentence Code specification.

The current tree has no path clearly named Sentence Code, sentence grammar, semantic parser or operation-intent specification. Selected interfaces include a generic `Signal(origin, content: Any, context)` in `The_Central_Column.py`, JSON cognitive directives in `Cognitive_Reasoning_Node.py`, LLM-produced action dictionaries in `Behavior_Execution_Node.py`, dictionary-based action input with placeholder execution in `Action_Execution_Node.py`, and keyword-prefix special cases in `Conversational_Intelligence_Node.py`. These are partial interface patterns, not evidence of a validated natural-language-to-operation compiler.

Do not conflate repositories or import architecture by name. Sentience_5.5's node-relevance selection threshold is its own workspace mechanism; it must not become a NEX Mind Aspect or Tibetan mind-map gate. Its code, doctrine, review artefacts and security findings do not become NEX authority. The locator was read-only; no Sentience_5.5 files were modified. Canonical owner-authored Sentence Code grammar/schema remains NOT LOCATED.

No NEX runtime, prompt, schema, flags, thresholds, authority, frozen specification, roadmap or backlog classification changed. Phase 0 / Gate 0 only.


## §167 — Sentence Code locator follow-up: ThoughtPacket, chat route and RDO are separate (30 November 2026)

Research: `research/NEX_SENTENCE_CODE_THOUGHTPACKET_RDO_CROSSWALK_2026-11-30.md`.

A read-only census covered all 252 tracked Markdown/text/YAML/JSON files and all 273 `theory_x/**/*.py` files in current main. No canonical `SentenceCode`/`sentence_code` identifier, sentence compiler or operation-intent schema was located in those Theory X sources. This remains **NOT LOCATED**, not a claim that the user-supplied existing artifact does not exist elsewhere.

A real typed near-match is `theory_x.stage_gate.coherence_gate.ThoughtPacket`: `content`, `source_node`, `confidence`, optional `branch_id`, `metadata`. Its concrete producers are Stage-2 crystallization and emergent drives, Synergizer, BSM, Fountain crystallizer/drive probe, CounterfactualNode and ThrowNet. The gate evaluates generated thoughts against the belief substrate; HoldingZone/Resolver/ReshapeTransformer handle HOLD/RESHAPE. This is belief-admission/provenance, not a natural-language-to-operation compiler, approval authority or execution receipt. Do not relabel it as Sentence Code.

The current `gui/server.py` chat path stores the user sentence and sends that raw prompt to ToolCaller → ToolRegistry → ToolResult → prompt composition. It contains no ThoughtPacket construction or direct CoherenceGate.check() for the incoming chat sentence. The Mind Aspect prompt blocks are assembled separately and do not reach ToolCaller as a shared typed operation representation. Thus the first missing join remains between human-sentence interpretation and a typed operation proposal; the narrow arithmetic/retrieval/fetch capability path is not general sentence compilation.

The located `rdo.objective.v1` intake preserves `original_text` and caller-submitted `intent` inside a structured objective with seed obligations and bounded depth. Its Recursive Extrapolator accepts already structured `Obligation` seeds and expands a development work graph. RDO is advisory, external development tooling; it does not parse runtime chat sentences or change NEX. Theory X's `ReshapeTransformer` is a separate LLM restatement of held ThoughtPackets, not the RDO Recursive Extrapolator and not code synthesis.

This tightens the source locator without inventing a replacement: canonical Sentence Code producer/path/schema/version/consumer remains NOT LOCATED. Next action is to locate its exact owner-authored source identity or references and trace that existing object through current Mind Aspect and execution consumers. No production code, tests, prompts, schema, flags, thresholds, authority, host state, frozen specification, roadmap or backlog changed. Gate 0 remains pending.


## §168 — NEX opcode research lineage located; not an inbound Sentence Code compiler (30 November 2026)

Research: `research/NEX_OPCODE_RESEARCH_VS_SENTENCE_CODE_2026-11-30.md`.

A much closer owner research artefact was located in the separate `kron777/Nex_v5.0_research` repository. It contains a NEX-generated-output opcode taxonomy, 22 sub-opcodes plus cross-references, and sequence-level structural laws. The mapping in `nex5_opcode_verification.txt` is SENSE_OBS→OBSERVE, ABSTRACT_NOMINAL→INTROSPECT (partial), SIMILE→TRANSLATE, DIALECTICAL→HOLD_CONTRADICTION and QUESTION→UNRESOLVE. `Phase2_SYNTHESIS.txt` classifies REGISTER, INTERRUPT, REACTIVE, REG-SATURATING and EPISODIC-ARC behavior. This is a genuine NEX semantic research lineage, not an absent or invented concept.

The critical input/output boundary is now explicit. `decryption/classifier.py` in current NEX main exposes `classify_text(text) -> one output-template label` and `register_from_template()`; its docstring calls its input “one fountain output.” It applies regexes and returns a label, not a parse tree, operation schema, argument set, speaker/authority, polarity, target, temporal scope or execution receipt. `decryption/README.md` calls the package external probe/analysis tooling and says it does not drive the live fire loop. `decryption/probe_runner.py` waits for a new `fountain_insight`, classifies the generated output and stores `output_template`/register in `probes.db`; `atlas_builder.py` aggregates probe condition → output-template distributions. Current `run.py`, `gui/server.py` and `theory_x/stage6_fountain/generator.py` have no references to `decryption.classifier`, `classify_text`, `classify_batch` or `output_template`.

This explains why the opcode research should be preserved: it names meaningful cognitive/language operations and their contextual sequence properties. It does not yet constitute a live inbound human-sentence compiler. The ACTION label is especially not equivalent to machine action: the Phase 1 archive reports no genuine ACTION in the 245-fire Fountain corpus; its separate chat sample of 69/205 first-person marker responses is mostly declaration (41) and negation (26), with only one commitment and one enactive example; 64/69 were user-reactive. The ACTION taxonomy is thus largely a linguistic response family, not a capability instruction. TRANSLATE is documented as SIMILE, not a separate classifier category.

The locator conclusion is refined: **located** = NEX opcode research taxonomy, generated-sentence skeleton corpus and a current post-hoc classifier/probe harness; **NOT LOCATED** = an owner-authoritative, machine-readable Sentence Code contract that parses arbitrary incoming human sentences into typed operation proposals and links them to capability validation, approval, execution receipts and result verification. Do not throw away or rewrite the opcode taxonomy; do not wire its output labels directly to tool execution. The next research target is whether the owner's intended Sentence Code is a formal extension of this research protocol or a separate artefact/version, then trace its actual producer/consumer.

No runtime, prompts, schema, flags, thresholds, authority, host state, frozen specification, roadmap or backlog status changed. No Sentience_5.5 / research-repo files were modified. Phase 0 / Gate 0 only.


## §169 — ACTION/COMMITMENT_SINGULAR is not a user-command execution bridge (30 November 2026)

Research: `research/NEX_COMMITMENT_SUBOPCODE_VS_LEDGER_2026-11-30.md`.

The historical `Phase2_COMMITMENT_SINGULAR.txt` records only two ACTION-family examples and explicitly says the sample is insufficient for a robust structural verdict. One is NEX's “I will adhere…” response to the user's “only DO it!” imperative; the other is a present-habitual “what actions I take” clause. Both are reactive linguistic outputs, not machine operations or execution receipts.

The current `theory_x/stage_world/commitments.py` contract is separate. It parses only NEX-authored Fountain/chat statements, requires an explicit deadline to create `kind="commitment"`, and otherwise records an `intention`. Checkable discharge is limited to a qualifying thought or NEX speech in an operator session; other discharge is uncheckable/learning-only. The scanner calls `parse()` only for role='nex'; user/admin utterances are limited to a narrow counterparty-release action against an existing NEX commitment. Commitments never authorize an external operation or write to the belief graph. These source facts agree with the earlier §160 census.

Static comparison: historical B7-27 contains “I will” but no explicit deadline. Under the current source rules it would be an intention, not a commitment; this was inferred from source and not replayed as a runtime experiment. The commitment ledger is therefore an adjacent typed obligation/reconciliation precedent, not a parser from human imperative to ToolCaller operation.

Do not widen the parser to human commands or treat ACTION/COMMITMENT labels as capabilities. Preserve separate semantics for speech-act interpretation, operation proposal, capability validation, approval, execution, effect verification and obligation tracking. No runtime/schema/prompt/flag/threshold/authority/host/backlog change. Gate 0 remains pending.


## §170 — Opcode-to-runtime consumer crosswalk and WorldBridge injection boundary (30 November 2026)

Research: `research/NEX_OPCODE_RUNTIME_CONSUMER_CROSSWALK_2026-11-30.md`.

The five archived output-side opcode families have partial current-runtime analogues but no shared opcode dispatcher:

- **OBSERVE:** a real source-reachable path exists: `run.py` constructs WorldBridgeSelector → FountainGenerator._build_prompt() calls `select_and_log(mark_injected=True)` → selected sense events are appended to the prompt. The selector/class docstring and run.py wiring comment still describe Phase A as log-only/future injection; current implementation already injects. The live call does not pass `fountain_event_id`, so `world_bridge_log` can show `injected=1` with a NULL fire ID. Draft PR #511 adds test-only characterization of this exact prompt+log behavior; workflow 46331233517 was pending at test head `152a06a453a40ee7fcb8c01e3e35970652aa28d1` when this note was drafted. No runtime fix or attribution contract selected.
- **INTROSPECT:** current Membrane classifier/QueryRouter routes inbound self-inquiry to SelfModel snapshot and inside-belief retrieval, but this is separate from the archived ABSTRACT_NOMINAL output label; it is not a typed operation.
- **SIMILE/TRANSLATE:** archive establishes these are the same output-side source→target metaphor operation; no typed runtime translator/operation consumer was located.
- **DIALECTICAL/HOLD_CONTRADICTION:** Harmonizer compares persisted belief pairs using topic similarity and polarity/negation; not the same as regex classification of generated text and not human-sentence action authority.
- **QUESTION/UNRESOLVE:** ProblemMemory stores/resurfaces NEX-authored open questions; TriggerDetector/ThrowNet performs repeated-gap/rejection recovery. Neither is the archive's question-mark output classifier or an inbound operation compiler.

The archive's SENSE_OBS→INTROSPECT precursor statistics (14/31 entries; 45%) and sequence classes (REGISTER, INTERRUPT, REACTIVE, REG-SATURATING, EPISODIC-ARC) are corpus findings. Current Fountain composition combines context sources, but no source-level opcode transition dispatcher was found. Current main run.py, gui/server.py and FountainGenerator do not call `decryption.classifier`, `classify_text()`, `classify_batch()` or dispatch on archived output labels.

The correct conclusion is “functional analogues, separate contracts”, not “the opcodes are absent” and not “Sentence Code is complete”. The missing bridge is a shared inbound semantic contract and its producer/consumer: speaker/authority, speech act, polarity, target/time scope, typed operation arguments, capability validation, approval, execution receipt and result/effect verification. Do not wire post-hoc output labels directly to ToolCaller/ToolRegistry.

No runtime, prompt, schema, flag, threshold, authority, host, frozen specification, roadmap or backlog classification changed. PR #511 is test-only; no merge or Gate 0 advancement.


### §170 supplemental evidence — injected flag semantics

A second source/test boundary is now explicit. `WorldBridgeSelector.select_and_log(mark_injected=True)` logs the passed boolean even if event formatting produces an empty list. The Fountain generator appends prompt text only when the returned list is non-empty. Thus `injected=1` can mean the caller requested the injected path, not that text was actually inserted. An active stream with an empty payload can leave `selection_count=0`, `injected=1` and NULL fire ID. Draft PR #511 now has a full-generation non-empty case and this empty-payload characterization. Current test head `f83ad27da5077fc5300796f6f5d645471b135033`; exact-head CI result is pending. See research §170 refinement above. No runtime or log-contract change.


### §170 supplemental evidence — missing WorldBridge ancestry in InfluenceRecord

Fountain's `fountain_voice_prompt_ready` trace parents are `fountain_prompt_context_selection` and `fountain_workspace_selection`. The prompt-context event is a belief manifest; no current trace event carries WorldBridge selection IDs or selected sense-event IDs. The aggregate prompt digest cannot identify its individual WorldBridge contributor. Combined with `world_bridge_log.fountain_event_id=NULL`, the source path lacks the explicit join `sense_event_id → WorldBridge selection → prompt-ready → fountain_event_id`. Fountain does have prompt-level tracing; the specific WorldBridge contributor edge is missing. Keep raw prompt and external text out of trace metadata; retain hashing and define any identifier/digest contract separately. PR #511's test head `f83ad27da5077fc5300796f6f5d645471b135033` does not test InfluenceRecord ancestry; exact-head CI 46331798773 is in progress.


#### §170 refinement — selection JSON drops the source sense ID

The selector reads `sense_events.id` in `_pick_events()`, but `_format_selections()` rebuilds each entry from only `stream`, `formatted_text` and `timestamp`. `selected_events_json` therefore drops the source row ID before persistence. The generator also supplies no `fountain_event_id`, and the InfluenceRecord prompt-ready chain contains no WorldBridge selection parent. The current source has no explicit source sense → selected record → prompt-ready → Fountain fire join. PR #511 asserts that the seeded source ID is absent from the logged selection JSON; current exact test head `caf1d1ae7edb201600960a43e45389bee4bcb4f5`; CI pending. No runtime changes.


#### §170 trace-test refinement — aggregate prompt trace vs WorldBridge writer

Draft PR #511 now enables the trace overlay during the full-generation test. It confirms `fountain_voice_prompt_ready` records prompt digest/length and no raw selected event title, while the separate beliefs `world_bridge_log` write has no `sqlite_writer_delta` event in that trace. Thus this is not “Fountain has no trace”; it is “the WorldBridge selection/log is not linked into the existing prompt/output trace”. Current PR #511 head `d9dd38c5cfb8de9d18fca7e3076c9ccbd752abca`; exact-head CI pending.


### §170 evidence wording correction

This supersedes the earlier sentence saying PR #511 does not test InfluenceRecord ancestry. The current test now enables the trace overlay during full Fountain generation, captures the TraceContext, verifies prompt-ready digest/length and raw-text absence, and verifies no writer-delta event exists for the separate WorldBridge log write. It characterizes that missing link; it does not claim every trace parent is absent or change trace/runtime behavior. Current test head `d9dd38c5cfb8de9d18fca7e3076c9ccbd752abca`; CI pending.


## §171 — Current PR CI and mirror checkpoint (30 November 2026)

**Inspection:** 30 November 2026, 06:59 SAST (UTC+02; 04:59 UTC). PRs #506, #509, #510 and #511 were open, draft and unmerged. Earlier pending/in-progress statements in this record describe their named historical snapshots; this checkpoint supplies the later results. Subsequent #509/#510 test additions are recorded separately in §172.

The workflows below are associated with the exact PR heads shown. Their checkout logs explicitly use `refs/pull/<number>/merge`: the suites ran against GitHub's synthetic merge commits, not the bare branch heads. #506 targets `docs/phase0-followthrough-current2-2026-11-29` at `a5648e35ba71a949259a50a898845f66ec834431`; #509–#511 target `main` at `b0b1171dce7757daa20ce1f417de2530b789b6cc`.

| PR | Inspected head | Tested synthetic merge | Successful workflow | Passed |
|---|---|---|---|---:|
| #506 | `2a545574c96b57a4548c247e1b7fd1886655d188` | `823416e109ab2e370986b0bd1efa91c49a6dd402` | [46333008923](https://github.com/kron777/Nex_v5.0/actions/runs/46333008923) | 3,079 |
| #509 | `09e9462f3d220ebc20a48a0e1d61f28fc057ab77` | `72cf1e9e7fb5c9b4dc7a1010a6ea59502e54acb4` | [46326243008](https://github.com/kron777/Nex_v5.0/actions/runs/46326243008) | 3,085 |
| #510 | `b097915f9f328f6868d955066a2e78de9cff46cc` | `1746c6f3726b09c4b3f81e5de44c0a9b30dcc6de` | [46323124617](https://github.com/kron777/Nex_v5.0/actions/runs/46323124617) | 3,087 |
| #511 | `c705ff79b61892326f886b489eee0797de9b2bf2` | `39ed2645a336adf66c6f0db38305a6f5a5d72f13` | [46353782155](https://github.com/kron777/Nex_v5.0/actions/runs/46353782155) | 3,081 |

All four logged **7 skipped, 5 xfailed and 86 subtests passed**, zero known-intentional deselections, a successful disposable sandbox probe and baseline OK. The mind-map checks exited successfully with 30 nodes, 0 unverified, 12 dark and 2 blocked; the two missing doctrine references and past-due `p13_finitude` marker remain warnings. The #506 result covers the listed pre-refresh tree, not subsequent documentation edits.

### PR #511: verified scope and remaining boundary

The one-file test change in `tests/test_fountain.py` characterizes full Fountain generation with the real selector and a temporary database, plus an empty formatted selection. The non-empty case reaches the mocked model request and persists a Fountain fire while `world_bridge_log.fountain_event_id` remains NULL; the selected-event object lacks both `id` and `sense_event_id`. The empty case returns no selection but logs `injected=1` and `selection_count=0`.

The full-generation fixture explicitly enables the trace overlay, asserts prompt SHA-256 metadata and absence of the raw selected title, and finds no `sqlite_writer_delta` for `beliefs.world_bridge_log`. It does not directly assert the prompt-length field or prove that all Fountain trace ancestry is absent. The corrected head removes the numeric-ID substring assertion, which could match unrelated serialized values such as a timestamp; the structural missing-key assertions remain. These are controlled characterization results, not a production attribution repair, approved correlation contract or live-host observation.

### Exact Claude handoff mirror

The tracked mirror is `NEX_5.0_DEVELOPMENT_MANUAL_CLAUDE_HANDOFF_2026-11-27.txt`. At the inspected #506 head `2a545574c96b57a4548c247e1b7fd1886655d188`, it and `INDEX.md` both resolve to Git blob `33bf8ad7443eac4cba6557be6e040931a0aec9b2`, establishing whole-file byte identity. Preserve that whole-file equality on every refresh; `docs/nex manual.txt` is a separate companion manual, not this mirror.

This checkpoint changes documentation only. Phase 0 / Gate 0 remains pending founder review; no runtime behavior, schema, prompt, feature flag, frozen specification or approval authority changes.


## §172 — Parallel retry and concurrency characterization (30 November 2026)

This follow-up extends the §171 checkpoint of **06:59 SAST (UTC+02; 04:59 UTC)**. Its new test heads are separate evidence snapshots; the older successful full-suite workflows in §171 do not validate them. The changes stay on the existing draft PRs, with no merge or production-source change.

### PR #510: rejected provenance retries retain the accepted answer and lineage

Published test head: `45ecc9a3dda39e73a77a415c6d00ec52eb421d8b`. `tests/test_chat_reply_fidelity_characterization.py` now has **10 passing local cases**, up from eight. Two parameterized cases give the retry an equal or worse provenance mirror score than the original. Both retain the correct original `RESULT: 555` in the HTTP response and stored NEX row, preserve its output hashes and sanitizer parent, and mark the incorrect `RESULT: 554` retry as unselected.

The implementation already behaved correctly on this rejection branch; the change closes a coverage gap. A targeted comparator mutation allowing equality was detected by the equal-score case. A separate mutation assigning the rejected candidate as sanitizer parent was detected by both cases. These checks establish sensitivity to the particular acceptance/lineage regressions, not a general natural-language correctness verifier. The observer remains test-local and post-response.

**Full-CI receipt:** new-head workflow [46356808090](https://github.com/kron777/Nex_v5.0/actions/runs/46356808090), job `141642701458`, completed successfully: **3,089 passed, 7 skipped, 5 xfailed, 86 subtests passed**. The checkout log identifies synthetic merge `2b80d9165df3db398eeed4e37094fe48fdbd383c`, combining head `45ecc9a3dda39e73a77a415c6d00ec52eb421d8b` with main `b0b1171dce7757daa20ce1f417de2530b789b6cc`. The disposable sandbox probe and baseline passed with zero known-intentional deselections. The mind-map check exited successfully: 30 nodes, 0 unverified, 12 dark, 2 blocked; the same two missing-doctrine references and past-due P13 marker remain warnings. This full-suite result is distinct from the ten-case local module run. Workflow `46323124617` remains evidence for the older `b097915f` snapshot only.

### PR #509: a later reply reaches an earlier request through a post-generation reader

Published test head: `0d7640f7aff7dceeddd98f2ab30c22afb29f7ddf`. New file: `tests/test_chat_antirepeat_concurrency_characterization.py`. The local focused suite passed **12/12 cases across four modules**, up from ten; two new event-controlled cases exercise the real in-process route through two Flask clients, temporary SQLite and deterministic model replies. The clients are admin-authenticated, chat memory is enabled, and provenance and trace are disabled. Independent cross-review found no blocker in this bounded test change.

Request A enters its model call before B is submitted. Assertions establish that neither B's prompt nor its eventual reply was in A's original model prompt. B then completes and persists a reply while A remains blocked; the test asserts B's stored row. When both requests share a session, A's later anti-repeat read sees B's reply, triggers one extra model call and changes A's returned response. With different sessions, the same ordering produces no such retry or replacement. A's final persisted row is not asserted by this test. This locates a second temporal boundary after prompt assembly: request-local context can change when a later reader runs.

A diagnostic in-memory reader mutation that imposes a current-message ID cutoff flips the same-session behavior: the two-case probe reports **1 failed, 1 passed**, as expected, with the different-session control still passing. This is evidence that the later read mediates the observed effect; it is not a production cutoff implementation or an approved concurrency contract. No live-host occurrence, intended ordering rule or remediation is established.

**Full-CI receipt:** new-head workflow [46357074801](https://github.com/kron777/Nex_v5.0/actions/runs/46357074801), job `141643548702`, completed successfully: **3,087 passed, 7 skipped, 5 xfailed, 86 subtests passed**. The checkout log identifies synthetic merge `96c50c05ca07d4369e32297b5b0e67c10a18b627`, combining head `0d7640f7aff7dceeddd98f2ab30c22afb29f7ddf` with main `b0b1171dce7757daa20ce1f417de2530b789b6cc`. The disposable sandbox probe and baseline passed with zero known-intentional deselections. The mind-map check exited successfully: 30 nodes, 0 unverified, 12 dark, 2 blocked; the existing doctrine/P13 warnings remain. This full-suite result is distinct from the 12-case local focused run. Workflow `46326243008` remains evidence for the older `09e9462f` snapshot only.

### Development-method observation

The parallel work used independent source review → deterministic characterization with controls → targeted mutation → cross-review → exact-ref CI. It exposed both an already-correct rejection path lacking coverage and a later reader that changes an in-flight response. A source-to-consumer trace must therefore include readers after generation, not stop when the initial prompt is assembled. Record the actual CI checkout identity, including a synthetic merge when used, before calling the new ref verified.

This is a supported process observation, not new governance or authority to change production behavior. The frozen specifications and Phase 0 / Gate 0 boundary remain unchanged. See manual Supplement 95 and the handoff continuation.


## §173 — Fountain corroboration telemetry and prompt participation (30 November 2026)

Thraine's [Fountain attribution evidence page](https://chatgpt.com/space/page_6e52bd25d484819199952e75b59d461c) was independently reviewed and reproduced. The source under inspection is `FountainGenerator._record_rare_dwell_telemetry()` in `theory_x/stage6_fountain/generator.py`. Main `b0b1171dce7757daa20ce1f417de2530b789b6cc` and pinned #511 head `c705ff79b61892326f886b489eee0797de9b2bf2` have the same generator blob, `26061914b1dd80858c3568217cd1ef0c49ce2c51`.

The method reads `world_bridge_log` rows with timestamps between `now - 600` and `now + 1`. It applies lexical matching to selected-event text and counts distinct `stream` values. It does not filter on `injected` or `fountain_event_id`. This establishes a nearby lexical-channel count; the count alone cannot establish that each channel contributed to this fire's model prompt.

### Isolated method cases

The independent in-memory SQLite probe reproduced all six expected counts:

| Case | `corroboration_channel_count` |
|---|---:|
| Primary matching stream only | 1 |
| Add recent matching, non-injected row from a different stream/fire | 2 |
| Add matching row outside the time window | 1 |
| Add nearby unrelated text | 1 |
| Add matching row from the same stream | 1 |
| Non-injected matching row only | 1 |

### Paired full-generation fixture

Two fresh temporary substrates exercise the real selector and Fountain generation with a deterministic model transport. The fixture enables reconciliation, shadow telemetry and the trace overlay, and pins wide-mode/explain focal selection. Adding a recent matching row from `news.nearby`, with `injected=0` and `fountain_event_id=999`, changes the stored count **1 → 2**. The primary selected event's marker appears in the model prompt; the nearby row's marker is absent from every model message. The test also verifies the stored fire and its focal item.

Both runs store the same output because the model transport is deliberately stubbed to return that output. That equality is expected fixture behavior, not causal evidence that a real model's response would remain unchanged. The discriminating observation is the changed telemetry count alongside the nearby marker's absence from the captured model request.

Source comments explicitly describe this telemetry as observational. A repository Python search found the shadow table's schema/initialization/write sites but no read consumer of its recorded values. This is a source-search result at the inspected snapshots, not a claim about external readers or live-host behavior. No runtime attribution repair, telemetry-contract change or new causal authority follows from the probe.

### Retained evidence and reproduction

The reviewed companion script is retained byte-for-byte at `tests/experiments/fountain_attribution_probe_2026_11_30.py`, SHA-256 `12e915ac80a3c38c9d0227ce5fed0d273fd4a78c8d38e5425a1543e015fe0db4`. It is an executable test observer, outside runtime imports. Its test-owned location preserves the existing one-pen architecture boundary without modifying the guard.

Use the prepared isolated test environment with project test dependencies. Replace the example absolute paths with the actual repository/docs checkouts; keep the observer script outside the pinned checkout and invoke it by its absolute path:

```sh
git -C /absolute/path/to/Nex_v5.0 worktree add --detach /absolute/path/to/nex-511 c705ff79b61892326f886b489eee0797de9b2bf2
cd /absolute/path/to/nex-511
python /absolute/path/to/nex-docs/tests/experiments/fountain_attribution_probe_2026_11_30.py isolated
python /absolute/path/to/nex-docs/tests/experiments/fountain_attribution_probe_2026_11_30.py full
```

The full probe asserts the exact pinned HEAD and requires that version's source and `tests.test_fountain` fixtures. The isolated probe extracts the method from main `b0b1171d` through `git show`, so that commit object must also be available. Do not silently run this evidence script against another revision.

Independent reproduction passed the baseline #511 fixture (one test), all six isolated cases and both full paired cases, with zero network attempts or live-data violations recorded. Environment versions differed from Thraine's; this was an independent reproduction, not an identical-environment rerun. After retaining the script, the focused `TestFountainCompliance.test_no_direct_sqlite3_outside_substrate` check passed (one test). No new full CI is claimed for this observer artifact or the documentation refresh; the earlier #511 workflow did not include it. Phase 0 / Gate 0 remains pending. See manual Supplement 96 and the handoff continuation.


## §174 — Verified execution versus verified communication: reply-accuracy probe (30 November 2026)

**Research:** `research/NEX_REPLY_COMMUNICATION_VERIFICATION_PROBE_2026-11-29.md`.

**Artifacts** (local research, not CI-collected): `research/experiments/exp_reply_communication_probe_2026_11_29.py` (16/16) and `research/experiments/exp_reply_communication_mutations_2026_11_30.py` (13/13 mutations killed). They run on the #505 head `997d8dac`, which carries #491's harness. The runtime blobs exercised are identical to `main` `b0b1171d`.

**Question:** can NEX show, with evidence, that the answer communicated to the human is consistent with an independently verified operation result?

**Method:**
- The real `/api/chat`, ToolCaller, ToolRegistry and TraceContext; a deterministic model reply; the expected value `"555"` is a fixture constant.
- After the route returns (**post-hoc**), a test-only `tool_verification` event is parented to the route's `tool_execution`.
- A test-only deterministic `communication_check` is parented to both `tool_verification` and `output/result`. It extracts numeric claims, excludes restated operands, and **abstains** (`indeterminate`) on negation, hedging or conflicting values.
- This complements #510's narrow `RESULT: <integer>` grammar and its retry cases. The probe covers free-text controls; it does not cover retries.

**Results (TEST-VERIFIED local):**
- **Consistent:** 555 → 555, and "15 * 37 = 555".
- **Inconsistent:** 554, and the wrong-answer stub. In both, the operation was confirmed.
- **Not assessable:** missing verification, failed tool, empty reply.
- **Indeterminate:** hedge, **denial ("It is not 555", which substring presence would call consistent)**, both 555 and 554, number words, and the voice-failure fallback.
- **False inconsistent:** "555.0", because results are untyped strings.

**Further findings:**
- **Ancestry:** the check descends from `received`, `tool_execution`, `tool_verification`, `chat_reply_sanitized` and `result`. The route's own output descends from `tool_execution` without the probe's edge. The check's reply digest equals `output/result.sha256`.
- **Empty reply:** a confirmed operation followed by an empty model reply is returned as `''` with HTTP 200 and stored as `''`. The fallback sentence appears only on a `speak()` exception.
- **Sanitizer refinement:** numbers are written verbatim **unless under a `_TEXT_KEYS` key**; `{"output": 555}` is digested.
- **Mutations:** 13 applied singly (checker, runtime, sanitizer and wiring), all killed. Two first-round survivors exposed an equivalent mutant and a weak ancestry assertion; both were fixed.

**Trace representability:** yes, without modification, for representation. The limits:
- no after-the-fact reconstruction, because the plaintext is needed in process;
- key-dependent numeric digesting;
- unvalidated parents and sequence reuse;
- default-off and fail-silent;
- non-atomic with the stored row;
- untyped results;
- post-hoc ordering only.

**Next:** a typed-result normalization probe ("555" / "555.0" / "5.55e2").

No production code, prompt, schema, flag, threshold, authority, approval mechanism, store or frozen-specification change. No defect classification. Phase 0 / Gate 0 remains pending.


## §175 — Concurrent tool-answer replacement reaches later conversation history (30 November 2026)

See `research/NEX_CONCURRENT_TOOL_REPLY_HISTORY_TRACE_2026-11-30.md`, manual Supplement 98 and backlog E-08. Production source remains main `b0b1171dce7757daa20ce1f417de2530b789b6cc`; all inspected PRs remain draft/unmerged.

### Composed proof and next consumer

The real route executes `print(15 * 37)` and obtains `555`. A's first controlled model reply is `RESULT: 555`. While A is paused in generation, B completes and commits a matching same-session reply. A's later anti-repeat reader sees that row and accepts the controlled `RESULT: 554` retry. The returned and stored A answer changes while `tool_used` still records the successful `python_exec` operation. Request traces remain distinct and correctly identify their own inputs, outputs and committed message IDs; A's retry lacks a B event-parent edge.

The first two-case composed module was published in #509 at `a64ca25ac715471d285eb828f4b7dfa43d05b2b1`. Workflow [46359379696](https://github.com/kron777/Nex_v5.0/actions/runs/46359379696), job `141650843726`, passed **3,089 tests, 7 skipped, 5 xfailed, 86 subtests**. Its actual checkout was synthetic merge `98d425d123e05494af14b0306985be02c4197422` against main `b0b1171d`. This strengthens the older §172 result by asserting A's stored row and both request traces.

The follow-through at `2bd4ac3c9fdb956cc3f608cfc677caa338316c6b` extends the same retained module to four cases and a later request C:

| Controlled condition | A stored answer | C's actual model request |
|---|---|---|
| Same-session matching B | `RESULT: 554` | Includes B's `555` and A's `554` as transcript history |
| Different-session matching B | `RESULT: 555` | Includes A's answer; excludes B's question |
| Same-session nonmatching B | `RESULT: 555` | Includes the unrelated B exchange and A's answer |
| Disable memory only before C | `RESULT: 554` remains stored | No conversation-history block |

C executes no tool. Its captured system/user messages lack A's original `Tool used: python_exec\nResult: 555` receipt block. Its aggregate prompt hash/length match the actual model request, but no A/B event is a parent in C's trace. A `convo` faculty label alone is insufficient evidence of transported history because the selector can name an empty block. C's output is deliberately fixed; no claim of model adoption or another wrong answer follows.

All four cases pass locally; the four concurrency modules plus the existing chat-memory tests pass **16/16**. Independent review passed. Three temporary mutations discriminate C-history suppression (3 fail/1 pass), adding B's real committed row ID to retry metadata (2 fail/2 pass), and forcing memory on only for C (1 fail/3 pass). The previously surviving metadata mutation is now detected by the exact retry metadata-shape assertion. These checks characterize current omissions rather than forbidding future attribution. Workflow [46360586092](https://github.com/kron777/Nex_v5.0/actions/runs/46360586092), job `141654611733`, passed **3,091 tests, 7 skipped, 5 xfailed, 86 subtests**. The actual checkout was synthetic merge `cbb21fa35cb76bbab7a2023ee53831fc07e4c159` of `2bd4ac3c9fdb956cc3f608cfc677caa338316c6b` into main `b0b1171dce7757daa20ce1f417de2530b789b6cc`; sandbox, baseline and mind-map checks passed with zero intentional deselections and the existing doctrine/P13 warnings.

### Intent, evidence limits and documentation CI

The origin commits `e464978de49f49ca6f995ac10710932e46d1a3b2` (chat memory/anti-repeat) and `a91372f476c2ea3114709486d74e19a8d36fa82f` (tools/badge) were read alongside current source. They support sequential current-turn exclusion and tool-use attribution, but do not establish concurrent snapshot timing or final-answer verification. History's authoritative-record wording describes what was said. The intended concurrency/fidelity/receipt contract remains unresolved; no cutoff, lock, verifier, schema, badge change or new trace field is chosen.

#506 head `84c67fec14645f218aae832045aee5302c13b6e8` now has successful workflow [46358234775](https://github.com/kron777/Nex_v5.0/actions/runs/46358234775), job `141647236478`: **3,079 passed, 7 skipped, 5 xfailed, 86 subtests**. Checkout was synthetic merge `e343cfc9f343da091e1ba986ecb5e6ed2c619762` against documentation base `a5648e35ba71a949259a50a898845f66ec834431`. This supersedes §173's then-pending refresh CI, but the full suite did not invoke the Fountain observer's manual modes. The newly edited documentation has no full-CI receipt yet.

#506 head `04940bca41b309cb765a75781e97f2e0e7bfc75c` separately passed workflow [46359858414](https://github.com/kron777/Nex_v5.0/actions/runs/46359858414), job `141652345647`: **3,079 passed, 7 skipped, 5 xfailed, 86 subtests**. Actual checkout: synthetic merge `aacf7d57ba19458e41f66163c0c9bd8970c2d750` against documentation base `a5648e35ba71a949259a50a898845f66ec834431`. This additive continuation is based on that head, preserving its restored files and the separate §174/Supplement 97 communication-verification work. No files are deleted. Its manually invoked probe/mutation modes remain distinct from full-suite CI.

Completed jobs passed the sandbox and baseline, with zero intentional deselections; the mind-map check passed while retaining missing-doctrine/P13 warnings. Fountain observational telemetry remains distinct from the reply/history investigation. The source-model browser-consumer follow-through is recorded below; native-browser replay remains open. No production, host, frozen specification, roadmap or Gate 0 change; canonical Sentence Code remains a separate locator task.


### Browser-code consumer follow-through: controlled source harness

`research/NEX_CHAT_DISPLAY_READALOUD_ORDER_2026-11-30.md` and the retained `tests/experiments/chat_ui_order_probe_2026_11_30.cjs` characterize the next consumer using unchanged source excerpts, controlled response promises and an explicit Node DOM/timer model. All three schedules pass, including independent reproduction. This is **source control-flow evidence, not browser/full-app verification**; all fetch transport is mocked and no operating-system network monitoring is claimed. Source-file hashes are enforced, not checkout HEAD.

A and B retain their own submission placeholders and supplied tool badges when B completes first. After A completes later, `latestNexText()` still selects B's later-positioned reply, and the mocked speech POST carries B. If B's later placeholder is empty, the function returns empty and read-aloud makes no speech POST despite A being complete. A sequential control reads A and then B. The response text/badges are supplied fixtures, so this does not independently reproduce the server calculation or imply audio output.

The observer SHA-256 is `debacb588c0792ada32652b217a2625f91465b9a0f79684cd162bb8814c34578`; its recorded JSON hash is `b6b86ad335985fce64f462ee993f738d5a0a5c19c328589866d1235a0b9555c5`. It is not Python-CI-collected. A real isolated-browser replay and the intended meaning of latest reply remain open; no product policy or runtime change is selected.


## §176 — Reverse completion while both chat requests remain in flight (30 November 2026)

The fifth composed case in #509 holds both initial model calls before either reply completes. Arrival order remains A then B; the two committed rows at the barrier are A's question and B's question. The test then releases A, verifies its completed response and committed row while B remains blocked, and only then releases B. This is a completion-order control with real overlap, not a sequential-chat control. See `research/NEX_CONCURRENT_TOOL_REPLY_HISTORY_TRACE_2026-11-30.md`, manual Supplement 99 and backlog E-08.

At test revision `dc5a08251acd6d8ed33f6e29a6552f1c00b4bcbd`, the actual ToolCaller/ToolRegistry still execute `print(15 * 37)` once and return `555`. A has no prior assistant row when its repeat check runs, so it returns/stores `RESULT: 555` with `tool_used="python_exec"`. B's original prompt was already assembled without that answer, but its later repeat check sees A's committed `555`. B retries with the unchanged fixture, which again supplies `555`; the real detector rejects that candidate. B's sanitizer remains parented to its original model candidate. Pre-follow-up model-call order is A, B, B.

The next C request receives A question, B question, A `555`, B `555` in persisted ID order. Both assistant texts are identical; only the database and request-trace assertions identify their owners. C's plain history transcript alone does not supply those identities or A's original tool receipt. Its output remains fixed, so this is transport evidence, not model-adoption evidence.

The previous four outcomes are preserved under the stronger dual-entry barrier. Together they show that this fixture's change to A's answer requires the matching same-session B reply to exist at A's later repeat read. They do not establish a general concurrency policy, a deployed failure rate or a chosen remedy.

### Verification and exact revision

The five-case composed module passes; independent execution of the four concurrency modules plus existing chat-memory tests passes **17 tests**. Independent review found no blocker. A temporary in-memory mutation that remembers B's rejected retry as the selected trace candidate gives **1 failed / 4 passed**: only the new A-first case fails its sanitizer-parent assertion, while reply text and `selected_as_final=False` remain unchanged. The baseline and mutation runs recorded zero observed IPv4/IPv6 socket-connect attempts across ten cases, and source/test hashes were unchanged by the mutation.

Test SHA-256: `7eb81e79e40a431ad4d78a7b32f0bf4e7c5933af3d9710ac72c63df7e2bfafee`. Reviewed local commit `ebcbbc2337112e80bea1d93f0e82960dde69829c` and published `dc5a08251acd6d8ed33f6e29a6552f1c00b4bcbd` share Git tree `d6faaf8549f2a04f4256bd461c6f0bb4efc6f30b`; only commit metadata differs. Workflow [46366306775](https://github.com/kron777/Nex_v5.0/actions/runs/46366306775), job `141672705374`, passed **3,092 tests, 7 skipped, 5 xfailed, 86 subtests** (256.62 seconds). Actual checkout: synthetic merge `4ee8eaf2e3c884b5c48afcc852b92d3c3f308ddc` of `dc5a08251acd6d8ed33f6e29a6552f1c00b4bcbd` into main `b0b1171dce7757daa20ce1f417de2530b789b6cc`; sandbox, baseline and mind-map passed with zero intentional deselections and unchanged doctrine/P13 warnings.

The preceding #506 docs head `670c42eb68792099aceefc04ec9b50d2a850394e` passed [workflow 46361671758](https://github.com/kron777/Nex_v5.0/actions/runs/46361671758), job `141657998116`: **3,079 passed, 7 skipped, 5 xfailed, 86 subtests**, on synthetic merge `c4320ef34cfacff468d1fb1009f42e4b3453111f` into documentation base `a5648e35ba71a949259a50a898845f66ec834431`. Sandbox, baseline and mind-map checks passed with zero intentional deselections and the existing doctrine/P13 warnings. That receipt supersedes the then-pending §175 documentation note; it does not validate this subsequent edit. The full suite does not run the standalone Node observer or Fountain CLI modes.

### Browser boundary and continuation

A supported cloud Chrome surface was found, but opening an isolated local development fixture returned `ERR_CONNECTION_REFUSED`. The subsequent attempt to inspect the browser error page was denied by the browser URL policy. That path was stopped; no relay, alternate surface or indirect browser workaround was attempted. No native NEX interface, controlled-response browser fixture or audio path executed. The retained Node observer remains a source-model instrument and continues to state `browser_verified: false` and `full_app_executed: false`.

The additional source-model check below measures whether a read-aloud click during frontend character animation sends the currently visible prefix of an already received full response. A native-browser reproduction remains unverified. Preserve that distinction and the separate Claude communication-verification/result-normalization and Thraine Fountain lines. This test/documentation update changes no runtime, contract, frozen specification, defect classification or Gate 0 decision. NEX is not complete; Phase 0 / Gate 0 remains pending.


### Source-model read-aloud follow-through

The unchanged chat excerpts now run in five standalone Node schedules. In the added pair, the complete response `RESULT: 555` is consumed before any display callback. After nine original 14 ms callbacks, the modeled DOM contains `RESULT: 5` without its badge; clicking read-aloud posts that prefix. After three further callbacks, the DOM and badge are complete, but the existing speech POST is not replaced. Waiting until rendering completes before clicking posts all of `RESULT: 555`. Independent reproduction matches the recorded JSON, and an in-memory atomic-render mutation fails only the partial-render checkpoint. The prior three case-result objects and production source pins are unchanged.

Current observer SHA-256 `e25f40bc0a78bc13be83d1858ca4186d19f43a5f77a35b05009fa70b3490814e`; JSON `a438a83f7ba061f4b121c1fd346169fdcf180d3eba2e0ae952e14b68874ee86f`. The earlier §175 artifact hashes describe the predecessor. This is mocked source-model evidence, not native-browser, Flask speech, real-model or acoustic evidence. See the display/read-aloud research addendum.


## §177 — Independent review of the communication checker: a false positive and corrected receipts (30 November 2026)

The founder requested an assessment of C's update. See `research/NEX_REPLY_COMMUNICATION_PROBE_INDEPENDENT_REVIEW_2026-11-30.md`, manual Supplement 100, and its retained helper, route and mutation receipts. C's original probe and mutation runner remain byte-identical to §174/Supplement 97, so the reviewed experiment remains reproducible.

Independent execution on the exact #505 checkout `997d8dac1a2272ba2a8219f2a966a1bda84abba8` confirms **16 original tests pass and all 12 retained mutations are detected**, with all 16 original tests affected by at least one mutation. The dictionary and C's table each contain twelve entries, not the thirteen repeatedly claimed. The disposable runtime worktree is clean after restoration. This qualifies the earlier §174/Supplement 97 count; no thirteenth artifact is invented.

The original real-route probe also reproduces a material research-checker failure: `python_exec` correctly produces 555 while `The result is -555.` is returned and stored; the checker strips the sign during token extraction and reports `consistent`. It likewise returns `consistent` for `Is the result 555?`, so matching a numeral is not evidence that the reply asserts the answer. These are controlled model replies, not observed deployed incidents. The checker is test-only, and this does not imply a production verifier was changed or is enforcing those verdicts.

The retained helper-only review characterizes five exact replies: 555 and -555 are both labeled consistent; a question about 555 is consistent; 555.0 is inconsistent; 5.55e2 is tokenized as 5 and labeled inconsistent. Explicit `Decimal` comparisons of fixture literals establish numerical equivalence/sign without pretending to parse sentence meaning. The helper review does not execute the route; the separate JSON receipt records the two full-route adverse cases. Original source hash pins are checked before and after.

C's correct distinction between execution and communication, empty-reply assertions and post-hoc trace representation remain useful. The claim that only the present narrow form is checkable without a model is too broad: deterministic numeric normalization and restricted grammars remain available research directions. The claim that natural replies mostly require abstention is unmeasured. The mutation runner also needs a hard clean-baseline/return-code check; independent inspection supplied that check in this reproduction.

The prior #506 workflow 46359858414 explicitly deselected zero known-intentional tests and passed 3,079; the twenty-nine embedding-cache failures belonged to the separate historical local run, not CI exclusions. C admitted inventing the suffix of a partially checked hash, then corrected it. The corrected INDEX/mirror blob `cef44dee613f016ba849ae742d837411971bb6e5` at `04940bca` is independently verified. Exact identities must come from source/tool output; these findings do not establish motive or obstruction.

Next on C's research line: reconcile the twelve-mutation inventory, add signed-value/non-assertion controls, harden the research runner, then continue explicit typed-result normalization. Keep this separate from ChatGPT Work's concurrency/history/browser-consumer line and Thraine's Fountain telemetry. No original C artifact, production policy, frozen specification, defect classification, merge authority or Gate 0 state changes through this review. A successful documentation CI or a finished fixture does not make NEX complete.


## §178 — Communication checker v2: corrections accepted after independent review (30 November 2026)

**Research:** `research/NEX_REPLY_COMMUNICATION_PROBE_V2_CORRECTIONS_2026-11-30.md`. This responds to §177. The v1 artifacts of §174 stay byte-identical.

**Artifacts** (research, not CI-collected), run on `997d8dac`:
- `research/experiments/exp_reply_communication_probe_v2_2026_11_30.py`: **20/20**;
- `research/experiments/exp_reply_communication_mutations_v2_2026_11_30.py`: **15 mutations, all killed; 20/20 tests killed by at least one**.

**Corrections:**
- **v1 defined 12 mutations, not the 13 claimed** in §174, Supplement 97, the handoff, the v1 note and on #506. The correct v1 statement is: 16 tests pass, 12 mutations, all killed.
- **Two v1 false positives are fixed:** a signed wrong answer (`-555`, and U+2212) is now `inconsistent`, and a question ("Is the result 555?") is now `indeterminate` / `question_not_assertion`.
- **Exponent notation** (`5.55e2`) now abstains instead of being tokenized to `5`.
- **The v1 tokenizer is now mutation MK6**, killed by both signed controls.
- **Scope wording corrected:** *this* checker handles a narrow form. Deterministic normalization and restricted grammars are untested directions, not ruled out. The real-reply abstention rate is UNKNOWN.

**Runner v2:** it refuses a dirty checkout (exit 3) and aborts on an unclean baseline or collection error (exit 2). It reads JUnit XML, separates failures from errors, and checks each restore by SHA-256. Its count is `len(MUTATIONS)`. All three abort paths were self-tested.

**What remains:** a `consistent` verdict means only that the sole signed numeric claim equals the verified string with no abstention cue. It does not establish that the sentence asserts the answer. The question cue over-abstains. `+555` and `555.0` remain false inconsistents (untyped results).

**Next:** a typed-result normalization probe (signed finite `Decimal`, decimal and exponent forms, declared units, abstention otherwise).

No production code, prompt, schema, store, authority, approval or frozen-specification change. Phase 0 / Gate 0 remains pending.


## §179 — Exact numeric values and whole-reply grammar, with independent v2 runner review (30 November 2026)

The founder requested continued work and relevant persistence after the C assessment. The assessment remains in `research/NEX_REPLY_COMMUNICATION_PROBE_INDEPENDENT_REVIEW_2026-11-30.md`, unchanged from `98cff6a9` through C's `a615b2ee` continuation. The new independent experiment is `research/NEX_TYPED_NUMERIC_COMMUNICATION_CONTRACT_2026-11-30.md`, with a separate script and complete JSON receipt under `research/experiments/exp_typed_numeric_claim_contract_2026_11_30.*`. C's v1/v2 artifacts are unchanged.

The explicitly fixture-supplied contract is a confirmed, dimensionless, finite exact decimal and a whole reply of `The result is NUM` with an optional final period and outer ASCII whitespace. Exact Decimal comparison recognizes `+555`, `555.0` and `5.55e2` as equal to `555`; it preserves the difference in `555.0000000000000000000000000001`. It never removes input operands. Unknown type/unit/verification or invalid results prevent comparison; unsupported sentence forms abstain. The explicit exponent, coefficient, token and reply limits are research choices, not runtime policy.

**Measured:** 54 helper cases, 12 in-memory falsifiers and 12 real-route cases pass. The unchanged #505 route at `997d8dac1a2272ba2a8219f2a966a1bda84abba8` executes the real Python tool once per case, which returns `555`; deterministic model replies are asserted against the HTTP and stored text. C v2 still labels the unpunctuated question, reported speech, unit suffix, ratio and second-assertion fixtures consistent; the new whole-reply grammar abstains. A reply of `15` is classified different instead of disappearing as an input operand. These are controlled observations, not a real-model error-rate estimate.

Independent execution reproduced the first full receipt byte-for-byte. The final revision only clarifies two metadata keys and two falsifier labels, and adds route-case inventory assertions; final 54/12/12 results match after those metadata/label/hash adjustments. Script SHA-256: `17ed9f9d5fc45934cfc4a98fc229c8da0d6c17f7b225522e2c0ba03ed82ee219`; JSON SHA-256: `190ad9a4a65dd89873312284f9549676f447c18196654b99ad6455b36e52bfc7`. Source hashes and runtime cleanliness are checked. The check runs after response/storage and adds no verification trace event. Neither operation attribution nor production enforcement follows from a matching value.

### C v2 runner: reported failures versus assertion-supported evidence

The original v2 probe independently passes 20 cases. The original runner reports 15 kills and 20 tests affected, matching §178's report. Actual retained JUnit results qualify that interpretation: 43 AssertionErrors and two TypeErrors, with at least one assertion failure for 14 mutations and assertion coverage of 19/20 tests. MP3a is TypeError-only; MP3b has one assertion and one TypeError. The affected test is `test_numeric_claim_values_would_leak_if_stored_as_numbers`.

Separate synthetic controls confirm dirty-checkout refusal, baseline assertion/collection aborts, and mutation-child collection errors being labeled ERROR. A call-phase RuntimeError is instead a JUnit failure and can be counted KILLED; an all-skipped baseline is accepted. Thus the guards distinguish JUnit failure from collection/setup error, not assertion failures from every execution exception or passed tests from skipped cases. Preserve the fifteen-entry inventory and distinguish these controls from the original matrix. The retained `research/experiments/exp_reply_communication_v2_runner_review_2026_11_30.py` and matching JSON document both observations; C's scripts are not rewritten. A separate in-memory prerequisite assertion makes MP3a fail explicitly on an integer output instead of through TypeError: 20-case baseline, one shape AssertionError under MP3a, zero TypeErrors. That strengthened control is outside the original matrix.

### Exact predecessor CI and next seam

At `a615b2ee`, workflow [46370041601](https://github.com/kron777/Nex_v5.0/actions/runs/46370041601), job `141684516975`, passed **3,079 tests, 7 skipped, 5 xfailed, 86 subtests** in 160.12 seconds. Actual checkout was synthetic merge `1c1351e26f8d728de36927164353b598874b0158` into documentation base `a5648e35ba71a949259a50a898845f66ec834431`. Sandbox, baseline and mind-map passed with zero intentional deselections; existing missing-doctrine/P13 warnings remain. That CI does not invoke the standalone research experiments, and it is not a receipt for this new continuation.

Next: equal-valued results from distinct operations, with deliberate post-hoc cross-wiring, to distinguish numeric equality from result-to-operation association. No production verifier, prompt/schema/store change, phase advance, merge or frozen-specification change. Gate 0 remains pending. See manual Supplement 102 and the backlog's verified-execution/communication evidence gap.


## §180 — Equal values, different operations: post-hoc evidence association (30 November 2026)

The next experiment is complete: `research/NEX_EQUAL_VALUE_OPERATION_BINDING_2026-11-30.md`, with `research/experiments/exp_reply_operation_binding_2026_11_30.py` and its JSON receipt. The unchanged #505 runtime executes two real calculations, `15 * 37` and `111 * 5`, each returning `555`. Both deterministic replies are returned/stored as `The result is 555.`. Calls are sequential, with separate temporary databases and one actual tool invocation each; all original route traces remain unchanged.

After the routes finish, six evidence pairings vary only the supplied execution event and captured result. C v2's unchanged helpers report confirmed/consistent for all six: two own pairings, foreign execution, foreign capture, both foreign, and a pooled capture list whose last entry belongs to the other turn. The observer's reexpression of C's existing event-name/digest predicates also accepts all six; the original C ancestry test is not itself rerun against altered input.

The fixture-owned identity observer labels the two own pairings bound and the four mismatches not_bound. B's execution ID is absent from A's output ancestry, but pairing B's capture with A's own execution preserves that ancestry. Capture ownership therefore needs separate evidence from execution/output reachability. The fixture derives its ownership labels from verified isolated single-call captures, actual arguments, ToolResult.input and input/event identities; production ToolResult has no new request/trace/execution field.

A value-only identity falsifier causes **4 explicit AssertionErrors / 2 passes / 0 execution errors**; the restored observer again passes all six. Independent source/receipt review found no blocker, and root reproduction confirms the two actual tool calls and six pairings. Script SHA-256: `f691f92c582fd27f3e728c8f47234315fa01a59b8aafac73159b7754a107586c`; retained root JSON SHA-256: `1941bc4dc7416c225a350c011c6bba72d0a8cfc6a928946ab7cd6d79bdf92867`. Runtime source hashes and exact checkout cleanliness are verified; zero guarded Python socket connection attempts were observed. Receipts contain actual generated IDs/timestamps, so reproduction is semantic rather than byte-identical.

These are deliberately mismatched post-hoc ownership records, not an observed wrong numeric reply or runtime cross-talk. The strict observer is fixture-only. No retries, concurrency, multiple tools in one route, model uptake, native browser or audio are measured here. Next review: reuse the existing selected/rejected retry evidence before adding any further composition case. No runtime/authority/frozen-specification change; Gate 0 pending. See manual Supplement 103 and the communication evidence gap in the backlog.


## §181 — Correct delivery, failed assistant storage and the next history reader (30 November 2026)

Review of #510 at `45ecc9a3dda39e73a77a415c6d00ec52eb421d8b` confirmed that its equal/worse provenance-retry cases already preserve the correct original answer, rejected-candidate marker/digest and exact sanitizer parent. A duplicate composition case was therefore unnecessary. The continuation instead examines a selected correct reply whose assistant INSERT fails. See `research/NEX_CHAT_REPLY_STORAGE_HISTORY_2026-11-30.md` and `research/experiments/exp_chat_reply_store_failure_2026_11_30.py` with its complete JSON receipt.

The two paired cases use unchanged exact #505 `997d8dac1a2272ba2a8219f2a966a1bda84abba8`; all six examined runtime files match #510. In each, A's actual Python tool returns 555 and its deterministic correct reply is delivered with HTTP 200 and tool_used=python_exec. The control commits the assistant row. The fault case raises only at A's assistant Writer.write entry before delegation to the real writer; that assistant row is absent. All other ordinary writes remain real.

Generic output metadata.status remains produced in both. Separate assistant_store_status is committed versus failed, assistant_message_id is the actual row ID versus null, and only the control has the committed assistant-writer event in its exact output parents. The original selected candidate remains the sanitizer parent and the real tool execution remains in output ancestry in both cases. The HTTP response exposes neither store-status nor assistant-row ID.

Next request C shares the session and explicitly enables memory. Its actual captured history block contains A's question and answer in the control, and only A's question after the injected failure. The captured prompt digest/UTF-8 length match the trace. C has no tool call; both its user and assistant writes commit. Its reply is fixed, so this establishes transcript transport rather than model uptake. Absence of A's original tool wrapper is separately checked across all C model messages; no broader absence claim is made about every context surface.

**Measured:** two passing cases, four real route calls, two real tool executions and four deterministic model callbacks. Independent execution and root reproduction agree on semantic results. The script SHA-256 is `e80584f239a99cb8c4948d05d60382f8874f5b9b240c8fce982364589feac707`; retained root JSON SHA-256 is `fff8ef05b279765bef6389dec4ee5aeda9180b3b3775e80d17863b57ab4db4e7`. Runtime source/checkouts remain unchanged; no research trace event is added; zero guarded Python socket connection attempts were observed. Generated IDs/timestamps vary, so reproduction checks exact relationships and outcomes.

This is a pre-delegation fixture exception, not an actual SQLite/disk/commit-then-error reproduction. The successful-delivery/failed-persistence contract remains unresolved. No retry, rollback, schema, HTTP-status or warning policy is selected. Next read-only seam: conversation reload/history consumers; native-browser limits remain in force. Phase 0 / Gate 0 unchanged. See manual Supplement 104 and the backlog's communication/persistence evidence entry.


## §182 — Recent-message GET and unchanged polling-source consumer (30 November 2026)

The continuation after §181 is retained in `research/NEX_CHAT_RECENT_SOURCE_CONSUMER_2026-11-30.md`, with adjacent `research/experiments/exp_chat_recent_consumer_2026_11_30.py`, `exp_chat_recent_consumer_source_2026_11_30.cjs` and complete JSON. Three controls pair ordinary successful storage, ordinary assistant-write failure before delegation, and an explicitly seeded internal-session message. The successful control prevents an incorrect attribution of every missing ordinary replay to the failed write.

The real server executes two chat POSTs, three recent-message GETs and three page GETs, using temporary canonical writers/readers, two real Python tools and fixed model replies. Recent GET row counts are **2 / 1 / 1**. All three fresh server HTML responses contain an empty chat-log. Python parses that HTML; no native page or browser is loaded.

Actual GET bodies then feed unchanged, pinned apiFetch/esc/appendChat/polling excerpts in a minimal Node element model. Exactly one registered polling callback executes per case. Modeled append counts are **0 / 0 / 1**, and final cursors are **1700000000 / 1700000000 / 1700000005**. The source-generated URL and actual GET both use since=1699999950, derived from a fixture clock of 1700000010. Body hashes, request paths, cursor movement, element properties and harness violations are checked; the internal positive control exercises the path that the source's silent catch could otherwise conceal.

The polling source admits only internal_ session rows; ordinary rows advance its cursor but are not appended, even when stored successfully. This is source-model behavior, not native-browser reload or session restoration. The seeded positive row is not a running internal producer. Equal-timestamp payload ordering is not asserted; no second poll, late arrival or newest-50 completeness case runs here. browser_verified=false and full_app_executed=false remain explicit. Python connection guards observe zero attempts; Node fetch transport is mocked and not network-monitored.

Independent execution and root reproduction are byte-identical. Python SHA-256: `d869c27dde15abf7f0f894953d49f963a982370806343a44c23825f4f884f7e1`; Node SHA-256: `78609285040e69dffdf4c87fac5faee264b7829456b9cf684e61938f8e23a36f`; JSON SHA-256: `09d8ea790d408d2e61e3563665b072cc469bfc2288f551426859cc1a815812ae`. The route, app.js and template pins match both exact #505 and main b0b1171d; the runtime checkout remains clean. Earlier Node and storage artifacts are unchanged.

The origin commit `b1e588fc45a4cf9253148590ecc8adb4974de7a1` (16 May 2026) was read: this feed was introduced to surface NEX-initiated messages. It does not supply an approved ordinary-history restore, completeness, tie or pagination contract. Next: two polls with a late internal row at the already-observed timestamp T versus T+1, preserving one source context and checking actual DB/GET/append observations. This remains a source-supported hypothesis; rows already included in a batch at equal timestamps are not excluded by the append condition. A newest-50 boundary is a separate later case. No cursor/remedy/policy selection follows from this checkpoint.

### Completed predecessor CI

Published `39cccfd340d2f9c5c00155965a13e985dc2255dc` passed workflow [46376697662](https://github.com/kron777/Nex_v5.0/actions/runs/46376697662), job `141705789232`: **3,079 passed, 7 skipped, 5 xfailed, 86 subtests**, 199.54 seconds, zero intentional deselections. Actual checkout: synthetic merge `4d9d7ea700dd20e48a3bfecaa68485907184443d` into documentation base `a5648e35ba71a949259a50a898845f66ec834431`. Sandbox, baseline and mind-map passed; map 30 nodes / 0 unverified / 12 dark / 2 blocked, retaining missing-doctrine/P13 warnings. Published 39cccfd and reviewed local c759346 share tree e587e05d19b212f35d2833c50080ce5556394c80. This is the predecessor's receipt, not this additive continuation's CI or execution of standalone research modes.

See manual Supplement 105 and the backlog's recent-message consumer entry. Phase 0/Gate 0, frozen specifications and native-browser access boundaries remain unchanged. NEX is incomplete; the next bounded task is explicit in the handoff.


## §183 — Two-poll late-arrival extracted-source model (30 November 2026)

See research/NEX_CHAT_LATE_ARRIVAL_EXTRACTED_SOURCE_MODEL_2026-11-30.md. Full isolated checkout and Flask execution were blocked by unavailable GitHub DNS and missing Flask in this environment. A narrower three-case model runs the extracted handler's unchanged SQL on committed temporary SQLite rows, with request/Reader/writer/jsonify adapters and two callbacks in one unchanged, hash-checked Node source context. Late equal T: first/second returned rows 1/0, cumulative appends 0/0, both rows committed by poll 2; T+1: 1/1, 0/1; equal row already in first batch: 2/0, 1/1. Actual source cursor determines the second modeled request. All three cases pass twice with byte-identical local receipts. This is neither actual Flask GET nor canonical storage nor native-browser evidence. The actual two-poll experiment remains pending. Producer inspection incomplete; no new production defect or remedy; LIMIT-50 separate. Predecessor #506 f141311b CI job 141717469708 succeeded (run 46380283130; prior PR receipt records 3,079 passed/7 skipped/5 xfailed/86 subtests, actual synthetic merge 29f4a86f20286576116a1abcc40d35fb4fcb630e into a5648e35). Gate 0 pending.


## §184 — Actual two-poll late-arrival control and producer review (30 November 2026)

The queued application-level task is complete in `research/NEX_CHAT_CURSOR_LATE_ARRIVAL_2026-11-30.md`, with adjacent Python/Node/JSON artifacts under `research/experiments/exp_chat_cursor_arrival*`. The separately published `9b284490` extracted-source model in §183 remains intact; its missing-Flask/fresh-checkout limit belongs to that environment and is not attributed to this execution.

Three controls execute six real Flask-test-client GETs over canonical temporary Writers/Readers. Rows are deliberately seeded; zero chat POSTs, model callbacks or tools run. Each case preserves one Node VM and lexical cursor across two completed callbacks. The unchanged source generates the URLs; the bridge services those exact URLs through the real GET and returns actual body bytes/hashes. A late insert occurs only after the first callback completes, and the real Writer return plus separate Reader confirm the row before poll two.

| Control | Poll 1 / poll 2 GET rows | Cumulative appends after poll 1 / poll 2 | Final cursor |
|---|---:|---:|---:|
| Internal row committed after poll 1 at T | 1 / 0 | 0 / 0 | 1700000000 |
| Internal row committed after poll 1 at T+1 | 1 / 1 | 0 / 1 | 1700000001 |
| Internal row at T present before poll 1 | 2 / 0 | 1 / 1 | 1700000000 |

Both rows remain committed and Reader-visible by/after poll two in every case. The late-T observation is omission from this GET/source-consumer pass, not deletion or demonstrated permanent loss. The third control appends one element in the first poll and zero new elements in the second; table counts are cumulative. Raw SQL order is retained, with no tie-order assertion or all-permutations claim.

Root and independent reproduction match the complete retained JSON byte-for-byte: `73adc892a18cea23c236e315aa59e7c1252f883a990bc98cb43ddd5960a2061a`. Python SHA-256: `aefe97f5f1e02cdc03f3254e2df864f8632178d6eda5a3b2d611e8609ac79227`; Node: `e0b842a3f1a7868023f09c576c47e11909dbb22a7b4f7b1d67873e53e8cc02f4`. Runtime pins and clean checkout are preserved; states close successfully. Source/model/transport boundaries remain explicit: no native browser, full app, live producer rate, network-isolation or model-effect evidence. Unsafe output locations are refused before execution; receipts are created exclusively.

Upstream review located internal_focus_loop and internal_daily_life producers using canonical Writer batches and integer-second timestamps captured before delegation. Ordinary chat rows share the global query window. The inspected endpoint has one production caller, refreshChatRecent; other messages-table readers use separate queries. This is source wiring, not evidence of current host activity. No approved completeness/late-arrival/pagination contract was located in the inspected feature evidence. Next distinct task: one internal T+1 row with 49 versus 50 newer ordinary rows, using distinct timestamps and the actual consumer. LIMIT-50 behavior remains unexecuted here; no cursor/remedy/production policy is selected. See manual Supplement 107 and the current handoff.


## §185 — Additive v3 runner, actual exception evidence and output integrity (30 November 2026)

The accepted v2 qualifications are implemented in a separate instrument, `research/NEX_REPLY_COMMUNICATION_V3_RUNNER_2026-11-30.md`, with runner/qualification scripts and complete JSON receipts under research/experiments. C v1/v2 and the original 15-entry inventory remain byte-identical. The inventory is imported from its pinned original, not revised to remove inconvenient outcomes.

The original v2 probe has a complete 20-pass baseline. Actual pytest exception objects and setup/call/teardown reports yield **13 KILLED, 1 MIXED and 1 ERROR**; the matrix correctly exits **1**. MP3a is TypeError-only; MP3b contains an assertion plus TypeError. Counts remain **43 AssertionErrors / 2 TypeErrors**, assertion evidence in 14 mutations and 19/20 tests. Raw assertion_supported is evidence presence, not a clean-kill verdict; non-call failures and invalid/incomplete reports remain ERROR even if an assertion is present.

The baseline requires all collected tests and all phases to pass; empty, skipped, partly skipped, xfailed, uncollectable and malformed runs are refused. Mutants must retain exact test identities. A message containing “AssertionError” does not establish its actual exception type. Real subprocess exit status is kept distinct from the report's claimed status. Runtime edits are restored byte-for-byte; source pins/checkout cleanliness and original v2 hashes are checked. New-file output paths outside the runtime are required before any execution; unsafe paths are refused without writing there.

Independent and root full reproduction agree on 15 synthetic process controls, five malformed/contradictory report assessments and four actual CLI refusal controls; the qualification driver exits 0. The immutable full matrix separately exits 1 for its two non-clean outcomes. Runner SHA-256 `08cfa9dc6d4c646dbcd4050af7b32592d912b2225ea7358725841dc23ddc51c2`; driver `15c04984575254b1303626ab641ec7e7a5d44e33b2f778d1faaad0f81bc68892`; root matrix JSON `a7e6060c0807e39bcb32d123eb48a58374e49ca13b02cc999252ccb6e80bf2da`; control JSON `f1e8313e48c96eab7695b5ffa8318204d95b19218382e3bcfa90cac5eb156507`. JUnit/log timing and paths vary across runs; semantic classifications and exact source identities are reproduced, not byte-identical full receipts.

Development lesson: study the observer when labels stand in for actual events, and include its final output write in integrity checks. A stored row, a query-selected row, cursor advancement and a rendered element are different observations. Parallel continuations must refresh heads, retain ownership markers, preserve concurrent evidence and distinguish narrower models from full application fixtures. The separately retained typed-numeric probe already covers C's proposed normalization study; do not duplicate it. See manual Supplement 108.

### Completed publication-parent CI

The concurrent parent `9b2844906e724faa9db07489dcc9a5492fc10c30` passed workflow [46387437273](https://github.com/kron777/Nex_v5.0/actions/runs/46387437273), job `141741204740`: **3,079 passed, 7 skipped, 5 xfailed, 86 subtests**, **172.00 seconds**, zero intentional deselections. The completed log confirms actual synthetic merge `0850e9ff1eeae041de318d96c9168534746db3a3` of that head into documentation base `a5648e35ba71a949259a50a898845f66ec834431`. Sandbox/baseline/mind-map passed; map 30 nodes / 0 unverified / 12 dark / 2 blocked, retaining missing-doctrine/P13 warnings. This is the parent's CI, not this additive publication's CI or execution of the standalone research CLI modes.

The frozen register, runtime behavior, authority hierarchy and Phase 0/Gate 0 remain unchanged. NEX is incomplete. The real two-poll task is characterized; the newest-50 boundary and the intended delivery contract remain open.


## §186 — Initial recent-message window: initialization cutoff versus first virtual tick (30 November 2026)

See research/NEX_CHAT_INITIAL_WINDOW_SOURCE_MODEL_2026-11-30.md. Work owns the actual newest-50 fixture; the parallel continuation instead tested a distinct initialization question using the unchanged hash-pinned JS excerpts and extracted SQL with a fresh temporary Node SQLite database, virtual timer and minimal element model. Full checkout unavailable (DNS failure; no Flask). This is not actual Flask, canonical storage, actual HTTP, native browser or live-host evidence. Full app.js inspection locates one interval registration and no immediate invocation in the polling block. Reuse §184's producer/shared-reader/alternate-path map.

Two cases/four callbacks per execution, repeated twice with byte-identical JSON. With five internal rows at T−1, T, T+1, T+60, T+74, initialization at T+60 sets cursor T; before first virtual tick T+75 zero requests, first selected/appended IDs 5,4,3. A fresh context initialized at T+75 sets cursor T+15; before its first virtual tick T+90 zero requests, first selected/appended IDs 5,4. Both retain all five committed rows and end at T+74; second requests use that cursor, select no rows and append zero new elements. Thus cutoff is fixed at initialization until row advancement, not recomputed from first/second tick wall time. Strict timestamp boundary and positive controls are explicit; no native reload, permanent loss, actual browser timing or delivery contract inferred. The cap is not approached.

Script SHA-256 f53c52826a796587611d737514802e9765312dff74ef3899c31643023591ac6e; complete receipt 1fcb159a386a9a1796cfef39c125509ff972b042a27a908475ebb46c03f9d403, under research/experiments/chat_initial_window_2026_11_30/. Node v22.16.0 / SQLite 3.49.1. Retained prior excerpt blobs match local bytes. Local reproduction only, not independent or CI.

Publication-parent CI independently rechecked: d3c73dace31458dce344607a77264fed2b2573e7, workflow 46390048677/job 141749945422, completed actual synthetic checkout 44105b9d46d2a567cf5ca794b17b68b9288a3ae8 into a5648e35ba71a949259a50a898845f66ec834431; 3,079 passed, 7 skipped, 5 xfailed, 86 subtests in 198.49s, mind map 30/0/12/2. This is parent CI, not collection/execution of the standalone source model. See Supplement 109. Actual application initial-window characterization remains open; Work-owned newest-50 separate. No change to frozen authority, runtime or Gate 0.


## §187 — Stored internal row versus the global newest-50 query window (30 November 2026)

The separate cap task is complete in `research/NEX_CHAT_RECENT_QUERY_WINDOW_2026-11-30.md`, with Python/Node scripts, full JSON and independent output-refusal evidence under `research/experiments/exp_chat_recent_limit50*`. All rows are committed before poll one, all timestamps are distinct, and fixed browser-model time T+60 initializes the unchanged cursor at T. One internal row at T+1 is paired with 49 or 50 newer ordinary rows. This separates query capacity from late arrival, tied ordering and initialization cutoffs.

| Observation | Real GET rows, polls 1 / 2 | Cumulative appends | New appends | Final cursor |
|---|---:|---:|---:|---:|
| Original LIMIT 50, 49 ordinary rows | 50 / 0 | 1 / 1 | 1 / 0 | T+50 |
| Original LIMIT 50, 50 ordinary rows | 50 / 0 | 0 / 0 | 0 / 0 | T+51 |
| Temporary LIMIT 51, 49 ordinary rows | 50 / 0 | 1 / 1 | 1 / 0 | T+50 |
| Temporary LIMIT 51, 50 ordinary rows | 51 / 0 | 1 / 1 | 1 / 0 | T+51 |
| Restored LIMIT 50, same overflow DB/Reader | 50 / 0 | 0 / 0 | 0 / 0 | T+51 |

Five observations use four seeded canonical database fixtures and ten actual Flask GETs, with zero POST/model/tool calls. Each observation has one persistent source VM across two callbacks. Source-generated URLs, actual body bytes/hashes, callback/JSON completion, exact row properties and retained database rows are checked. The restored observation reuses the falsifier overflow DB/Reader with a fresh VM. All rows remain stored after both polls; no permanent-loss or universal-unavailability claim follows.

An in-memory wrapper changes only the exact recent SQL from LIMIT 50 to LIMIT 51, intercepting exactly two intended queries per mutant and delegating other reads unchanged. Every observation, final snapshot, restoration and state cleanup completes before assessing the original-limit expectation. Four assessments pass; only the overflow falsifier raises the dedicated actual AssertionError for internal-ID inclusion and cumulative appends. Setup, transport, cleanup or other validation exceptions cannot count. The overall characterization exits 0. The cap change is a discriminator, not a selected repair.

Author/root/independent complete JSON is byte-identical: `4d76857c533f7cb31be0344fad794eb41f7d1c6e47699346f312dca6447600c5`. Python SHA-256 `ffcb685553ae763a4ef5ba4619ae9f34c1368439497242a4836204c43d0a8323`; companion Node retains predecessor bytes `e0b842a3f1a7868023f09c576c47e11909dbb22a7b4f7b1d67873e53e8cc02f4`. Three independent CLI refusal controls preserve runtime/existing/symlink destinations before evidence creation; guard receipt `f592e863530f2cc196fd0e1013cb598dd122e39007d75f0af9fc378c474c9e98`. Source/instrument hashes, clean runtimes and successful state closure are verified. The post-seed write schedule is explicitly a source statement, not a measured Writer-call counter.

Source-path review separates direct sendChat placeholder updates, ordinary-session model history and internal polling. Diagnostic/memory/metric readers can still read stored internal content; no alternate automatic chat-log recovery path or approved complete-delivery/recovery/pagination/exactly-once contract was located in the inspected evidence. Actual host state and external consumers remain unknown. Node element properties are not native-browser/full-app/real-timer evidence.

The concurrent §186/458dac99 initialization model remains unchanged. Root independently replayed it on Node v24.22.3/SQLite 3.54.1, agreeing on every source/model/case value; only Node/SQLite version fields differ from its original v22.16.0/3.49.1 receipt. Separate new receipt: research/experiments/chat_initial_window_2026_11_30/independent_root.results.json, SHA-256 `e61589f3540411169f60e4eb7d205514162882bcef59a54a7e170cd2a4731ec7`. This does not turn its extracted model into actual Flask execution.

Publication parent `458dac99a669645bd4845a1299d078b1b4ba1e85` passed workflow 46396739108 / job 141772560217: actual tested merge `3804dee1899616d5fccf89cb8e39d0d6659a2c0d` into documentation base `a5648e35ba71a949259a50a898845f66ec834431`; 3,079 passed, 7 skipped, 5 xfailed, 86 subtests in 204.40 seconds; zero intentional deselections. Sandbox/baseline/mind-map pass, map 30/0/12/2 and retained doctrine/P13 warnings. This is parent CI; standalone execution and the new publication's CI remain separate.

Next active task: serialized versus overlapping recent-message callbacks, one internal row, actual source-generated requests and controlled response release order. It is assigned and in progress, not measured by this cap fixture. Preserve active ownership and refresh the remote before work/publication. See Supplement 110. NEX remains incomplete; no runtime, delivery policy, frozen authority, merge or Gate 0 change.


## §188 — One stored row, two outstanding polling callbacks (30 November 2026)

`research/NEX_CHAT_POLL_OVERLAP_2026-11-30.md` and adjacent `research/experiments/exp_chat_poll_overlap*` artifacts complete the already assigned overlap task. Three fresh canonical database cases each seed one internal row at T+1; fixed source-model time T+60 sets initial cursor T. Six actual Flask GETs execute, with zero chat POST/model/tool calls. Each case keeps one unchanged polling-source VM and lexical cursor across two registered-callback invocations.

| Schedule | Source request cursors, requests 1 / 2 | Returned row IDs, requests 1 / 2 | Completion order | Cumulative appends after each completion | New appends per completion |
|---|---|---|---|---:|---:|
| Serialized | T / T+1 | [1] / [] | 1 then 2 | 1 / 1 | 1 / 0 |
| Overlap, request-order release | T / T | [1] / [1] | 1 then 2 | 1 / 2 | 1 / 1 |
| Overlap, reverse release | T / T | [1] / [1] | 2 then 1 | 1 / 2 | 1 / 1 |

Final cursor is T+1 in every case, and exactly one stored message remains. Two distinct modeled elements carry the same row in each overlap case; this is not a duplicated database write. Request columns use invocation order, while append columns use completion order. In reverse release, element 1 belongs to callback 2 and element 2 to callback 1. These callback/element labels are instrument ownership labels, not production trace IDs.

Both source fetches are checkpointed as outstanding before either response reaches Node. Flask calls themselves execute sequentially, with actual responses buffered in Python; no server-side concurrency is claimed. Response availability, json() invocation, raw body release, parsing in its owned promise continuation, source append and callback completion are separately observed. Actual source URLs, response bytes/hashes and row identities are checked. Assertions outside the silent polling catch require exactly two requests, JSON consumptions and completions, no pending work and exact modeled element ownership/properties.

The serialized control generates its second URL after the first cursor update and returns no second row. Overlap instead retrieves the same row twice before either response is consumed; the later callback still appends even after the other updates the cursor because append eligibility is separate from timestamp advancement. The source's 15000 ms interval is registered but callbacks are manually dispatched. This is a controlled source schedule, not native-browser timing, a latency distribution, full-app execution or live-host frequency.

Author/root/independent full JSON is byte-identical: `887151dcf00357173815e6d4212e717731d73a31e440d15c8ba38a460df080d7`. Python SHA-256 `1c3a9d15f8f6e64f6f6b88d5383b86086960753f7c5b0833dc039154a88f4f15`; Node `3ebcb1fe0fda20fc709ff141b5c927198ebc876fbf6c19e124e89de02efca7be`; separate review/refusal receipt `882e9a8e05c9b3849688785f055aa58a1d44e53767fbd84b8203459bf1d86516`. Three CLI refusal controls exit 3 before fixture setup and preserve runtime/existing/symlink destinations. Final receipts are created exclusively. Runtime and instrument pins, successful cleanup and clean checkouts are verified; all predecessor artifacts remain unchanged.

Publication parent `8ac1fd3f888be14baf9d9607ad22abee2f12a2a4` passed workflow [46399441985](https://github.com/kron777/Nex_v5.0/actions/runs/46399441985), job `141781772172`. Root and independent completed-log review confirm actual tested merge `cdf0188a5e8a8b016b50c3119a2b51b9b5ea7fa7` into documentation base `a5648e35ba71a949259a50a898845f66ec834431`: **3,079 passed, 7 skipped, 5 xfailed, 86 subtests**, **206.48 seconds**, zero intentional deselections. Sandbox/baseline/mind-map checks passed; map 30 nodes / 0 unverified / 12 dark / 2 blocked, with existing missing-doctrine/P13 warnings. This is the parent's CI, not the new publication's CI or execution of standalone research CLI modes.

Next bounded task: reuse initialization model case A with the actual route and one precisely injected recent-query exception. Compare successful polling at virtual T+75/T+90 with a first HTTP 500 and restored second GET. The prediction is unchanged cursor T after failure, then actual second URL since=T returning IDs 5, 4, 3; the successful baseline returns those first and none second. Because apiFetch rejects non-OK before json(), the failed callback must record one fetch and zero source JSON calls/consumptions. Preserve five rows at T-1, T, T+1, T+60, T+74, one context per case, real canonical storage and explicit restoration. This is queued, not executed here; no automatic retry or recovery promise follows. See Supplement 111/current handoff.

The newest-50, initialization, late-arrival and direct-send-order studies retain their separate boundaries. No approved exactly-once display/recovery contract or deduplication/scheduling remedy is selected. Phase 0/Gate 0, frozen authority and native-browser restrictions remain unchanged; NEX is incomplete.


## §189 — Post-cursor display-failure source model (30 November 2026)

See `research/NEX_CHAT_POST_CURSOR_DISPLAY_FAILURE_SOURCE_MODEL_2026-11-30.md`, script and complete receipt under research/experiments. Separate from Work's active actual recent-query failure/restoration. With a modeled successful 200/JSON response [2,1] at T+2/T+1, unchanged frontend advances cursor to T+2 before append. Normal first appends [2,1]; an injected before-appendChild throw leaves []; a scrollTop throw after insertion leaves [2]. Both throws abort remaining batch. A new row 3 at T+3 is returned/appended on second callback; old IDs are not replayed in that observation. Final arrays [2,1,3], [3], [2,3]; all fixture rows retained. Exact source ranges match app.js blob d31f136b582b4166c77a66456aedf9b132f7096f. Two full JavaScript model executions agree; 12 callbacks total, zero actual HTTP/SQL, no native browser, no independent review. Synthetic fetch/row/element adapters and manual dispatch, not canonical storage or actual GET. Standalone wrapper authored but not separately executed. Actual application post-cursor display-failure fixture remains open; Work's query failure remains distinct. No policy, remedy or new defect classification selected. Gate 0 pending.

Parent 0bed696e9d35ac165f1829f650eef9d1a8a5fe91: re-read CI job 141788277991, workflow 46401330940, actual checkout bcadc91477bfb7b05fcd7f36ccb4372890036eaa into a5648e35ba71a949259a50a898845f66ec834431, 3,079 passed / 7 skipped / 5 xfailed / 86 subtests in 172.91 s; mind-map 30/0/12/2, retained missing doctrine warnings. New publication CI separate. Preserve previous artifacts and active Work ownership.


## §190 — Query failure before cursor advancement, restored polling, and diagnostics (30 November 2026)

[Full report](research/NEX_CHAT_QUERY_FAILURE_RESTORATION_2026-11-30.md) and adjacent exp_chat_recent_query_failure artifacts complete the assigned actual-route restoration experiment. The exact #505 runtime uses canonical temporary Readers/Writers and unchanged extracted frontend functions in one persistent VM per case. Rows 1–4 carry timestamps T−1/T/T+1/T+60 before initialization at virtual T+60; row 5 at T+74 is Writer-committed after source readiness and before callback one. Registered callbacks are manually dispatched at virtual T+75/T+90.

| Control | Actual recent statuses | Source request cursors | Response IDs | Source JSON calls | Cursor after callbacks | Cumulative appends |
|---|---|---|---|---|---|---|
| Success | 200 / 200 | T / T+74 | [5,4,3] / [] | 1 / 1 | T+74 / T+74 | 3 / 3 |
| One exact-query failure, then restored Reader | 500 / 200 | T / T | Error / [5,4,3] | 0 / 1 | T / T+74 | 0 / 3 |

All five rows remain Reader-visible. New appends are 3/0 and 0/3 respectively. Four source-driven recent GETs and two observer-requested /api/errors/recent GETs make six actual Flask test-client GETs, with zero observed chat POST/model callback/tool execution calls. The diagnostic baseline has no events; the failure returns its exact actual gui.server ERROR event, including timestamp/traceback, and the real disk sink records it at a fixture-owned destination. This is diagnostic transport, not observed GUI display.

The failed source apiFetch sees the real 500 status and rejects before json(). Python alone inspects the retained error body; Node gets status/hash metadata with zero source body consumption. A disclosed pass-through tap returns the original apiFetch promise unchanged. Reader bound-method/receiver/function/code restoration is directly asserted before callback two; Python record(exc=e) identity is source-established, not dynamically measured. The restored successful body is byte-identical to the baseline first body.

Author/root/independent runs agree on every deterministic field. Full raw receipts retain actual times and traces; eight validated error-evidence leaf differences are preserved in two raw-diff files. Shared declared semantic digest is 3a632aa6aff21b7df68a12eac95f5e15895aeda46847d24b8ed377d1021f1309. Independent validation checks the complete raw serialization, event/log membership and a stricter projection. Three output refusals exit 3 before evidence setup. All runtime files/directories/symlinks, including ignored paths, remain unchanged. The real error sink is isolated/restored, and create_app's persistent session-secret helper is explicitly substituted/restored; session initialization is outside scope. Log prefixes use default local time, not assumed UTC.

Root also executed §189's saved standalone wrapper against the matching pinned source. Complete output matches its original receipt byte-for-byte (ffd4500483f1bbc07d1bd19fad5a78095addcbb3ea37223548839a9ca2e8d9fa); a separate root-review JSON records this. Earlier artifacts remain unchanged. The display-failure result remains a synthetic fetch/row/element model, with its actual canonical-storage/Flask upgrade still open.

Publication parent 7661926d34e31f176d36058580619305905284aa passed workflow 46405762643 / job 141803561107. Root read actual tested merge 4d866976530cc516b6a78285471c860d383e8b70 into a5648e35ba71a949259a50a898845f66ec834431: 3,079 passed / 7 skipped / 5 xfailed / 86 subtests in 221.61 seconds, zero intentional deselections. Sandbox/baseline/mind-map passed; map 30/0/12/2 with retained doctrine/P13 warnings. New-publication CI and standalone CLI execution are separate.

See manual Supplement 113. This controlled restoration establishes no native browser, live outage, automatic retry, complete-delivery or policy guarantee. The separate meta-awareness payload-to-preview study is the next consumer check; actual post-cursor display failure remains a distinct queued task. No production/frozen-authority/merge/Gate 0 change.


## §191 — MetaAwareness payload changes and an unchanged preview (30 November 2026)

[Full report](research/NEX_META_AWARENESS_PREVIEW_2026-11-30.md) and adjacent exp_meta_awareness_preview artifacts execute two actual MetaAwareness.poll calls around one explicitly recorded fixture ERROR. The constructor receives writer=None, writers={}, scheduler=None; real poll/pack/now and the real isolated error ring/disk functions execute. No scheduler, submit, Sense-event persistence or HTTP path is exercised.

| Input to exact extracted parsePreview | error_channel_length | Preview |
|---|---:|---|
| First actual producer payload | 0 | beliefs:? pipeline:? |
| Second actual producer payload after one recorded error | 1 | beliefs:? pipeline:? |
| Synthetic second-payload copy plus beliefs=23 and pipeline_runs=17 | 1 | beliefs:23 pipeline:17 |

The actual producer emits six queue/error/scheduler fields and neither beliefs nor pipeline_runs. The helper's internal.meta_awareness branch reads those two absent fields; the positive control confirms its response to them. The actual count refers to the all-level recent ring limited to 500, not total historical failures. This fixture records a new synthetic error independently of §190's actual-route failure; the two studies are not one application execution.

The CJS runs only the exact pinned parsePreview definition and three direct calls. Source inspection separately shows refreshSense placing its result beside timestamp, badge and stream, without a full-payload title or expandable Sense-row detail. The route source for /api/sense/recent still returns stored full payloads. That HTTP/storage path and native display are not executed here; do not call errors globally invisible.

Author/root/independent results agree. Shared declared projection SHA-256 is abaaf10f25c6e80dab3b23ad0fd465843070de03f1cc4f1b8d79297738453ccb, covering decoded payloads, preview strings, labels, named counts and source pins. Independent review also checks stable fields outside that projection, including the complete 11-entry source-call inventory, artifacts, raw inputs, isolation and versions. Ten validated raw leaf differences per comparison remain in the retained full receipts; complete receipts agree after narrow volatile normalization, with no raw byte-identity claim.

The main-thread profile records poll/pack/now twice and record once; named Writer/submit/HTTP-helper/scheduler/voice/tool entries remain zero within its declared scope. All 1,101 runtime entries remain unchanged, including ignored paths. One fixture-owned log handler closes and original rings/globals/named-logger configuration are restored. Three independent direct-output refusals and four separate author workdir/parent-symlink refusals all exit 3 before evidence creation and preserve targets. See Supplement 114 and the complete review.

This closes the narrow producer-to-preview question. The next queued application-level task is §189's post-cursor display failure with actual canonical storage and Flask responses, preserving the normal, before-insertion and after-insertion controls. Current-host, native GUI and complete-delivery claims remain unverified. No production behavior, display policy, frozen authority, activation, merge or Gate 0 change; NEX is incomplete.

## §192 — Captured-body replay, fault on second insertion (30 November 2026)

[Report](research/NEX_CHAT_CAPTURED_BODY_SECOND_INSERTION_REPLAY_2026-11-30.md). A distinct offline replay uses the two captured successful §190 bodies [5,4,3] and [] rather than new HTTP or synthetic SQL. Exact #505 frontend excerpts; virtual T+60 initialization, T+75/T+90 manual callbacks. Normal final elements [5,4,3]; modeled second appendChild throw [5]; modeled second scrollTop throw [5,4]. Row 5 completes insertion and scroll before either fault on row 4; row 3 is not attempted in fault cases. All six callbacks per execution complete with one JSON consumption each, cursor T+74, zero new appends on the second callback. Two executions match in full. Historical DB rows are input evidence, not new Reader confirmation. Separate same-assistant receipt checker rejects seven altered receipts; local body-hash check matches the recorded bodies. No independent runtime/reviewer, fresh GET/DB operation or native browser. Actual queued §189 three-control canonical-storage/Flask upgrade remains open because the supplied workspace/venv locators are absent, Flask import fails and fresh network Git access fails.

Parent CI re-read: 46410814975 / 141820932995, tested merge 88f913561cd8df5b521f81abc69f9cb33f49d8bc into a5648e35ba71a949259a50a898845f66ec834431; 3,079 passed / 7 skipped / 5 xfailed / 86 subtests, 209.37 s. Standalone replay separate. No production or authority change. NEX incomplete; Gate 0 pending.


## §193 — Actual post-cursor display faults and independent replay follow-through (30 November 2026)

See `research/NEX_CHAT_POST_CURSOR_DISPLAY_FAILURE_ACTUAL_2026-11-30.md` and the complete instruments, author/root/independent receipts, review, exact raw differences and output refusals under `research/experiments/`. On exact #505, three cases each execute two actual source-generated Flask GETs through canonical temporary storage. Both actual bodies are consumed; all six statuses are 200. Initial IDs [2,1] advance the cursor to T+2 before any modeled insertion fault. The normal first callback inserts [2,1], a throw before appendChild gives [], and a throw at scrollTop after insertion gives [2]. A third row is Writer-committed and Reader-confirmed only after callback one completes. Its stored timestamp T+3 is separate from the virtual clock T+75 at that commit. Callback two at virtual T+90 requests since=T+2, returns/appends [3], and finishes at T+3. Final fixture row associations are [2,1,3] / [3] / [2,3]; all three complete stored rows remain, including after close.

The original §189 synthetic role assistant violates the canonical messages schema. The actual fixture explicitly adapts it to nex while retaining the remaining row corpus and sequence; source inspection establishes the shared non-user rendering branch. The rejected development setup occurred before any VM/GET and is not a passed fourth case. Element allocation labels are separately [1,2,3] / [2] / [1,2], not production trace IDs. Exact fault-site, consumed-body, cursor and operation checks live outside the unchanged silent catch.

Author/root/independent receipts agree after only twelve independently validated real close timing leaves are normalized; their raw values remain saved. Declared semantic SHA-256: 6935c0b14004c2f918309a5eb2e28986bccd925d2b4931522984ed6107a32d75. Three output refusals pass; all 1,101 runtime entries, including ignored paths, remain unchanged. Ten error-ring checkpoints per case are empty and no contained sink file/handler appears; these are observed states, not record-call counts or a universal/native visibility claim. The adjacent unchanged §190 Python helper is a pinned dependency.

The separate §192 portable wrapper/checker is now independently executed and matches the original complete receipt byte-for-byte (eb2a74f699ae6bf1eb20f42201c141ab38682355d21b5f26f6e08e944a5c5eaf); this later evidence is separately saved, and its original seven altered-receipt controls were not separately rerun. That replay remains offline historical-body evidence with no fresh HTTP/storage. The new display fixture has actual storage/Flask but still modeled clock/timer/element faults, not native-browser, live outage, permanent omission, delivery policy or repair. Parent f7dc1eda CI is independently/root verified from completed logs: run 46414282360 / job 141832897534, actual merge de91431f7fed1b272e6589ba9425264b22fa93de into a5648e35; 3,079 passed / 7 skipped / 5 xfailed / 86 subtests, 169.71 seconds, zero deselections. Standalone CLI execution and later-head CI are separate receipts.

The queued actual display question is closed at this boundary. The next active core study compares a verified matched belief lookup, a genuinely empty eligible pool, an exact auxiliary query failure with matching rows retained, and restored access on the same Reader/database. No belief result-state measurement is claimed by this section. NEX is incomplete; frozen authority, production behavior, Phase 0 and Gate 0 are unchanged.


## §194 — Healthy-empty versus failed auxiliary belief reads (30 November 2026)

See `research/NEX_BELIEFS_QUERY_EMPTY_FAILURE_BOUNDARY_2026-11-30.md` and the frozen instrument, complete author/root/independent receipts, independent review and output-refusal evidence under `research/experiments/`. Four real /api/chat observations on exact #505 compare an eligible matched belief, a separately proven empty eligible pool, one exact auxiliary initial Reader failure with the matched row retained, and restoration on the same Reader/database. The failed read is a deliberate RuntimeError before canonical delegation under the actual tool-execution ownership marker, not an observed SQLite/host outage.

Healthy-empty and failed-read return equal actual ToolResult values: success=true, error="", output="No relevant beliefs found.", with the same tool-derived block once in the actual model user-message content and absent from its system-message content. Both tool_execution events have success=true/error_type=null; stored and returned tool_used is beliefs_query. The complete turns differ: the fault case retains the matching row, ordinary model context and one real retrieval ERROR. Its error is recorded by the retriever before it returns []; the tool then maps [] to the successful empty result. This characterizes one component boundary, not whole-prompt/turn equality, model adoption or an approved meaning of success.

One canonical Reader is shared by ordinary and auxiliary consumers in each fixture. Actual retrieval limits are 3/5/10 (ordinary fallback, auxiliary tool, ordinary FocalSet). Results are 1/1/1, 0/0/0, 1/0/1, 1/1/1 across the four observations. The real FocalSet is preserved, and ordinary erosion makes two canonical usage increments in each matched-data request: 0→2→4→6, six writes total. All four POSTs return 200; four tool/model calls and no extra candidate/request are observed under explicit memory/provenance-off, non-admin fixture settings. The same positive result returns after restoration. No embedding output is substituted; semantic fallback is off with real lexical overlap and an empty edge table verified.

Raw storage/response attribution is separate from the output trace’s digest representation. An initial authoring assertion expecting plaintext there failed and is excluded from passing case counts; the final oracle checks the actual digest and raw attribution independently. Complete payloads, traces, IDs, times, logs, rows and close reports remain saved. Author/root/independent declared semantic projection SHA-256 is 3a28f876d1c890fb557f41becd9bc8416010bd172ab00a7b43b64899e904d018; this digest covers only its stated fields, not full-raw identity. Independent review finds 325 differing leaves per comparison after literal root remapping, validates the stated UUID/time/log/hash/inventory/close fields, and confirms complete normalized equality with no stable differences. Corresponding model requests match across runs; empty and failed-read requests still differ within each run. Three output refusals pass before helper access. All 1,101 runtime entries remain unchanged. Server log globals and known hardcoded /tmp destinations are contained; original Reader, secret helper, FocalSet, open binding and error/logger state are restored.

The intended result.success/data-access/empty-result contract remains open under E-08; the missing-reader failure test is a different branch. No new production-defect number or repair is selected. Parent display publication 15e27290 passed completed CI run 46423460698 / job 141864278372, actual merge a3dff8fdcccc1dc0a0aa22fb094a9cb7e3dc78be into a5648e35, 3,079 passed / 7 skipped / 5 xfailed / 86 subtests in 212.82 seconds with zero deselections. That is parent CI, separate from these standalone runs and later-head CI. NEX remains incomplete; Phase 0 and Gate 0 are unchanged.

Next actual task: `research/NEX_INTEROCEPTION_SAMPLE_AGE_NEXT_PROTOCOL_2026-11-30.md` saves the source audit, independent scope review and three-observation protocol for retained sample age through SelfModel and an INSIDE model request. Its implementation is assigned; no runtime result is claimed by this protocol or §194. Refresh ownership before work.

The §194 publication scan also corrected its new review helper: original direct SQLite audit source is retained as historical JSON; the separately executed v2 review uses pinned canonical Reader.connection, reproduces both digests and preserves closed database bytes. The initial review/raw evidence remains unchanged, and the repository canonical-access test passes. This is an audit implementation correction, not a production change or another experiment case.


## §195 — Actual retained Interoception sample age at the INSIDE model input (30 November 2026)

See `research/NEX_INTEROCEPTION_SAMPLE_AGE_ACTUAL_2026-11-30.md` and its frozen instrument, three complete raw receipts, independent review, full raw comparisons and destination refusals. This executes the earlier source protocol. One exact #505 canonical fixture runs two real Interoception polls/submissions and three actual INSIDE chat requests. Event 1, sampled at T, supplies the same SelfModel text at assembly T and T+3,600: “NEX's current inner state” and “Belief graph: 76 beliefs, 76 locked.” A real paused Tier-7 insert and repoll create event 2 at T+3,600 and change the supplied count to 77/76. Observer-computed sample ages are 0 / 3,600 / 0. The control remains excluded from actual retrieval and standing-points, so the count changes through the sampled contribution.

All 76 initial seed rows remain, paused with explicitly prepared created_at=T−60. The first producer delta is null and the second is 1. Both complete SenseEvents and six conversation messages remain stored. Each exact SelfModel block occurs once in actual model user-message content and is absent from its system-message content. Three snapshots produce six format calls (router plus observability log using the same object per request); SelfModel tick/state calls are zero. Actual ordinary INSIDE/FocalSet retrieval gives six empty results. Harmonizer ticks three times; BehaviouralSelfModel ticks three times and observes once. Three tool selections return None and no tool executes. Three fixed-response model calls have no extra candidate/request; no model adoption is inferred.

The base.time and self_model.time module bindings receive separate named providers and are restored. AppState.now_fn separately follows assembly time on the disposable fixture state. Shared time.time remains unchanged. Diagnostic/model wall clocks and unrelated caches remain real, so the virtual hour does not age those caches. Real canonical Writer workers run and are drained; stage builders, scheduler and faculty background loops are absent. The inherited error-helper label does not establish record/sink execution in this empty-event run: original bindings remain, with no observed event or sink handler/file.

The declared projection SHA-256 is 7b373869ca46a1d2dfc74212ac0b15cf11bd718471ebe4d3adc1c61ae58eb4ea. Each full comparison lists 381 raw difference entries and 315 leaves after literal root remapping. Review validates the exact thirteen-member source-IN query’s set-order permutation, trace/cache/log clocks and dependent hashes, close timings and inventories before normalization. All measured virtual clocks, payloads and cache metrics remain exact; no stable differences remain. Full normalized SHA-256 is 86bfc20ba8b605eee79a1cee333da65caa72faa85469777abd3634698340cc03. Corresponding complete model payloads agree in these runs, without implying general prompt invariance. All 1,101 runtime entries and 15 known external destinations remain unchanged; three output refusals pass. Canonical Reader review confirms closed stores without changing database bytes.

This establishes age omission in the measured SelfModel-derived contribution with actual responsiveness. It does not establish a live stale-data incident, an all-consumer rule, an expiry threshold or a repair. The finding refines E-04 without declaring a new production defect. Parent f90e8f47 passed run 46427360965 / job 141877674943, actual merge 00581f734ca15cc58c2fb37c3941f1eb9d44b7e3 into a5648e35: 3,079 passed, 7 skipped, 5 xfailed, 86 subtests in 256.54 seconds with zero deselections. Sandbox/baseline/map checks pass with existing warnings. Parent CI, standalone execution and later-head CI remain separate. NEX is incomplete; Phase 0, Gate 0 and frozen/production boundaries are unchanged.

The next queued protocol is research/NEX_SELFMODEL_TWO_STATUS_NEXT_PROTOCOL_2026-11-30.md, with source, ownership and independent-scope receipts under research/receipts. It proposes three observations of one real DynamicState: stable before, one original Bonsai attendance deliberately scheduled between SelfModel's two status reads, and stable after. Source predicts structured active counts 0/0, 0/1 and 1/1; those are predictions, not executed results. Both thresholds are focus > 0.05. The current formatter omits meta-awareness, so this candidate cannot by itself show contradictory model text. Preserve six actual status returns by value and require one original attendance outside production catches. Refresh ownership before implementation.


## §196 — Offline SelfModel formatter projection replay (30 November 2026)

See `research/NEX_SELFMODEL_FORMATTER_PROJECTION_REPLAY_2026-11-30.md` and `research/experiments/selfmodel_formatter_projection_2026_11_30/`. The actual two-status protocol remains NOT EXECUTED in this study. This separate consumer characterization uses the exact #505 formatter excerpt and the three complete captured §195 snapshots (dynamic=None), plus nine labelled synthetic field perturbations of the recent snapshot. Two same-environment runs of 12 observations match the full saved receipts byte-for-byte (SHA-256 8be023088018a53cbe54780a007e44234dd90b972487b027e03f4e1d3957fd00). Three historical exact-text controls pass; independent execution/review of this new instrument is not claimed.

Meta active 0 versus 1, pipeline_runs=17, consolidation_active=true, and attention aggregate_texture=e individually leave the baseline text unchanged. Attention count alone changes text; synthetic mixed meta/attention 0/1 and matched 1/1 with identical hottest ai_research focus 0.10 give exactly equal full formatted strings. Focus 0.20 changes the emitted token. Every complete input and exact text is saved, with leaf-change and no-input-mutation checks. The original formatter is not edited; all source/input/receipt transfer identities are verified. Three destination refusals pass. No new timestamps are fabricated, and no normalizing raw differences is needed.

This is offline historical-snapshot replay plus synthetic consumer input, not actual Bonsai attendance, SelfModel status or snapshot, canonical storage, HTTP, model, GUI, host timing or concurrency evidence. Source-reviewed producer and consumer map stays unchanged. The four known runtime/venv locators were unavailable and Git DNS failed; actual application question remains open for the real runtime. No atomicity or formatting contract, defect number, remedy or authority change is inferred. Parent CI 46431984004 / job 141893848818 independently re-read, merge 5f5c79189652b2ec86eb228dc325f3854164468d into a5648e35ba71a949259a50a898845f66ec834431: 3,079 passed / 7 skipped / 5 xfailed / 86 subtests, 218.90 seconds. Parent CI and standalone replay are distinct from later-head CI. Next: execute the existing real two-status protocol if unclaimed; preserve E-04 and Gate 0 pending.

## §197 — Actual two-status SelfModel composition (30 November 2026)

[Full report](research/NEX_SELFMODEL_TWO_STATUS_ACTUAL_2026-11-30.md), frozen instrument and complete author/root/independent evidence under research/experiments. One actual initialized BonsaiTree and DynamicState supply three direct SelfModel snapshots. Stable-before meta/attention counts are 0/0. One original attend("ai_research",1.0), deliberately scheduled after the first actual status return and before the second, produces 0/1. Stable-after gives 1/1. Each captured status is internally consistent for its own focus > 0.05 count. The same node changes focus 0→0.1 and texture 0→0.03; the first return is preserved by value before mutation. The actual formatter omits meta-awareness, so middle and final complete strings match. This is a controlled between-call transition, not a measured host race or contradictory model text.

Actual original-code profiling confirms six DynamicState.status calls, one attendance, three SelfModel snapshots and three formats. Seven Bonsai snapshots include one explicit final observer. Twelve real Writer lifecycles comprise six canonical initialization workers plus six shared state handles, all drained and closed. The 368 writes, two write_many and 370 submissions occur during initialization; measured transitions make no Writer call. Fifteen SelfModel Reader calls retain the actual four sensor reads plus inside-belief query per snapshot. All 76 seeded beliefs remain unchanged: eight eligible inside rows become five snapshot standing points and three formatted points. With no Interoception sample, the graph line defaults to 0/0; it does not describe the actual stored belief count.

No clock is patched. Raw seed, attendance, snapshot and initialization times, uptime, full stores and source-IN ordering are retained. The declared semantic projection matches across the three executions (8355a4aab7313c5e251007c022a531342a7904d6aa5c412bfc3d0f277b99ed57); full raw comparison is separately documented in the report. Class-method resolution, Reader/profile/environment bindings and registry state restore. All 1,101 runtime entries and 15 named outside paths remain unchanged. Actual named error-function calls are zero within the stated main/new-worker-thread profiling scope; the inherited helper execution label alone is not evidence of a call. No stage builder, background faculty loop, pipeline, HTTP/model or native GUI is executed.

The unchanged §196 portable formatter replay now passes independently: twelve observations, with exactly one full-receipt difference, Python 3.13.5 versus 3.12.14. Removing only that version field makes the complete receipts equal (a3eac297e22caf88dba09b90ad1611ecca03080b4b04cb5ffafec0685ec72c12). Original refusal controls were not independently rerun. Separate receipts preserve ordinary local Python/file I/O and correct the original scope label's SelfModel.status naming to the unexecuted SelfModel.snapshot; the historical artifacts remain unchanged.

Parent eed83ec4 CI is root/independently verified from completed logs: run 46434779138 / job 141903720412, actual merge e0753f6e24decee87444ee38af2c6e938c1cbf64 into a5648e35ba71a949259a50a898845f66ec834431; 3,079 passed / 7 skipped / 5 xfailed / 86 subtests, 260.88 seconds, zero intentional deselections. Sandbox/baseline/map 30/0/12/2 pass with existing warnings. Parent CI does not collect standalone research modes or establish later-head status.

The two-status question is complete at this boundary. Next is the separately assigned CounterfactualNode/ProblemMemory selection protocol, with actual healthy-empty retrieval and one original touch control; predictions remain distinct from future results. No atomicity/fairness policy, production remedy, frozen-authority change or Gate 0 advancement is selected. See Supplement 120 and the latest handoff.

Full comparison follow-through: both actual-study comparisons contain 477 raw differing leaves and 464 after literal runtime-root remapping; independently validated replacements leave zero stable differences (complete normalized SHA-256 391053b61de88ae94536890cdbcbd9385c49faef27972cacee7b3b15d2eb904d). All actual uptime values remain exact zero in that full comparison. Canonical closed-store audits and three destination refusals pass. The complete report distinguishes historical audit programs from the portable driver.

Next source protocol: research/NEX_COUNTERFACTUAL_SELECTION_NEXT_PROTOCOL_2026-11-30.md and four receipts under research/receipts are saved. The actual G-51 characterization is assigned and in progress, with A/A/B still a prediction. Real tag-generation success/stderr and persisted SelfNarrative hooks are required; caught failures cannot count as healthy empty retrieval. The historical specification's locked-design header and amended-draft footer are both retained, with approval status unresolved.


### Parallel G-59 evidence addendum — state label and two cooldowns (30 November 2026)

[Report](research/NEX_PROBLEM_INJECTION_STATE_COOLDOWN_EXTRACTED_2026-11-30.md) and [complete reproducible archive](research/experiments/problem_injection_state_cooldown_2026_11_30.tar.gz). Two same-environment runs, six cases each, exact extracted selector/observe and generator prompt/writeback blocks with synthetic row, clock and classifier adapters. In each open/stuck/closed control, candidate 1 is selected and receives identical “still open” text. Duplicate stripped text from another source produces no modeled observation write; global floor advances to T, no selection at T+2399 and candidate 1 returns at T+2400. Novel text adds one tagged observation and candidate 2 is selected at the boundary; state unchanged. This adds a distinct result-state/consumer question under G-59/E-04, not actual canonical storage, generator execution, host occurrence, independent reproduction, or a policy/repair. Complete raw receipts match; actual application fixture remains open. G-51 ownership and its reserved section remain separate. Parent f1352fafa CI 46442776471/job141931985116, merge ea1d7cc4f7c506ab1fda6866aee1b662b98f125a into a5648e35ba71a949259a50a898845f66ec834431: 3079 passed/7 skipped/5 xfailed/86 subtests, 257.52s; no deselection, sandbox/baseline/map pass with existing warnings. No Gate 0 change.


## §198 — Actual Counterfactual selection after healthy empty retrieval (30 November 2026)

[Full report](research/NEX_COUNTERFACTUAL_SELECTION_ACTUAL_2026-11-30.md), frozen driver and complete author/root/independent evidence under research/experiments. Two original ProblemMemory.open calls create A then B, with successful actual tags and two persisted problem_opened SelfNarrative hooks. Three original direct CounterfactualNode ticks select A/A/B. All six tick-owned Reader calls succeed: each selects its actual problem and performs a genuine empty TimeFetch belief query. Independent eligibility queries and complete closed beliefs stores corroborate emptiness. All 76 seeded beliefs remain unchanged.

The first two ticks change neither problem. One explicitly scheduled original ProblemMemory.touch(A), after tick two, changes only A.last_touched_at; the third tick selects B and makes no write. Actual unpatched clocks strictly establish A.initial_touched < B.touched < A.after_touch_touched. The source uses ascending touched order with no secondary tie-breaker. Tick counts are 1/2/3, while problems_processed, accepted candidates and promotions remain zero. The Writer's touch return 2 is cursor.lastrowid, not two changed rows; ProblemMemory.touch returns None. Complete row comparisons establish the actual one-field mutation.

The same real shared owners retain SelfNarrative, ProblemMemory, TimeFetch, CounterfactualNode, RefinementEngine and the boot-like tagging beliefs Writer. Gate is explicitly None and unexecuted. Actual profiling records 12 canonical Writer lifecycles; 373 writes, two write_many and 375 submissions comprise initialization plus two problem inserts, two narrative inserts and one touch. Of 381 Reader.read calls, 363 are full-store observers, 12 other observers and six tick-owned reads. No refinement, Gate, belief-wrapper write, candidate insertion, promotion, Fountain, HTTP/model, stage builder or faculty loop executes. Direct ticks do not wait through the reported 300-second interval.

The driver has 38 named pins and 36 imported runtime Python files, overlapping in 30 for a union of 44; six extra gate/world imports are independently verified against exact #505. Do not call the import list a subset of the pin list. A failed first author cleanup inspected the wrapper's nonexistent _thread field; its original source/traceback/store evidence is preserved separately and excluded from accepted observations. Corrected instrumentation retains canonical handles and cleans each independently.

Both complete comparisons preserve 567 raw differing leaves, 514 after literal runtime-root remapping. Validating every operative clock role/alias/ordering, real store/hash/inventory and cleanup difference leaves zero stable differences. Full normalized SHA-256 is b15350ffbf9e5214a6992ca265eed3bdec054cda871cdc9febdee95186c469ef; narrower semantic projection is 875f431bc0ce7c63e25c0e404850a5e61999a14adbe2a3a1d1e5b150826578e7. All six closed databases in all three runs match final tables under canonical Reader audit with unchanged bytes. All 1,101 runtime entries and 15 named external paths remain unchanged. Three destination refusals pass. Raw receipts and historical validator dependencies remain explicit.

Earlier verified head f1352faf passed completed run 46442776471 / job 141931985116, actual merge ea1d7cc4f7c506ab1fda6866aee1b662b98f125a into a5648e35ba71a949259a50a898845f66ec834431: 3,079 passed / 7 skipped / 5 xfailed / 86 subtests, 257.52 seconds, zero intentional deselections. Sandbox/baseline/map pass with existing warnings. Parent CI is separate from these standalone executions and later-head CI.

This refines existing G-51's healthy-empty branch and dependence on other timestamp writers; it establishes no fairness policy, live starvation rate, host touch caller or repair. Both historical specification status statements remain recorded with approval unresolved. The next assigned actual study follows one original problem opening into both actual chat consumers; prior literal-filter/positive-delivery evidence is credited and no outcome is assumed. The G-59 extracted addendum is retained; the concurrent G-80 pending-overwrite audit remains separately owned. See Supplement 121 and the handoff. Gate 0 and frozen/production boundaries are unchanged.


Next assigned source protocol: research/NEX_PROBLEM_NARRATIVE_CHAT_NEXT_PROTOCOL_2026-11-30.md and five receipts under research/receipts are saved. Source/duplication review is complete; the actual three-request joined-producer study is assigned and in progress, with complete narrative sentence counts 1/0/1 still a prediction. The parallel ProblemMemory block must remain observed in all three requests, with actual ordinary retrieval writes retained. Earlier #449/#450/#452/#493/#497 evidence is credited. No separate publication number is reserved by this protocol.


### Parallel G-80 extracted reanimation pending-consumer characterization (30 November 2026)

See [report](research/NEX_REANIMATION_PENDING_SOURCE_CONSUMER_2026-11-30.md) and [complete archive](research/experiments/reanimation_pending_source_consumer_2026_11_30.tar.gz). Five sequential cases, twice executed with byte-identical full receipts: healthy wake A → [1], []; exact post-pop lookup fault/restoration and later wake B → [], [], [2]; non-cadence → [], [1]; two wakes before consumption → [2], []; serialized wake/consume → [1], [2]. All synthetic original beliefs remain; A/B marks persist in the two-wake/failure cases. Full unchanged reanimate module and exact Fountain consumer excerpt execute real source SQL against synthetic in-memory SQLite schema/adapters and module-local virtual clock. Not actual canonical runtime, scheduler ordering, full generator, model or live host evidence. G-80 delivery contract and actual fixture remain open; no repair selected. Previous publication 6b4975ff CI 46447530182/job141948836544: merge ad9829c690427c030855247b8bd4ac0bd82c24a1, 3079 passed/7 skipped/5 xfailed/86 subtests, 256.56s, zero intentional deselections, baseline/map pass. Numbered Work sections and all previous evidence preserved.


## §199 — Original problem producer and parallel actual chat consumers (30 November 2026)

[Full report](research/NEX_PROBLEM_NARRATIVE_CHAT_ACTUAL_2026-11-30.md) and complete experiment evidence under research/experiments. One original ProblemMemory.open creates title your attention continuity and its actual problem_opened SelfNarrative row. Three original Flask/VoiceClient requests use that exact title, Tell me about your attention continuity, then the exact title again, with fresh non-admin sessions on the same owners and stores. Original PM matching selects ID 1 and supplies its actual problem block in all three user messages. Original narrative LIKE queries succeed with row counts 1/0/1; the complete stored narrative sentence appears 1/0/1 in user messages and 0/0/0 in system messages. Both measured source rows remain unchanged. A missing narrative contribution is not global problem loss.

The actual shared producer and parallel consumers add integration evidence beyond prior #449/#450/#452/#493/#497 filter/positive-delivery work, which is credited rather than rerun here. No source row, query return or formatter output is fabricated. The chosen strings contain no wildcard and remain below 100 characters; this is not a cap/wildcard/prevalence study. All three routes are INSIDE and use the ordinary Philosophical path; one original speak/transport call per POST, with the fixed neutral transport reply and declared absent optional services/containment. No external provider use or model uptake is established.

Keep surrounding effects: ordinary INSIDE retrieval returns 1/2/1 rows, FocalSet 10/10/10; 34 real erosion writes occur, 11/12/11 by case. Three sessions/six messages add 9 writes. Total Writer.write 413 comprises368 initialization plus2 producer,34 usage and9 session/message writes; write_many 2 / submit 415. Twelve real Writer lifecycles close. Reader.read 626 / read_one 64 include 605 full-store observer reads and 85 API reads during requests, not 690 independent consumers. Sixty named pins and 73 actual runtime imports overlap in 48 for 85 distinct files; 56 named original entry points targeted by profiling have a stated post-import/main-and-new-Python-thread scope. Original clocks, seed times, cache/working-memory effects and all complete stores remain.

All three accepted runs share the named semantic projection ccc48bd67463905e02bf3a94aaff9b5b0501c73e05b9a8282720f7f6f1998911. Complete model-request arrays and all six retrieval arrays match across runs. Full raw receipts do not: author/independent 4,480→3,688, author/root 4,488→3,696 and independent/root 4,481→3,689 after only literal runtime-root remapping. Actual set-derived SQL parameter order, FocalSet/WorkingMemory order and decay, cache ages, original clocks, IDs, logs/hashes and cleanup values remain recorded and classified. No complete normalized-receipt equality is claimed. A separate explicitly scoped logical-store projection matches at 986f1db7e8514c6e80e7578e659c413cf8ffb906a8d2448ac8cba48e622a60d1. Canonical closed-store audit matches all six final stores per run and leaves all 18 data/sidecar files unchanged. Three destination refusals pass; 1,101 runtime entries / 15 named outside paths remain unchanged.

The first author attempt failed on an extra trace oracle: prompt metadata is a SHA-256/UTF-8-length/type dictionary, not full text. The pre-run review missed it. Failed source/execution/trace/integrity and both revision diffs remain separate, with zero accepted-case contribution. Frozen corrected b06a6ad4 changes only that oracle; all three accepted runs use it. Full payload and role-specific checks remain intact.

Parent ddf46769 passed completed run 46449347103 / job 141955440570 on actual merge 600fe5199e66f213b5c06dfb5e6a615e1f262ebe into a5648e35: 3,079 passed / 7 skipped / 5 xfailed / 86 subtests, 200.08 s, zero intentional deselections; sandbox/baseline/map pass with existing warnings. Earlier 6d47 CI was cancelled during image build with the baseline skipped and cause unstated; it has no passing count. Both receipts and earlier 6b CI are saved separately. Standalone research execution remains separate from repository CI.

The unchanged G-59 extracted portable probe now has one independent root replay, complete 34,321-byte output identical to both originals, SHA db9c6a4933bb9a604fad642c8343ad98b238e3a68ed1567f93b712dbbaeb96a8; source/full raw review passes without another probe execution. This remains synthetic-source evidence. The next source-reviewed candidate narrows actual G-59 work to a real close/resume transition and Fountain versus normal-matcher consumers, leaving cooldown/writeback open. No new defect ID, relevance policy, repair or Gate 0 advancement. See Supplement 122 and the latest handoff.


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


## §200 — One closed problem at two actual consumer boundaries (30 November 2026)

[Full report](research/NEX_PROBLEM_CLOSE_FOUNTAIN_ACTUAL_2026-11-30.md), [frozen driver](research/experiments/exp_problem_close_fountain_actual_2026_11_30.py), and [complete run/review evidence](research/experiments/problem_close_fountain_actual_2026_11_30/). Three original problem openings precede three original Fountain prompt builds, with one original close and one resume of the first actually selected winner P between them. On exact #505, all three prescribed executions select ID 1 throughout: persisted state open/closed/closed; complete original “still open” block 1/1/1; same normal matcher's target results 1/0/0. Resume returns closed and changes no store. Selection has no source ORDER BY, so observed winner/order is not a universal guarantee.

Original tags, four persisted narrative hooks, canonical Reader/Writer owners, real classifier and shared WorldBridge remain. Every WorldBridge call makes two successful empty reads, returns [], and persists the original no_active_streams log with injected=0. Each original DynamicState status plus canonical count/tier reads supplies real prompt arguments. Six binding units, six activation calls and the first residue reap retain their real effects. Twelve caught ancillary schema errors and three separate DEBUG channel records remain explicit. Constructor activity adds four empty tables/seven indexes; existing row contents are unchanged, while complete schema/store mappings differ.

Per run: 69 named profiling targets, 148 pass-through component records, 1,529 canonical API records and 5,046 original statement outcomes. The 1,099 Reader API calls include 1,036 full-store/schema observers. Full prompts vary with original random context: the author ends with five activation rows, other runs six. Independent audit reconstructs all nine complete prompts exactly and checks source clocks, retrieval manifests, complete stores and transition writes. Author/independent full comparisons retain 20,588 structural differences (4,459 after literal path remapping); author/root retains 20,548 (4,419). No full-receipt equality or time/random normalization is claimed.

All six closed stores and 121 logical tables in each run (18 stores across the three runs) match canonical readback; observed database/sidecar bytes remain unchanged. Three run archives preserve 88 original files / 54,048,221 content bytes, with every member independently checked. Execution named/imported unions are 96/96/98: root's two extra exact-source modules come from the original probabilistic lazy import. That late module's connect alias falls outside the driver's tracked restoration proof; a residual observer alias is source-supported inference, not a saved identity observation. The isolated process exits, and all 1,101 runtime entries plus 24 named external paths remain unchanged. No full fire, model, writeback, elapsed cooldown, stuck-state lifecycle, repair or Gate 0 conclusion is added.

### Independent follow-through on parallel source models

Original reports/archives stay byte-identical. Additive review packets are stored beside them:

- [G-80 review](research/experiments/reanimation_pending_source_consumer_2026_11_30/): one unchanged five-case replay has identical complete case records; the only full raw difference is SQLite version. Additive locator correction: DormancyScanner.pick_dormant, not top_dormant; neither scanner path ran. The extracted pending block does not establish complete ordinary-retrieval membership.
- [G-83 review](research/experiments/groove_stillness_replay_source_model_2026_11_30/): one unchanged five-case replay preserves all complete case records; only reported Python/compiler and SQLite versions differ. All 73 adapter records, required successful reads, ten narrative taps and eighteen INFO diagnostics are checked. Actual full producer/tick/crystallizer remains open.
- [G-76 review](research/experiments/erosion_trigger_counter_source_model_2026_11_30/): one unchanged seven-case, nineteen-operation replay. All three complete pairwise comparisons have exactly 28 real clock/alias differences and zero other values changed. A separate audit binds every timestamp to exact undo SQL and row identity; the original comparator's broader path predicate is qualified, not rewritten. These remain synthetic-source results with unresolved policy and canonical follow-through.

### Completed predecessor CI and continuation

Root and independent reviewers read each completed workflow and full job log. Each tested the listed synthetic merge into a5648e35ba71a949259a50a898845f66ec834431, passed 3,079 tests with 7 skipped / 5 xfailed / 86 subtests and zero intentional deselections, and passed sandbox/baseline/mind-map checks with existing warnings:

| Publication head | Run / job | Actual tested merge | Test seconds |
|---|---|---|---:|
| 2dd30209 | 46456683166 / 141981513029 | 1ce22943feee9d55878d5fc66e030a5e686f1fbf | 200.51 |
| 1e3dd15d | 46457924515 / 141985889389 | 7b8926e85aed7964009a8a5d50d21beb9b340e60 | 178.20 |
| ae34b1c6 | 46460032979 / 141993408826 | 687a6d7ce9e055f5d800dd5940e67e92d885d680 | 225.23 |

[CI and publication receipts](research/receipts/) keep those revisions distinct from later-head CI and from standalone experiments. This is a G-59/E-04 consumer refinement, with no new defect ID or selected repair. The next distinct question follows the original G-80 pending consumer through the complete default retrieval method, including ordinary retrieval of the same stored beliefs. Its [source-reviewed protocol](research/NEX_REANIMATION_FULL_RETRIEVAL_NEXT_PROTOCOL_2026-11-30.md) is assigned for implementation; no actual result is claimed. See Supplement 123 and the handoff.


## §201 — Actual reanimation handoff and complete ordinary retrieval (30 November 2026)

The actual complete Fountain consumer qualifies the earlier extracted G-80 pending-slot observation. Two original `wake_one()` calls replace pending A with B, with exactly one real persisted mark per call. The first original complete `_retrieve_context_beliefs()` returns A once/B twice plus two real seeded rows (length 5); the next returns A once/B once plus two seeds (length 4). Dedicated ID lookups are 1/0, pending is cleared by the original pops, both marks persist and all 78 complete belief rows remain unchanged. Ordinary native row identities and their separate column projections are retained, so duplicated B is visible rather than collapsed into an ID set.

Author, root and independent executions pass unchanged frozen `162028f3` on runtime `997d8dac`; narrow projection `89d237ad…` agrees. This is a synthetic two-belief eligible cohort, default ordinary/seed budgets 7/2 and explicit fixture counters 20/40, with real canonical schemas/owners, constructors, clocks, random seeds and Writer workers. Governor/residue/HOT reads are healthy empty. First retrieval performs one real empty-residue DELETE and advances its real throttle; no later store delta follows. No prompt/model/fire/scanner/ClockRunner/notification executes. G-80 remains open for durability and delivery policy. See [actual report](research/NEX_REANIMATION_FULL_RETRIEVAL_ACTUAL_2026-11-30.md); full receipts, source/history, synthetic run data and manifests accompany it.

The 39 named pins and 49 imported runtime files have a 62-file union. All 1,101 runtime entries and 24 named outside paths remain unchanged. Three output refusals pass before dependency loading. Exact binding restoration, explicit pending/reaper/counter restoration and a final 49-module/1,235-global wrapper census are recorded. Claims remain bounded to those measured scopes, not universal host/process invariance.

Final independent review passes with stated limits. The complete author/independent, author/root and independent/root comparisons retain 27,120 / 27,110 / 27,120 differing leaves (12,872 / 12,862 / 12,872 after literal runtime/workdir remapping). Every remaining difference is classified and retained; no complete normalized-receipt equality is claimed. Separate original canonical Reader audits verify all 18 retained databases, with 119 logical tables per run and all 54 database/sidecar files byte-unchanged during readback. The first five immutable archives contain 97 members / 66,811,299 uncompressed content bytes, independently matched to originals. The final review packet preserves its two offline parser corrections; none reruns or changes the measured source.

Completed predecessor publication fccaa305 passed CI run 46485260755 / job 142082977360 on actual merge 95e45158f97906685f58f26c61813a8917c5513f into a5648e35: 3,079 passed, 7 skipped, 5 xfailed, 86 subtests in 227.31s, zero intentional deselections, and sandbox/baseline/map checks pass. That CI remains separate from these standalone experiments and the later publication head. Complete recovery/publication/CI receipts are in research/receipts/section200_recovery_publication_2026_11_30/.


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
