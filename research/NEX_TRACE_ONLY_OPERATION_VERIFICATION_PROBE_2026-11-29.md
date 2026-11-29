# Trace-only operation-verification probe (29 November 2026)

**Follows:** `research/NEX_SENTENCE_OPERATION_VERIFICATION_ARCHITECTURE_2026-11-29.md` (Supplement 67).

**Source:** `main` `b0b1171d`. The #491–#505 stack is tests/docs only.

**Scope:** research experiment only.
- No production code, schema, producer, database, event store, prompt, authority, threshold or frozen-specification change.
- No merge or deployment.
- Phase 0 / Gate 0.

**Artifact:** `research/experiments/exp_trace_verification_probe_2026_11_29.py`.
- Not CI-collected; the name is not `test_*`.
- 14/14 pass locally against the #505 head `997d8dac`, with real modules.

**Evidence labels:**
- SOURCE-VERIFIED = read in source;
- TEST-VERIFIED (local) = this disposable experiment, uncommitted, re-runnable.

## 0. Corrections and refinements to the previous report

1. **NEX has a central authentication gate for mutating HTTP routes.**
   - `@app.before_request _require_admin_for_mutations` (`gui/server.py:1206-1221`) requires an authenticated admin session for every POST/PUT/PATCH/DELETE.
   - When no admin password is configured, it answers 403.
   - SOURCE-VERIFIED.
2. **`/api/chat` is explicitly excluded.** `_PUBLIC_MUTATIONS = {api_admin_login, api_admin_logout, api_chat, static}` (`:1198-1203`), commented "public chat is a designed capability". SOURCE-VERIFIED.
3. **The chat ToolRegistry exposes three capabilities** (`theory_x/stage_capability/tools.py:117-134`):
   - bounded arithmetic: an AST allowlist, not Python;
   - allowlisted HTTP GET: no redirects, bounded body;
   - belief retrieval: a read of NEX's own store.

   None mutates NEX state or an external system by design. A GET does reach an allowlisted remote host. SOURCE-VERIFIED.
4. **No per-operation approval stage is demonstrated in the ToolCaller path.**
   - **Correction of framing:** for this read-oriented toolset, its absence is **not** a demonstrated safety defect. The previous report's "no approval in the runtime" is accurate as a description, but it should not be read as a defect verdict.
5. **The concepts stay separate:**
   - **authentication:** who the caller is; the admin session;
   - **authorisation:** what that identity may do; the route-level gate;
   - **approval:** consent to a specific operation instance;
   - **execution;**
   - **verification:** whether the result matches an independent expectation.

   NEX has the first two at route level. It has none of the last three as recorded steps; execution happens but is not a recorded step.
6. **What changes when side-effecting capabilities are introduced:**
   - **The public route matters.** A chat-selected tool that writes, posts, pays, deletes or actuates would be reachable from the public `/api/chat` route, which is exempt from the admin gate.
   - **Approval becomes material.** Effects may be irreversible, so per-operation approval matters, as do idempotency and pre-execution capability decisions that are recorded separately from failures.
   - **A fail-silent record becomes a liability.** The trace is off by default and drops writes it cannot make safely (§2, B6/B7). For an effect that already happened, a missing record would hide it.
   - **Existing patterns are only partial precedents.** Moltbook's `dry_run` kill switch (non-GET blocked by default) and admin-session-only commitment releases are the nearest; neither is per-operation approval.

## 1. Experiment A: trace-only verification

**Setup:**
- a real `TraceContext` writing to a temporary `.jsonl`;
- real `ToolCaller.should_use_tool` / `build_tool_kwargs`;
- real `ToolRegistry.execute` on `calculate 15 * 37`;
- **expected value `"555"` supplied by the fixture.**

**The test-only `record_verification()` helper** writes one `tool_use/tool_verification` event, with `parent_ids = [tool_execution event_id]`. Metadata:
- `tool_name`, `operation`, `strategy="exact_label"`, `decision`, `reason_code`, `success`;
- `typed_input`, `expected_result`, `actual_result` (strings, digested by the existing sanitizer).

