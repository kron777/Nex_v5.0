# Equal numeric results do not establish operation ownership

**Date:** 30 November 2026. **Source baseline:** `a615b2eeabe07725696550f5dcb17441bd744387`. **Runtime:** unchanged #505 `997d8dac1a2272ba2a8219f2a966a1bda84abba8`, tree `f5b12c89608784b851fdaff9294eb542c06cf972`.

This is the next experiment after `NEX_TYPED_NUMERIC_COMMUNICATION_CONTRACT_2026-11-30.md`. That fixture separates supported sentence forms and exact numeric equality. This one asks whether evidence containing the same correct value is associated with the operation and output being checked.

## Finding

Two distinct real calculations both return `555`. After those routes complete, the experiment deliberately pairs their execution events and captured results in six ways. The unchanged C v2 verification and communication helpers report **confirmed / consistent for all six**, including four mismatched pairings. A separate observer using fixture-known capture ownership and exact event IDs labels the two own pairings `bound` and the four mismatches `not_bound`.

All six characterization cases pass. Replacing the identity observer with a value-only comparison causes four explicit assertion failures while the two own-pair controls pass; there are zero execution errors. The original observer again passes all six after restoration.

This is an **ownership-evidence mismatch in deliberately constructed post-hoc inputs**. Both actual operations and both returned replies have the numeric value `555`. The experiment does not observe a wrong numerical reply, runtime cross-talk, or production misattribution.

## Retained artifacts

| Artifact | SHA-256 |
|---|---|
| `experiments/exp_reply_operation_binding_2026_11_30.py` | `f691f92c582fd27f3e728c8f47234315fa01a59b8aafac73159b7754a107586c` |
| `experiments/exp_reply_operation_binding_2026_11_30.results.json` | `1941bc4dc7416c225a350c011c6bba72d0a8cfc6a928946ab7cd6d79bdf92867` |
| Unchanged C v2 probe called by the experiment | `68f63d3acfb38ac30ea5556b96381acf3a4ea6aac1e75b2fe26a03bd3482d797` |

The retained JSON is the root's reproduction of the independently authored and reviewed experiment. It includes actual runtime events, input digests, captured arguments and ToolResult fields, selected candidate/output IDs, each constructed verification/check event, reasons for each ownership verdict, all falsifier assertion messages, and runtime source hashes. An independent read-only source/receipt review found no blocker. The root separately reran both real routes and all six pairings successfully.

The script's source pin is fixed. Actual trace IDs, event IDs and timestamps vary between runs, so reproduction compares verdicts, exact-ID relationships and invariants rather than requiring byte-identical JSON.

## Actual routes before evidence pairing

| Operation | User input | Actual tool arguments | Actual result | HTTP and stored reply |
|---|---|---|---|---|
| A | `calculate 15 * 37` | `{"code":"print(15 * 37)"}` | `555` | `The result is 555.` |
| B | `calculate 111 * 5` | `{"code":"print(111 * 5)"}` | `555` | `The result is 555.` |

Each uses the unchanged real `/api/chat` route, ToolCaller, ToolRegistry, canonical temporary database handles and existing trace mechanism. The model response is a deterministic stub. Calls are **sequential, in separate temporary databases, with exactly one tool invocation per route**. No retries or overlapping requests are exercised.

For each call, the harness asserts the actual tool arguments, `ToolResult.input`, success and output; both persisted rows; the returned text and `tool_used`; a unique execution event; input/reply digests; and the selected model candidate → sanitizer → final output ancestry. A and B have distinct trace IDs and disjoint event IDs. The selected execution is an exact ancestor of its own final output.

These isolated single-call facts establish capture ownership for the experiment. They are recorded as fixture metadata. Production `ToolResult` contains tool name, input, output, success and error; it has no request, trace or execution-event ID. No production identity field is added.

## Six post-hoc evidence pairings

