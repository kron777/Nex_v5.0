# NEX 5.0 — INDEX / DEVELOPMENT MANUAL

**Last verified against:** `main` at `b0b1171dce7757daa20ce1f417de2530b789b6cc` (PR #471 merged as a test-only provenance/trust-boundary characterization); PR #471 exact-head workflow `46231394283` passed; post-merge full main workflow `46232939895` passed on `b0b1171d` (3,078 passed, 7 skipped, 4 xfailed, 86 subtests; pytest, disposable sandbox and baseline checks successful). Runtime source snapshots in §§73–74 remain at `30cc14221aa9c0acab8bbcc3012d5b72b32b79a6`; the latest cross-stage/Sentence Code documentation snapshot is `b3789989e69e63605b2b219567a30db5fb3d3198`.
**Evidence date:** 29 November 2026  
**Purpose:** first-read guide for development, architecture review and operational investigation.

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

*Last amended: 28 November 2026 — records Sentience 5.5/NEX cognitive wire trace (§46), self-binding shared-Writer correction and open semantic edges (§47), and current RDO/Watcher progress; Gate 0 boundaries remain.*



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
- **Disposition:** CLOSED on current main.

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

The faculty wire map records that most of these prompt contributors are individually environment-flagged and admin-session-scoped, with source defaults OFF; the spectrum read and tag helper have their own handling. `NEX5_CHAT_WORKSPACE` separately controls whether available blocks are concatenated in authored order or selected within a character budget, and `NEX5_SELF_PRESENT` can carry a per-session salience vector between turns when both gates are active. These are prompt-space and interpretive influences, not operation scores or action authority. Effective host flags and live use remain UNKNOWN. Preserve the source distinction: faculty modules interpret and shape the response; the raw-sentence ToolCaller selects the current narrow capability independently; the map does not participate in runtime routing.

The canonical source path/schema for the user's existing **Sentence Code** has not yet been pinned by this trace. This is a locator gap, not a claim that the artifact is absent. A recursive tree inventory of main `30cc14221aa9c0acab8bbcc3012d5b72b32b79a6` returned 1,088 entries, including 311 `theory_x/` files; none of the inspected paths is named for Sentence Code or a sentence compiler. GitHub reports `is_code_search_indexed=false` for `Nex_v5.0`, `Sentience_5.5` and `Nex_v5.0_research`; therefore prior zero-result code searches cannot support an absence claim. Continue by identifying the existing representation from its actual source references, schema and consumers; do not create a substitute.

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

### Existing text classifiers and the missing operation representation

Several current components process the human sentence, but their output types and consumers are narrower than a general Sentence Code:

- **Membrane classification:** `MembraneClassifier.classify_query()` returns only `MembraneSide.INSIDE` or `OUTSIDE`. `QueryRouter.route()` uses that value to choose self-state/inside-belief retrieval or ordinary outside retrieval; the INSIDE route returns a fixed `philosophical` register hint. This is a self/world and retrieval distinction, not an operation intent.
- **Executive Control:** `ExecutiveControl.select()` scores lexical signals and may apply a session-continuity bias, then returns a `voice.Register`. It is instantiated and registered as a process-lifetime `SentienceNode`, and its unit tests exercise `dry_run()` / `select()` in isolation. However, the current `gui/server.py::api_chat` path does not call `_executive.select()`: it defaults to the Philosophical register unless the request supplies an explicit register. `tests/test_gui.py` asserts this default. `voice.registers.classify()` remains a stub returning Conversational. These are voice-presentation choices, not typed operations.
- **Capability selection:** `ToolCaller.should_use_tool()` applies explicit arithmetic, belief-query, URL and supported price patterns to the raw prompt. `build_tool_kwargs()` emits tool-specific argument dictionaries. This is a narrow heuristic tool selector, not a general operation schema.
- **Commitment parsing:** `theory_x.stage_world.commitments.parse()` recognises first-person future/commitment phrases in NEX-authored utterances (`I will`, `I'll`, `I am going to`, `I commit to`, `I promise to`). `scan()` reads `fountain_events.thought` and chat rows whose role is `nex`; user messages are not parsed as action requests (admin-user text is only considered for release of an existing commitment). It records `commitment` versus `intention` with an obligation, optional explicit deadline/counterparty, and a narrow `think`/`speak` discharge or `uncheckable`. The expectation reconciler later checks whether NEX discharged that recorded statement. This is a self-obligation/evidence ledger, not a human-sentence operation code, a tool call, or an executor.

  The module docstring says it is dark by default behind `NEX5_COMMITMENTS=1`, and `enabled()` exposes that flag; however, `scan()` itself does not call `enabled()`. In the current main snapshot, neither `run.py` nor `gui/server.py::api_chat` invokes `scan()`, and the `expectations` module ingests/reconciles already-recorded rows rather than scanning utterances. Tests call `scan()` directly with injected readers/writers. A production caller was not located in the inspected entrypoints; do not count this as a live chat wire or claim that the helper flag independently enforces activation.
- **Thought ingress:** `ThoughtPacket` carries `content`, `source_node`, `confidence`, optional `branch_id` and metadata into the CoherenceGate. The gate's ACCEPT/REJECT/HOLD/RESHAPE result governs thought/substrate handling; its documented ACCEPT-on-error fallback is not an execution-approval contract.

Consequently, these components must not be fused by name or promoted into an assumed Sentence Code. Their current roles, outputs and consumers are independently identifiable, while the canonical source path/schema for the user's existing Sentence Code remains NOT LOCATED. This finding is not evidence that the artifact is absent.

**Documentation note:** `ARCHITECTURE.md` still describes `voice.registers.classify()` as a Phase-1 stub awaiting a later intent classifier. That description does not capture the implemented-but-currently-bypassed `ExecutiveControl` selector or the temporary hard-coded Philosophical default in `api_chat`. Treat current source and route tests as the factual basis; reconcile the orientation document separately rather than changing runtime selection here.

### Historical opcode research is adjacent evidence, not the Sentence Code

A second repository, `kron777/Nex_v5.0_research` (147 tree entries; last pushed 9 October 2026), is a corpus/decryption archive rather than a runtime source tree. Its README states a research discipline of mapping the protocol before modifying NEX. Its A5 skeleton inventory and opcode files analyse historical NEX-generated Fountain sentences and chat responses. The reported mappings (for example, SENSE_OBS→OBSERVE 100/100, DIALECTICAL→HOLD_CONTRADICTION 19/19, ABSTRACT_NOMINAL→INTROSPECT 37/61) are structural/corpus predictions, not human-instruction parsing or machine-execution tests.

The purportedly action-oriented samples are especially important to classify correctly: `ACTION_PROPOSAL` consists of generated question-form reflections such as “Why don't I catch that dip today?”; `COMMITMENT_SINGULAR` has only two examples and its source document explicitly calls its verdict tentative. One is a natural-language promise (“I will adhere”), the other an enactive description (“what actions I take”). `CANONICAL_DECLARATION` is described as retrieval of a fixed belief. None demonstrates a typed operation emitted from a human sentence and consumed by an executor. The research archive contains no executable Python compiler. Its historical taxonomy should not be used to invent operation IDs, schema, permissions or execution semantics.

Current v5 `SelfLocationCommitment.commit()` is different again: `run.py` calls it at boot to write a fixed, idempotent Tier-1 self-location belief. It is not a sentence parser or a command executor.

RDO's `rdo.objective.v1` is another typed near-neighbour, but its `rdo/OBJECTIVE_INTAKE.md` contract defines an external/advisory development-objective intake. It preserves caller-supplied `original_text` and `intent`, then expands a development-obligation graph for source reconciliation and work-package planning. The input excludes approvals, gate authorisations, executable commands and deployment instructions; eligibility is advisory and resuming a cycle does not continue execution or grant approval. This is the development-work extrapolator path, not the user's runtime Sentence Code or a natural-language machine-action executor.

A further check covered the remote `claude/nex-continuity-wire` snapshot `aaa11df02d744c51c1521efc13eee24008d9bbed` (782 tree entries). Its branch-only Phase 0 material includes chat-composition/route traces, a producer-consumer tranche, self-continuity, open-problem/goal lifecycle, speech-queue, dynamic-loop, Mind Map and Stage 9/10 audits. The selected route and producer/consumer documents do not identify a Sentence Code producer, schema or consumer. The tranche itself describes its 256-file `theory_x` inventory as partial and keeps the governing Frozen V2.1/Founder approval unresolved. This is additional search coverage, not evidence that the artifact does not exist.

**Locator consequence:** the existing Sentence Code remains user-confirmed but **NOT LOCATED** in the inspected sources. GitHub reports code search as not indexed for NEX v5, Sentience 5.5 and the research repository, so zero-result search is not evidence of absence. Continue through actual source references, original authoring documents, schema and consumers; do not reconstruct the missing artifact from historical opcode studies.

### Historical v4 and Sentience 5.5 near-matches — source-checked, not substitutes

A bounded historical source check covered `kron777/Nex_v4.0` `main` at tree `f5c4bac0ca12d1099993937926dbf4dee2ae83ea` (1,395 entries) and `kron777/Sentience_5.5` `main` at tree `1767acf1fdb321d046261eb3c3059084c85fc0c8` (127 entries). It adds context but does not locate the canonical Sentence Code:

- NEX v4's normal terminal route is `NexKernel.process()` → `SoulLoop.respond()` → voice wrapper / symbolic fallback. SoulLoop's `orient()` classifies conversational response intent; its `intend()` selects one of NEX's persistent intentions to shape response purpose; `express()` returns prose. It does not emit an executable operation.
- v4 `eunoia.py` maps a human query to belief topics/keywords/matching beliefs. It is a proposed belief-retrieval translation; no callsite was found in the inspected kernel/API/SoulLoop path. v4 `nex/nexscript.py` is peer-to-peer belief offer/request encoding and is called when preparing selected Moltbook replies, not user commands.
- v4 `nex_intent_guard.py` is a regex action/capability refusal helper; no callsite was found in the inspected active entrypoints. `AgentBrain` contains a secondary LLM-generated `<tool_call>` JSON loop reached only if the normal kernel path raises. It has no stable schema/approval boundary; its registry dispatcher checks the tool name then passes kwargs directly. A registered `run_command` calls `subprocess.check_output(..., shell=True)`. Treat this as historical unsafe fallback, not a pattern to reuse. The separate ReAct loop and deferred execution queue also do not identify the existing Sentence Code.
- Sentience 5.5's `Cognitive_Reasoning_Node` stores `/user_instructions` as a `directive`, but the reasoning prompt omits that field and its result is not published in the inspected path. `Cognitive_Control_Node.evaluate()` is standalone. `Action_Execution_Node._perform_action()` simulates success; `Behavior_Execution_Node` accepts manual state dictionaries and logs actions without an actuator call; `Interaction_Interface_Node` emits canned feedback. The checked launch file omits `Action_Execution_Node`.

These are several distinct historical mechanisms, not an integrated sentence → typed operation → approved capability → verified execution chain. Keep them as source-history and design comparison only.

PR #369 also contains an owner-authored warning that a Sentence Code implementation had not been located in the NEX v5 tree at that time and must not be described as implemented there without a concrete external/differently named source reference: [owner review](https://github.com/kron777/Nex_v5.0/pull/369#issuecomment-7235702334). This does not negate the user's present instruction that the existing artifact is to be reused; it makes locating the original source/document the next necessary step.

### External tool-output provenance and trust-boundary characterization — PR #471 (29 November 2026)

PR #471 merged as `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Its test-only addition, `tests/test_tool_prompt_trust.py`, constructs a successful `web_fetch` `ToolResult` containing both a known source URL and hostile-looking external text. It inspects `ToolCaller.build_tool_prompt()` for preservation of the source and an explicit untrusted-data marker.

**Current finding:** the source URL is retained in `ToolResult.input`, but the current prompt wrapper emits the tool name and raw output without carrying that source through or explicitly marking the retrieved text as untrusted. The test records these missing conditions as expected failures. Therefore, a green workflow means the characterization test ran as designed; it does not mean the trust boundary has been repaired.

**Validation:** exact-head workflow [46231394283](https://github.com/kron777/Nex_v5.0/actions/runs/46231394283) completed successfully, including pytest, disposable sandbox and baseline checks. The probe makes no live web request and invokes no LLM. It is not an exploit demonstration and does not establish that hostile content has altered a model response.

**Research implication:** external tool output must be treated as untrusted input once it is reintroduced into a model context. OWASP's LLM01:2026 guidance notes that instructions and data share the same model token stream; provenance labels and structural separation can reduce risk but are not a hard security boundary. Enforcement belongs in trusted application code: constrain tool capabilities, validate structured outputs and arguments deterministically, and keep approval for privileged or irreversible effects outside model-generated interpretation. Reference: [OWASP GenAI Security Project — LLM01:2026 Prompt Injection](https://genai.owasp.org/llm2026/llm012026-prompt-injection/).

**Disposition:** preserve this as a test-backed Phase 0 boundary finding. Do not widen the tool allowlist, add state-changing tools, or treat a prompt marker as an authorization mechanism. Any runtime remediation must be separately scoped, traced through the full caller/consumer chain, validated against the governing specification and remain inside the applicable Gate 0 authority.

### What this means for the target

There is already a small, hardened bridge from a human sentence to a selected capability and bounded arguments, followed by result-to-response-context injection. That is a useful foundation for the broader goal, not the goal itself. The current code does not demonstrate the full sequence: human sentence → Mind Aspect interpretation → existing Sentence Code → typed operation → capability validation → explicit approval where required → execution → independent verification → grounded natural-language report.

### Next bounded research step — representation before expansion

1. Identify the canonical Sentence Code source path, schema and authoritative document from existing source references and consumers; the artifact is user-confirmed as existing, but its implementation location is not yet pinned in this trace.
2. Trace each existing Mind Aspect output from its source module to its actual consumers, preserving the distinction between the thirteen chat-faculty blocks and the descriptive 30-node map.
3. Trace the Sentence Code consumer chain and its actual Recursive Extrapolator/interface relationship. Do not assume the RDO development extrapolator is that runtime component.
4. Compare the existing representation with ToolCaller/ToolRegistry and record the precise mismatch. Only if an existing contract truly lacks a required field should a bounded extension be proposed for review; do not replace or recreate the representation.
5. Keep interpretation, operation representation, capability validation, approval, execution and verification as separate interfaces. A Mind Aspect or map position must never become an action veto.
6. Preserve the existing bounded arithmetic/retrieval tools as the known-good narrow path. Do not broaden the selector or add state-changing tools until the representation, policy and verification contracts are reviewed and tested.
7. Carry PR #471 into a bounded trust-boundary study: trace source metadata from `ToolResult` through prompt construction and later consumers; distinguish provenance display from enforced policy; design tests for source retention, untrusted-input isolation and deterministic downstream authorization. A textual marker alone is not a security boundary, and no runtime change is authorized by this characterization.

**Boundaries:** source study only; no runtime code, feature flags, tool allowlist, approval policy, database, frozen S-01–S-25/M1.8, Master Roadmap, Phase 0/Gate 0 boundary or host state changed.

## 75. Adaptive NEX development practice — when to study, build and reassess (29 November 2026)

**Purpose:** refine the human-led NEX development method so it can recognise when its understanding is no longer sufficient, when a bounded implementation is justified, and when a result needs observation before the next change. This is an engineering practice, not a NEX runtime faculty, autonomous authority, new roadmap or permission to cross Gate 0.

### One continuous process, three operating modes

- **STUDY — reduce consequential uncertainty.** Trace the actual source, callers, consumers, ownership, lifecycle, flags, tests, authority and operational assumptions. Keep competing explanations alive and identify evidence that could disprove them. Study may conclude with a test, a bounded change, a design correction, a deliberate non-change or an explicit UNKNOWN.
- **DEVELOP — change a demonstrated invariant or test a valuable hypothesis.** Proceed when the relevant contract is understood well enough, the change is bounded and reversible, the authority boundary is clear, and the test can distinguish success from failure. Change one coherent wire or invariant at a time.
- **OBSERVE — compare the result with the prediction.** Inspect exact-head CI, test outputs, the changed code, adjacent callers and consumers, integration effects and available runtime evidence. A green component test is not proof of subsystem coherence or beneficial whole-system behaviour.

These are modes, not phases or a fixed waterfall. Research and development can proceed concurrently when the proposed change remains justified. While CI runs, inspect a neighbouring contract, a caller, an alternate consumer, a test blind spot or a competing explanation. Do not claim the result before the exact-head check completes.

### When to return to STUDY

Study is triggered by evidence, not a calendar or a user having to say “study again”. Reassess after every substantive implementation, CI result, merge, source-snapshot change or material surprise. Strong signals include:

1. **Prediction failure:** a test fails unexpectedly, passes for a reason not understood, or the observed downstream effect differs from the hypothesis.
2. **Model staleness:** a new caller, consumer, owner, lifecycle stage, flag, branch head or source contract is discovered; existing documentation no longer matches the source.
3. **Repeated friction:** similar fixes recur across components, workarounds accumulate, or one local fix repeatedly exposes unexplained dependencies.
4. **Uncertainty exceeds consequence:** a broad, irreversible, cross-subsystem or externally consequential change is proposed while ownership, data meaning, persistence, rollback or runtime state remains unclear.
5. **Weak learning yield:** implementation adds activity without demonstrating consumption or value; a simpler existing mechanism may suffice; or more code would obscure the question that determines whether the feature is needed.
6. **Boundary confusion:** cognitive interpretation is being mistaken for an operation; a capability is being mistaken for approval; prompt text or a test is being mistaken for execution or verification; or a Mind Aspect/map position is being treated as action authority.
7. **Authority uncertainty:** the proposed change could affect the frozen register, Master Roadmap, Phase 0/Gate 0, Phase 1, or another approval boundary. This is a hard stop for the affected change until the proper authority is established.

A surprise is a reason to investigate the smallest relevant boundary, not automatically to redesign the whole system. Repeated surprises in supposedly independent components are stronger evidence that the shared architectural model may be wrong.

### The Study Gate before a non-trivial change

Ask five questions:

1. Have we traced the real source-to-sink path, caller, consumer, owner and lifecycle?
2. Can we explain the behaviour and name plausible alternative explanations and a disconfirming probe?
3. Is the invariant to preserve, including governance and action-authority boundaries, explicit?
4. Can a test or observation distinguish success from failure at the exact scope of the claim?
5. Would more study plausibly change the implementation decision?

If the first four cannot be answered for a consequential change, study first. If authority is unclear, do not cross the boundary. If the first four are sufficiently answered and another study is unlikely to change the decision, develop the smallest justified increment. If a change has landed or evidence is arriving, observe before selecting the next increment.

Scale study intensity to the uncertainty: a light refresh of changed code and its callers; a neighbourhood trace across direct consumers; a subsystem study of ownership, state transitions and failure recovery; or a system study only when evidence points to boot, persistence, global configuration or cross-subsystem authority. Do not expand the scope merely because more files exist.



### Control-flag coverage is a caller-graph property

A registered flag is not necessarily an enforced control. A central registry proves that a name and value type are recognised; it does not prove that every path to the controlled effect checks it. For any OFF/suppress flag, locate the effect-producing helper, enumerate every direct and indirect caller, and compare the location of the guard with the effect boundary. Prefer a guard in the shared decision/effect boundary when multiple callers can reach it. Characterize both the enabled positive path and every materially distinct entry path with qualifying input. An empty-data test cannot prove an OFF switch works: it may pass because the effect's threshold was never reached. Record registration, guard coverage, and runtime activation as three separate evidence questions.

### The recurring “How could this be better?” review

At each substantive checkpoint, review both NEX and the development method:

- **Causality:** Did we change the actual cause or only the visible symptom? Is there a simpler explanation or an existing mechanism we should reuse?
- **Coverage:** What neighbouring reader, alternate route, failure path, restart boundary or shared consumer could invalidate the result?
- **Evidence:** What did the test actually prove? What remained source-derived, unmeasured, host-unknown or only inferred? What counterexample would change our conclusion?
- **Efficiency:** Which repeated manual inspection, fragile step or duplicate record could be simplified? Can a validated check be automated without automating an assumption?
- **Architecture:** Did the change create a second owner, parallel store, duplicated policy, hidden coupling or unnecessary abstraction? Did it preserve canonical ownership and lifecycle?
- **Balance:** Are we doing too much development before understanding the system, or too much study after the decision is already clear? Keep OFT — not too much development, not too little — as a judgement about evidence and consequence, not a numeric target.
- **Next learning:** What did this work teach us about the system and our method? What specific observation would have the highest information gain now?

Keep the distinction: **discover the pattern before automating it; automate validated knowledge, not assumptions.** A repeated pattern creates a reason to investigate, not automatic permission for a bulk refactor.

### The learning pulse after each increment

Record a short, durable pulse in the relevant manual or handoff:

- **Expected:** the causal claim and predicted effect.
- **Observed:** exact source revision, test/CI/host evidence and outcome.
- **Delta:** what differed, including an expected effect that did not occur.
- **Confidence:** what is established and what remains uncertain, using evidence labels rather than false precision.
- **Consequences:** affected callers, consumers, owners, lifecycle and architecture notes.
- **Next mode:** STUDY, DEVELOP or OBSERVE, with the trigger and the smallest next action.

Then rescan the changed code and its callers, shared readers, alternate consumers, tests and shutdown/rollback owner. “One wire is never local”: a connection is not complete until its upstream inputs, downstream consumers and unintended side effects are understood.

### Practical loop

`ORIENT → STUDY when triggered → HYPOTHESISE → PROBE → DEVELOP when justified → OBSERVE → COMPARE → DISCOVER → VALIDATE → FORMALISE → AUTOMATE validated knowledge → REASSESS`

Stop studying when decision-relevant uncertainty is resolved or further evidence is unlikely to change the decision. Stop developing when the invariant is validated, the next step crosses an authority boundary, or the evidence model becomes inadequate. Record unavailable host/runtime evidence as UNKNOWN and specify the exact observation needed; do not fill the gap with a plausible story.

**Boundaries:** this method chapter changes no NEX runtime code, feature flags, schemas, databases, cognitive behaviour, tool permissions or action authority. Frozen S-01–S-25/M1.8, the Master Roadmap, Phase 0/Gate 0 and the Phase 1 prohibition remain unchanged. The Tibetan mind map stays descriptive; Mind Aspects remain interpretive, not action vetoes.

---

## 76. Route-level trust-boundary probe and language-representation locator update (29 November 2026)

### Route-level characterization — draft PR #474

PR [#474](https://github.com/kron777/Nex_v5.0/pull/474), branch `phase0/chat-webfetch-prompt-boundary-2026-11-29`, head `c35fcf1543566d4b4fcfe072a44e0b297d9e9150`, adds one test to `tests/test_gui.py`. It runs the real `POST /api/chat` route with a mocked `web_fetch` result and mocked voice transport. It checks that the fetched text reaches the actual model-facing user message, isolates the tool-output block from the user's own sentence, and records the current omission of the fetched source URL and an explicit untrusted-data marker as an expected failure.

The exact-head sandbox workflow [46235017162](https://github.com/kron777/Nex_v5.0/actions/runs/46235017162) completed successfully: **3,079 passed, 7 skipped, 6 xfailed, 86 subtests passed**. The disposable sandbox probe reported unprivileged execution, read-only source, disposable data/tmpfs, no default route and no outbound network. The map verification reported 30 nodes, 0 unverified, 12 dark and 2 blocked; it still warned that `VIRTUE_SLATE.md` and `mental_factors_inventory_alobha_spec.txt` are missing, and that `p13_finitude` carries a past-due UNBLOCK marker. These are documentation/map warnings, not authorisation to change flags or recreate missing doctrine. The test itself performs no live fetch and no LLM request.

**Interpretation:** this is an end-to-end reproduction of prompt-boundary exposure, not a successful prompt-injection demonstration and not a repair. The route performs the tool call before assembling the model request; the test proves the retrieved text is then included in that request. The missing provenance and untrusted-data framing remain open. A textual marker alone would not be a hard security boundary. No runtime code or tool policy was changed. PR #474 remains draft.

### Cross-generation language mechanisms — precise distinction

The historical-source locator now records a further NEX v4 finding: `nex_response_protocol.py` is actually imported by `nex_api.py`; its `classify_intent(query, prior_intent)` maps an incoming human query to a finite response-purpose/topic label, then the NRP retrieves matching beliefs and generates prose. This is a real sentence-to-response-intent path, but the output is not a machine operation or executable instruction. `nex_response_router.py` chooses answer-generation tiers. Eunoia maps concepts to belief topics; the standalone `nex_intent_guard.py` classifies capability/refusal categories but has no callsite in the inspected active API/terminal entrypoints. Keep these interfaces distinct.

The separate `Sentience_5.5` prototypes accept a raw instruction placeholder and can ask an LLM for action-shaped dictionaries, but the reasoning node's prompt omits the directive field, the standalone action node simulates success, and the behaviour node only logs action records. They are not a verified NEX v5 Sentence Code producer/consumer chain. The historical `Nex_v5.0_research` opcode corpus classifies generated Fountain output patterns rather than compiling user instructions. The private `nex-development-relay` contains only its transport README and a 25 November 2026 smoke-test inbox item; it supplies no Sentence Code artifact or NEX task handoff.

**Disposition:** the founder/user-confirmed Sentence Code remains an existing reuse constraint, with its canonical source, schema, producer and consumer **NOT LOCATED** in the source/document snapshots inspected. The NEX v4 response-intent classifier is the closest verified input-side predecessor found so far, but it does not justify substituting or rebuilding the canonical representation. Continue through authoritative authoring documents/source pointers, not by fusing historical fragments.

**Boundaries:** PR #474 is test-only; PR #473 is documentation-only. No NEX runtime code, feature flags, tool allowlist, database, mind-map authority, approval policy, frozen S-01–S-25/M1.8, accepted C-1 through C-4, revised U-08, Master Roadmap, Phase 0/Gate 0 or Phase 1 authority changed.

---

## 77. Cent intent encoder cross-repository trace — not Sentence Code (29 November 2026)

The adjacent owner repository `kron777/Cent_v1.3` was inspected because it contains `action/intent_encoder.py`. It is a distinct doctrine-grounded system narrator, not a NEX runtime source. Its encoder accepts a previously collapsed commitment object—not raw human language—and creates a timestamped intent/readiness envelope from the selected `choice`. The upstream contracts are CollapseEngine → CommitmentTracker → IntentEncoder. Internal thought-token generation feeds candidate shapes; the inspected interactive `interaction.py` path instead sends user text to a response-only LLM renderer. The entrypoint does not import or instantiate the action/decision modules.

Its downstream scheduler queues readiness but does not execute; the consequence mapper uses synthetic estimates; the embodiment mapper only maps a supplied intent to registered capabilities. The project README explicitly disclaims autonomous/goal-directed agent behaviour. This is a useful post-decision design distinction, not a human-sentence parser, executor, or canonical NEX Sentence Code. No Cent code is being ported.

**Disposition:** this lead is recorded as a false positive for the current Sentence Code locator, while preserving its potential value as a separate post-decision intent-envelope reference. The original user-confirmed NEX Sentence Code remains NOT LOCATED in the inspected sources; continue using exact authoring/source references rather than reconstructing from adjacent fragments.

**Boundaries:** documentation-only; no Cent source, NEX runtime, action authority, feature flags, database, mind-map policy, frozen specification, Master Roadmap, Phase 0/Gate 0 or Phase 1 boundary changed.

---



## 78. Current-main capability route ordering — learning pulse (29 November 2026)

An independent re-read of `tool_caller.py`, `tools.py` and the relevant `gui/server.py::api_chat` sequence confirms the current narrow sentence-triggered capability path and its ordering. The full source trace, blob SHAs and contract breakdown are recorded in `research/SENTENCE_TO_TOOL_WIRE_TRACE_2026-11-28.md` §15.

**Expected:** if the raw sentence is routed through ToolCaller, a recognised capability should be selected, receive bounded tool-specific arguments and return a ToolResult before the route decides whether to send a conversational response.

**Observed:** this is the source sequence. ToolCaller returns a tool-name string, not a general typed operation. The registry exposes only `web_fetch`, `python_exec` and `beliefs_query`. The arithmetic path uses a restricted AST interpreter, not arbitrary Python execution. Successful results are appended to prompt context before the thin-belief gate. That gate counts tier-labelled belief rows rather than capability results, so a successful arithmetic call can precede a gap refusal and remain absent from the final `tool_used` response field. Draft PR #459's exact-head fixture characterizes this ordering; it does not establish host frequency or settle the intended evidence policy.

**Trust boundary:** the current `build_tool_prompt()` emits the tool name and raw result output but drops `ToolResult.input`. For `web_fetch`, the fetched source URL is therefore lost from the tool block, and external content is not explicitly marked untrusted. PR #471 and route-level PR #474 are passing expected-failure characterizations, not repairs. A textual marker alone would not constitute an authorization boundary.

**Delta / learning:** capability selection, argument construction, execution, evidence composition, chat grounding and response delivery are distinct stages today. The current registry is read-oriented plus local arithmetic; this audit does not demonstrate a mutating action executor. Do not overstate the issue, but do not treat the narrow tool path as a general operation schema or approval system.

**Consequence:** future Sentence Code work must preserve a distinct typed operation and provenance contract, then separately establish capability validation and approval authority. Tool output must not be silently counted as belief evidence. Chat grounding must not be mistaken for execution approval. The Mind Map remains descriptive and Mind Aspects interpretive.

**Next mode — STUDY:** continue locating the founder/user-confirmed Sentence Code through exact authoring/source references and its real producer/schema/consumer. Trigger: the current v5 path and historical adjacent repositories have been bounded without locating that canonical artifact. Do not invent a replacement or fuse fragments.

**Governance:** documentation/research only. No runtime source, tests, flags, schema, database, tool allowlist, prompt policy, cognitive behaviour or action authority changed. Frozen S-01–S-25/M1.8, accepted C-1 through C-4, revised U-08, Master Roadmap, Phase 0/Gate 0 and the Phase 1 prohibition remain unchanged.


## 79. Membrane and ExecutiveControl boundary check — learning pulse (29 November 2026)

A direct source re-read of `stage4_membrane/classifier.py`, `router.py`, `theory_x/executive_control.py` and `gui/server.py` is recorded in `research/SENTENCE_TO_TOOL_WIRE_TRACE_2026-11-28.md` §16.

**Observed:** Membrane classifies a query only as INSIDE or OUTSIDE, then chooses self-model/inside-belief retrieval or outside-belief retrieval. INSIDE returns a fixed Philosophical register hint. It does not construct or approve an operation and the inspected classifier/router do not read the Tibetan Mind Map. ExecutiveControl is a heuristic voice-register classifier registered as a process-lifetime node, but the current `api_chat` route does not call `_executive.select()`; absent an explicit register, it initially chooses Philosophical. These names must not be confused with operation control or approval authority.

**Probe hypothesis:** `MembraneClassifier.classify_query()` checks the substring `you`. Therefore `youth` contains a self-inquiry keyword and may route a world-oriented query to INSIDE. This is a bounded source-derived candidate, not a verified defect or live-host occurrence.

**Next mode — STUDY:** a small table-driven characterization of classifier boundary words and their route/register consequences would resolve whether this is a real false-positive class. Do not change the classifier before measuring the exact inputs and downstream effects.

**Governance:** no runtime or policy change. Mind Aspects remain interpretive; the Tibetan Mind Map remains descriptive. Frozen S-01–S-25/M1.8, Master Roadmap, Phase 0/Gate 0 and Phase 1 prohibition remain unchanged.


## 80. Membrane classifier boundary probe — test-coverage finding (29 November 2026)

**Current source snapshot:** `main` at `52b93ddddf3e06e7701d291442f4e1992c07a862`. The classifier blob remains `84f68975083266ba1a3fecf5322664392711bf10`; the existing membrane test file blob is `2137d27538ad6e510dca6f94abbd9e5a677c910e`.

The existing `tests/test_membrane.py` covers representative self-inquiry phrases and representative world questions, but it does not cover substring boundaries or near-collision words. The classifier loops over `_SELF_INQUIRY_KEYWORDS` and applies `keyword in query.lower()`. Because `you` is one keyword, `youth` is sufficient to match it. The source therefore predicts that a world-oriented query such as “youth employment trends in South Africa” will be classified INSIDE. The existing world-query fixtures do not falsify this case.

**Evidence level:** source-derived deterministic test hypothesis, not yet executed as a test; no observed runtime frequency and no verified user-facing consequence. The router's INSIDE path would additionally attach self-model state and the philosophical register hint, so the effect is not merely a label change. The exact retrieval result depends on the supplied belief store and must be measured separately.

**Next bounded action:** add table-driven tests for (a) positive self-inquiry phrases, (b) world queries containing keyword substrings such as `youth`, and (c) neutral boundary terms. Capture classifier side and router return fields using controlled fakes. Before calling any mismatch a defect, confirm intended semantics against an authoritative membrane contract; do not infer that all pronouns or substring matches are wrong. If confirmed, propose the smallest token-boundary correction with regression tests, still subject to Phase 0 authority.

**Disposition:** test-coverage gap / candidate false-positive, not a runtime fix. No source, tests, map, flags, schema, database, prompt policy or authority changed. Mind Aspects remain interpretive; the Tibetan Mind Map remains descriptive. Frozen S-01–S-25/M1.8, Master Roadmap, Phase 0/Gate 0 and Phase 1 prohibition remain unchanged.


## 81. Membrane intent semantics and ExecutiveControl source/documentation reconciliation (29 November 2026)

**Current-main snapshot:** `b0b1171dce7757daa20ce1f417de2530b789b6cc`.

### Membrane intent contract

The current `theory_x/stage4_membrane/classifier.py` source blob `84f68975083266ba1a3fecf5322664392711bf10` lowercases the entire query and returns INSIDE if any configured self-inquiry keyword is a substring. The set includes `you`. This makes “youth employment trends” a deterministic candidate for INSIDE even though the architecture and classifier docstring describe the split as self-inquiry versus world-inquiry. `ARCHITECTURE.md` documents that same semantic distinction and identifies the INSIDE route's self-state/Philosophical effects. `theory_x/DOCTRINE.md` supplies positive INSIDE and OUTSIDE smoke examples, but does not define token-boundary semantics or a complete query grammar.

**Disposition:** the implementation/source mismatch is a well-grounded characterization candidate, but a token-boundary fix is not yet approved. Preserve a probe set that distinguishes explicit self-reference (“how are you feeling?”), philosophical/world inquiry (“tell me about consciousness”), ordinary world queries containing incidental substrings (“youth employment trends”), and mixed/ambiguous queries. Do not assume every use of “you” is incidental; test full sentence intent and route consequence.

### ExecutiveControl correction and documentation drift

The earlier §79 conclusion that current `api_chat` does not call `_executive.select()` is confirmed by a broader source scan, with an important historical-document conflict. `theory_x/DOCTRINE.md` §5 row 3 says Executive Control is wired at `gui/server.py:426` and cites EC-A results; that is a historical May 2026 status entry. Current `gui/server.py` source blob `ecaa6982544e883a50dbf85c5de1e10f74180c67` constructs and registers `_executive` at module import, but the active `api_chat` route contains an explicit 2026-05-29 comment saying to revert to the ExecutiveControl selection branch, and instead defaults to Philosophical unless the user supplied a register. The route later applies the Membrane's Philosophical hint only when no explicit register was supplied. No `_executive.select()` call appears in the inspected active route.

This distinguishes **constructed/registered** from **invoked on the chat path**. The Doctrine's historical “wired” status cannot be carried forward as current live route use without a fresh output trace. Nor does the present default Philosophical register prove ExecutiveControl is active; it is explicitly selected in the route's default expression.

**Evidence limit:** source inspection only; no live HUD traffic, runtime call counters, or host logs were read. The source says what the route calls, not how frequently a particular deployed host runs it. Do not remove the node or rewrite doctrine as part of this characterization.

**Development lesson:** a source trace must reconcile current call sites against dated architecture/doctrine notes and distinguish node construction, registry membership, invocation, output consumption and runtime-observed effect. “Registered” is not “wired”; “historically wired” is not “currently invoked.”

**Governance:** documentation/research only. No runtime, tests, feature flags, schema, database, tool allowlist, register policy or cognitive behaviour changed. Frozen S-01–S-25/M1.8, Master Roadmap, Phase 0/Gate 0 and Phase 1 prohibition remain intact.


## 82. Cognitive-node lifecycle versus causal influence — cross-node wiring audit (29 November 2026)

**Current-main snapshot:** `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Source inspected: `theory_x/__init__.py`, `theory_x/focal_set.py`, `theory_x/working_memory.py`, `theory_x/conversation_memory.py`, `theory_x/executive_control.py`, and the active `gui/server.py` chat route.

### Pattern discovered: lifecycle presence is not causal participation

The Theory X registry in `theory_x/__init__.py` checks structural conformance to `SentienceNode` and stores process-lifetime objects. Its own docstring describes registration as process-level monitoring. It does not schedule `tick()`, call `decay()`, or connect a node's output to a consumer. The Protocol's lifecycle language must not be mistaken for an implemented orchestrator.

The active chat path shows several distinct states:

| Component | Constructed / registered | Per-turn invocation | Output consumed by chat | Current source finding |
|---|---|---|---|---|
| FocalSet | Constructed and process-registered | `update()` called directly in `api_chat` when retrieved beliefs exist; not called through registry `tick()` | Its selected IDs feed WorkingMemory; the main retrieved belief set is not visibly replaced by the focal subset in this block | Active attention measurement and an indirect input to WM, not proof of general retrieval arbitration |
| WorkingMemory | Created per session on demand; not process-registered | Decay/add/get_active called directly after FocalSet update | Active items are conditionally appended to `belief_text` for Conversational register when belief count meets the gap threshold | A real but narrowly conditional cross-turn context path; the comment “log-only” does not describe the later injection path in full |
| ExecutiveControl | Constructed and process-registered | No `_executive.select()` call found in current `gui/server.py` | No current chat output from its classifier is consumed | Present and monitored as an object, but bypassed by current chat register selection |
| ConversationMemory | Constructed as a module-level object | No `_conversation_memory.tick()` or `.state()` call found in current `gui/server.py` | No output from this object is appended in the inspected route | Construction alone does not establish participation; the route's separate recent-dialogue mechanism must be traced independently |

This is not a judgement that any component is useless or should be removed. It is a correction to the evidence vocabulary. The registry's existence, a node's own unit tests, and a log line are not evidence that the node's state reaches the generated sentence.

### Causal chain to prove for every cognitive component

1. **Defined:** source and contract exist.
2. **Instantiated:** the active process creates the object.
3. **Registered/scheduled:** a registry or scheduler knows about it; specify which, because registration alone may only enable inspection.
4. **Invoked:** the active request path actually calls its mechanism.
5. **Output captured:** the return/state is retained, not merely logged or discarded.
6. **Consumed:** a named downstream input uses that output (retrieval candidates, prompt context, operation representation, etc.).
7. **Decision-relevant:** controlled comparison shows the output can change the intended downstream choice, without crossing an unauthorized boundary.
8. **Behaviourally observed:** the resulting response/action changes on a real host under a recorded test condition.
9. **Replicated:** the effect survives independent repetitions and relevant counter-cases.

Evidence must stop at the highest proven link. In particular, do not call a node “wired” without naming the consumer and showing the data path. Distinguish log-only observation from prompt injection and from action authority. A node that contributes interpretive context does not thereby gain capability validation, approval or execution authority; Mind Aspects remain interpretive and the Tibetan Mind Map descriptive only.

### Research consequence / next probe

Build a compact node-to-consumer matrix from current `main`: identify every instantiated Theory X node, direct call sites, registry/scheduler callers, output consumer, feature flag, log, and tests. Start with the four nodes above, then expand only where a call-site search finds a real integration edge. Use controlled tests to prove output consumption, not just object existence. For ConversationMemory, compare its own output against the route's separate recent-dialogue source before deciding whether it is unused, superseded, or duplicated. For WorkingMemory, characterize the exact register/gap-gate conditions and whether its “log-only” label is stale. Do not reactivate ExecutiveControl or alter register policy as part of this audit.

**Development-method improvement:** add a mandatory *causal participation check* to the research–develop–observe loop: for every claimed integration, record producer → invocation site → output value → consumer → observable consequence. This is the next refinement to “one wire is never local.” It catches dormant integrations, monitoring-only registrations, stale documentation and misleading “wired” status claims before they become assumptions in later work.

**Evidence level:** current-main source/call-graph inspection. No host runtime, logs, output counterfactuals, or behavioural frequencies were inspected. No test was added or executed. No runtime, test, feature flag, schema, prompt, map, register policy, tool allowlist or authority changed. Frozen S-01–S-25/M1.8, Master Roadmap, Phase 0/Gate 0 and Phase 1 prohibition remain unchanged.


## 83. Active chat faculty path — producer-to-prompt census (29 November 2026)

**Snapshot:** main at b0b1171dce7757daa20ce1f417de2530b789b6cc; primary route: gui/server.py api_chat; state construction: build_state().

The previous node census exposed an important correction: some modules are not called through the SentienceNode registry, but are nevertheless called directly by api_chat. The route contains a substantial explicit prompt-assembly pipeline. The correct audit target is therefore the active request's producer-to-prompt data path, not only registry/tick calls.

### Current source-visible paths

| Producer / subsystem | Route invocation | Prompt consequence | Conditions / limits |
|---|---|---|---|
| Membrane + WorldModel retriever | state.membrane.route(...) | Sets initial belief_text; route result can set register override | Requires both state objects; INSIDE/OUTSIDE path and retrieval result matter |
| Behavioural SelfModel | behavioural.tick() + format_for_prompt() | Appended to belief_text | Only when route result is INSIDE and behavioural model exists |
| SelfModel snapshot | Returned in route result and formatted for observability | Router's INSIDE route already injects self-state; server adds a log | Log is not a second prompt contribution |
| WorldModel Harmonizer | harmonizer.tick(), then formatter | Appended to belief_text | INSIDE only; text appended only when active paradox count is positive and formatter returns text |
| WorldModel disturbance | get_disturbance() | Conditional tension text appended | Depends on returned disturbance and register conditions; exact output not guaranteed per turn |
| ProblemMemory | find_matching(prompt), then format_for_prompt(id) | First matching open problem text appended | Only if a match exists |
| GoalManager | get_active() | No goal text appended; result is logged | Explicit comment records that prompt injection was removed after it bled an internal fountain goal into chat voice |
| Metacognition | tick() + format_for_prompt() | Non-empty pattern text appended | Called whenever component exists; output may be empty |
| NovelAssociation | format_for_prompt() | Non-empty association text appended | Component-dependent; comment says surfaced annotation is marked to avoid repeat |
| SelfNarrative | format_for_prompt(topic=prompt[:100]) via context | Non-empty autobiographical text appended | Topic matching and component availability determine output |
| AffectState | format_for_prompt() | Non-empty mood/valence text appended | Reads persisted DB state according to source comment |
| DriveEmergence | format_for_prompt() | Non-empty current-drive text appended | Reads persisted DB state according to source comment |
| SelfMindView | current_summary() | Non-empty cognitive-state summary appended | Conditional on component and summary |
| SocialPresence | current_summary() | Non-empty social-posture summary appended | Conditional on component and summary |
| WorkingMemory | get_active() | Recent-attended items appended | Only Conversational register and belief count at/above CHAT_GAP_MIN_BELIEFS; narrow cross-turn path |
| Recent dialogue | _recent_dialogue(...) | Included as the convo faculty block | Separate route mechanism; not evidence that ConversationMemory.state() is called |
| Tag retrieval | _tag_summary_block, _tag_search | Tag block enters faculty assembly | Query-dependent; separate from ConversationMemory |
| Operator / affect faculties | Multiple stance/composition functions | Named blocks enter _assemble_chat_blocks() | Some are assembled every turn; workspace arbitration/ablation flags can affect inclusion |
| ToolCaller / ToolRegistry | Select, build kwargs, execute, format result | Tool output is appended into belief_text before final prompt assembly | Tool execution can precede later grounding/gap decision; not action-approval authority |

The route then passes assembled faculty blocks and belief_text into voice_prompt, followed by the user prompt and response composition instruction. This proves a source-level path to model input for the conditional blocks above. It does not prove that the model attends to, obeys, or behaviourally expresses each block. Prompt inclusion is not equivalent to causal influence on the generated sentence.

### New distinction: prompt presence versus sentence influence

The evidence ladder needs one further split:

- **Prompt-present:** source shows non-empty text appended to the actual prompt for a controlled request.
- **Model-conditioned:** a controlled ablation or counterfactual comparison shows the generated output changes when the block changes or is removed, with other inputs held stable.
- **Task-relevant effect:** the change improves or harms the intended behaviour under predeclared scoring and counter-cases.
- **Replicated effect:** the result persists across seeds/sessions/representative prompts and is not merely wording noise.

A formatter returning text or a source concatenation is only a candidate causal input. It is not yet evidence of influence. Existing NEX5_CHAT_ABLATE and NEX5_CHAT_WORKSPACE code paths appear designed to support bounded contribution measurement, but their current configuration, safe use, test coverage and recorded host results must be inspected before relying on them. Do not turn on flags or run behavioural experiments as part of this Phase 0 source audit.

### Important negative result: GoalManager is observed, not injected

The chat route calls GoalManager.get_active() and logs the active goal, but deliberately does not append goal text to the chat prompt. The source comment explains the prior injection was removed because an internal fountain goal leaked verbatim into conversational voice. Therefore this is not an inactive GoalManager: it is actively queried for monitoring, while its returned goal is deliberately excluded from the current chat composition path. This is a useful example of a component with a real invocation but no prompt-consumer edge.

### Next bounded study

1. Map the exact final prompt order and identify every block's source and conditional guard.
2. Inspect the chat-ablation and workspace tests/docs to determine whether contribution experiments are already specified, retired, or permitted only under a separate authority.
3. Trace how the route's trace overlay records prompt assembly and tool events, and verify that it remains read-only/default-off.
4. Reconcile ConversationMemory against _recent_dialogue and other chat-history/tag retrieval paths; do not label it redundant until source and persistence semantics are compared.
5. Keep all claims at source/call-path level until an approved, controlled behavioural study supplies output comparisons.

**Disposition:** source-level active-route census; no runtime or test changes. No flags changed, no ablation run, no behavioural claim made. Mind Aspects remain interpretive; the Tibetan Mind Map remains descriptive; no prompt faculty gains operation approval or execution authority. Frozen S-01–S-25/M1.8, Master Roadmap, Phase 0/Gate 0 and Phase 1 prohibition remain unchanged.


## 84. Chat contribution instrumentation — what existing tests prove and do not prove (29 November 2026)

**Current-main snapshot:** b0b1171dce7757daa20ce1f417de2530b789b6cc. Files inspected: gui/server.py, tests/test_chat_ablation.py, tests/test_influence_trace.py, tests/test_influence_trace_integration.py, tests/test_self_present.py, influence_trace.py, theory_x/stage_tom/global_workspace.py.

### Three distinct instruments exist

1. **NEX5_CHAT_ABLATE:** named faculty blocks can be omitted before assembly; compassion and compass are exempt. tests/test_chat_ablation.py proves default-off full concatenation, named-block omission, exemption and unknown-name no-op. It tests the assembly function only. It does not call the language model, score replies, or prove a block changes behaviour.
2. **NEX5_CHAT_WORKSPACE / NEX5_SELF_PRESENT:** the workspace selector keeps exempt blocks then admits other non-empty blocks by salience within a character budget, preserving original order. With self-present enabled, salience can carry across turns. tests/test_self_present.py exercises salience momentum, eventual yielding to sustained signal, fail-safe fallback and persistence through the assembly helper. It does not establish improved conversational quality or reduced repetition in a live host.
3. **NEX5_TRACE_OVERLAY:** influence_trace.py documents default OFF. When enabled it records parent-linked JSONL events, hashes text-bearing values and avoids persisting raw prompt/reply content. Tests cover default-off behaviour, hashing, fail-safe sink rejection, fixture/runtime evidence labelling and output-identical tracing. The integration test verifies that tracing does not change chat block assembly and that trace selection metadata reflects the actual selected set.

### Important evidence boundary

The tests establish that the instruments are implemented and that their local mechanics behave as specified in fixtures. They do not constitute an authorised behavioural experiment, do not establish live-host configuration, and do not demonstrate that prompt-block removal or workspace selection changes answer quality. A unit test that proves a block was removed is not a test that proves the block mattered to the model.

The source's own comments describe workspace as provisional and default-off. The trace overlay is also default-off and explicitly read-only. Keep these states unchanged during this audit. Do not infer that the trace overlay has been enabled on the user's host, or that any runtime L4 evidence exists because tests can construct a runtime-context fixture.

### New method rule

For a future approved contribution study, separate the experiment into: (a) verify identical base prompt and controlled single-block intervention; (b) capture actual model inputs/outputs without leaking private text into trace artifacts; (c) predeclare task-specific scoring and counter-cases; (d) repeat across representative sessions; (e) inspect safety-relevant blocks and preserve exemptions; (f) report uncertainty and unintended side effects. The intervention should not begin until the governing Phase 0/Gate 0 authority explicitly permits it.

**Disposition:** test/source evidence only. No flags enabled, no model calls or behavioural trials performed, no tests executed in this session, no runtime changes. Frozen S-01–S-25/M1.8, Master Roadmap, Phase 0/Gate 0 and Phase 1 prohibition remain unchanged.


## 85. Conversation continuity is split across distinct stores and gates (29 November 2026)

**Snapshot:** main at b0b1171dce7757daa20ce1f417de2530b789b6cc. Sources: gui/server.py, theory_x/conversation_memory.py, theory_x/coincidence/tag_retrieval.py call sites.

The ConversationMemory class is not the only nor the active chat-history path. Current api_chat uses at least three distinguishable forms of continuity:

1. **Recent dialogue transcript:** _recent_dialogue() reads the conversations.messages table for the current session, selecting user/nex roles by descending message id, then reverses to chronological order. It excludes the just-inserted current user turn and normally includes up to three user+nex pairs. It sanitizes stored NEX replies before replay. This block is included only when NEX5_CHAT_MEMORY=1 and the session is admin. NEX5_CHAT_ANTIECHO=1 changes prior NEX turns to a short first-sentence gist while retaining the user's turns in full.
2. **ConversationMemory object:** theory_x/conversation_memory.py independently reads the same messages table using timestamp ordering and a configurable n_turns limit (default constructed as eight), returning structured turns. It is instantiated at module load, but the inspected api_chat path does not call its state() or tick(). Its class-level log is not evidence of current route use.
3. **Tagged thought memory:** coincidence.tag_retrieval supplies an always-in-prompt recent tag summary (up to three) and up to four prompt-matched tagged thoughts when available. This is a different retrieval representation from raw dialogue turns.

These mechanisms overlap in source data domain but have different selection, transformation, activation and prompt semantics. The correct status is not “ConversationMemory supplies chat continuity”: the active conditional transcript path is _recent_dialogue; the separately instantiated ConversationMemory object is not invoked in this route; tagged thought retrieval is another active memory path.

### Pattern / risk to investigate

Continuity is not one scalar or one store. Raw turn history, sanitized dialogue replay, anti-echo gist, tagged autobiographical thought, WorkingMemory attended beliefs and SelfNarrative topic matches can all contribute different context. Some are admin/flag gated; others depend on query matches or component availability. Their combined effects may reinforce continuity, duplicate content, or create competing narratives. This is a hypothesis about composition, not a measured defect.

### Next bounded study

Map the exact source rows and retention windows for each path; compare their overlap and ordering; identify whether the same event can enter the prompt through more than one path; inspect admin/flag gates and sanitization; then use fixture-only prompt assembly tests to characterize duplication without running model behaviour experiments. Do not consolidate or remove stores based on naming similarity. No data migration or runtime change is authorized.

**Evidence:** source and call-site inspection only. No host DB, logs or runtime configuration inspected. No tests executed. Phase 0/Gate 0 unchanged.


## 86. Continuity gate correction — active dialogue and tagged memory are opt-in (29 November 2026)

**Correction to §85:** the mechanisms were correctly distinguished, but their activation conditions need sharper wording. Current-main source and tests establish:

- `_recent_dialogue()` is called only when `_chat_memory_active(session)` is true. That helper requires both `NEX5_CHAT_MEMORY=1` and an admin session. `tests/test_chat_memory.py` exercises prompt inclusion for admin and exclusion for non-admin. The same flag also enables a one-retry anti-repeat check against recent NEX replies. This is not unconditional/default chat continuity.
- `tag_retrieval` is guarded internally by `NEX_TAG_FEEDBACK_ON`; its default is `0`. `recent_tags`, `tags_matching`, `tag_summary` and `format_prompt_block` return empty/disabled results unless the flag is exactly `1`. `gui/server.py` attempts to construct `_tag_block`, but the feature module's kill switch makes it empty by default. Thus tagged-thought summary and prompt matches are **potential conditional pathways**, not always-in-prompt context.
- `ConversationMemory` is instantiated at module import with `n_turns=8`, but its own module docstring says it is not registered in the process-lifetime registry. No `state()`/`tick()` invocation was found in the inspected `api_chat` path. Its tests prove isolated DB retrieval and protocol conformance, not chat-route integration.
- `_recent_dialogue` and `ConversationMemory.state()` read the same `messages` table but use different SQL ordering and selection: recent dialogue orders by integer `id`, selects `user`/`nex`, requests `limit*2+1`, drops the current user prompt if it is the final row, then retains up to `limit*2`; ConversationMemory orders by `timestamp`, selects the last `n_turns` rows regardless of role at query level, then reverses to chronological order. These are not equivalent windows.

### Revised continuity classification

| Path | Constructed / available | Active chat consumer | Default status established by source |
|---|---|---|---|
| `_recent_dialogue` | Helper exists | `convo` faculty block | Off unless admin + `NEX5_CHAT_MEMORY=1` |
| ConversationMemory object | Module-level instance, if construction succeeds | No call found in active route | No route consumer found; tests are component-only |
| Tagged thought retrieval | Helpers imported/called while building `_tag_block` | `tag` faculty block when non-empty | Off unless `NEX_TAG_FEEDBACK_ON=1` |
| WorkingMemory | Per-session in-memory buffer | Conditional `belief_text` append | Only when active items exist, Conversational register and belief threshold satisfied |
| SelfNarrative | Separate formatter path | Conditional `belief_text` append | Depends on topic match and component state |

The earlier phrase “tagged thought retrieval supplies an always-in-prompt summary” was too broad: it is only potentially present when its kill switch is enabled and matching tagged data exists. Likewise, recent dialogue is not a general default continuity path; it is explicitly admin/flag gated. Correcting the evidence matters more than preserving a neat narrative.

**Research consequence:** future continuity maps must show the activation predicate alongside producer and consumer. “In source path” must never be reported as “active by default.” Compare query windows only after capturing their exact predicates, ordering columns, role filters, sanitizers and current-turn exclusion rules. No flags changed; no runtime/test changes; no behavioural study. Phase 0/Gate 0 unchanged.


## 87. Fountain event lineage — human coincidence labels versus automatic Genius scores (29 November 2026)

The two tag families discussed in §86 are separate systems. They share fountain-event identity, not a shared classification pipeline.

### Human-applied coincidence labels

- Fountain producers write events into `dynamic.db.fountain_events`. The principal LLM fire path also writes a paired `sense.db.sense_events` record with stream `internal.fountain`; other paths include substrate-voice and quiescent outputs, while a duplicate-retrieval stillness marker can write an empty thought row.
- The explicit `POST /api/coincidence/tag` endpoint accepts `fountain_event_id` and one of `coin`, `maybe`, `non`. It reads the thought/timestamp, then writes the label to `fountain_events.tag` and `word_contexts.fountain_tag` with `write_many`. It subsequently calls `capture_and_persist` to record substrate context in `coincidence_context` and attempts hypothesis auto-scoring.
- The snapshot captures aperture, branch activation state, recent fountain events, recent surprises, recent daemon fires, one-hour fountain-event count, and last identity/pattern/witness context. It is a linked context row keyed by fountain event ID, not another event stream.
- **The tag write and context snapshot are not one all-or-nothing endpoint outcome.** Snapshot capture/persist is inside a separate try/except after the tag writes. If snapshot capture fails, the handler records an error but still returns `ok: true` for the label operation. Therefore an acknowledged label does not by itself prove a complete context snapshot exists.
- `tag_retrieval.py` reads `fountain_events.tag`, so this prompt pathway is driven by those explicit coincidence labels. Its rich formatter surfaces only `aperture`, `hot_branch` and `belief_delta_1h` from `coincidence_context`; other captured context remains stored but is not rendered by this formatter.
- The prompt block can contain up to three recent examples per tag class plus up to four prompt-matched examples. No cross-list event-ID de-duplication is visible in the assembly code; the same event may therefore appear in both parts. This is a possible repetition path, not evidence that it occurs at a material rate.

### Automatic Genius scores

- `run.py` constructs `GeniusTagger`, starts its loop (immediate first tick, then 60-second interval), and registers the instance with Theory X. This is configured lifecycle wiring in source; it is not proof that the user's current host process is running it.
- The tagger reads fountain-event rows and T6 beliefs, calculates a weighted score, and writes `STRIKING` or `ordinary` to `conversations.db.genius_tags`, one row per `(fountain_event_id, weights_version)`. It backfills a default 14-day window, then processes a rolling recent window. The module explicitly describes this as log-only with no behavioural effect on other nodes.
- `tag_retrieval.py` does not read `genius_tags`; it reads the separate `fountain_events.tag` field. The inspected chat composition builds its tag block from that retrieval module, not from the Genius score table. Do not describe automatic Genius scores as the source of the currently inspected tagged-thought prompt block.
- The scorer's documented V2 feature path is separately gated by `NEX5_SCORE_F2_V2`; the default is off, and a separately fitted weights file is selected when enabled. Keep the feature/weight pairing intact; do not infer host flag state from repository defaults.

### Input-domain boundary to characterize

The fountain generator can write empty-thought stillness marker rows into `fountain_events`. The Genius tagger's `_load_fires_window` query has no non-empty-thought predicate, so those rows enter the scoring loop. The coincidence tagging endpoint also validates the event ID and label but does not itself reject an empty thought; the retriever's tag queries filter only on non-NULL tag, not non-empty thought. This establishes a possible marker-row path through both label families, not a demonstrated bad label or live prompt injection. Characterize it with fixture tests before changing any filter or schema.

**Causal boundary:** fountain event production → (A) explicit label endpoint → context snapshot + coincidence retrieval, or (B) periodic Genius scoring → versioned log row. These branches must remain distinct until an authoritative design explicitly connects them. No code, DB, runtime or flag changes; no behavioural experiment. Phase 0/Gate 0 unchanged.


## 88. Genius-score downstream effects, rut mirror gate and narrative identity (29 November 2026)

**Correction to §87:** the Genius tagger is not merely an isolated log with only prospective consumers. That description is too broad. It remains non-actuating with respect to tools/physical capabilities, but current source has downstream readers and one narrative-generation path:

### Verified source chain

1. run.py constructs the persistent theory_x.stage_self_narrative.self_narrative.SelfNarrative, registers it and passes the same object to Metacognition; it later assigns that object to state.self_narrative.
2. gui/server.py::api_chat calls state.metacognition.tick() whenever the Metacognition instance is present. The Metacognition instance's tick() invokes self._narrative._maybe_notice_rut() through getattr.
3. _maybe_notice_rut() reads conversations.db.genius_tags rows with tagged_at in the last 5,400 seconds (90 minutes). It requires at least four rows. It writes a fixed rut_notice to narrative_log when the STRIKING fraction is at most 0.05 (5%), with a 7,200-second (2-hour) throttle between notices.
4. Later in the same api_chat path, state.self_narrative.format_for_prompt() is called and any returned text is appended to belief_text. Its query uses case-insensitive SQL LIKE with the full prompt[:100] as a contiguous substring of narrative content. This is a strict lexical match, not semantic topic matching. The rut note can therefore enter chat context only when this narrow predicate matches; actual frequency and user-visible effect are not established.

This means Genius classifications have a real **conditional narrative/observability consumer**. The chain is not a tool/action authority and no Mind Aspect or Tibetan map position gates it. The earlier statement that the Genius branch was not established as any chat-memory input must be narrowed: it is not read by tag_retrieval.py, but it can indirectly feed the persistent SelfNarrative path through the rut detector.

### Gate inconsistency — G-97

SelfNarrative.tick() checks NEX5_RUT_MIRROR_OFF != "1" before calling _maybe_notice_rut(). But the active chat caller does not call SelfNarrative.tick(); it calls Metacognition.tick(), whose private-method call invokes _maybe_notice_rut() directly and does not check that flag. NEX5_RUT_MIRROR_OFF=1 therefore does not suppress this invocation path in source. This is a source-verified caller/kill-switch inconsistency; whether the condition fires on the user's host is UNKNOWN. The inspected tests/test_self_narrative.py and tests/test_metacognition.py contain no rut-mirror flag or cross-caller regression case.

### Versioned sample denominator — G-98 characterization risk

The genius_tags schema uniquely keys rows by (fountain_event_id, weights_version), intentionally allowing multiple versions for the same fountain event. The tagger's version-scoped existing-ID query and backfill can therefore create multiple rows for one source event across versions. The rut detector's query selects only class by recent tagged_at; it does not constrain weights_version, group by event ID or de-duplicate. A re-tagged event can count more than once in the 90-minute striking-rate denominator. This is a supported source-level possibility, not proof that a live window contains duplicates or that a rut notice was mis-triggered. Notably, /api/decoder/recent explicitly selects the newest score row per fountain event for display, whereas the rut query does not apply that per-event collapse.

### Two classes named SelfNarrative — distinct prompt routes

- theory_x.stage_self_narrative.self_narrative.SelfNarrative is the persistent conversations-DB narrative_log writer/reader used by run.py and the GUI chat route.
- theory_x.stage_tom.self_narrative.SelfNarrative is a separate Fountain-generator helper, constructed only when NEX5_SELF_NARRATIVE=1. It builds a fresh narrative from recent substantive fountain fires, recent T6 beliefs, active branches, HOT self-observation, aggregate self-model and momentum, then injects it into the Fountain LLM prompt. It does not read the persistent narrative_log. Its write_narrative() only appends to a private in-memory list; get_narrative() calls build_narrative() and does not consume that list. The inspected current run.py wiring supplies the other SelfNarrative class to CoherenceGate/Metacognition/ProblemMemory/GoalManager/NovelAssociation. Do not treat the two class names as one store or one interface.

### Documentation/test consequences

The comments in substrate/init_db.py and theory_x/genius/tagger.py calling Genius “log-only” or describing consumers as future-only are incomplete against these current readers. The GUI also exposes Genius rows in /api/decoder/recent and /api/genius/recent; these are presentation consumers, distinct from narrative influence. The rut path needs an integration test for the kill-switch across both direct and Metacognition callers, and a fixture test with multiple weights versions for one fountain_event_id. Do not change source or weights before Gate 0.

**Evidence boundary:** current-main source inspection at b0b1171dce7757daa20ce1f417de2530b789b6cc; existing tests inspected but not executed. This proves source wiring, not current host flag state, running process, database row distribution, rut activation, prompt receipt by the model or behavioural effect. No runtime/code/DB/flag changes. Phase 0/Gate 0 unchanged.

## 89. Rut flag registry and SelfNarrative specification drift (29 November 2026)

### Flag registry status

NEX5_RUT_MIRROR_OFF is present in nex_config.KNOWN_FLAGS as a string flag. NEX5_SELF_NARRATIVE is registered as a boolean flag. tests/test_nex_config_flag_registry.py scans literal NEX5_ environment reads in NEX source and requires every read flag to be registered. Therefore G-97 is not a missing-registry typo: the flag exists in the central registry, but its guard is bypassed by one active caller.

The type distinction matters: the code compares NEX5_RUT_MIRROR_OFF exactly against the string "1"; it is not using a boolean parser. Do not infer the effective value on the user's host from registration or repository source.

### Specification status versus implementation

theory_x/SELF_NARRATIVE_SPEC.md still labels itself **DRAFT — awaiting Phase 26-build**. Its §5 table says SelfNarrative.tick() is a no-op and §3 v1 lists only goal completion and groove as write triggers. The current persistent implementation has evolved: tick() conditionally calls the rut detector; source call sites also write narrative entries for problem open/close, qualifying Gate acceptance, and qualifying NovelAssociation events. Current tests include several of those later trigger paths.

This is a source/specification drift, not authority to rewrite the old design document. The spec is explicitly draft and its status has not been elevated in the inspected repository. Keep it as historical design evidence; do not infer that the newer implementation additions were approved by that file.

The existing test named test_tick_is_noop passes on a fixture with no eligible Genius-tag rows; it proves no row is written in that empty-data case. It does not prove tick() is universally side-effect-free or test the active rut condition. That test name/description can be misleading when read without its fixture state.

### Development consequence

For each evolving faculty, compare its spec's status and claimed lifecycle against current source, callers and fixtures. A test called 'no-op' must state the data/flag conditions under which no-op was established. Preserve DRAFT, UNKNOWN and historical status rather than silently normalising the spec to match implementation. No source/spec mutation or tests executed; Phase 0/Gate 0 unchanged.

## 90. Genius sample time semantics and consumer denominator reconciliation (29 November 2026)

### Backfill time versus fountain-event time — G-99

GeniusTagger's default backfill window is 14 days. Its loop performs an immediate first tick at startup; the first tick calls _backfill(). The backfill selects fountain_events by their original ts, but passes the single current ts_now to _write_tag() for every event. The stored genius_tags.tagged_at therefore represents score/write time, not the source fountain event's ts.

The rut detector's 90-minute query filters genius_tags.tagged_at, not fountain_events.ts. After initial backfill, this window can contain rows for fountain thoughts produced across the previous 14 days, all scored during the recent backfill batch. It can therefore compute a supposedly recent quality/rut rate from a batch of historical material. The source proves this timestamp transformation and query mismatch; it does not prove that a rut notice actually fired or that the current host has a recently backfilled dataset.

Disposition: G-99 is an OPEN temporal-attribution risk. The intended sample clock must be established: scoring-time window or source-event-time window? If it is intended to represent recent thinking, event time is likely the relevant clock, but that is a design interpretation, not yet an authorized code change. Characterize backfill and steady-state samples separately; preserve both timestamps in any proposed evidence model rather than silently overwriting one with the other.

### Multiple dashboard/query units — G-98 refinement

The consumers of genius_tags do not share one aggregation contract:

- The rut detector counts recent rows by tagged_at and does not group by fountain_event_id or filter weights_version.
- theory_x/genius/panel.py returns recent score rows with their weights_version, so the displayed list can include more than one version row for a fountain event. Its summary stats use COUNT(*) GROUP BY class across the entire table, not only the newest/current version and not distinct fountain-event IDs. It then sets current_version from the newest returned tag row. Thus its aggregate rate is row/version-weighted while its current_version label is taken from one newest row.
- gui/server.py /api/decoder/recent instead collapses rows by fountain_event_id, keeping the newest tagged_at row for each event before attaching the score badge.

These may be intentional different views (score-run history versus latest score per event), but the contracts are not named as such. Until the intended statistical unit is specified, do not compare their counts/rates as if they measure the same population. G-98 remains a characterization risk, not a reproduced runtime defect.

**Evidence boundary:** current-main source at b0b1171dce7757daa20ce1f417de2530b789b6cc. No host DB or live score data inspected; tests not executed. No score, timestamp, schema, runtime, flag or prompt changes. Phase 0/Gate 0 unchanged.

## 91. Fountain-side SelfNarrative — live assembly, mixed clocks and test boundary (29 November 2026)

The second SelfNarrative class, theory_x.stage_tom.self_narrative.SelfNarrative, is an optional Fountain prompt builder. FountainGenerator constructs it only when NEX5_SELF_NARRATIVE=1, and the same flag gates its get_narrative() insertion into prompt_parts before the static spectrum standing-points. NEX5_SELF_NARRATIVE is registered as a boolean flag; its effective host value is UNKNOWN.

Its build_narrative() does not read conversations.db.narrative_log. It synthesises a prompt block from separate reads:

- Recent fires: select up to 18 newest fountain_events rows, then retain at most six substantive thoughts after minimum-length and first-60-character de-duplication. The SQL has no fixed age cutoff; the actual time span is determined by event cadence.
- Active branches: counts non-empty hot_branch values in fountain_events over the previous two hours and returns the top three.
- T6 beliefs: reads recent tier-6 belief contents (up to a 12-row candidate pool) and retains up to three after content/pattern filtering; no explicit age cutoff appears in this helper.
- HOT observation: reads the latest hot_observer belief with tier < 8; no explicit age cutoff appears in this helper.
- Aggregate self-model: separately computes statistical self-pattern information from beliefs.db, fail-safe if unavailable.
- Momentum: prepends the current carried thread when one is available.

These are intentionally different selection windows, not one coherent timestamped snapshot: six recent substantive fires, two-hour branch frequency, latest T6 and HOT records without explicit age bounds, aggregate state and current momentum. The resulting prose should be understood as a multi-window synthesis. Do not describe every component as “from the last few hours” or assume cross-source temporal consistency.

### Test evidence

tests/test_fountain.py::test_selected_bonsai_branch_is_carried_into_next_self_narrative_prompt explicitly sets NEX5_SELF_NARRATIVE=1 and NEX5_MOMENTUM=1, generates a fire on a forced highest-focus branch, verifies that the branch is persisted on the fire and momentum record, then calls _build_prompt() again and verifies the branch and carried-thread text appear. This is test evidence for the fixture-controlled source/selection/prompt continuity path. It does not invoke a real model or establish behavioural influence on generated content, and it does not establish the flag's current host value.

### Integration consequence

The Fountain-side narrative is a separate prompt input from the persistent chat SelfNarrative. It is generated from substrate reads and affects the next Fountain prompt only when enabled; the persistent chat class accumulates trigger-based narrative_log rows and conditionally renders them into api_chat belief_text. Keep both paths separate in future tracing. The Fountain generator comments also record that a previous EmphasisEngine use of get_narrative() was removed after it was diagnosed as a self_relevance contamination source; this is a historical reason not to reconnect the two mechanisms casually.

**Evidence boundary:** current-main source/test inspection at b0b1171dce7757daa20ce1f417de2530b789b6cc; no tests executed in this audit. Prompt-assembly test evidence is fixture-scoped, not model or runtime behaviour. No flags, code, DB or host state changed; Phase 0/Gate 0 unchanged.

## 92. Fountain branch narrative mixes attention domains and execution-path labels (29 November 2026)

Fountain-side SelfNarrative._active_branches() aggregates every non-empty hot_branch value in fountain_events from the previous two hours, counts each value and returns the top three. The query does not constrain event producer/path, thought length, stillness_reason or mode.

Current FountainGenerator writers use the hot_branch column for both actual dynamic branches and special execution-path labels:

- Main LLM-generated fire writes the branch selected from dynamic_state.status().branches (focus_num weighted pick).
- Substrate-voice fire writes the literal "substrate_voice".
- Quiescent fire writes the literal "quiescent".
- Voice-fallback fire writes the literal "voice_fallback".
- Duplicate-retrieval stillness marker writes an empty thought and NULL hot_branch, so this known stillness marker does not contribute to this specific aggregation.

The generator's trace metadata explicitly labels the substrate-voice, quiescent and voice-fallback records as producer paths. The same values are then treated by _active_branches() as peer group keys alongside actual subject branches. If one of these path labels is frequent enough within the two-hour window, it can appear in the narrative sentence "My attention in the last few hours has been on..." as if it were a topical branch.

**G-100 — OPEN / source-verified semantic aggregation risk:** one field serves both branch identity and producer-path identity, and the narrative aggregation does not distinguish those domains. Whether a path label reaches the top three on a real host is UNKNOWN. No live data or model output was inspected. Characterize event volume by producer/path and confirm the intended `hot_branch` contract before deciding whether to add a filter, use a separate source column or change the narrative wording. Do not alter persisted schema or prompt behaviour before Gate 0.

### Snapshot and eligibility nuance

build_narrative() assembles fires, T6 beliefs, active branches, HOT, aggregate self-model and momentum through separate helpers/connections and sequential reads, not one shared DB transaction or cross-database snapshot. This is an intentionally live/multi-window composition, but it is not a point-in-time atomic state. Its sources use different windows: recent event count (no fixed age limit), branch counts over two hours, aggregate HOT statistics over 24 hours, latest T6/HOT rows without explicit time cutoffs, and momentum stale after 30 minutes.

The T6/HOT narrative readers also do not filter paused=1, unlike the main WorldModel BeliefRetriever, which does. However, the inspected Harmonizer path uses paused as an intermediate resolution state: resolve() pauses the two beliefs, and the held-tension path explicitly unpauses them; the ordinary path retires/synthesizes and resets paused=0. This does not establish a broad persistent pause-policy violation. Treat paused-row visibility as an edge/interruption question until all pause producers and transaction failure semantics are traced.

**Evidence boundary:** current-main source inspection at b0b1171dce7757daa20ce1f417de2530b789b6cc; no tests run and no host DB inspected. No code/schema/runtime/flag changes. Phase 0/Gate 0 unchanged.

## 93. Momentum persistence precedes the paired Fountain event write (29 November 2026)

In the main generated-thought path, FountainGenerator calls capture_momentum() before it writes the corresponding sense_events and fountain_events rows. The sequence is:

1. Check _stopping().
2. If NEX5_MOMENTUM is enabled (default "1" in source), capture_momentum() upserts the single-row dynamic.db momentum record through the shared dynamic writer.
3. Check _stopping() again.
4. Only then insert the internal.fountain sense_events row and corresponding fountain_events row.

If shutdown arrives after the momentum upsert has committed but before the second stop check, the generator returns None without writing either event row. The carried thread can then refer to an output that was not committed as a Fountain event. It can be surfaced into the next Fountain SelfNarrative only if NEX5_SELF_NARRATIVE is enabled, the momentum is still within its 30-minute freshness limit and a substantive fire exists for build_narrative() to proceed.

**G-101 — OPEN / narrow shutdown consistency race:** source-level ordering makes this interleaving possible; it has not been reproduced. Existing tests/test_fountain_shutdown.py stop during voice generation or prompt assembly and verify no core event writes; they do not inject stop after capture_momentum returns and before sense-event insertion. tests/test_momentum_writer.py tests the isolated one-row persistence and resolution helpers but not the joint fire/momentum commit contract.

The momentum table is a single mutable id=1 row with no fountain_event_id foreign key. Its trace writer delta can link to an in-flight trace candidate when tracing is enabled, but the durable momentum row itself does not identify a committed event row. This is a provenance limitation, not by itself a functional defect.

**Disposition:** G-101 remains OPEN characterization. Add a deterministic seam test that blocks immediately after momentum persistence, sets stop, and asserts the agreed outcome for momentum and the core event pair. Decide whether momentum is provisional staging or committed continuity state. Do not alter write order or add a second event store before Gate 0.

**Evidence boundary:** current-main source/test inspection at b0b1171dce7757daa20ce1f417de2530b789b6cc; tests not executed. No live process, feature flag, database or cancellation race observed. No code/schema/flag changes. Phase 0/Gate 0 unchanged.

## 94. Genius scores have a direct Fountain prompt consumer (29 November 2026)

Correction/extension to §§87–90: Genius is not merely a dashboard/rut/narrative observability source. FountainGenerator has a direct prompt consumer, `_build_recent_striking_block()`, called from `_build_prompt()` unless `NEX5_GENIUS_PROMPT_OFF == "1"`. The flag is registered as a string; unset/other values leave this consumer enabled in source.

### Direct recent-STRIKING prompt block

- Reads `conversations.db.genius_tags` where class is `STRIKING`, `tagged_at` is within the previous 24 hours and older than five minutes; orders by score descending, initially up to 200 rows.
- Fetches matching `dynamic.db.fountain_events.thought` text and rejects missing/short text (<=10 characters).
- Greedily deduplicates first-sentence 5-gram overlap at Jaccard >=0.5, keeps up to ten, optionally applies the topic gate when `NEX5_CARRY_TOPIC_GATE=1`, samples up to two, then removes current groove-alert and static chronic-groove matches.
- If anything survives, appends the explicit prompt block `Recent voice of yours that landed as itself:` and the selected fire texts.

This is a real source-to-prompt edge: Genius tag → recent STRIKING selector → Fountain prompt text → next model generation. The stated design intent is an anti-template counterweight. It does not grant an action capability or approval authority.

### Two more score consumers / their activation

- A separate Layer-3 `CONTINUITY` prompt block reads the globally highest-scoring `genius_tags` rows when constructor setting `NEX5_CONTINUITY_N > 0`. It has no class/time/version filter in the visible query. Its constructor default is `0`, so this second prompt path is off unless configured. `NEX5_CONTINUITY_N` is registered as a string flag.
- The previously mapped persistent SelfNarrative rut-detector path reads recent Genius rows and may write to narrative_log; separate from both Fountain blocks.

### G-99 and G-98 interactions

The 14-day first backfill writes current scoring time into `tagged_at`. Therefore the direct 24-hour prompt consumer can treat historical event text from the backfill as recent scored material, after its five-minute exclusion. This is not merely a rut-detector concern. The intended meaning of “recent” (event time or evaluation time) remains UNKNOWN.

The direct selector also has no weights_version restriction or per-event grouping before its LIMIT 200. If one fountain event has rows under multiple versions, duplicate IDs can occupy multiple query slots. The subsequent thought de-duplication may remove duplicate text, but only after those rows have already consumed candidate capacity; distinct candidates below the limit can be crowded out. This extends G-98 from rut-denominator risk to candidate-pool diversity risk. No live duplicate distribution has been inspected.

### Test boundary

Inspected `tests/test_genius_tagger.py`, `tests/test_genius_tagger_shutdown.py`, `tests/test_fountain.py` and `tests/test_signal_rut.py`: they cover tagger scoring/writes/shutdown and other Fountain paths, but no targeted test was found for `_build_recent_striking_block()`'s query/window/version handling or the actual appended prompt block. The direct consumer is source-verified; test-verified integration is not established.

**Evidence boundary:** current-main source at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. No tests run, no host flags/DB inspected, no generated model output observed. No code/runtime/flag changes. Phase 0/Gate 0 unchanged.

## 95. HOT observer: retrieval/activation versus textual prompt inclusion (29 November 2026)

`_retrieve_context_beliefs()` selects one `hot_observer` belief from a 72-hour pool, randomly ordered and near-duplicate filtered. It appends the selected record to its result, after which `_build_prompt()` calls `bump_activation()` and records use/diagnostic retrieval history for every selected belief.

However, the prompt renderer then partitions `context_beliefs` into `_OWN_CONTENT_SOURCES` and `_SEED_SOURCES`. `hot_observer` belongs to neither tuple. The default `own_sense` block renders only `precipitated_from_sense`; the optional `NEX5_OWN_CONTENT_RENDER` block renders only distilled members of `_OWN_CONTENT_SOURCES`, explicitly excluding `precipitated_from_sense` and therefore also excluding `hot_observer`. No dedicated HOT text block or `retrieval_manifest` slot is written for the selected hot_observer row in this path. So the dedicated selection currently establishes retrieval + activation, not direct text injection into this prompt.

There is a separate textual route: the optional stage_tom SelfNarrative's `_recent_hot()` reads the latest `source='hot_observer'` belief where `tier < 8` and, when `NEX5_SELF_NARRATIVE=1` and at least one substantive fire exists, `build_narrative()` inserts it as `What I most recently noticed about myself:`. The same HOT record may therefore influence the Fountain prompt through this separate narrative builder, but not because the dedicated retrieval slot renders its selected row.

The comment on the dedicated retrieval slot says the meta-beliefs "actually reach the prompt". Against the current renderer, that statement is at least incomplete: prompt text inclusion depends on the separate SelfNarrative flag/read path. The retrieval diagnostic `/tmp/nex5_retrieval_history.log` records the selected HOT row, but it is not a durable prompt manifest. The persistent `fountain_retrieval_log` is populated from `retrieval_manifest`, and the HOT selection is not entered there.

**G-102 — OPEN / source-comment and observability contract mismatch:** clarify whether the dedicated HOT slot is intended only to refresh activation/erosion statistics or also to render its selected content. If textual inclusion is intended, define its prompt slot and manifest semantics before altering code. If activation-only is intended, correct the stale comment and preserve the separate narrative route. Tests inspected do not explicitly assert that a selected HOT slot appears (or does not appear) in prompt text. No behaviour change proposed.

**Evidence boundary:** source inspection at current-main snapshot above; tests inspected, not executed. The separate SelfNarrative test proves other prompt components (branch/momentum), not HOT text inclusion. No flags/runtime/DB state observed. Phase 0/Gate 0 unchanged.

## 96. Genius design-note lag versus implemented prompt consumer (29 November 2026)

`GENIUS_SCORE_v2.md` §7 describes the tagger as a signal-only component and explicitly says consumers that read `genius_tags` and alter behaviour—giving Fountain prompt context as an example—are future work after the tagger lands. The current source no longer matches that statement: FountainGenerator already reads recent STRIKING rows and adds selected thoughts to the next Fountain model prompt unless `NEX5_GENIUS_PROMPT_OFF=1`.

This is not evidence that the design note authorised the later consumer, and it is not evidence that the prompt consumer is defective. It is a historical design/current-implementation drift. Preserve the old document and its date; do not rewrite it or silently treat its proposed sequencing as a live specification. The current source is evidence of implementation, not proof of Founder Sign-Off or frozen-spec approval.

Development lesson: for any subsystem with a historical “does not yet” or “future consumer” statement, search current readers and prompt/action call sites before concluding the component is inert. Re-check this whenever new source consumers appear. The Genius case demonstrates why producer-only audits are insufficient: the tagger's own module docstring says log-only, while downstream Fountain, rut/narrative and HUD consumers now exist.

No source or design document changed. No tests run. Phase 0/Gate 0 unchanged.

## 97. Prompt-block manifest precedes final phrasing transformation (29 November 2026)

`_build_prompt()` constructs `_prompt_text`, then calls `_prompt_block_manifest(_prompt_text)` and stores the result in `self._last_prompt_blocks`. It also emits the `belief_manifest_recorded` trace event. Only after both records are created does it check `NEX5_PHRASING_ROTATE == "1"` and replace `_prompt_text` using `_rotate_item_referent()`. The function returns the transformed prompt.

The caller then supplies the returned prompt to `VoiceRequest` and separately emits the `fountain_voice_prompt_ready` trace event. Thus the model-facing prompt trace reflects the post-rotation prompt, while the durable `fountain_prompt_blocks` table is written later from `_last_prompt_blocks` captured pre-rotation.

`fountain_prompt_blocks` records block ordinal/name (first line prefix), content hash, length and bounded prefix, not full prompt text. When phrase rotation changes a block, its stored hash/length/prefix can disagree with the prompt ultimately sent to the model. The discrepancy is conditional on `NEX5_PHRASING_ROTATE=1`; source comment marks it default OFF. The helper test `tests/test_phrasing_rotate.py` verifies rotation text behavior but not prompt-manifest correspondence; no manifest-specific test was found.

**G-103 — OPEN / audit-manifest ordering mismatch:** move manifest capture after the final transformation or record distinct pre/post hashes with explicit labels, but only after the intended evidence contract is established. Do not change source before Gate 0. The prompt sent to the model is not altered by the manifest; this is an observability accuracy issue.

**Evidence boundary:** source-level order verified in current-main `theory_x/stage6_fountain/generator.py`; test file inspected, not executed. No host flag state or actual manifest rows inspected. No code/runtime/flag changes. Phase 0/Gate 0 unchanged.

## 98. HOT retrieval, retired beliefs and DriveEmergence candidate scope (29 November 2026)

### The HOT retrieval exception to the tier-8 exclusion

`theory_x/stage6_fountain/generator.py::_retrieve_context_beliefs()` has an explicit docstring promise: tier=8 retired beliefs are excluded from Fountain context; it further claims `drive_emergence.py` is among the other paths that bound tier <=5/6/7. The ordinary own-content query does apply `tier < 8`, and seed selection is separately constrained. However, the dedicated HOT query is appended afterwards and reads `source='hot_observer' AND created_at > ?` without any tier, paused or confidence predicate.

`hot_observer.observe()` initially writes tier=3, confidence=0.6, paused=0, retaining the originating `hot_branch` in `branch_id`. Harmonizer `_apply_synthesis()` can later retire a belief by setting `tier=8`, `locked=0`, `paused=0`, prefixing content with `[RETIRED]`, and leaving source/branch/confidence intact. Therefore a recently retired HOT record remains eligible for the dedicated 72-hour HOT query. It can be appended to the retrieved result and has `record_use()` called on it.

The selected HOT record is not directly rendered by the dedicated prompt block (G-102); it is therefore inaccurate to say this selection alone places the retired text in the next model prompt. But the use counter is durable: `ProvenanceErosion.record_use()` increments `use_count`, and DriveEmergence's repetition score reads that field.

### DriveEmergence does not currently enforce the claimed tier bound

`run.py` constructs DriveEmergence, starts its background loop (first tick immediately, then every 600 seconds), registers the node and passes the same object to VoiceEngine. Current `_background_tick()` candidate query selects `id, content, confidence, branch_id, use_count, created_at` for all beliefs where `confidence >= 0.15 AND paused=0 AND created_at >= now-14days`, with no tier or source predicate. `DRIVE_EMERGENCE_SPEC.md` states the same candidate predicate; thus current implementation and its dedicated design note agree, while the Fountain retrieval docstring's statement that DriveEmergence bounds tier <=5/6/7 is stale/inaccurate.

DriveEmergence's repetition score uses `(sum(use_count)/cluster_size) * recent_created_at_fraction`, where recent means created within seven days. A tier-8 record can contribute if it remains unpaused, sufficiently confident, in the 14-day candidate window, embedded into a qualifying cluster of at least four, and has a branch contributing to the required multi-branch convergence. If a selected HOT belief is re-read, its use_count can further increase the repetition score. This is not a guarantee that it will determine the winning drive; the embedding/cluster/threshold predicates still apply.

The resulting persisted drive topic is rendered as `Drawn lately to: ...` in `gui/server.py` chat `belief_text`. The same DriveEmergence object is passed to VoiceEngine; its `drive_alignment` axis contributes weight 0.10 to candidate ranking whenever the use-substrate VoiceEngine route is active. Therefore retired beliefs can, conditionally, influence a synthesized drive topic and downstream chat/VoiceEngine retrieval even though the dedicated HOT text slot is not rendered.

### Contract and test boundary — G-104

**G-104 — OPEN / source-comment and candidate-scope contract mismatch.** There are three different policies in play: ordinary Fountain own-content excludes tier 8; dedicated HOT retrieval has no tier filter; DriveEmergence candidate selection has no tier filter and its spec explicitly mirrors that broad scope. The Fountain docstring claims the latter is tier-bounded, but current source/spec disagree with that claim. Tests/test_drive_emergence.py supplies mocked candidate lists; its `_belief` fixture does not include a tier field, and the tests do not assert the SQL candidate-domain predicate. No fixture test covers a recently retired HOT belief moving through HOT retrieval/use_count into DriveEmergence.

Do not automatically add a tier filter: the DriveEmergence design note currently defines candidates by confidence, pause state and age, not tier. First settle whether DriveEmergence is intended to measure recurrence across the whole active/non-paused substrate or only live/non-retired beliefs, and whether retired HOT records should refresh use_count. If the former, correct the Fountain comment and document the exception; if the latter, the intended contract needs approval plus a targeted test before any fix.

**Evidence boundary:** source/test inspection at main `b0b1171dce7757daa20ce1f417de2530b789b6cc`. The run.py loop is configured in source; this does not establish it is currently running on the user's host. No live belief rows, drive topics, feature flags or VoiceEngine use were observed. No code, DB, flags or tests changed. Phase 0/Gate 0 unchanged.

## 99. use_count measures retrieval selection, not verified model exposure (29 November 2026)

`FountainGenerator._retrieve_context_beliefs()` calls `ProvenanceErosion.record_use()` for every row in the returned candidate list, before `_build_prompt()` filters the list into prompt-rendering groups. `record_use()` increments `beliefs.use_count`. `_build_prompt()` then calls `bump_activation()` for every selected `context_beliefs` row, again before rendering source-specific prompt content.

The dedicated HOT observer row demonstrates the difference: it is appended to `context_beliefs`, receives `use_count` increment and activation bump, but its source is neither `_OWN_CONTENT_SOURCES` nor `_SEED_SOURCES`; no dedicated HOT text renderer exists in this path. It therefore does not become model-visible text merely because it was selected. The candidate trace can record it as a candidate, but candidate trace/activation/use_count is not proof of prompt inclusion.

`DriveEmergence._repetition_score()` uses the sum of `use_count` across a cluster, divided by cluster size and multiplied by the fraction of members created in the last seven days. Consequently, DriveEmergence is measuring repeated retrieval selection/attention events (as implemented by the writer), not confirmed model consumption. A belief can contribute to drive recurrence without its content having appeared in the prompt on that selection.

A separate nuance: `ProvenanceErosion.record_use()` increments `use_count` but `_erosion_check()` advances erosion stage based on `reinforce_count`, not `use_count`. Thus the use counter does not itself advance the erosion stage; its known downstream scoring consumer is DriveEmergence.

**G-105 — OPEN / evidence-semantics contract.** Decide and name whether `use_count` intentionally means selected/retrieved, actually rendered into prompt, or consumed by a model call. Current source implements selection counting. Do not silently reinterpret historical counters as prompt exposure. If exposure is required, it needs a separate event/measurement or a precisely defined post-render increment, subject to the event-store constraints and authority; do not add a second store. Tests cover raw counter increment and DriveEmergence scoring separately, but no cross-test asserts candidate-selected versus prompt-rendered semantics. No code/test changes. Phase 0/Gate 0 unchanged.

## 100. Predictive drive feedback and empty-window surprise amplification (29 November 2026)

### DriveEmergence → prediction → surprise → next-fire consumers

run.py passes the same DriveEmergence instance to PredictiveSubstrate. PredictiveSubstrate's `_predict_internal()` computes a centroid from recent belief embeddings (weight 0.6), open-problem embeddings (0.3) and the current drive topic embedding (0.1), normalises it, chooses the nearest belief as representative content, and writes an `internal_belief` prediction. Its lifecycle waits one 300-second interval before the first tick and then verifies prior predictions before writing the next.

`_verify_one()` compares the frozen centroid against beliefs created in the prediction window; the nearest distance becomes `surprise_score`. It writes `surprise_events` and updates the prediction row. Global Workspace's `arbitrate()` is enabled in Fountain source unless `NEX5_GLOBAL_WORKSPACE` is set away from `1`; it selects a surprise event from the last 60 seconds when score >0.3, weights it at 1.0 and may prepend it as the focus frame. The query does not filter prediction_type.

The same surprise score also feeds Fountain crystallization: with `NEX5_SURPRISE_WEIGHT` unset/default `1`, `FountainCrystallizer` calls `confidence_for_fire()`. That helper selects the latest surprise event in the last 60 seconds without checking `actual_content`, prediction_type or surprise_flag, and maps score 1.0 to confidence 0.92 (0.70 + 0.22). The crystallizer uses that confidence for the newly deposited Tier-6 belief.

Thus the source-level feedback path is: DriveEmergence topic → internal prediction centroid → later surprise score → (A) Global Workspace focus framing and (B) confidence assigned to the next crystallized Tier-6 belief. This is a real conditional feedback path in source. It does not establish that the exact same generated fire is changed by the prediction, or how frequently the temporal windows overlap on the host.

### Empty prediction window — G-106

`PredictiveSubstrate._verify_one()` explicitly sets `surprise_score=1.0` and `actual_content=None` when no belief/sense/user-message observations exist in the prediction window. The derived flags are therefore `surprise_flag=1` and `big_surprise=1`.

Global Workspace's `_surprise_candidate()` selects the newest event in the last 60 seconds with score >0.3. Its `NEX5_GW_SURPRISE_NONEMPTY` guard excludes NULL actual_content and near-1.0 empty scores only when the flag equals `1`; source comment and flag registry establish default OFF. `_W_SURPRISE=1.00`, exceeding normal momentum (0.55), bonsai (0.50), drive (0.45) and stakes (0.90) salience. The empty event can therefore win the default workspace competition and be rendered as “something surprised you” with an empty quote. `tests/test_gw_surprise_nonempty.py` explicitly verifies that the empty row wins when the flag is off and is skipped when on.

The confidence consumer is more permissive: `confidence_for_fire()` does not exclude NULL actual_content, so an empty-window score of 1.0 can produce the maximum 0.92 confidence for a subsequently crystallized Tier-6 belief while the surprise-weight flag is enabled (source default `"1").

By contrast, `theory_x/life/surprise_loop.py::surprise_tick()` requires non-empty actual and predicted content before promoting a surprise into a belief. No `surprise_loop` reference/startup call was found in `run.py`; it is therefore not established as part of the current main boot graph. These three consumers have different eligibility semantics: GWT admits empty by default, confidence weighting admits empty, and the promotion helper rejects empty.

**G-106 — OPEN / evidence contract and default-gate mismatch.** Decide whether no-observation windows should count as expectation violations, whether they should affect belief confidence, and whether GWT may present them as meaningful surprises. Do not simply reuse one global filter: each consumer's intended population may differ, but it must be explicit and tested. Preserve the distinction between no evidence / no event and observed-but-unexpected evidence. No fix or flag change made; Phase 0/Gate 0 unchanged.

**Evidence boundary:** source + focused test code inspected at main `b0b1171dce7757daa20ce1f417de2530b789b6cc`; tests not executed. The existing GW test verifies candidate helper behaviour, not end-to-end timing or host impact. Current environment flags, running loops and database event distribution remain UNKNOWN.

## 101. DriveEmergence fan-out ledger — one state, multiple influence contracts (29 November 2026)

run.py constructs one DriveEmergence instance, starts its background loop and passes that same object to several consumers. The topic is not a single prompt-only feature:

- **VoiceEngine:** `_score_candidate()` embeds the active drive topic and adds a cosine-similarity `drive_alignment` axis weighted 0.10 to candidate score. It changes retrieval ranking only when the VoiceEngine route is used; it is not an approval or action gate.
- **PredictiveSubstrate:** `_predict_internal()` adds the current drive embedding at weight 0.10 to the centroid, alongside recent belief embeddings at 0.60 and open-problem embeddings at 0.30 when present. It selects the nearest recent belief as representative content and predicts the next internal-belief window. Its belief input query is the latest ten rows with no tier or paused filter; do not silently import the WorldModel retriever's eligibility contract into this separate predictor.
- **Fountain:** when `NEX5_GLOBAL_WORKSPACE` is unset/default `1`, the drive text is passed as a candidate into Global Workspace arbitration. Separately, FountainGenerator appends `format_for_prompt()` output directly to `focus_block` when non-empty. These are two distinct insertions: a winning drive can first appear inside the workspace framing and then again as the direct drive line in the ordinary DRIFT prompt path. Wide-mode rendering intentionally omits the workspace and drive lines from `_wide_fac`; do not assume the same prompt seam for DRIFT and wide fires.
- **Chat:** `gui/server.py` directly appends `drive_emergence.format_for_prompt()` to `belief_text` when the AppState object is present. It separately appends `SelfMindView.current_summary()` as `Current cognitive state:`. That summary reads the current drive topic and, when active_drive_count > 0, describes “one drive forming around...” the same topic. The two textual descriptions can therefore coexist in one chat prompt.
- **SelfMindView snapshots:** the same DriveEmergence state is read as `current_drive_theme`, included in combined snapshot content for tag generation, and persisted in `self_mind_snapshots`. Its `current_summary()` recomputes current state; it is not merely replaying the last saved snapshot.

### What this means for causal interpretation

DriveEmergence is a shared state source with multiple read contracts: semantic ranking (VoiceEngine), prediction-basis weighting (PredictiveSubstrate), prompt framing (Fountain GWT), direct prompt text (Fountain and chat), and descriptive self-state/snapshot tagging (SelfMindView). None of those uses grants capability, approval or execution authority. Each path must be traced and tested independently.

The same drive topic can be rendered more than once in Fountain DRIFT and chat because independent consumers append it. This establishes source-level duplication opportunity, not measured model attention or harm. A future test should capture the fully assembled prompt for a winning-drive DRIFT fire and a chat turn, then count distinct drive-topic occurrences; keep wide-mode cases separate.

**Evidence boundary:** current-main source inspection at `b0b1171dce7757daa20ce1f417de2530b789b6cc`; no actual feature flags, AppState wiring or host runtime values inspected. The source startup passes the shared object to these constructors, but host processes are unobserved. No code/test/runtime changes; Phase 0/Gate 0 unchanged.

## 102. Surprise consumer eligibility matrix — same event, different meanings (29 November 2026)

**Correction to §100 / G-106:** the empty-window score itself is not an implementation defect. `theory_x/PREDICTION_PROTOCOL.md` §5 explicitly requires `surprise=1.0` when the comparison set is empty, explaining that nothing happened where NEX expected activity. `tests/test_predictive_substrate.py` verifies score 1.0 and `big_surprise=1`. The unresolved question is how different consumers should represent and use that specified event.

| Consumer | Eligibility rule | Effect of empty event |
|---|---|---|
| AffectState | `surprise_flag=1`, since the prior tick | Included; contributes to mean score × 0.2 arousal bump |
| Global Workspace | score `>0.3` in last 60s; no flag check; empty excluded only if `NEX5_GW_SURPRISE_NONEMPTY=1` | Default path can frame it with an empty quote; test explicitly proves this |
| Surprise-weighted crystallization | newest event in last 60s; no flag, content or prediction-type filter | Score 1.0 can set next T6 confidence to 0.92 |
| `life.surprise_loop.surprise_tick()` | `surprise_flag=1` and both actual/predicted content non-empty | Empty event rejected; this loop was not found in `run.py` boot wiring |

### Threshold divergence — G-107

Prediction Protocol's binary surprise flag uses `_SURPRISE_THRESHOLD=0.5`. Global Workspace instead uses raw score `>0.3`, without checking `surprise_flag`; therefore an observed score such as 0.40 (flag=0) can still enter attention competition. The `NEX5_GW_SURPRISE_NONEMPTY=1` filter excludes NULL/near-1 empty windows but does not raise the score threshold to 0.5.

`confidence_for_fire()` selects the latest `surprise_events` row, selects `surprise_flag` and `big_surprise` columns but ignores them, and continuously adds `0.22 * score` to base confidence. A non-flagged observed score of 0.40 therefore produces 0.788 rather than the stated routine baseline of 0.70. The empty 1.0 event produces 0.92. AffectState, by contrast, reads only flagged events; surprise-loop requires flagged + non-empty.

**G-107 — OPEN / consumer-threshold contract question:** these differences may be intentional sensitivities, not a defect. They are not interchangeable semantics: candidate salience (>0.3), binary prediction surprise (>0.5), mood reaction (flag=1), continuous confidence weighting (any score), and promotion eligibility (flag+non-empty). No common threshold should be imposed by guesswork. Decide and document each consumer's intended population, and add matrix tests for scores 0.30, 0.40, 0.50, 0.51, empty 1.0 and valid high-surprise content. Preserve prediction_type distinctions where relevant.

**Evidence boundary:** PREDICTION_PROTOCOL, source and focused tests inspected at current-main snapshot `b0b1171dce7757daa20ce1f417de2530b789b6cc`; tests not executed. No live surprises, host flags or loop state observed. No source, DB or runtime changes; Phase 0/Gate 0 unchanged.

## 103. Genius backfill also feeds active AffectState valence; SocialPresence is not active (29 November 2026)

### Genius → AffectState → chat

`run.py` constructs AffectState, starts its 300-second background loop, registers it, and assigns it to `AppState`. `gui/server.py::api_chat` then appends `state.affect_state.format_for_prompt()` to `belief_text` when the object exists. The formatter returns only `Affective state: <mood_label> (valence <x>)`; it does not expose arousal in that block.

`AffectState._compute_valence_delta()` first requires at least one eligible tier>=5, confidence>0 belief (and if `NEX5_EXPECT_MOOD` is enabled, it additionally limits to authored/self/seeded sources). After calculating confidence-weighted belief polarity, it reads every `genius_tags` row with `tagged_at` in the last 90 minutes. At least five rows are required. It computes the STRIKING rate, maps it around a 20% baseline to a bounded [-1,1] nudge, scales that by 0.30, blends it with belief polarity and updates valence/mood.

Therefore the 14-day Genius first-backfill timestamp behaviour in G-99 can also make historical fires count as the current 90-minute self-evaluation used by AffectState. And G-98's multiple weights-version rows can multiply-count the same fountain event in that valence denominator. This makes both risks affect more than the rut detector and Fountain prompt sample: the resulting valence and mood are then injected into ordinary chat prompt context through AffectState. Conditions include the eligible-belief precondition and at least five recent-tag rows; host occurrence remains UNKNOWN.

### Surprise → AffectState arousal — downstream gating nuance

AffectState separately reads surprise_events since its last tick where `surprise_flag=1`; it adds mean surprise score × 0.2 to arousal after baseline decay. This includes protocol-defined empty comparison windows, because those rows carry surprise_flag=1. However, its ordinary chat formatter omits arousal and prints only mood/valence. The separate Fountain novelty modulation `_valence_reach()` is gated by `NEX5_VALENCE_DRIVE=1` (source says default OFF), and the composed-emotion Fountain prompt line is gated by `NEX5_MOOD=1` (default OFF). Do not claim that surprise arousal directly changes default chat wording or default Fountain candidate selection. When those flags are enabled, arousal can participate in those separate consumers.

`SocialPresence` must not be treated as an active arousal consumer in the current boot graph. Although its class can read affect_state.arousal and render a “Recent voice: tone arousal...” summary, current `run.py` explicitly says the node was cut in 2026, sets `_social_presence=None`, and passes None into Metacognition/AppState. Its prompt injection block in `gui/server.py` is conditional on a non-None AppState value. The class and tests remain in source, but current run.py wiring does not activate it.

### Evidence consequence for G-98/G-99

Extend G-98's duplicate-version denominator risk to AffectState's 90-minute Genius valence rate. Extend G-99's backfill clock mismatch to the same AffectState window. The affect path is currently a live source-wired consumer (unlike SocialPresence), but this audit does not establish current host run, flag values, recent row counts, or whether enough events exist to cross its five-row threshold.

**Evidence boundary:** current-main source inspection at `b0b1171dce7757daa20ce1f417de2530b789b6cc`; no tests executed. No host DB/flags/process status observed. No code/runtime/flag changes. Phase 0/Gate 0 unchanged.

## 104. AffectState validation boundary and boot-order race (29 November 2026)

`tests/test_affect_state.py` covers surprise→arousal through `test_flagged_surprise_raises_arousal`, `test_unflagged_surprise_no_arousal_bump` and `test_no_dynamic_reader_no_surprise_delta`. These tests use a mocked dynamic reader and zeroed component deltas; they establish the background-tick integration behavior for flagged versus absent rows. They do not test an actual PredictiveSubstrate empty-window row (`actual_content=NULL`) flowing through the real database query.

The same test file contains **no** `genius_tags`, `_GENIUS_VALENCE_WEIGHT` or `genius_nudge` reference. So the Genius-score→AffectState valence formula is source-inspected but has no focused unit coverage in this file. Its ordinary prompt formatter is tested and explicitly returns mood + valence without arousal.

`run.py` starts the GeniusTagger thread before it constructs/starts AffectState. GeniusTagger's thread performs an immediate initial tick/backfill; AffectState's thread also starts with an immediate tick. There is no startup join/barrier forcing the backfill to complete before the first AffectState read. Therefore first-tick exposure is a race/ordering possibility, not deterministic. Later AffectState ticks run every 300 seconds; whether the backfill is still in progress or complete at that point depends on row volume and thread timing.

Test interpretation: existing unit tests establish isolated methods/consumer behavior, not the full startup sequence or event-time/tagged-time effects. Recommended bounded fixtures (after Gate 0 authority): (a) old source event timestamps stamped with one current tagged_at; (b) same source event under multiple weights versions; (c) five eligible tags + one eligible T6 belief, assert Genius valence denominator according to the agreed event/score-time contract; (d) flagged empty actual_content row and verify AffectState arousal path. No code or tests changed/executed.

## 105. NEX5_EXPECT_MOOD changes the baseline sample before its pre-registered gate opens (29 November 2026)

`NEX5_EXPECT_MOOD` has two independent effects in `AffectState`:

1. `_compute_valence_delta()` calls `mood_on()` to conditionally append `AND source_kind IN ('authored','self','seeded')` to the high-tier belief polarity query. When OFF, the query includes all beliefs with `tier >= 5 AND confidence > 0`; when ON, only authored/self/seeded source kinds remain. This changes the baseline polarity sample immediately, independent of `mood_eligible()`.
2. `_background_tick()` separately checks `mood_on()` and, only when `mood_eligible()` is true, adds the capped `expectations.mood_nudge()` to valence.

`observation_reports/expectMood_PREREGISTRATION.md` §3 states that ON and OFF are behaviourally identical from arming until the first negative admitted event opens the mood gate. That assertion is not guaranteed by the current code: the source-kind filter changes as soon as the environment flag changes, before the gate opens. If high-confidence external/read beliefs in the top-20 sample have polarity different from authored/self/seeded beliefs, the baseline `valence_delta` can differ during the nominally identical period.

The own-only filter is not a recent accidental edit: it was already present in the Oct 27 source snapshot (`affect_state.py` at commit `a21831b24f9b59d483a031864d289e12c6d82159`); the pre-registration was committed Nov 7 (`a242716ca33bf8716af70e8caf26bb67c06d78ee`). `tests/test_affect_state.py` contains no `NEX5_EXPECT_MOOD`, `source_kind` or `own_only` coverage. The source has two `mood_on()` call sites, but tests currently do not characterize their combined toggle semantics.

**G-108 — OPEN / pre-registration confound, arming blocker.** Before the flag is armed, the owner must decide whether the own-only polarity restriction is intended to be part of the treatment. Either the pre-registration must explicitly include both effects and add a baseline/source-mix measure, or the implementation must separate the controls under approved authority. Do not toggle the flag, silently edit the pre-registration, or treat its stated pre-gate equivalence as established. The pre-registration itself says arming requires the owner's explicit call; no arming was performed.

**Evidence boundary:** source at current main and historical Oct 27 snapshot; pre-registration commit metadata; focused test source inspected, not executed. No host belief distribution inspected, so actual baseline divergence is UNKNOWN. No code, flag, spec or pre-registration changes. Phase 0/Gate 0 unchanged.

## 87. Fountain tag lineage and Genius-score feedback consumers (29 November 2026)

**Correction to the preceding continuity account:** the coin/maybe/non label stream and the Genius score stream are separate, but the GeniusTagger is not system-wide log-only. Its module and the `run.py` startup note call it log-only and say downstream consumers do not exist; current Stage 6 source directly reads `genius_tags` and uses those rows in prompt construction and selection. The scoring daemon is a writer; the system around it has consumers. Treat the older log-only statements as stale.

### Operator-assigned coincidence labels

1. Stage 6 writes Fountain outputs to `dynamic.db.fountain_events` through several output paths (ordinary, substrate-voice, quiescent and voice-fallback paths were inspected).
2. The GUI client (`gui/static/app.js`) sends `POST /api/coincidence/tag` when the operator chooses `coin`, `maybe` or `non`. The route validates the event ID and label, reads the thought, then writes `fountain_events.tag` and updates any existing `word_contexts.fountain_tag` rows in one `write_many` operation.
3. It then attempts a tag-time snapshot in `coincidence_context` and hypothesis auto-scoring. Both are best-effort: exceptions are logged and swallowed after the primary label updates, so an `ok` tag response does not prove that the context snapshot or hypothesis scoring succeeded.
4. The decoder loop reads new non-empty Fountain events by monotonically increasing event ID, tokenizes them, and inserts per-word `word_contexts` rows carrying the event's current `tag`. The tag route also updates rows already decoded. This covers both orderings: tag-before-decode is inherited from `fountain_events`; decode-before-tag is updated by the API.
5. `context_capture.capture()` records a broader substrate snapshot at tag time: aperture/branch state, recent Fountain events, surprises, daemon firings, belief-fire count, and latest identity/pattern/witness records. Snapshot persistence is an upsert keyed by `fountain_event_id`.

### Retrieval of operator-assigned labels

- `tag_retrieval` reads `fountain_events.tag` directly; it does not read the Genius table or use `word_contexts` as its prompt source.
- Its kill switch is `NEX_TAG_FEEDBACK_ON`, default `0`. When enabled, the summary reports counts and up to three recent examples per label; the query-matched path takes up to four recent rows whose thought contains the entire lower-cased prompt as a SQL `LIKE` substring. This is literal substring matching, not semantic retrieval.
- The rich rendering joins only three context fields into the prompt example: aperture, hot branch and one-hour Fountain-event count. The larger stored snapshot is not itself injected by this formatter.
- The summary and query-matched paths are concatenated independently; the same event can qualify for both. Duplicate prompt examples are therefore possible in principle; prevalence is not measured.

### Automated Genius-score lineage and actual consumers

- Training labels live in `conversations.db.genius_training` (`fountain_event_id`, `striking`). The scorer reads that table to fit the v2 weights. This binary striking/ordinary training signal is distinct from later `coin/maybe/non` operator tags; the live tagger's fire query does not select `fountain_events.tag`.
- `run.py` instantiates and starts `GeniusTagger` at a 60-second loop interval. The tagger reads Fountain events plus recent T6 beliefs, computes the five-feature score, and writes `conversations.db.genius_tags` rows keyed by `(fountain_event_id, weights_version)`. Runtime weight-file availability and successful host operation remain unverified here.
- **Consumer A — recent-striking prompt block:** `FountainGenerator._build_recent_striking_block()` reads STRIKING rows from the previous 24 hours, excludes the latest five minutes, ranks by score, examines up to 200 candidates, removes near-duplicate first-sentence 5-gram sets (Jaccard threshold 0.5), keeps up to ten and samples up to two. It filters active groove phrases and has an optional topic gate. The resulting lines are appended to the Fountain generation prompt unless `NEX5_GENIUS_PROMPT_OFF=1`. The source default is therefore enabled when data/readers exist.
- **Consumer B — adaptive reanimation governor:** `_retrieve_context_beliefs()` reads Genius classes from the previous 90 minutes unless `NEX5_GOVERNOR_OFF=1`. With at least four rows and striking rate at or below 5%, it changes dormant-belief reanimation cadence from every 20th Fountain fire to every fifth. In the same trough branch it can write a `tier=6`, confidence `0.6` belief from source `self_rut_notice`, throttled to once per two hours. The selected reanimated belief is added to the method's Fountain-context result, which is then used by prompt construction. This is a source-level influence path; no claim is made that the threshold fired on the user's host.
- **Consumer C — optional continuity layer:** `NEX5_CONTINUITY_N` defaults to `0`. When positive, the generator retrieves high-score fire IDs and appends their thought text to the Fountain prompt. That query orders by score but does not filter class, age or weights version. This is a separate, opt-in path from the recent-striking block.
- **Presentation consumers:** the decoder ticker and `/api/genius/recent` expose Genius scores/classes for HUD display. Presentation is not itself a cognitive effect.

### Evidence and unresolved issues

- The two streams must stay distinct: operator-applied coincidence labels are not equivalent to the supervised binary Genius training labels or the machine's later score/class.
- There is an implemented source path from Genius score to future Fountain prompts and belief selection. This establishes prompt/selection participation, not model attention, output change, task benefit or replicated behavioural influence.
- The tagger's own module/class documentation and `run.py` startup message are stale at system level. They should describe the writer/producer role and name the existing Fountain consumers; no production code or runtime behaviour was changed in this audit.
- `tests/test_genius_tagger.py` covers scoring, tag writes, backfill/window and protocol behaviour. The inspected adjacent Fountain tests (`test_fountain.py`, `test_fountain_arc_awareness.py`, `test_fountain_crystallizer.py`) contain no direct Genius/striking/governor/reanimation assertions. Consumer-specific regression coverage was not located in this test set.
- The consumer queries do not consistently scope to a single `weights_version` or unique event. Re-fits preserve old versions by design. In particular the governor's 90-minute class count is row-based, and the optional continuity query is score-only. Whether multiple versions/events materially distort a decision requires a dedicated fixture/source study; do not call it a runtime defect yet.
- `self_rut_notice` is written at tier 6, but it is not among the inspected generator's `_OWN_CONTENT_SOURCES`. Its later readers and any route back into context remain to be traced; do not assume the ordinary own-content slot consumes it.

**Next trace:** enumerate all `genius_tags` readers and their exact predicates, establish version/event dedup semantics, trace `self_rut_notice` beyond its write, and inspect consumer-specific test opportunities. No experiments, flags, code or host runtime state were changed. Phase 0/Gate 0 remains in force.


## 88. Rut-notice loop activation and Genius timestamp semantics (29 November 2026)

### SelfNarrative rut detection is active through Metacognition

The previous §87 left the rut-notice consumer's activation unresolved. Current-main source closes that gap:

- `run.py` constructs the `stage_self_narrative.SelfNarrative`, supplies it to `Metacognition`, and assigns it to `AppState`. Its registry entry alone would not schedule it; the Theory X registry is only a registry.
- The active `gui/server.py::api_chat` calls `state.metacognition.tick()` on the chat path. `Metacognition.tick()` directly calls the injected narrative object's private `_maybe_notice_rut()` method when present. It does not rely on `SelfNarrative.tick()` being scheduled.
- `_maybe_notice_rut()` reads Genius class rows from the previous 90 minutes, requires at least four rows and a STRIKING rate <=5%, and writes one `narrative_log` row with trigger `rut_notice` if the last such row is at least two hours old. `NEX5_RUT_MIRROR_OFF=1` disables this check.
- Later in the same `api_chat` flow, `state.self_narrative.format_for_prompt()` is called and its output can be appended to `belief_text`. The formatter limits output to five recent entries and, when given a topic, uses a case-insensitive SQL `LIKE` substring filter. The route supplies `prompt[:100]` as that topic. Therefore a newly written rut notice can become prompt context on the same or a later chat turn only when it matches that literal topic substring; it is not unconditional injection.
- `SelfNarrative.tick()` also calls `_maybe_notice_rut()`, but no direct call to that method was found in the inspected route/start path. The active call is through Metacognition. A generic process-registry sweep must not be inferred from `register()`.
- `tests/test_self_narrative.py::test_tick_is_noop` runs with no qualifying Genius rows. It demonstrates the no-data branch, not an unconditional no-op contract for all production states.

There are now two distinct rut-notice writers driven by the Genius score stream: Fountain's governor can write a tier-6 belief with source `self_rut_notice`; the chat's Metacognition→SelfNarrative path can write a `narrative_log` entry with trigger `rut_notice`. They use separate stores and throttles. Their text is similar, but their downstream readers differ. The tier-6 belief is not in Fountain's `_OWN_CONTENT_SOURCES` or membrane `_INSIDE_SOURCES`; general `BeliefRetriever` does include eligible tier<=6 beliefs without a source allowlist and can therefore retrieve it when query overlap/ranking permits. Its route-level retrieval remains conditional and unmeasured.

### Timestamp semantic mismatch in versioned scoring

A more important issue emerged in the Genius data contract:

- `GeniusTagger._backfill()` loads Fountain events from the preceding configurable window (14 days by default), but writes every backfilled row with the same `ts_now` as `tagged_at`: `_write_tag(fid, score, cls, version, ts_now)`. The original Fountain event timestamp remains in `fountain_events.ts` and is not stored in `genius_tags`.
- Steady-state `_tag_window()` also writes `tagged_at=ts_now`, which is ordinarily close to the event's `ts`. The column therefore means **score-record creation/processing time**, not reliably the age of the underlying thought.
- Consumer A (`_build_recent_striking_block`) describes a last-24-hour set of recent fires, but filters `genius_tags.tagged_at` within 24 hours and excludes rows tagged in the last five minutes. After a new-weights backfill, older fires within the backfill window can consequently qualify as recently tagged and be placed into the later Fountain prompt once the five-minute exclusion elapses.
- Consumer B (the 90-minute governor in `_retrieve_context_beliefs`) and the chat SelfNarrative rut detector also use `tagged_at` as their 90-minute window. A backfill can make historical fires appear newly scored for those windows, potentially changing the measured striking rate and triggering cadence/rut responses on historical rather than contemporaneous output.
- The schema deliberately permits one row per `(fountain_event_id, weights_version)`. A re-fit/backfill can therefore produce multiple recent rows for one underlying fire. Consumer B counts rows, not unique event IDs or a selected active version; this can weight repeated events more than once. Consumer A applies content dedup only after taking up to 200 score rows, so duplicate versions can consume candidate slots before dedup. The optional `NEX5_CONTINUITY_N` query can return repeated event IDs across versions and has no explicit ordering on the subsequent dynamic `IN` fetch.

This is a **source-confirmed temporal-semantics defect candidate**, conditional on a successful backfill and enough rows; host manifestation is unknown. The code proves the timestamps are assigned as described and consumers use those timestamps as freshness windows. It does not prove a re-fit happened on the host or that any threshold fired. No production change is made in Phase 0. The next defensible correction, if authority later permits, is to distinguish event time from scoring time at the consumer boundary (join to `fountain_events.ts`) and explicitly select the intended weights version / one score per event. Do not add another event store or silently rewrite historic timestamps.

### Research consequence

The Genius score is not just a classifier result: it is a prompt exemplar selector, a retrieval-cadence input, and a rut-notice trigger. Each consumer needs explicit event-time semantics, version policy, duplicate-event policy, and an auditable threshold. The current tests establish tagger producer mechanics and isolated no-data narrative behavior; the reviewed tests do not characterize consumer behavior under multi-version backfill or 90-minute freshness windows. This gap belongs in Phase 0 evidence work before any behavioural experiment.

No code/runtime/flag changes; no tests run in this session; exact host trigger state remains unknown. Phase 0/Gate 0 remains in force.


## 89. Rut mirror kill-switch bypass on active chat path (29 November 2026)

**Correction to §88:** the statement that `NEX5_RUT_MIRROR_OFF=1` disables the rut check was too broad. It disables the call only when `SelfNarrative.tick()` is used. The active chat path does not call that method.

Source trace:

1. `run.py` constructs `stage_self_narrative.SelfNarrative`, injects it as `narrative=` into the `Metacognition` constructor, and assigns the instance to `AppState.self_narrative`.
2. `gui/server.py::api_chat` invokes `state.metacognition.tick()` directly.
3. `Metacognition.tick()` fetches `self._narrative._maybe_notice_rut` and calls it without checking `NEX5_RUT_MIRROR_OFF`.
4. The environment check exists inside `SelfNarrative.tick()` only. No flag check exists inside `_maybe_notice_rut()` itself.
5. The direct Metacognition call therefore bypasses the advertised OFF flag. With qualifying Genius rows and an elapsed two-hour narrative throttle, the helper can still write `narrative_log(trigger='rut_notice')` while `NEX5_RUT_MIRROR_OFF=1` is set.

This is a **source-confirmed control-path defect** (flag coverage), not a claim that the threshold fired on the host. The inspected `tests/test_self_narrative.py::test_tick_is_noop` fixture contains no qualifying Genius rows and tests the no-data result; the reviewed Metacognition tests do not establish the injected narrative + flag interaction. The two visible tests do not characterize the bypass.

A future bounded repair, when Phase 0/Gate 0 permits code changes, should place the flag check at the shared decision point (preferably inside `_maybe_notice_rut()` or a shared wrapper) so every caller observes the same policy, then add a test that seeds >=4 qualifying recent score rows and proves both `SelfNarrative.tick()` and the active Metacognition call respect the OFF flag. Also retain a positive-path test proving the notice is written when enabled. No code changed now; adding this to verified source defects/control gaps for Gate 0 review does not mean it is behaviourally observed.


## 90. Genius score: computed features are not necessarily effective features (29 November 2026)

The checked-in score artifacts show why the evidence map must distinguish feature computation, feature weight, selected weights file, and live host configuration.

- `score_v2.compute_features()` calculates five features: length/structure (F1), anti-template (F2), T6 promotion (F3), self-witnessing (F4), and unprompted branch (F5).
- The checked-in default `genius_score_weights.json` has version `v2`, threshold `0.5`, 103 training rows (67 striking / 36 ordinary), and weights approximately `[2.1634, -1.5770, 0.0, 1.1571, 4.7151]`. F3 is computed but has exactly zero weight: it does not affect the score under this artifact. The file's own history says the T6 feature was confirmed dead/zero-weight and retained in the five-wide vector rather than restructuring it.
- The optional `genius_score_weights_v2.json` has version `v2-f2v2`, threshold `0.569`, and weights approximately `[2.5276, -0.4479, 0.0, 1.1486, 4.6260]`; F3 remains zero. Its note says not live until approved.
- `NEX5_SCORE_F2_V2` defaults off. When exactly `1`, `GeniusTagger.__init__` selects the V2 weights path and `score_v2.compute_features()` switches to the alternate anti-template feature. This pairing is explicit in source and avoids applying the old F2 weight to the new feature scale.
- Default path resolution is `data_dir() = <repo>/data` unless `NEX5_DATA_DIR` overrides it; the score files are selected from `data_dir().parent`. Therefore the checked-in root default is selected when the normal repo data directory is used, but a host override can point to a different adjacent weights file. The actual host environment and loaded version are not visible in this audit.
- The checked-in default reports 97.1% training accuracy on its 103 training examples. This is in-sample fit evidence, not independent holdout performance. The score design explicitly targets the operator's recognition of striking moments, not a universal or objective measure of “genius”. Do not turn its class labels into claims about intrinsic thought quality.

**Interpretation:** the deployed/default artefact's effective score is a weighted combination of F1, F2, F4 and F5; F3/T6 promotion is present in the feature vector but contributes nothing under the checked-in weights. This matters when describing the causal inputs to the downstream prompt/governor consumers. Runtime selected weights, NEX5_DATA_DIR and NEX5_SCORE_F2_V2 remain unknown. No weight, flag, code or runtime changes; no tests run. Phase 0/Gate 0 unchanged.


## 91. AffectState is a separate Genius-score consumer (29 November 2026)

The previous Genius map now needs a fifth consumer category beyond the Fountain prompt selector/governor, optional continuity layer, and chat rut mirror: AffectState reads the same score rows and turns them into a persistent valence input.

- `run.py` constructs AffectState with the conversations Writer/Reader and starts its 300-second background loop. The loop performs an immediate `_background_tick()` before waiting for its first interval; this is separate from the chat route's direct `format_for_prompt()` read.
- `AffectState._compute_valence_delta()` reads all `genius_tags` rows with `tagged_at >= now - 5400`. If at least five rows exist, it calculates the STRIKING fraction across those rows, maps the fraction around a 0.20 baseline into [-1,1], and blends `0.30 * genius_nudge` with confidence-weighted polarity from the top 20 tier-5+ beliefs. The result is clamped to [-1,1].
- This query has no class-version selection or distinct fountain-event grouping. It therefore shares G-98's multi-version denominator issue and G-99's backfill scoring-time/event-time issue. A single fire may count more than once after a weight-version backfill; historical events stamped with recent scoring time may enter the current 90-minute mood window.
- The resulting AffectState row is persisted. `gui/server.py::api_chat` later calls `state.affect_state.format_for_prompt()`, which reads that row and appends the mood label and valence to `belief_text`. The score-to-affect path therefore reaches ordinary chat context through a persisted intermediate.
- `run.py` starts GeniusTagger before AffectState, but both worker threads perform their initial tick asynchronously and there is no join/barrier. Do not claim that AffectState's first tick necessarily sees the whole GeniusTagger backfill. Later 300-second ticks can read rows after they have been written.
- `NEX5_EXPECT_MOOD` changes the belief-polarity base population (`source_kind IN ('authored','self','seeded')` when on), independently of the Genius nudge. The existing G-108 pre-registration/measurement concern is separate and must not be collapsed into this Genius lineage question.
- `tests/test_affect_state.py` covers the generic valence math and prompt formatter but contains no Genius-specific fixture/assertion for `genius_tags`, `_GENIUS_VALENCE_WEIGHT` or `genius_nudge`. It does not prove or characterize score-row contribution, multi-version handling, backfill timing or the chat route's assembled affect block.

Updated consumer classification: Genius scores can (1) select recent striking exemplars for Fountain generation, (2) alter dormant-belief reanimation cadence and write a tier-6 rut belief, (3) optionally supply score-ranked continuity exemplars, (4) create a topic-matched SelfNarrative rut note on chat, and (5) nudge persistent AffectState valence that is subsequently included in chat. The HUD remains a presentation reader. These are source-connected routes; host trigger frequency and model-level effects remain UNKNOWN.

Backlog cross-reference: D-04 (stale system-level “log-only” description), G-98 (multi-version denominator), G-99 (backfill timestamp semantics and downstream consumers), G-109 (rut-mirror OFF bypass), and G-108 (separate EXPECT_MOOD measurement-design issue). Do not duplicate the open items or silently reinterpret them.

No production code, weights, feature flags or tests changed; no runtime/DB inspection was performed. Phase 0/Gate 0 unchanged.


## 92. Fire-path tool scope: current arithmetic executor is an AST interpreter, not a Python subprocess (29 November 2026)

The historical scope note `observation_reports/fire_path_tools_SCOPE.md` correctly distinguishes the human-triggered chat path from a proposed autonomous Fountain caller, but its description of `python_exec` no longer matches current-main source.

- Current `theory_x/stage_capability/tools.py::_python_exec()` parses in `ast` mode and interprets a narrow allowlist of numeric AST nodes. It does not call `subprocess`, `exec`, `eval` or a Python interpreter. It accepts only expression statements plus a narrowly handled `import math`; the import node is skipped and supported `math` constants/functions are interpreted through local allowlists. Assignments, loops, arbitrary calls, attributes and general imports are rejected.
- The chat selector is narrower still: `ToolCaller._extract_math_expression()` accepts only a prefix such as calculate/compute/evaluate/what is/what's/result of, followed by numeric characters/operators/parentheses; it validates expression length and AST-node count before selection. It then constructs `print(<expression>)`. The ordinary user-sentence path never forwards general Python source.
- `tests/test_tools.py` checks bounded arithmetic, math constants/functions, OS/sys import denial, dunder import denial, filesystem access denial, assignments/loops denial, oversized exponents and query-as-code rejection. This is unit-test/source evidence, not a sandboxed Python runtime.
- Therefore the older scope-note claims about a subprocess, a broad module allowlist (`statistics`, `json`, `datetime`, etc.) and blocked subprocess/network/filesystem imports describe a different/older implementation or are otherwise stale. Preserve the old report as historical evidence; do not use it as the current capability contract.
- The tool path is still only found in the chat route in the inspected current-main tree; `observation_reports/fire_path_tools_SCOPE.md` describes autonomous Fountain access as a candidate, not something built. No `ToolCaller`/`ToolRegistry` call was found in `theory_x/stage6_fountain/generator.py` during this bounded source check.

### Sentence-to-operation boundary consequence

The existing bridge remains a lexical selector → tool-specific kwargs → registry dispatch → `ToolResult` → prompt formatter. It does not yet demonstrate a canonical Sentence Code object, a general typed operation envelope, approval object or execution receipt contract. The constrained arithmetic AST is an internal parser/evaluator for one capability, not the missing general Sentence Code artifact. Keep the canonical artifact status NOT LOCATED.

Backlog cross-reference: D-05 records the scope-report implementation drift. No tool, parser, registry, prompt or autonomy behavior was modified. Phase 0/Gate 0 unchanged.


## 93. Decryption classifier is a probe-side labeler, not the Sentence Code (29 November 2026)

The `decryption/classifier.py` lead has been checked end-to-end and must not be promoted into the runtime operation chain.

- `decryption/README.md` explicitly defines the package as a probe and analysis subsystem that characterizes NEX from outside and **does not drive the live fire loop**. It labels `classifier.py` an analysis classifier.
- `decryption/probe_runner.py` is the caller located for `classify_text()` and `register_from_template()`. After a live probe returns a new Fountain belief, the runner classifies that already-produced text and stores `output_template` and `output_register` in the probe result. This is post-generation measurement, not generation-time interpretation or action selection.
- `classify_text()` uses regex priority to return one of eight strings: `ABSTRACT_NOMINAL`, `DIALECTICAL`, `SENSE_OBS`, `SIMILE`, `QUESTION`, `ACTION`, `RECEPTIVITY`, `UNCATEGORIZED`. `register_from_template()` reduces that string to `observer`, `action`, `question` or `unknown`. Neither returns a typed operation object, arguments, provenance, preconditions, side-effect classification, approval request or execution result.
- Exact import scan of current-main `run.py`, `gui/server.py`, `theory_x/stage6_fountain/generator.py` and `theory_x/stage_capability/tool_caller.py` found no `decryption` import or `classify_text()` call. The classifier-specific test inventory under `tests/` is also empty; the classifier is covered as a probe-analysis utility, not as a runtime contract.
- The companion research repository `kron777/Nex_v5.0_research` is a separate, 147-file text corpus/analysis log. Its README says the work is decipherment research and says not to engineer on NEX runtime until the protocol is mapped in NEX-native grammar. `nex5_opcode_verification.txt`, `Phase2_SYNTHESIS.txt`, the Phase 1/2 opcode files and sentence-skeleton inventory document hypotheses and structural analyses of observed output; they do not define a machine-readable operation schema or runtime compiler.
- The research note `Phase2_TRANSLATE_note.txt` states that TRANSLATE was not independently classified in the Fountain corpus and is represented through the SIMILE class in that analysis. This is a taxonomy decision about the sample corpus, not proof that a runtime operation called TRANSLATE exists or does not exist.

**Disposition:** this lead is resolved as a useful *analysis/interpretation artifact* but not the requested canonical Sentence Code. It should remain available as empirical vocabulary and hypothesis evidence; do not connect it directly to `ToolCaller`, use its `ACTION` class as execution authority, or infer a replacement schema from it. The user's statement that a Sentence Code exists remains a project constraint; its exact canonical source/type/producer/consumer are still **NOT LOCATED**. No source/runtime/feature flags changed; Phase 0/Gate 0 remains in force.

### Research implication for the next scan

Search the original user-authored source references and any handoff/design docs that mention Sentence Code, rather than continuing to search for a guessed filename. Inspect the actual fields and object creation sites, then trace the first consumer and any Recursive Extrapolator interface. Keep RDO development obligations, the decryption opcode taxonomy, Mind Aspects and the runtime capability layer as distinct systems until a direct reference proves a join.
### Additional classifier distinction — live Membrane is not an operation parser

`theory_x/stage4_membrane/classifier.py` is a live chat-routing classifier, but it is a different kind of classifier from `decryption/classifier.py`. It assigns `MembraneSide.INSIDE` or `MembraneSide.OUTSIDE`, based on self-inquiry keywords, and is consumed by `QueryRouter` to choose self-model/inside-belief retrieval versus world/outside-belief retrieval. It does not produce an opcode, operation, action arguments or an executable instruction. The current chat route's call to `state.membrane.route()` makes this an active interpretation/retrieval distinction, not a Sentence Code producer.

The distinction is therefore: (1) Stage-4 Membrane classifies the *query's self/world retrieval side*; (2) decryption classifier labels *generated Fountain output form after a probe*; (3) ToolCaller heuristically selects a narrow *capability* from raw user text. None of these by itself is the canonical Sentence Code or a typed join between cognition and operation.


## 94. Remaining live classifiers are not sentence-to-operation translation; Stage-B provenance boundary remains open (29 November 2026)

### Problem classifier is a memory-quality filter, not a user-intent parser

`theory_x/stage7_sustained/problem_classify.py` is shared by `ProblemMemory` and offline `scripts/problem_persistence.py`. It classifies stored open-problem records, not incoming user sentences: `is_template()` detects mechanically generated title shapes; `has_anchor()` delegates to the Fountain crystallizer anchor heuristic; `is_real_question()` requires a non-template title plus a specific anchor. `ProblemMemory.select_for_injection()` uses this to filter old open-problem candidates before resurfacing them. This is a live memory selection predicate, not operation translation, tool selection, or authority.

### Tool output drops source provenance and untrusted-data framing

- `ToolResult` carries `tool_name`, `input`, `output`, `success` and `error`. For successful `web_fetch`, `input` is the fetched URL and `output` is the page text.
- `ToolCaller.build_tool_prompt()` currently formats only tool name and result body; it does not include `ToolResult.input`, nor explicitly delimit the external text as untrusted. `gui/server.py::api_chat` appends this wrapper to `belief_text` when tool execution succeeds.
- `tests/test_tool_prompt_trust.py::test_external_tool_output_has_source_and_untrusted_boundary` constructs hostile page text plus a source URL and checks both requirements. It calls `pytest.xfail()` when either is absent. Current formatter meets that xfail branch: source URL and untrusted marker are both absent. This is a recorded, reproducible prompt-boundary gap—not an exploit demonstration or proof the model obeyed page instructions.
- The route's fetch is constrained to an allowlisted domain, HTTP(S), rejects credentials, disables redirects, limits bytes and response text. Those are transport/source restrictions, but they do not replace provenance retention or untrusted-content delimiting at the model boundary.

**Disposition:** source-constructed and test-characterized gap; model-level influence not measured. Keep provenance, content trust classification and any future operation-authority envelope as separate fields. A bounded future repair can use the existing `ToolResult.input` rather than inventing a second source registry, but changes remain subject to Phase 0/Gate 0 authority.

### Current classifier candidate matrix

| Component | Input | Output | Actual role | Sentence Code? |
|---|---|---|---|---|
| Stage-4 Membrane classifier | User query | INSIDE / OUTSIDE | Select retrieval side | No |
| Stage-7 problem classifier | Stored problem title/description | template/anchor/real-question booleans | Filter memory resurfacing candidates | No |
| Decryption classifier | Post-probe Fountain text | 8 descriptive labels + broad register | Empirical output-shape classification | No |
| ToolCaller | Raw user query | one of 3 tool names or None + kwargs | Narrow capability selection | No typed operation object |
| RDO Extrapolator | Development objective | obligations/work packages | External development planning | No runtime role |

The exact canonical Sentence Code source/type/producer/first consumer remains NOT LOCATED. This is not evidence that it does not exist. Next search should follow source history and direct references, not infer a compiler from the nearest classifier.


## 95. MIND_MAP source and policy are present; descriptive interpretation is not operation authority (29 November 2026)

Current remote `main` contains `mind_map/MIND_MAP.yaml` (blob SHA `80ebfc506830d297f328fb5ab715c71ccbcd6e85`). Its metadata identifies the subject as NEX5/Sentience aspects of mind sorted by ledger role and its centre as one moment = one Cost-and-Trace Ledger entry. The file contains 30 substantive aspect/phenomenological entries plus four structural/summary entries (`scope_void`, `prices_void`, `two_of_thirteen`, `dark_family`); it groups them into five ledger roles: Prices, Writes, Readers, Consumers and Scope markers.

The YAML's explicit constraint says the map is descriptive only: no node may gate, score, block or veto an action. Its policy requires source/evidence/verification metadata and treats `dark`, `blocked`, and `unverified` as evidence/status modifiers, not authority. This is a strong source-level expression of the user's interpretive/descriptive-versus-operational separation.

This constraint is not merely decorative. `mind_map/mind_map.py::check_descriptive_only()` validates the constraint, rejects action-authority keys, parses a set of NEX runtime roots to reject imports of `mind_map` and runtime references to `MIND_MAP.yaml`, while allowing external RDO evidence readers. `tests/test_mind_map_policy.py` has eight policy tests, including current-map compliance and rejection of runtime imports/YAML loads. CI's test workflow runs `python mind_map/mind_map.py --check --verify` after the test baseline.

**Boundary:** the map documents aspects and their relationship to the ledger; its data contract contains descriptive node IDs, role notes, evidence and source references. It does not provide sentence grammar, operation opcodes, typed arguments, preconditions, provenance for a requested operation, approval or execution receipts. It is therefore a cognitive/interpretive map, not the canonical Sentence Code. It must inform our understanding of Mind Aspects without acquiring execution authority.

**Correction to old local snapshot note:** a prior host/local checkout report said the `mind_map/` directory was absent. The currently inspected remote main includes it. These are different snapshots; for current remote repository source, the map is present. No user-host runtime conclusion follows from remote main alone.

Canonical Sentence Code remains NOT LOCATED as an independently identifiable source/schema/producer/consumer. The map's presence and policy now sharpen the candidate boundary but do not close the Sentence Code search.


## 96. V2 Genius scorer is in the launch configuration; its first-run backfill refreshes event timestamps (29 November 2026)

### Correct the “not live until approved” note

The checked-in `genius_score_weights_v2.json` note says “Not live until approved.” That sentence is stale relative to the deployment history and current launcher:

- `nex_keepalive.sh` includes `NEX5_SCORE_F2_V2=1` in its `run.py` launch environment.
- Commit `f9bfbc57cf893f04ea2b21b49c4423d6048df643` explicitly armed the flag in the launcher via graceful swap; commit `f95ae19d28301c3b464218636c27f49c3d7895e5` later records it as “armed live (keepalive)”. This is historical deployment evidence, not a current `/proc` read.
- `GeniusTagger.__init__` selects `score_v2.WEIGHTS_PATH_V2` whenever `_f2v2_score_active()` sees the flag; `score_v2.compute_features()` switches the paired F2 implementation. `run.py` constructs the tagger without an overriding `weights_path` and starts its worker.
- Thus the repository's current launch configuration selects `v2-f2v2`, assuming its standard data path and a successful worker start. Actual process environment, loaded file version, and runtime tagger health remain unobserved.

The V2 file retains five computed features with F3/T6-promotion weight 0. Its threshold is 0.569 and training accuracy is 95.15% on the same 103 labelled examples; this is in-sample evidence, not independent validation. Its “not live until approved” comment should be corrected by an authorized docs pass; it is not a trustworthy description of the current launcher.

### Backfill makes event freshness differ from score freshness

- `GeniusTagger.start_loop()` calls `tick()` immediately on its worker thread. On first tick, it loads the selected weights and calls `_backfill()` over the previous 14 days (default `_DEFAULT_BACKFILL_HOURS = 14*24`).
- `_backfill()` finds existing tags only for the selected `weights_version`. A new V2 version therefore retags events that have V1 rows but no V2 row, writing one new V2 row per event.
- `_write_tag()` stores `tagged_at=ts_now` for every backfilled event. It does not preserve the original `fountain_events.ts` in that timestamp. Thus an old event from the 14-day backfill receives the same near-current score-write time as a genuinely new event.
- The 90-minute governor in `_retrieve_context_beliefs()`, the 90-minute SelfNarrative rut detector, and AffectState's 90-minute query use `genius_tags.tagged_at`; the recent-striking Fountain prompt selector uses a 24-hour `tagged_at` window. When the 14-day V2 backfill runs, all backfilled rows can enter those freshness windows even though their underlying Fountain events are up to 14 days old.
- Because rows are versioned, the new V2 row also coexists with prior V1 rows. Consumer queries do not consistently choose one active version or deduplicate event IDs. Newly backfilled events may therefore be overrepresented where both versions' rows fall inside a consumer window; the dominant distortion is that event age is replaced by scoring time.

**Assessment:** the source path and current launch configuration make this a high-priority G-99 Phase 0 temporal-semantics issue. It is not just a speculative edge case in a dormant optional file: the keepalive config is set to V2, and deployment commits say the swap was armed. However, without host process/log/database evidence we cannot say that the latest host start completed a backfill or that a consumer threshold fired. Do not silently change timestamps, remove versions, or alter consumer semantics before Gate 0. A future repair should preserve event time separately from score-write time and define per-consumer version/dedup policy.


## 97. Vitarka/vicara have a real Fountain-to-Fountain memory wire, but not a user-sentence operation compiler (29 November 2026)

The descriptive MIND_MAP can be tied to an actual, narrow source path without granting it authority:

- **Vitarka (applied thought):** in Stage-6 wide mode, the selected focal item is saved as `self._last_focal_item = _kw.get('item')`. The code comment says this recording has no effect on selection, ordering or the current prompt in that fire. It is the recorded object that was taken hold of.
- **Vicara (sustained thought):** on a later Fountain fire, `_retrieve_context_beliefs()` checks `NEX5_ASSOC_RECALL=1` and `own_n>1`, then `_associative_recall()` reads the previous fire's `_last_focal_item` as a query. It tokenizes the thread and candidate own-content beliefs, ranks by overlap, limits the number of dedicated slots, excludes tier-8 retired content and uses a six-hour per-thread already-shown set. The regular own-content retrieval budget is reduced by the associative slot count so total context is not expanded.
- `nex_keepalive.sh` currently sets `NEX5_ASSOC_RECALL=1`; `tests/test_associative_recall.py` has eight tests for relevance over recency, no thread/no overlap, ranking/cap, tier-8 exclusion, six-hour dedup, reader failure and lazy state.
- This gives a concrete one-moment-to-next-moment cognitive continuity mechanism in the Fountain generator. It uses the previous Fountain fire's chosen focal object, not the current human chat sentence. It is not imported by the Stage-B `ToolCaller` and produces selected belief context, not machine instructions.

This is a useful positive example of a Mind Aspect with an implemented source path: the map names a descriptive functional distinction, and the code carries a focal object across successive Fountain fires. The map remains a descriptive index; the live code path is the actual mechanism. Keep this separate from sentence-to-operation translation.


## 98. Vitarka/vicara: both sides are launch-configured; historical firing evidence remains historical (29 November 2026)

Correction and precision for §97: the current `nex_keepalive.sh` launch line sets **both** `NEX5_WIDE_MODES=1` and `NEX5_ASSOC_RECALL=1`. The first enables `_select_wide_mode()` and the focal-item write to `_last_focal_item`; the second enables later `_associative_recall()` retrieval when `own_n>1`. The setter and reader are therefore both configured in the repository launcher, not merely the reader.

The `mind_map/MIND_MAP.yaml` record for vitarka reports 2,821 historical `[WIDE MODE] item=...` hits in the 15-Nov soak log, including examples of concrete feed items. That is a documented historical runtime observation and corroborates that the setter fired in that recorded period. It is **not** a current-process check, and it does not establish that wide mode fires on every Fountain cycle. The map itself scopes the mechanism to wide-mode fires only.

Evidence ladder: source path implemented; eight associative-recall tests characterize retrieval mechanics; launcher config arms both gates; MIND_MAP records historical 2,821-hit observation; current host process/flag/worker state remains UNKNOWN. This is the appropriately bounded positive example of a cognitive continuity wire. It does not turn the map into authority and it does not create a user-sentence-to-operation compiler.


## 99. Genius consumer gate matrix — implementation is not deployment activation (29 November 2026)

Reconciled against the current `nex_keepalive.sh` launch environment and the actual code predicates. This matrix supersedes any wording in §§87–96 that could be read as saying all source consumers are enabled together.

| Genius-score consumer | Source gate / condition | Current keepalive configuration | Launch interpretation |
|---|---|---|---|
| Fountain recent-striking exemplars | `NEX5_GENIUS_PROMPT_OFF != 1`, readers exist, selected block non-empty | OFF flag is absent | Enabled by config; actual rows/block availability unknown |
| Fountain adaptive governor / 20→5 cadence / tier-6 rut belief | `NEX5_GOVERNOR_OFF != 1` | `NEX5_GOVERNOR_OFF=1` | Explicitly disabled |
| Optional Fountain score-continuity block | `NEX5_CONTINUITY_N > 0` | Unset; source default `0` | Disabled by default |
| Metacognition→SelfNarrative rut note | `Metacognition.tick()` directly calls `_maybe_notice_rut()`; helper has no internal flag guard | `NEX5_RUT_MIRROR_OFF` absent | Route is enabled when qualifying rows/throttle allow; explicit OFF setting would be bypassed by this caller (G-109) |
| AffectState Genius valence nudge | Worker started from `run.py`; query needs at least 5 rows in 90m | Worker startup is unconditional in inspected `run.py`; no separate Genius-off gate found | Source path is started; qualifying rows and effect on computed valence remain data-dependent |
| HUD/panel score display | API/panel endpoint reads score rows | Not an action pathway | Presentation only; UI visibility/config not assessed here |

**Backfill impact revised accordingly:** if the launch-configured V2 tagger completes its initial 14-day backfill, recent-striking exemplars can include old events newly tagged under V2; the SelfNarrative rut-rate window and AffectState 90-minute valence window can likewise include historical events. The adaptive Fountain governor is OFF in the current launcher and should not be counted as a configured live effect. The optional continuity block is also OFF by default. The same rows can still exist in the database and remain queryable to dashboards.

**Control finding:** `NEX5_GOVERNOR_OFF=1` demonstrates that the adaptive governor path is intentionally shut off in the current launch configuration. G-109 remains a separate control defect: if `NEX5_RUT_MIRROR_OFF=1` is later set, the active Metacognition direct call bypasses it. The two flags do not control the same writer.

**Evidence boundary:** launcher configuration is source-observed; current running process environment, worker health, backfill completion, number/version of rows and threshold outcomes remain UNKNOWN. Do not infer runtime from a shell launch script.


## 106. Sentience 5.5 action prototypes are fragmented; no canonical Sentence Code or connected execution chain (29 November 2026)

A bounded cross-repository check of `kron777/Sentience_5.5` clarifies one historical source of action-oriented architecture, but does not locate NEX's canonical Sentence Code.

- `Cognitive_Reasoning_Node` receives `/user_instructions` into `latest_states['directive']` (and has a non-ROS placeholder that records a directive/command_payload). Its `_async_perform_reasoning()` builds the LLM input from sensory data, attention, emotion, motivation, value drift and world model; the `directive` is not included in that LLM input. The reasoning path does not establish a sentence-to-operation compiler.
- `Behavior_Execution_Node` is a separate prototype. Its `_compute_action()` reads a `directive` dict with reasoning/emotion/value-drift state and asks an LLM for `action_type`, `target`, `parameters`, and `confidence`. `_apply_action()` records the fields in `behavior_log` with note `executed`; in the inspected code it does not invoke a physical/tool capability.
- `Cognitive_Control_Node.evaluate(directive: dict)` is a separate deterministic approval prototype. The inspected `Behavior_Execution_Node` does not call it; no shared approved-operation receipt is passed between the two.
- `Action_Execution_Node.execute_action(action: dict)` is yet another separate prototype. Its local rule checks read `force` and `ethical_score`; optional LLM advice is advisory. `_perform_action()` is explicitly a placeholder returning a random boolean, not an action executor. It does not implement CentralColumn's `assess_relevance/process` interface.
- `The_Central_Column.py` defines `Signal(origin, content, context)` and a broadcast protocol for nodes implementing `assess_relevance()` and `process()`. The inspected action/execution classes do not implement that interface. The console `Orchestrator.py` runs a different path and does not import the CentralColumn or ActionExecutionNode.

**Result:** Sentience 5.5 contains useful separate prototypes for directive, action proposal, approval, and execution-shaped records, but no evidenced end-to-end wire joins them, and no canonical typed sentence/opcode schema was found. Do not transplant the dict shapes into NEX or assume this is the artifact the user referred to. Keep Sentience_5.5 separate from active NEX and from the inaccessible/unlocated Sentience_5.0 predecessor. Canonical Sentence Code in the active project remains NOT LOCATED.


## 107. Rut-mirror OFF flag must govern every caller (29 November 2026)

**Source snapshot:** current main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Test characterization is added on the open Phase 0 evidence branch in commit `159c86067c7aa687ba92d0424cc019e5e4df250f`; exact-head validation is still pending at this documentation checkpoint.

### The shared effect and its callers

- `theory_x/stage_self_narrative/self_narrative.py::SelfNarrative.tick()` checks `NEX5_RUT_MIRROR_OFF == "1"` before calling `_maybe_notice_rut()`.
- `theory_x/stage9_metacognition/metacognition.py::Metacognition.tick()` independently obtains that helper from the injected narrative object and calls it directly. It does not check the flag.
- `run.py` injects the same persistent SelfNarrative object into Metacognition. The active `gui/server.py::api_chat` calls `state.metacognition.tick()`, so the live chat entry path reaches the unguarded call.
- `_maybe_notice_rut()` itself has no OFF-flag guard. It can write `narrative_log(trigger='rut_notice')` when at least four recent Genius tags exist, the STRIKING fraction is at most 5%, and the two-hour notice throttle has elapsed. The helper reads the preceding 90 minutes of `tagged_at` values.
- The flag is present in `nex_config.KNOWN_FLAGS` as a string. The registry therefore establishes name/type recognition, not coverage of every caller.

This is a concrete example of a control being attached to one wrapper rather than the shared effect boundary. The neighbouring `Metacognition._detect_digest()` and `_detect_self_pattern()` methods check their own feature flags inside the respective detector, before reading or producing findings. The rut path does not follow that caller-independent pattern.

### Bounded characterization

`tests/test_metacognition.py::TestRutMirrorGateCharacterization` adds three isolated-database probes:

1. A positive control seeds four recent ordinary score rows and checks that the Metacognition path writes one rut notice when the flag is `0`.
2. A direct `SelfNarrative.tick()` probe seeds the same qualifying input and checks that flag `1` suppresses the note.
3. An active `Metacognition.tick()` probe uses the same qualifying input and checks that flag `1` suppresses the note; it dynamically xfails when the current caller bypasses the flag.

The positive control prevents an empty or below-threshold fixture from disguising a broken negative test. The dynamic xfail is a defect detector, not an accepted specification. It is a component-level characterization combined with the existing source trace of the `api_chat` caller; it is not a full GUI-route test, a current-host observation, or evidence of any model-level effect.

### Disposition and limits

**G-109 remains OPEN.** The repository source establishes the caller/guard mismatch; the test makes the conditional write reproducible in an isolated fixture. Whether the threshold and throttle have been met on the user's host remains UNKNOWN. No production helper, flag, database, launch configuration, cognitive behaviour or action authority was changed. Phase 0 / Gate 0 remains in force; no repair is authorised by this characterization.

A future repair, after the required authority, should enforce the guard at the shared helper/decision boundary and retain both positive and negative tests. Re-scan all callers after that change. Do not merely add another check to one wrapper and assume the bypass is closed.


## 108. WorkingMemory is a real cross-turn prompt path, with shared upstream attention (29 November 2026)

**Source snapshot:** main at `b0b1171dce7757daa20ce1f417de2530b789b6cc`. Full source trace: `research/NEX_WORKING_MEMORY_CROSS_SESSION_TRACE_2026-11-29.md`.

### Correct the log-only description

The comments near the GUI module globals and FocalSet/WorkingMemory update still describe these mechanisms as log-only or refer to injection as future work. The current `api_chat` source does append active WorkingMemory entries to the model-facing `belief_text`; the comments do not match the current consumer.

The actual wire is:

1. The GUI module constructs one process-global `FocalSet(K=4)` and registers it with the process-lifetime registry.
2. During `api_chat`, the World Model retriever returns up to ten candidates for the current prompt. The route constructs a candidate dictionary keyed by belief ID and updates the shared FocalSet.
3. The current request's focal IDs are looked up in that same request's candidate dictionary. Matching belief contents (truncated to 200 characters) are added to the WorkingMemory object keyed by the current `session_id`.
4. WorkingMemory is in-memory, per session, capacity seven, with exponential activation from `last_seen` and a 300-second base half-life. Re-attending an existing ID boosts activation and refresh count; it does not refresh the stored content string.
5. Later in the route, up to five active items are appended as “Recently attended (cross-turn)” only when the register is `Conversational` and `belief_count >= 2`. The default `get_active()` threshold is 0.1; `decay()` prunes below 0.05 and is called in the focal-update path.

This is attended-belief carryover, not the prior user/NEX dialogue transcript. It is a genuine source-connected path into a later model prompt, though host activation frequency and behavioural benefit are unmeasured.

### Shared attention does not mean shared session buffer

The upstream FocalSet is process-global; the downstream WorkingMemory dictionary is keyed by session. The common focal priorities, last-shift tick and hold window can therefore be influenced by request order across sessions. However, the route adds only focal IDs that also exist in the current request's candidate dictionary. The inspected code does not copy another session's candidate content into the current session's buffer. This is not a demonstrated private-message leak. It is an unresolved ownership contract: should attention selection be global across user sessions, or isolated per session?

### Lifecycle and coverage questions

- The module-global `_working_memory_by_session` dictionary has lazy creation and lookup but no cleanup/removal path was found in the inspected `gui/server.py`. Per-session buffers are bounded to seven items, but the number of retained session objects is not bounded there. Treat this as a retention question, not a measured leak.
- WorkingMemory is volatile and disappears on restart; the shared FocalSet is also process memory. Neither is a durable dialogue store.
- Existing unit tests cover decay, capacity, refresh and activation; they do not establish route-level prompt insertion, two-session isolation, or global-FocalSet ordering effects.
- Because the current-turn FocalSet candidates also originate from prompt retrieval and WorkingMemory is appended separately, duplicate belief text with the current RAG grounding is possible. No deduplication is visible at the append site. Measure through a controlled prompt fixture before calling it a defect.
- If a belief's content can change under a stable ID, the WorkingMemory refresh branch retains the earlier content. The relevant belief mutation contract has not been established here.

**Disposition:** integration/lifecycle study, not a verified defect. Do not make FocalSet per-session, add cleanup policy, persist buffers, change content-refresh semantics or deduplicate prompt blocks until the intended scope is known and a controlled route test distinguishes the alternatives. No runtime, feature flag, DB, cognitive behaviour or action authority changed. Phase 0 / Gate 0 remains in force.


## 109. WorkingMemory side boundary, session scope and causal/concurrency seams (29 November 2026)

Full trace: research/NEX_WORKING_MEMORY_CROSS_SESSION_TRACE_2026-11-29.md (Phase 0 addendum). Source snapshot: main at b0b1171dce7757daa20ce1f417de2530b789b6cc.

### Secondary retrieval can cross the INSIDE path

The Stage-4 INSIDE route explicitly calls the World Model retriever with side_filter="INSIDE". Later in the same chat request, the global FocalSet performs a second retrieval of up to ten beliefs with no side_filter, selects IDs, and feeds their text into per-session WorkingMemory. The later WorkingMemory append has no Membrane-side check. Therefore an INSIDE-routed request can receive OUTSIDE-source belief text through this separate path if the secondary candidates are selected and the other injection gates are met.

The actual gates are narrow: the initial belief_text must already have at least two "- [Tier ...]" lines; the effective register must be Conversational; a session ID and active buffer must exist. The default register and INSIDE hint are Philosophical, but an explicit Conversational register can take precedence. The FocalSet/WorkingMemory insertion occurs before the injection point within the same api_chat request, so selected items can be injected into the current prompt as well as persist for later turns. The prompt label "cross-turn" is not the full timing contract.

tests/test_chat_memory.py::TestWorkingMemoryMembraneBoundary characterizes the real Flask handler with a controlled INSIDE route/retriever, real FocalSet and WorkingMemory objects, and prompt capture. The test xfails if OUTSIDE-source content selected by the secondary path appears in the INSIDE prompt. Its first exact-head full workflow (46249745610 at f46463ac) passed 3,081 tests, 7 skipped, 7 xfailed and 86 subtests. The test assertion was subsequently made forward-compatible with a future filtering or equivalent exclusion at commit 951e63f44ef1b8010dec3082a9b7c1f44bd0d15a; that revised head must receive its own exact-head CI result. The fake Membrane route means the probe tests the real API handler and prompt path, but not the production classifier/router in the same fixture.

Disposition: source-wired potential side-boundary crossover, not a host observation or yet a verified specification defect. Do not change runtime retrieval until the intended meaning of INSIDE/OUTSIDE for attended context is located or clarified.

### Session scope after admin logout

The logout handler removes admin and admin_since, but retains chat_session_id. The WorkingMemory dictionary is keyed by that ID, and its prompt injection has no admin-session predicate. By contrast, recent dialogue replay and anti-repeat require both NEX5_CHAT_MEMORY=1 and an admin session. Attended belief text can therefore survive an admin-to-public transition in the same browser session, subject to the normal Conversational/belief-count gates. This is not prior user-message replay: WorkingMemory stores belief content. Whether that continuity across logout is intended remains UNKNOWN; no dedicated route probe or host observation exists.

### Thread safety and source ownership

run.py starts the GUI with threaded=True. The process-global FocalSet is mutated by each chat request using separate next_tick(), update() and get_focal_ids() calls. FocalSet contains no internal lock, and the route does not make that sequence atomic. Two requests may interleave shared focus state before either filters the returned focal IDs against its request-local candidates. This is a deterministic-probe candidate, not a reproduced production race.

WorkingMemory item operations are internally locked, and tests/test_working_memory.py::TestThreadSafetySmoke covers concurrent adds/decay on one existing object. But _get_or_create_wm() checks and assigns the module-global per-session dictionary without a map-level lock. The object lock does not cover buffer creation/ownership. The same route block broadly swallows exceptions, further weakening visibility if a race does occur.

### Prompt-trace lineage

With InfluenceTrace enabled, QueryRouter records the initial route candidate event, and final prompt assembly records the complete prompt. The FocalSet/WorkingMemory path emits no explicit candidate, selection, add or injection event and contributes no dedicated parent to chat_prompt_ready. The final prompt is captured, but its lineage graph omits this intermediate source edge. This is an observability gap when the optional overlay is enabled, not proof of an incorrect prompt or a current-host event.

Next mode: STUDY. Add deterministic two-session interleaving coverage for the FocalSet request transaction and same-session first-buffer creation. Clarify the intended Membrane side and admin-logout context contracts. Compare the final prompt with its explicit causal parents. No production code, feature flag, database, runtime state, behaviour, tool authority or approval policy changed. Phase 0 / Gate 0 remains in force.