**`adjudicate()` is used only to map a caller-computed exact-label discrepancy (0/1) to `confirmed`/`violated`.** It supplies neither the expectation nor correctness. It is never called for failed, missing or unparented results.

**Results:**
- **Direct variant:** the execution event is recorded with the route's exact metadata expression.
  - The verification is parented to it.
  - `decision="confirmed"`, `reason_code="match"`.
  - The typed-input digest equals `sha256` of the sorted-keys JSON `{"code": "print(15 * 37)"}`.
  - The expected and actual digests both equal `sha256("555")`.
- **Route variant:** a real `/api/chat` turn with the overlay on; the ToolResult was observed by a pass-through spy.
  - The verification is appended to the **real route's** trace (same `trace_id`) and parented to the **route's own** `tool_execution` event.
  - Ancestry from the file: `tool_verification → tool_execution → received`.

## 2. Experiment B: falsification controls

| # | Control | Result |
|---|---|---|
| 1 | correct, 555 | `confirmed` / `match` |
| 2 | wrong expectation, 554 | `violated` / `mismatch`; expected ≠ actual digest |
| 3 | missing result (output emptied) | `unverified` / `missing_result` |
| 4 | failed execution (`import os` blocked) | `unverified` / `execution_failed`; the execution event shows `success: false, error_type: "str"` |
| 5 | missing execution parent | `unverified` / `missing_execution_parent`, `parent_ids = []` |
| 5b | fabricated parent id | **accepted by `TraceContext.record()`**: there is no referential integrity. The reader must validate parents |
| 6 | trace disabled | `new_trace()` returns `None`; a disabled context writes nothing; the in-process verdict exists but **no durable record** |
| 7 | rejected sink (`.txt`; symlinked `.jsonl`) | nothing written; the target stays empty. `record()` returns `None` **silently** |
| 8 | digest contract | no raw sentence, `print(15 * 37)`, kwargs JSON or `"555"` value anywhere in the JSONL |
| 8b | contract nuance | **numbers are not digested**: `{"actual_value": 555}` is written verbatim. The guarantee covers strings only |
| C2 | second writer on the same trace | the verifier's `TraceContext` restarts `sequence` at 1, so **duplicate sequence numbers** appear within one `trace_id` |

In every control, a missing or failed result was never recorded as confirmed.

**Mutations of the real modules (each reverted), all caught:**

| Mutation | Caught by |
|---|---|
| MT1: the tool returns a wrong result | A-direct, A-route, B2, C. Proves the expectation is independent of the tool |
| MT2: the sanitizer stops digesting strings | B8, A, B2 |
| MT3: the sink guard is disabled | B7 ×2 |
| MT4: `adjudicate` always confirms | B2 only |

## 3. Experiment C: answerability from the trace file alone

**Route events in order:**
1. `received`;
2. `write_result` (user row);
3. `tool_execution`;
4. `tool_prompt_injected`;
5. `register_finalised`;
6. `candidates_selected`;
7. `selection_recorded`;
8. `chat_prompt_ready`;
9. `voice_model_reply`;
10. `chat_reply_sanitized`;
11. `write_result` (assistant row);
12. gate `decision`;
13. output `result`;
14. then the probe's `tool_verification`.

| Question | Native route trace | With the probe event |
|---|---|---|
| A sentence entry | Partially: source, digest, length; not the content | same |
| B interpretation | Partially: register initial/final/override, candidate counts and kinds, selection order; no membrane classification event in this turn | same |
| C typed operation | Partially: `tool_name` only | Partially: plus a typed-input digest, checkable only against a candidate value |
| D capability validation | **Not answerable**: no event; refusal and failure look alike | not answerable |
| E approval | **Not answerable**: no stage exists | not answerable |
| F execution | Answerable: `success`. Failure kind **not** (`"str"`) | same |
| G result recording | Not answerable: `injection_length` only | Partially: result digest |
| H traceback | Answerable: parent chain to `received` | Answerable: verification → execution → input |
| I outcome states | Partially: success/failure only | Partially: plus `confirmed` / `violated` / `unverified` with reason codes. No partial or ambiguous |
| J ledger participation | Answerable that the ledger is not involved | same |

