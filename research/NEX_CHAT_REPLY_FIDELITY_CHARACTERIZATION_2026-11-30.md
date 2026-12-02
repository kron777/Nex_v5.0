# NEX chat reply-fidelity characterization — 30 November 2026

**Repository:** kron777/Nex_v5.0
**Branch / PR:** claude/phase0-verification-docs-2026-11-29 / [#506](https://github.com/kron777/Nex_v5.0/pull/506)
**Initial six-test commit:** 7ea4ad4aa412e7c1f853d59f3a3ef9ceed3a0c78
**Latest test commit:** e942226a9977e9317e79ce2939d7a2e11165dd04
**Latest CI:** workflow 46318225403 — [completed successfully](https://github.com/kron777/Nex_v5.0/actions/runs/46318225403)
**Source baseline:** main at b0b1171dce7757daa20ce1f417de2530b789b6cc.

## Scope and evidence

Phase 0 / Gate 0. The initial artifact added six route-level tests. The current test file contains seven route-level reply-fidelity tests plus one ToolCaller grammar matrix (eight tests total). No runtime module, schema, prompt, flag default, threshold, host state, authority or frozen specification changed. The existing default-off trace is used in isolated temporary data/sink locations.

The exact-head sandbox CI result was:

- **3,087 passed**
- 7 skipped
- 5 xfailed
- 86 subtests passed
- 0 known-intentional deselections
- 222.34 seconds for the pytest baseline

The sandbox probe passed. The final mind-map check exited successfully and printed: 30 nodes, 0 unverified, 12 dark, 2 blocked. It also emitted warnings for missing cited files VIRTUE_SLATE.md and mental_factors_inventory_alobha_spec.txt, plus the past-due p13_finitude unblock dated 21 November 2026. These warnings are reported, not reclassified as clean or as part of this experiment.

## Source path established

The live gui.server.api_chat path has these relevant boundaries:

1. ToolCaller selects a tool and builds typed kwargs from the sentence.
2. ToolRegistry.execute returns a transient ToolResult; successful output is inserted into the model-facing prompt.
3. The first model response is only a candidate. With the relevant admin-scoped flags enabled, the anti-repeat branch may retry once and accept a candidate that no longer matches recent replies. The provenance branch may retry once and accept a candidate with a lower mirror score.
4. Neither retry criterion checks whether the candidate accurately reports the tool result.
5. The selected text passes through question-parrot removal and _sanitize_reply.
6. The sanitised text is written to the assistant message row, recorded as a digest in the trace output event, and returned in the /api/chat JSON.

The source uses the same final text for assistant-row storage and HTTP response. The route trace links the final sanitisation event to the selected candidate and the output event, but stores text as digests. The existing production route does not emit a tool-result verification or reply-fidelity verdict.

## Test method

Each case drives the real Flask /api/chat route with the real ToolCaller and ToolRegistry, an isolated database, a temporary trace sink, and a deterministic VoiceClient response function. A pass-through spy captures the actual ToolResult and typed kwargs without replacing the execution logic.

The fixture's independent expected arithmetic result is the string 555. The deliberately narrow final-answer grammar is RESULT: <integer>. This is an exact-label characterization; it is not a semantic verifier for open natural language.

The test-only observer appends two records to the same in-process TraceContext:

- tool_verification, parented to the route's actual tool_execution;
- reply_fidelity, parented to both that verification record and the route's output/result event.

Reusing the same trace object avoids creating a second writer/context and therefore avoids the duplicate sequence-number issue recorded in the preceding trace-only probe.

**Important timing qualification:** the test-local observer runs after the HTTP request has returned. These are post-hoc characterization records, not production events, in-request checks or gates. They prove that the captured evidence can be joined and represented in the existing trace; they do not prove that NEX verified the operation before generating or returning the answer.

## Results

| Case | Controlled condition | Test-local result |
|---|---|---|
| Positive control | Tool result 555; final reply RESULT: 555 | operation confirmed; reply consistent |
| Wrong answer | Tool result 555; final reply RESULT: 554 | operation confirmed; reply inconsistent |
| Failed execution | Tool execution fails; model nevertheless says RESULT: 555 | operation and reply both unverified |
| Anti-repeat retry | First candidate says 555; accepted retry says 554 | final selected candidate is 554; reply inconsistent |
| Provenance retry | First candidate says 555; lower-mirror accepted retry says 554 | final selected candidate is 554; reply inconsistent |
| Out-of-grammar reply | Tool result 555; model says “The answer is probably 555.” | operation confirmed; reply unverified |

Two additional route-boundary checks passed:

- The digest in the route's output/result event equals the digest of the exact text returned in the HTTP JSON.
- The persisted assistant message content equals that same returned text; the sanitised-reply trace digest also matches it.

The retry cases are the key discriminator: the first candidate is correct, but the route accepts a different candidate using a repeat/mirror criterion. The final answer is therefore the correct measurement point. Neither retry branch is a correctness check.

## Interpretation and bias check

**Strongest case for the current architecture:** the model receives a real tool result in its prompt; the route retains candidate lineage; the existing trace can represent operation verification and final-reply fidelity without adding another event store. For deterministic, tightly typed answers, an exact comparison can expose a wrong final answer.

**Strongest case against overclaiming:** the verification and fidelity events in this experiment are test-only and post-hoc. The trace remains default-off and digest-oriented; the final reply is not checked by a production verifier. The narrow fixture grammar rejects or cannot assess paraphrase, ambiguity, partial answers, and non-deterministic tool results. A lower mirror score or changed opening says nothing about factual correctness.

**Conclusion:** the final-reply seam is now characterized with source inspection and CI-backed route tests. A production gap is visible, but this work does not classify it as an approved defect or select a fix. It remains Phase 0 evidence, not Phase 1 authorization.

## Next discriminating research

1. Inspect host ownership, permissions and retention for /tmp/nex5_last_chat_prompt.log.
2. Characterize source attribution and explicit untrusted-data boundaries for external web_fetch content.
3. Expand sentence coverage only through a declared grammar and typed mappings with negative controls.
4. Examine non-deterministic results, paraphrase and partial answers; keep unverifiable claims unverified.
5. Keep interpretation, typed operation, capability validation, approval, execution, verification and final communication as separate contracts.

Do not introduce a second store, production verifier, threshold, prompt change or authority change based on this characterization alone.


## Addendum — sentence grammar, combined retries, display and data-handling boundary (30 November 2026)

**Latest exact-head commit:** e942226a9977e9317e79ce2939d7a2e11165dd04  
**Workflow:** 46318225403 — **3,087 passed, 7 skipped, 5 xfailed, 86 subtests**, zero known-intentional deselections. Sandbox check passed. Mind-map check passed with 30 nodes, 0 unverified, 12 dark, 2 blocked; warnings remain for missing VIRTUE_SLATE.md, missing mental_factors_inventory_alobha_spec.txt, and past-due p13_finitude unblock dated 21 November 2026.

### Bounded sentence-to-operation grammar

The current ToolCaller route accepts six tested forms:
- calculate 15 * 37
- compute 15 * 37
- evaluate 15 * 37
- what is 5 * 111
- what's 5 * 111
- result of 15 * 37

All become typed python_exec input and return 555 through the restricted AST interpreter. Eight negative controls remain unselected: a bare expression; calculate 15 times 37; calculate fifteen times thirty-seven; math 15 * 37; formula 15 * 37; what is 15 * 37; what's 15 * 37; what is the result of 15 * 37.

The immediate what-is selector is restricted to a single digit by the current intent regex. The math and formula trigger patterns do not have corresponding accepted extraction prefixes. The registry's safe AST evaluator supports some math functions/constants, but the caller rejects letters, so these are not available through the current sentence path. This is a constrained grammar, not general language-to-code synthesis; no parser widening was made.

### Combined retry test

The seventh route test accepts both retries in one turn: first answer RESULT: 555, anti-repeat candidate RESULT: 554, provenance candidate RESULT: 553. The event sequence and parent edges confirm the provenance retry is descended from the accepted anti-repeat candidate and is the parent of the sanitised output. The final candidate is inconsistent with the actual fixture result 555. Retry criteria remain repetition/mirror criteria, not result correctness.

### Display and speech source trace

/api/chat returns the final sanitised text in JSON; the same text is stored in the assistant row and represented by an output digest. The browser sendChat() consumes d.text, and streamIntoDiv() writes characters through textContent; the CSS uses white-space: pre-wrap. The immediate UI path therefore does not perform another semantic rewrite. This is source-inspected, not browser E2E-tested.

The optional read-aloud control retrieves the latest visible text with .textContent.trim(), posts it to /api/speech/say, and the handler enforces non-empty text and a 2,000-character cap before passing it to the existing Kokoro synthesis backend. This audio path was not E2E tested.

### Prompt trust and data handling

External web_fetch output is inserted into model-facing prompt context without retaining the source URL or an explicit UNTRUSTED delimiter. The existing tests/test_tool_prompt_trust.py intentionally xfails on this wrapper gap. URL allowlisting and redirect restrictions do not replace a prompt trust boundary. No adversarial model outcome was demonstrated.

The trace overlay is default-off unless NEX5_TRACE_OVERLAY is explicitly truthy. _safe_metadata hashes text-bearing metadata; tests/test_influence_trace.py::test_text_is_hashed_and_never_persisted confirms raw prompt/reply strings are absent from the JSONL sidecar.

Separately, gui.server.api_chat best-effort writes the complete user prompt and composed voice prompt to /tmp/nex5_last_chat_prompt.log on model-generation turns. This write is not controlled by NEX5_TRACE_OVERLAY and may include injected tool output and composed internal context. The actual host file owner, permissions, lifecycle and exposure were not inspected. Treat them as UNKNOWN until host verification; do not claim an incident or permissions mode from source alone.

### Source baseline and evidence limits

The relevant inspected source files—gui/server.py, ToolCaller, ToolRegistry, influence_trace.py, provenance, browser JS/template/CSS, voice adapter and speech modules—have matching blob SHAs between main b0b1171dce7757daa20ce1f417de2530b789b6cc and the tested branch. This investigation adds tests and documentation only.

Evidence is source-inspected and CI-tested at fixture level. It is not host runtime observation, browser E2E, live-model semantic validation, or audio E2E. Test-local verification and reply-fidelity events are appended after the HTTP response returns and are post-hoc representation, not a production gate.

### Next research

1. Check host ownership, mode and retention of /tmp/nex5_last_chat_prompt.log.
2. Test source attribution and explicit untrusted delimiters for external web_fetch text before any live-model experiment.
3. Extend sentence coverage through declared typed grammar and negative controls, not heuristic widening.
4. Test non-deterministic tools, paraphrase and partial answers; retain unverified when no bounded verifier exists.
5. Consider browser/audio E2E only with a harness that measures actual display and speech.

No runtime, second store, prompt, threshold, flag, approval authority or frozen-specification change. No defect classification, merge or Phase 1 authorization. Phase 0 / Gate 0 remains.


## Addendum — exact provenance field and model-prompt placement (30 November 2026)

Source snapshot: main b0b1171dce7757daa20ce1f417de2530b789b6cc. ToolResult.input carries the URL returned by successful web_fetch; ToolCaller.build_tool_prompt() omits that field and includes only tool name and output. The source URL is therefore available but discarded at prompt construction, not missing from the result structure.

gui.server.api_chat appends the successful tool wrapper string to the existing belief_text block. That block is placed under “Your interior right now” in the final voice prompt, together with retrieved beliefs and other contextual injections. External page content is not separately role-labelled. The current conditional xfail test checks wrapper representation only; it does not demonstrate a live exploit or instruction override.

The fetcher separately restricts URL schemes, credentials, hostnames and redirects. These are network destination controls, not semantic trust controls. Its HTML tag stripping/whitespace normalization does not authenticate page content.

Next discriminating tests: retain source URL; explicit untrusted-data framing; adversarial content that imitates and attempts to close the delimiter; verify tool-type distinctions; ensure failed results are not injected as evidence. A live-model experiment follows only after deterministic representation tests and should use fixed neutral/adversarial pairs with repeated trials. A delimiter alone is not a security guarantee.

No runtime change, exploit classification, breach claim or Gate 0 advancement. Host prompt-log permissions remain a separate unresolved inspection item.


### Trace provenance joinability

The api_chat tool_execution trace event stores tool_name, success and error_type; the child tool_prompt_injected event stores tool_name and injection_length. The events are parent-linked, but neither records ToolResult.input (the fetched URL) or output. Thus the trace can establish that a tool injection followed a tool execution without identifying the source URL. This is a traceability limitation, not by itself a defect classification. Do not persist raw page text to solve it; consider a privacy-reviewed source identifier or URL digest only if the audit use case justifies it.


### Role and placement precision from the existing #505 route experiment

The independent route experiment observed a request with a separate system-role message from build_system_prompt() and a user-role message containing voice_prompt. Hostile fetched page text appeared inside the user-role content under “Your interior right now”, before “Someone has just said to you”; one mocked model request was made. Thus this is not system-role injection. It is untrusted external content framed inside NEX's own interior/context block. Model uptake and behavioural consequence remain UNKNOWN.
