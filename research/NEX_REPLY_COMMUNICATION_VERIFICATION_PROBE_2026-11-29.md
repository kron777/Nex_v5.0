# Reply accuracy: verified execution versus verified communication (29–30 November 2026)

**Research question:** can NEX establish, with evidence, that the answer communicated to the human is consistent with an independently verified operation result?

**Follows:** Supplement 68 (trace-only operation-verification probe). **Complements:** Supplements 69, 81 and 88 and the reply-fidelity tests in draft PR #510 (see §2a).

**Source:** `main` `b0b1171d`. The probe runs on the #505 head `997d8dac`, which carries #491's lineage harness. The runtime blobs it exercises are identical on both commits: `gui/server.py`, `tool_caller.py`, `tools.py`, `influence_trace.py`, `expectations.py` and `voice/llm.py`.

**Pre-check:** #506 head `0972ed18`, workflow `46313071041`: **success**, verified from the job log (3,079 passed, 7 skipped, 5 xfailed, baseline OK).

**Scope:**
- An observability experiment only. No production code, schema, prompt, authority, approval or store is changed. Nothing reads the experiment's verdicts.
- Phase 0 / Gate 0.
- **Post-hoc:** the test-only verification and communication-check events are appended **after** `/api/chat` has returned. They show that the evidence can be joined and represented. They are not an in-request check, a gate or a production verifier.

**Artifacts** (not CI-collected; neither file name is `test_*`; neither imports the sqlite3 module directly, which the repository compliance scans reject):
- `research/experiments/exp_reply_communication_probe_2026_11_29.py`: **16/16** locally.
- `research/experiments/exp_reply_communication_mutations_2026_11_30.py`: a single-mutation runner, **13/13 killed**.

**Evidence labels:**
- SOURCE-VERIFIED: read in source.
- TEST-VERIFIED (local): these disposable artifacts.

No CI covers the artifacts themselves. No runtime observation.

## 1. The actual output path (SOURCE-VERIFIED, `gui/server.py`)

1. `voice.speak()` produces a reply. The trace records `candidate_generation/voice_model_reply` with the reply as a digest.
2. An anti-repeat retry (`_is_repeat_reply`) may replace it.
3. `_strip_question_parrot()` runs; it is off unless `NEX5_NO_PARROT=1`.
4. A provenance-cue retry (`read_provenance`) may replace it again.
5. **Only on a `speak()` exception** does the route substitute the fixed fallback "I can't reach my voice right now. …", with `voice_ok = False`.
6. `text = _sanitize_reply(_strip_question_parrot(text, prompt))` (`:2723`). It strips leaked scaffolding and meta sentences, and is fail-safe to the original text. Trace event `output_filter/chat_reply_sanitized`, parented to the accepted reply candidate.
7. The NEX row `INSERT INTO messages` with `tool_used`. Trace event `sqlite_writer_delta/write_result`.
8. Gate `NOT_APPLICABLE` (chat_crystallization_gate).
9. `output/result`: its parents are the sanitized reply, the write and the gate. `sha256` is the digest of the final text.
10. `jsonify({"text": text, …})`.

**The communicated answer is the final `text`, after the sanitizer.** It is identical to the stored NEX row (TEST-VERIFIED local).

## 2. Experiment

**Harness:**
- The #491 lineage harness: the real `/api/chat`, the real ToolCaller and ToolRegistry, and the real `TraceContext` overlay writing to a temporary JSONL.
- **Only** the deterministic model reply is configurable.
- A pass-through spy observes the `ToolResult`.
- `EXPECTED = "555"` is a fixture constant, **independent of tool and model**.

**The chain:**
1. The real route emits `received → … → tool_execution → … → output/result`.
2. The test-only verifier appends `tool_verification`, parented to `tool_execution`. It uses an exact-label match; `adjudicate()` only maps 0/1 to a verdict.
3. The test-only deterministic checker appends `output_verification/communication_check`, parented to **both** `tool_verification` and `output/result`.
   - Metadata: `decision`, `reason_code`, `strategy`, and `reply` (a text key, so it is digested).
   - Both events reuse the route's `trace_id`.

**The checker** (test-only; it abstains whenever semantics are needed):