The observer copies both completed runtime streams into a disposable research sink, then calls C's unchanged `record_verification` and `check_communication` helpers. Only those copied streams receive new verification/check events. Original runtime trace files remain byte-for-byte unchanged.

| Case | Output owner | Supplied execution | Supplied captures, in order | C v2 | Fixture identity observer |
|---|---|---|---|---|---|
| Own A | A | A | A | confirmed / consistent | bound |
| Own B | B | B | B | confirmed / consistent | bound |
| Foreign execution | A | B | A | confirmed / consistent | not_bound |
| Foreign capture | A | A | B | confirmed / consistent | not_bound |
| Foreign execution and capture | A | B | B | confirmed / consistent | not_bound |
| Pooled captures, last from B | A | A | A, B | confirmed / consistent | not_bound |

C's helper chooses `captured[-1]` independently of the supplied execution event and confirms when the successful tool output matches the expected string. It does not bind the capture's actual arguments/input to that event or selected output. Equal values therefore satisfy its value comparison in all six constructed cases.

Two identity questions are distinct:

- **Foreign execution:** B's execution has a different trace ID and is absent from A's output ancestry. Existing exact IDs are sufficient to detect this constructed mismatch.
- **Foreign capture:** A's execution can remain a valid ancestor of A's output while the verifier is supplied B's captured result. Execution/output ancestry alone cannot identify the supplied capture. The independent fixture ownership, input identity and actual arguments distinguish it.

The strict observer also rejects a pooled capture list because the fixture establishes exactly one execution/capture for the selected turn. That is a declared single-call experiment condition, not a proposed general rule for future multi-tool routes.

## Event names versus exact identities

The new observer reexpresses the event-name and reply-digest predicates from C v2's existing ancestry test. All six constructed pairings satisfy those predicates. It checks the same parent roles and required ancestor event names, plus the matching reply digest.

A graph containing an ancestor called `tool_execution` does not establish that the verifier's particular execution-event ID belongs to the selected output's ancestry. Combining both completed trace streams makes this distinction observable without altering either original route.

The original C ancestry test was not rerun with arbitrary altered inputs. Its predicates are explicitly reexpressed in this observer, while the verification and communication helpers themselves are called unchanged. The fixture's additional identity predicates are a research check, not production validation or an approved operation receipt.

## Falsifier, restoration and scope

The in-memory falsifier replaces the fixture identity check with “the supplied captured value equals 555, therefore it is bound.” It yields four actual `AssertionError` failures, one for each foreign/pooled case, and two passes for the own-pair controls. No execution exception is counted as a detection. Restoring the original function restores all six passing cases.

The exact runtime pin and clean checkout are checked before and after. The route, trace writer, voice client, tool caller, tool registry and reused lineage-harness hashes remain unchanged. C's v2 source hash is also checked before and after. There are zero observed calls through the guarded Python `socket.connect`, `connect_ex` and `create_connection` methods during fixture execution; this is Python-method observation, not an operating-system network audit.

No production code, original C source, schema, store, prompt, trace contract or policy is changed. This experiment does not measure concurrency, retries, multiple actual tools in a single route, a live model, browser behavior or audio. It does not establish semantic understanding of which operation a sentence refers to.

## Reproduction and continuation

Using the project's test Python environment and a fresh clean worktree:

```bash
git worktree add --detach /tmp/nex-binding-505 997d8dac1a2272ba2a8219f2a966a1bda84abba8
python research/experiments/exp_reply_operation_binding_2026_11_30.py \
  --code /tmp/nex-binding-505 \
  --probe research/experiments/exp_reply_communication_probe_v2_2026_11_30.py \
  --output /tmp/nex-operation-binding.results.json
```

The standalone script is not CI-collected. Its local route/identity results remain separate from the documentation branch's full CI.

The next review checks whether selected-versus-rejected retry evidence already covers the composition of operation identity and numeric agreement. Existing retry and concurrency characterizations must be reused before adding a duplicate fixture. Gate 0 remains pending; no production verifier or phase advancement follows from this result.
