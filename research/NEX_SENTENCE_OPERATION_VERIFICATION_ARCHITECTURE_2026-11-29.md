# Human sentence → machine operation → verified outcome: independent architecture investigation

**Date:** 29 November 2026.
**Source:** `main` `b0b1171d`. The #491–#505 stack is tests/docs only, so runtime source is identical.
**Scope:** research only. No production code, schema, flag or merge change. The experiment ran only on disposable temporary databases.

**Governance:**
- Founder Sign-Off > Frozen V2.1 Specification > Runtime Truth > Roadmap.
- Phase 0 / Gate 0.
- S-01–S-25 frozen.
- Mind Aspects interpret; the Tibetan map is descriptive only and gates nothing.

**Evidence levels (the assignment's scale):**

| Level | Meaning here |
|---|---|
| PROPOSED | suggested, not yet backed by evidence |
| DOCUMENTED | written down in a project document |
| SOURCE-VERIFIED | read in source at the stated revision |
| IMPLEMENTED | present in the code |
| TEST-VERIFIED | **local** means my disposable experiment, uncommitted, re-runnable from `research/experiments/exp_operation_verification_2026_11_29.py` (13/13 pass); **CI** means a committed test with exact-head CI |
| RUNTIME-OBSERVED | not reached in this work |
| CAUSALLY CONNECTED | not reached in this work |
| BEHAVIOURALLY DEMONSTRATED | not reached in this work |
| REPLICATED | not reached in this work |

## 1. The five claims

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 1 | Five producers registered | **Confirmed** | `expectations.py:107-113` `PRODUCERS` (SOURCE-VERIFIED) |
| 2 | Evidence dispatch falls back to `_evidence_owned()` | **Confirmed, and worse than a fallback** | `reconcile()` if/elif at `:409-430`, then `else: _evidence_owned(cx, rid)` (SOURCE-VERIFIED). One row from an unregistered producer that falls due makes the **whole** reconcile pass raise. Without the owned table: `OperationalError: no such table`. With it (the launcher arms `NEX5_OWNED_BELIEF=1`): `TypeError: 'NoneType' object is not subscriptable`. A legitimate commitment due in the same pass stays `open`. The caller catches and logs (`self_prediction.py:1200-1208`), so the stall would repeat on every tick while the row is due (TEST-VERIFIED local, B3/B4; the repetition is SOURCE-VERIFIED) |
| 3 | `init_db` constrains subjects to self/world/surprise/commitment/goal | **Confirmed** | `init_db.py:692-693` `CHECK (subject IN …)`. `subject='operation'` is rejected with `IntegrityError CHECK` (TEST-VERIFIED local, B1). **`producer` has no constraint:** any text is accepted (B3) |
| 4 | The database rejects goal expectations because the faculty is deferred | **Confirmed** | trigger `trg_expectations_deferred_subject` (`init_db.py:729-734`) aborts "deferred subject (no faculty)"; `DEFERRED_SUBJECTS = ("goal",)` (`expectations.py:89`) (TEST-VERIFIED local, B2) |
| 5 | The adjudication maths is reusable; the ledger is not a general operation verifier | **Confirmed, with nuance** | `adjudicate(basis, tolerance, k, discrepancy)` (`:168-181`) is a **pure function** and verifies 555 correctly. `exact_label` gives `confirmed`/`violated` from a 0/1 discrepancy; a magnitude basis gives `violated` at ratio 2.0 for 554 versus 555; `None` evidence raises (TEST-VERIFIED local, A2). The **ledger** is not general: closed subjects, a closed dispatch, the single-reconciler and open-only triggers, and resolution feeding `event_valence`, affect and learning |

## 2. End-to-end causal map (questions A–J)

| Q | Stage | Where (function, file:line) | What exists | Evidence |
|---|---|---|---|---|
| A | Sentence entry | `api_chat()` `gui/server.py:1463`; user row `INSERT INTO messages` `:1521` | One HTTP route, the sentence persisted verbatim with session and register. Other text entries (feeds, Fountain, Moltbook DMs) are not human commands | SOURCE-VERIFIED; TEST-VERIFIED CI (#491) |
| B | Cognitive interpretation | `state.membrane.route(...)` `:1558/1565` → `MembraneState.route` `stage4_membrane/__init__.py:47` → `QueryRouter.route` `router.py:23` (classifier, register hint, belief retrieval); Mind Aspect stance producers (compassion, compass, upekkha …) | Interpretation produces prompt text and a register hint. Some stance producers **persist state** (compassion `_advance_level` `compassion.py:247`; affect carry `update_and_carry` `affect_carry.py:258`) | SOURCE-VERIFIED |
| C | Typed operation | `ToolCaller.should_use_tool` (`tool_caller.py`, lexical, ordered) → `build_tool_kwargs` → e.g. `{"code": "print(15 * 37)"}` | Typed **inputs** only: a kwargs dict. No operation object, id, schema or side-effect class. `ToolRegistry._tools` holds name/description/fn (`tools.py:117-134`) | SOURCE-VERIFIED; TEST-VERIFIED local (A1) |
| D | Capability validation | inside each tool: AST allowlist, node and length caps, `math`-only import (`tools.py:214-248`); domain allowlist, no redirects, bounded body (`_web_fetch` `:162-212`) | Real capability validation, but fused into execution: no separate validate step and no recorded validation result | SOURCE-VERIFIED; TEST-VERIFIED CI (#503) |
| E | Approval authority | **None in the NEX runtime.** The chat route executes whenever `state.tool_caller` and `state.tool_registry` exist (`gui/server.py:1913`); `run.py:789-792, 882-883` builds both in production | Nearest analogues: the Moltbook `dry_run` kill switch (non-GET blocked, default on, `stage7_moltbook/client.py:48-77`); admin-session gating of releases (`commitments.py`); approval/acceptance machinery in **RDO** (`rdo_adapters/handoff.py`, `objective_intake.py`), an external instrument, not a NEX faculty | SOURCE-VERIFIED |
| F | Execution | `ToolRegistry.execute` `tools.py:141-160`, in the request thread | Synchronous; exceptions are converted to `ToolResult(success=False)` | SOURCE-VERIFIED; TEST-VERIFIED local (A1/A3) |
| G | Result recording | transient `ToolResult(tool_name, input, output, success, error)` `tools.py:60-66`; `errors.record(..., level="INFO")` (in-memory only; the disk sink takes WARNING+); `messages.tool_used` on success only (`gui/server.py:2743`); trace `tool_execution` / `tool_prompt_injected` **only with `NEX5_TRACE_OVERLAY=1`** (default off) | No durable execution table in any of the six databases (C1). The trace carries `{tool_name, success, error_type}` and `injection_length`, with no input or result digest. The result reaches the model as prompt text | TEST-VERIFIED local (C1); TEST-VERIFIED CI (#491, #503) |
| H | Trace back to sentence and operation | trace parent links: input → execution → injection (`influence_trace.py` `TraceContext.record/remember/reference`) | **Only with the overlay on.** With it off, the durable join is the user row → the reply row's `tool_used` name; no arguments or result | TEST-VERIFIED local (C1) |
| I | Success / failure / partial / ambiguous / unverified | `ToolResult.success` bool; `error` free text | **Success versus failure only.** No partial or ambiguous state. **Everything is unverified:** nothing compares the reply with the result. A failed tool gives `tool_used = NULL`, the same as no tool at all (C2). Trace `error_type` is `None` on success and `"str"` on **every** failure (blocked import, refused domain, unknown tool), so failure kinds collapse (A3) | TEST-VERIFIED local |
| J | Can expectations participate without conflation? | `expectations.py` | Not without code and schema change. Subject `operation` is rejected; reusing `self`/`world` would conflate it with self/world predictions; resolution feeds `event_valence`, `affect_nudges` and `_learn`. Only the pure `adjudicate()` is cleanly reusable | TEST-VERIFIED local (B1–B4); SOURCE-VERIFIED |

## 3. Verified existing-capability inventory (reuse candidates)

| Capability | Where | Reusable for operations? |
|---|---|---|
| Typed operation inputs | `ToolCaller.build_tool_kwargs` | yes, as the operation's arguments |
| Capability validation | tool-internal allowlists | yes, but it would need separating from execution to be *recorded* |
| Side-effect-class gate | Moltbook `dry_run` | as a pattern: classify by side effect, block mutating calls by default |
| Operation identity and provenance | `influence_trace.TraceContext`: event ids, parent links, SHA-256 digests and lengths, append-only JSONL, default off | **yes; the strongest existing provenance facility.** It already links input → execution → injection. It lacks typed input/result digests and a verdict event |
| Frozen claim made at decision time | `frozen_at_made.frozen_values`, commitments `claimed_state` | as a pattern for "expected result frozen before execution" |
| Verdict maths | `expectations.adjudicate()` (pure) | **yes, directly** (A2) |
| Append-only verdict ledger, single writer | expectations + triggers | not as-is (§2 J; claim 2) |

## 4. Missing-connections inventory

1. **No operation object or identity outside the optional trace.** `ToolResult` has no id.
2. **Validation and execution are fused.** No recorded "validated / refused" decision separate from the attempt.
3. **No approval stage** anywhere in the runtime.
4. **No expected result** is frozen before execution, and nothing compares actual with expected.
5. **No verification step and no verdict.** The reply is not checked against the result.
6. **Failure is not durably distinguished** from "no operation" (`tool_used = NULL` for both), and failure kinds collapse in the trace.
7. **No partial or ambiguous outcome states.**
8. **No durable execution record** unless the trace overlay is on.
9. **The ledger dispatch is closed and fails as a whole.** One unregistered producer row stalls every resolution.

## 5. Contradictions and unresolved questions

- **Stale schema comments.** `init_db.py:684-689` says commitment and goal are "REJECTED on insert" and that `breached`/`released` are "unreachable until commitments ship". The trigger rejects only `goal`, and commitments have shipped (DOCUMENTED versus SOURCE-VERIFIED).
- **My own correction.** I first read `error_type` as always `"str"`. In fact it is `None` on success and `"str"` on every failure (verified in A3/C2, and consistent with #503's committed assertion).
- **Claim 2's framing.** "A fallback" understates it. The fallback is not a graceful default: it raises or mis-reads, and the failure is pass-wide. Mis-adjudication against an unrelated owned row that happens to share the id is a **hypothesis**, not yet run.
- **`ToolResult.input` semantics vary.** It holds the code for `python_exec`, the URL for `web_fetch`, and the query for refusals. There is no typed field.
- **Unresolved:**
  - whether "approval" is intended for read-only tools at all;
  - what verification should mean for a non-deterministic tool (`web_fetch`);
  - whether the overlay is ever enabled on the host;
  - the canonical Sentence Code location (NOT LOCATED; external input needed).

## 6. Disposable-database experiment (designed, and dry-run locally)

**Artifact:** `research/experiments/exp_operation_verification_2026_11_29.py`.
- It is not CI-collected.
- It uses the real modules, the `tests.test_commitments._Store` fixture (fresh temporary `NEX5_DATA_DIR`, `init_all()`) and `tests.test_chat_turn_lineage_characterization._run_turn` (real `/api/chat`, trace overlay to a temporary JSONL, deterministic VoiceClient, HTTP opener mocked only for web tests).
- Result: 13/13 pass on `b0b1171d` plus the #491 stack.

| Tier | Carries | Test | Expected (observed) | Falsified if |
|---|---|---|---|---|
| A1 | operation identity (tool + typed kwargs) and actual result | `ToolCaller` / `ToolRegistry` on "calculate 15 * 37" | `python_exec`, `{"code": "print(15 * 37)"}`, output `"555"` (a string), success | the selection or kwargs differ, or a sentence reaches execution untyped |
| A2 | expected result and verdict | `adjudicate('exact_label', None, None, 0/1)`; `adjudicate('absolute', 0.5, 4, \|555-x\|)` | 555 → `confirmed`; 554 → `violated` (ratio 2.0); `None` raises | adjudication needs database state, or cannot express exact equality |
| A3 | failure kinds | three failures through `execute()` | three distinct error strings, all `error_type == "str"` | the trace distinguishes failure kinds |
| B1/B2 | ledger acceptance | insert subject `operation` / `goal` | CHECK rejection / deferred-trigger abort | either is accepted |
| B3/B4 | ledger dispatch | a foreign `producer` row due alongside a real commitment | `reconcile()` raises and the commitment stays `open`; control without the foreign row: `confirmed` | the reconciler skips or correctly verifies an unknown producer |
| C1 | evidence provenance | the real route with the overlay on | execution → injection parent link; metadata `{tool_name, success, error_type: None}`; no `print(15 * 37)` or `555` in the trace; no tool table; reply `tool_used = python_exec` | the trace or a table durably carries typed input or result |
| C2 | failed versus no operation | `fail_tool=True` versus a plain sentence | both `tool_used = NULL`; the trace shows `success: False`, `error_type: "str"` | the durable store distinguishes them |

**Conclusion of the dry run:**
- The existing infrastructure can **compute** a verification verdict for 555 (`adjudicate`).
- It can **link** operation provenance (the trace, when enabled).
- It **cannot store or join** an operation's expected result, actual result and verdict without new code. The ledger route is closed at schema, dispatch and consumer level.

## 7. Minimal architectural recommendation (PROPOSED; founder decision; nothing implemented)

**Bias-safeguard analysis:**

- **For composition from existing parts:**
  - the trace already provides identity, parent links and digests;
  - `adjudicate()` already provides verdict maths;
  - `frozen_values` provides the "freeze before acting" pattern;
  - Moltbook provides a side-effect gate;
  - a verified chain could therefore be composed with **no second store** and no new faculty.

  Learned interpretation, such as an embedding classifier or Mind Aspect readings, could later propose richer operations without changing this chain, because interpretation stays upstream of the typed boundary.

- **Against:**
  - the trace is default-off and digest-only by design;
  - the ledger is closed and coupled to affect and learning;
  - verification semantics for non-deterministic tools are undefined;
  - approval authority is not located in any NEX document.

- **Evidence:** §2 and §6. **Missing:** an approval contract, verification semantics, host overlay usage, and the Sentence Code location.

- **Smallest next experiment (still test-only):**
  - in the existing trace, add (in a scratch fork only) a `tool_verification` event, parented to `tool_execution`;
  - it carries digests of the typed kwargs, the expected result and the actual result, plus the `adjudicate()` verdict;
  - then check whether every A–J question is answerable from the trace file alone.

  If yes, the trace is the natural operation record. If not, the gaps name the missing representation.

**Minimal direction, if the founder approves later. These are options, not commitments:**

| Option | What it does | Kind of change |
|---|---|---|
| (a) | keep the expectations ledger for NEX claims; do **not** extend it to machine operations | none |
| (b) | treat the trace event id as the operation identity, and record typed input/result digests and a pure-`adjudicate()` verdict there | test-only probe first |
| (c) | separately, make `reconcile()` isolate per-row failures, so one foreign row cannot stall all resolution | a runtime robustness fix, kept apart from (a) and (b) |
| (d) | record failure kinds, for example an error class code alongside the message | runtime change |

## 8. How could this architecture be better?

1. **Separate the five boundaries in data, not just in prose.** Today, selection, validation and execution happen in one call, and verification does not exist. A single operation record (id → typed args → validation decision → approval decision → result → verdict), carried by the *existing* trace substrate, would make every boundary inspectable without new stores.
2. **Make failure first-class.** "No tool" and "tool failed" must differ durably. Failure kinds must survive as more than `"str"`. Partial and ambiguous outcomes need names before any verifier can use them.
3. **Fail per row, not per pass.** The reconciler should never let one unrecognised row stall every resolution. The same lesson applies wherever a closed if/elif dispatch ends in a permissive `else`.
4. **One overlap rule, owned once.** Lexical topic overlap now decides commitment discharge, release and (as a sibling heuristic) tool selection. Duplicated heuristics drift. If they are kept, they should be one validated function with tests that pin its meaning.
5. **Keep interpretation free of side effects, or declare them.** Stance producers that persist state while interpreting blur the line between interpretation and operation. Either declare them as operations, with their own record, or make interpretation pure.
6. **Reuse the strongest existing facility.** The causal-trace overlay already has ids, parents and digests, but it is off by default and carries too little. Of everything inspected, it is the most promising base for verified operations. RDO's approval and lineage design is a precedent worth studying, but it belongs to an external instrument and must not be imported into cognition without a founder decision.
7. **Retire stale comments as part of a change.** The schema header still describes a commitment rule that the code no longer enforces.

## 9. What to investigate next

**The trace-only operation-record probe (§7).** It is test-only and needs no schema or ledger change. It decides whether the existing provenance substrate can answer A–J for one operation.

Investigate in parallel:
- **(i)** whether the overlay is enabled on the host (read-only host check);
- **(ii)** the founder's intended approval scope, i.e. which operations require it;
- **(iii)** the canonical Sentence Code location, which needs the separate repository.