| Condition | Verdict |
|---|---|
| verification not `confirmed` | `not_assessable` / `verification_not_confirmed` |
| empty reply | `not_assessable` / `no_communication` |
| numeric claims = the numbers in the reply, **excluding numbers that restate the input's operands** (15, 37) | — |
| no claims | `indeterminate` / `no_numeric_claim` |
| a negation cue | `indeterminate` / `negation_requires_semantics` |
| a hedge cue | `indeterminate` / `hedge_requires_semantics` |
| the only distinct claim equals the verified value | `consistent` |
| the verified value is absent from the claims | `inconsistent` |
| the verified value is present alongside other claims | `indeterminate` / `conflicting_numeric_claims` |

### 2a. Relation to the #510 reply-fidelity characterization

The two cover different parts of the question.

| | #510 (`tests/test_chat_reply_fidelity_characterization.py`, CI-covered on its PR) | This probe (local research artifact) |
|---|---|---|
| Reply grammar | narrow, fixture-defined `RESULT: <integer>`; anything else is unverified | free text, with a deterministic numeric-claim extractor and explicit abstention rules |
| Covered | positive, wrong value, failed tool, anti-repeat retry, provenance retry, both retries, rejected provenance retry, out-of-grammar, sentence grammar matrix | positive, restated operands, wrong value, wrong-answer stub, missing verification event, failed tool, **empty reply**, voice-failure fallback, hedge, **denial**, **both values**, number words, **format variant**, numeric-leak controls, route-only ancestry |
| Not covered | free-text claims, negation, conflicting values, empty reply | **retries** (see #510) |
| Mutation testing | not recorded | 13 single mutations, all killed (§3) |

## 3. Results (16/16, local; re-run 30 November on `997d8dac`)

| Case | Model reply | Verification | Communication verdict |
|---|---|---|---|
| positive | "The result is 555." | confirmed | **consistent** |
| positive with operands | "15 * 37 = 555." | confirmed | **consistent** |
| negative | "The result is 554." | **confirmed** | **inconsistent** |
| wrong-answer stub | "15 × 37 = 554, I calculated it carefully." | confirmed | **inconsistent** |
| missing verification event | "The result is 555." | — | not_assessable |
| failed tool | "The result is 555." | unverified | not_assessable |
| empty model reply | "" | confirmed | not_assessable. **The route returns `''` with HTTP 200 and stores `''` as the NEX row; there is no fallback.** |
| voice failure | (raises) | confirmed | indeterminate / no_numeric_claim. The user receives the fixed fallback sentence |
| ambiguous | "It might be around 555, I think." | confirmed | indeterminate / hedge |
| denial | "It is not 555." | confirmed | indeterminate / negation. **Substring presence would have said consistent** |
| both values | "It is either 555 or 554." | confirmed | indeterminate / conflicting |
| limitation: number words | "Five hundred and fifty-five." | confirmed | indeterminate / no_numeric_claim |
| limitation: format | "The result is 555.0." | confirmed | **inconsistent (a false negative)**: the verified result is an untyped string |

**Ancestry, read from the file alone:**
- **The check's ancestors** include:
  - `received`, `tool_execution`, `tool_verification`;
  - `tool_prompt_injected`, `chat_prompt_ready`, `voice_model_reply`;
  - `chat_reply_sanitized`, `write_result`, the gate `decision`, and `result`.
- **The route's own `output/result` ancestors**, without the probe events, include `received → tool_execution → tool_prompt_injected → … → voice_model_reply → chat_reply_sanitized`. The route itself links the communicated output back to the execution; the probe's verification edge is not what supplies that link.

**Content identity:** the check's `reply` digest **equals** `output/result.sha256`. So the trace proves which exact output text was judged, without storing it.

**Privacy:**
- No raw sentence, reply text or result value appears in the JSONL.
- **Numeric sanitizer behaviour (refines Supplement 68):** `_safe_metadata()` writes a number **verbatim unless it sits under a `_TEXT_KEYS` key**. For example, `{"claims_as_numbers": [555]}` and `{"actual_value": 555}` are written as-is, whereas `{"output": 555}` is digested (`value_type: "int"`, the same digest as `"555"`). Strings under any non-label key are digested.

**Mutations** (`exp_reply_communication_mutations_2026_11_30.py`; each applied singly to a disposable checkout and reverted):

| Mutation | Killed by |
|---|---|
| MK1 naive substring check | 6: hedge, denial, both values, voice fallback, both limitations |
| MK2 no negation check | denial |
| MK3 no operand exclusion | positive with operands |
| MK4 skip the verification guard | missing verification, failed tool |
| MK5 no hedge check | hedge |
| MP1 tool returns a wrong result (runtime) | 11: every case whose verdict depends on confirmed verification |
| MP2 route alters the communicated text (runtime) | 4: positives, denial, both values |
| MP3a `_TEXT_KEYS` branch disabled (runtime) | the numeric-leak control (`output: 555`) |
| MP3b plain strings written verbatim (runtime) | no-raw-values, numeric-leak control |
| MW1 check loses its output parent | ancestry |
| MW2 route parents the sanitized reply to the input instead of the candidate chain (runtime) | ancestry (the route-only ancestry assertion) |
| MP4 empty reply replaced by the fallback (runtime) | empty reply |

Every one of the 16 tests is killed by at least one mutation.

**Two process findings:**
- The first version of MP3 survived. It disabled only the text-key branch, which for plain strings is an equivalent mutant: the generic branch also digests them. Investigating that survival produced the numeric refinement above.
- The first ancestry assertion would also have survived MW2, because the probe's own edge supplies `tool_execution`. It was strengthened to check the route's ancestry independently.

## 4. Verified execution versus verified communication

**The central result:** these are different properties, and NEX currently establishes neither in production.

**Verified execution:** the tool's result equals an independently supplied expectation.
- Established deterministically here by exact-label comparison.
- It says nothing about what the human was told.
- In the negative and wrong-stub cases, execution was **confirmed** while the communicated answer was **wrong**. #510 shows the same split arising from accepted retries.

**Verified communication:** the text delivered to the human asserts the verified result.
- **Deterministically establishable only in a narrow form:** a single numeric claim, with no negation, hedge or conflicting value, after excluding restated operands, compared as an exact string.
- Everything else **requires semantic interpretation**: negation, hedging, number words, alternative formats, attributing a number to the right question, and qualitative or partial answers. The deterministic checker must abstain (`indeterminate`) rather than guess.

**Failed hypotheses, recorded:**
1. "Substring presence implies correct communication." Falsified by the denial, hedge and both-values controls (MK1).
2. "Verified execution implies verified communication." Falsified by the negative and wrong-stub cases.
3. "A missing model reply produces a fallback." Falsified: only a `speak()` exception does. An empty reply is delivered and stored empty after a verified operation (asserted; MP4 kills the assertion).
4. "Exact string equality is an adequate result comparison." Falsified by `555.0`. The result has no type, so equivalence is undefined.
5. "Numbers bypass the trace sanitizer." Only partly true: they bypass it **except under text keys** (MP3a).

**Deterministic versus semantic:**

| Deterministically established | Requires semantic interpretation (not attempted) |
|---|---|
| verification state; presence of a response; numeric claim tokens; equality of a sole claim; presence of conflicting claims; presence of negation or hedge cues (as abstention triggers); which exact text was judged (digest join); route and probe ancestry | whether a negated, hedged or multi-number sentence asserts the result; number words and units; numeric equivalence across formats; whether the number answers *this* operation; partial or qualitative answers |

**Bias safeguard:**
- **Strongest case for** a deterministic communication check: it never needs a model, every verdict carries a reason code, it abstains instead of guessing, and its failure modes are mutation-tested.
- **Strongest case against:** natural replies mostly fall into the abstention region (hedges, words, formats). A check that is right only when it speaks may therefore be uninformative on real traffic.
- **Missing evidence:** the distribution of real model replies to tool-backed questions (UNKNOWN; there is no host observation).
- **Discriminating experiment:** replay a fixed set of real or recorded replies through the checker and measure the abstention rate. It is impossible to judge this from fixtures.
- **Status of each claim:**
  - Semantic verification is **unimplemented**, not impossible.
  - A model-based judge is **unsupported** by any evidence here, and it would be a Phase-1-scale decision.

## 5. Can the existing trace represent this without modification?

**Yes, for representation.** Evidence:
- **Multiple parents:** `record()` accepts several, so the check joins `tool_verification` and `output/result`.
- **Verdicts:** safe-label keys keep `decision` and `reason_code` verbatim.
- **Text:** text keys digest the reply.
- **Identity:** a digest join links the check to the output's `sha256`.
- **Context:** reusing the route's `trace_id` places both probe events in the route's chain.

**Limits, all observed:**
1. **Not reconstructable after the fact.** The check needs the plaintext reply **in process**. The trace alone can confirm only that a check was made about a given digest.
2. **The sanitizer is key-dependent for numbers:** verbatim unless under a text key. A careless caller would leak result values.
3. **No integrity checks:** parent ids are not validated, and a second writer reuses sequence numbers (Supplement 68). This probe opens its own `TraceContext` on the route's `trace_id`, so its two events repeat sequence numbers already used by the route. #510 avoids this by reusing the route's in-process context. Order must therefore be read from the parent edges, not from `sequence`.
4. **Default-off and fail-silent.**
5. **Not atomic** with the stored reply row.
6. **Untyped results:** there is no field for the result's type, so a format-tolerant comparison has no contract to rely on.
7. **Post-hoc here:** representation is shown, but in-request ordering is not.

## 6. Causal event diagram (observed in the JSONL; probe events marked *)

```
received (input_arrival; sentence digest)
 ├─ write_result (user row)
 └─ tool_execution {tool_name, success, error_type}
     ├─ tool_prompt_injected {injection_length}
     │    └─ … register_finalised → candidates_selected → selection_recorded
     │         → chat_prompt_ready → voice_model_reply → chat_reply_sanitized
     │              ├─ write_result (NEX row)
     │              ├─ gate decision (NOT_APPLICABLE)
     │              └─ output/result {sha256 = digest(final text), tool_used}
     └─ *tool_verification {decision, reason_code, digests(expected, actual)}
            \                                    /
             *communication_check {decision, reason_code, digest(reply) == output.sha256}
                         (appended after the HTTP response: post-hoc)
```

## 7. What we learned

- The trace can carry an **input → execution → verification → communicated-output** chain, with a content-identity join, route-only ancestry and no new store.
- Verified execution and verified communication come apart in practice. Only a narrow deterministic slice of communication is checkable without a model.
- NEX can deliver and store an **empty reply** after a confirmed operation.
- An untyped result string makes "equals" fragile.
- Whether a number is digested depends on the **key** it sits under, not on the value.
- Mutation survivors (MP3, MW2) exposed an equivalent mutant and a weak assertion. Both led to sharper claims.

## 8. UNKNOWN

- Live behaviour of the real model: uptake, phrasing, format, empty-reply frequency.
- Whether the overlay is ever enabled on the host.
- The intended contracts for result types and units, and for empty replies.
- Whether communication fidelity should ever be judged by a model (a Phase-1-scale decision).
- The canonical Sentence Code location.

## 9. Next smallest experiment

**Typed-result normalization probe:** using the same chain, record the arithmetic result as a typed pair: a canonical numeric string (e.g. a normalized `Decimal`) alongside the raw string. Then check whether format variants ("555", "555.0", "5.55e2") compare deterministically, without semantic interpretation.

This decides whether the §3 false-negative class is a representation gap (fixable by typing) or needs semantics. No production change.

**Reproduction:**
```
git worktree add /tmp/w505 997d8dac            # #505 head (carries #491's harness)
mkdir /tmp/probe && cp research/experiments/exp_reply_communication_probe_2026_11_29.py /tmp/probe/test_probe.py
(cd /tmp/w505 && python -m pytest -q -p no:cacheprovider --rootdir=/tmp/probe /tmp/probe/test_probe.py)   # 16 passed
python research/experiments/exp_reply_communication_mutations_2026_11_30.py \
    --code /tmp/w505 --probe research/experiments/exp_reply_communication_probe_2026_11_29.py --workdir /tmp/mut   # SURVIVORS: none
```


## Independent review qualification (30 November 2026)

The original probe and mutation artifacts above remain unchanged. A subsequent founder-requested independent assessment reproduced 16/16 original tests and **12/12 retained mutations**, not 13; the original dictionary and table both contain twelve. It also reproduced two full-route counterexamples using the original probe: real tool 555 followed by returned/stored `The result is -555.` or `Is the result 555?` is labeled `consistent`. The first loses the sign during numeric tokenization; the second shows that token equality does not establish an assertion. These findings qualify the successful-check and universal-abstention claims above. They do not alter the useful execution/communication distinction or create a production verifier.

See `research/NEX_REPLY_COMMUNICATION_PROBE_INDEPENDENT_REVIEW_2026-11-30.md`, INDEX §177 and manual Supplement 100 for exact artifacts, corrected CI interpretation, retained receipts and bounded next work. The existing 16-test research suite and mutation runner remain separate from Python full-suite CI.
