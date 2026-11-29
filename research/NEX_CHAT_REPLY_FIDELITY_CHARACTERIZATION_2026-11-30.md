# NEX chat reply-fidelity characterization — 30 November 2026

**Repository:** kron777/Nex_v5.0
**Branch / PR:** claude/phase0-verification-docs-2026-11-29 / [#506](https://github.com/kron777/Nex_v5.0/pull/506)
**Test commit:** 7ea4ad4aa412e7c1f853d59f3a3ef9ceed3a0c78
**CI:** workflow 46316372661 — [completed successfully](https://github.com/kron777/Nex_v5.0/actions/runs/46316372661)
**Source baseline:** main at b0b1171dce7757daa20ce1f417de2530b789b6cc.

## Scope and evidence

Phase 0 / Gate 0. The artifact tests/test_chat_reply_fidelity_characterization.py adds six route-level tests. No runtime module, schema, prompt, flag default, threshold, host state, authority or frozen specification changed. The existing default-off trace is used in isolated temporary data/sink locations.

The exact-head sandbox CI result was:

- **3,085 passed**
- 7 skipped
- 5 xfailed
- 86 subtests passed
- 0 known-intentional deselections
- 171.84 seconds for the pytest baseline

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

1. Characterize paraphrased numeric answers and partial/ambiguous answers without relaxing the fixture grammar by assumption.
2. Examine non-deterministic results such as web_fetch, where exact equality is not a valid general strategy.
3. Test combined anti-repeat and provenance retries and any output transformation between the selected candidate and sanitised reply.
4. Keep interpretation, typed operation, capability validation, approval, execution, verification and final communication as separate contracts.

Do not introduce a second store, production verifier, threshold, prompt change or authority change based on this characterization alone.