**The eight specific questions:**

| Question | Answer from the file |
|---|---|
| What operation was selected | Answerable |
| What typed input was supplied | Digest only (probe) |
| Whether validation occurred | Not answerable |
| Whether approval was granted | Not answerable |
| Whether execution succeeded | Answerable |
| What result was returned | Digest only (probe) |
| Whether the result matched an independent expectation | **Answerable with the probe event** (decision plus digest equality) |
| Whether the final reply accurately communicated the result | **Not answerable**: the reply is digest-only. Containment of "555" in "It is 555." cannot be tested from digests, and digest equality is false by construction |

## 4. Bias safeguard: the trace as the operation record

**Strongest case for:**
- The existing substrate represented the whole operation-and-verdict chain with **no code change**: ids, explicit parent links, a per-turn `trace_id`, safe-label verdict fields, and automatic digesting of string payloads.
- Digest equality proves "result matched expectation" without exposing either value.
- It is append-only, a sidecar file, fail-safe, and already emitted on the real route. It is not a second database.

**Falsified if:**
- a required element cannot be carried without changing `influence_trace.py`; or
- the chain cannot be reconstructed from the file; or
- a failure mode yields a confirmed record. *All three were tested: none occurred.*

**Strongest case against:**
- It is **observability by contract**: "does not participate in any decision". Making it the authoritative operation record, the thing approval and verification depend on, would change its role.
- It is **default-off and fail-silent**: disabled, rejected sink, or record exceptions all leave no record, so absence does not mean "no operation".
- It has **no referential integrity**: fabricated parents are accepted.
- **Sequence numbers collide** across writers in one trace.
- **Digests cover strings only**, and digests of low-entropy values are not private (`sha256("555")` is trivially enumerable).
- It is **not transactional** with database writes: a reply row may persist while the trace line is lost.
- It records **no validation or approval** and cannot judge reply fidelity.

**Falsified if:**
- the trace can be made reliably on for audited operations without entering the decision path; and
- a reader-side validator (parents, ordering) restores integrity; and
- operation records never need atomicity with the effect.

**Assessment:**
- The trace is **sufficient as a research and audit representation** for read-only, deterministic operations: Experiments A–C.
- It is **not yet evidence of fitness** as a production operation record. In particular, it is unfit for side-effecting tools because of fail-silence, the lack of integrity checks, and non-atomicity.
- This is an assessment, not a design decision.

## 5. Stocktake

| Status | Items |
|---|---|
| Established | the trace carries operation identity, a parent link, typed-input/expected/actual digests, a verdict and a reason; failures and missing results are never confirmed; the digest contract holds for strings |
| Newly found | unvalidated parent ids; per-context sequence collision; numbers bypass digesting; silent loss when disabled or sink-rejected |
| Still missing | capability-validation and approval records; failure kinds; partial/ambiguous outcomes; reply-fidelity verification |
| UNKNOWN | host overlay usage; intended approval scope; verification semantics for non-deterministic tools (`web_fetch`); canonical Sentence Code location |

**Next smallest discriminating experiment:** **reply fidelity from in-process evidence.**
- In the same disposable route run, compute, test-locally and before digesting, whether the final reply text contains the verified result string.
- Record that as a second test-only event (`decision=consistent/inconsistent`), parented to both `tool_verification` and the output event.
- Then repeat with a deterministic model stub that answers with a wrong number.

This decides whether the "reply grounded in a verified result" link can be represented without storing raw text. It also checks whether the digest-only contract makes reply-fidelity auditing impossible after the fact.
