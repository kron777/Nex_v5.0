# Correct reply delivery, failed assistant storage, and the next history consumer

**Date:** 30 November 2026. **Runtime:** unchanged #505 `997d8dac1a2272ba2a8219f2a966a1bda84abba8`. **Related retry review:** #510 `45ecc9a3dda39e73a77a415c6d00ec52eb421d8b`.

## Finding

In a paired controlled fixture, A's real tool returns `555` and the route returns the same correct reply with HTTP 200 in both cases. The successful-store control commits A's assistant row. The other case raises a fixture exception at that assistant INSERT's `Writer.write` entry, **before delegation to the real writer**. A's assistant row is absent, while the route still delivers the correct reply.

The next request C enables memory for the same admin session and captures the actual model request. Its history block contains A's question and answer in the control, and only A's question after the injected assistant-write failure. C's own user and assistant writes still commit. This is a difference in persisted history transported to a later request; C's fixed reply does not measure model uptake.

Both cases pass: **4 real route calls, 2 real Python-tool executions and 4 deterministic model-transport callbacks**. Independent full reproduction and root reproduction agree on the semantic observations. No production source is changed.

## Why this follows the earlier work

The numeric experiment separates supported assertion forms from exact value equality. The equal-value binding experiment separates numeric agreement from fixture-known operation ownership. The next candidate was selected-versus-rejected retry composition, but #510 already covers that directly: `test_fidelity_keeps_original_when_provenance_retry_is_not_better` verifies actual `555`, original `RESULT: 555`, a rejected `RESULT: 554`, returned/stored `555`, `selected_as_final=False`, the rejected reply digest, the original sanitizer parent, and a consistent final test-local verdict.

The new paired failure fixture instead follows a selected correct reply through the assistant write, output trace and next history consumer. Existing located #509 persistence assertions cover committed rows; this experiment exercises the route's assistant-store exception branch. The six source files used here are byte-identical between the pinned #505 and reviewed #510 revisions. In particular, `gui/server.py` has Git blob `ecaa6982544e883a50dbf85c5de1e10f74180c67` at both.

## Retained artifacts

| Artifact | SHA-256 |
|---|---|
| `experiments/exp_chat_reply_store_failure_2026_11_30.py` | `e80584f239a99cb8c4948d05d60382f8874f5b9b240c8fce982364589feac707` |
| `experiments/exp_chat_reply_store_failure_2026_11_30.results.json` | `fff8ef05b279765bef6389dec4ee5aeda9180b3b3775e80d17863b57ab4db4e7` |

The JSON retains actual tool arguments/results, response bodies, stored rows, all four message-write observations per case, runtime trace events, exact parent IDs, C's transported history lines, and the digest/byte length of the actual C user message sent to the deterministic model transport. Generated IDs/timestamps vary, so reproduction compares these semantic relationships rather than requiring byte-identical JSON.

The script requires the exact clean runtime pin and verifies source hashes and checkout cleanliness afterward. It adds no research trace events. The route's persisted JSONL is checked against A's then C's actual in-memory trace events, and A's completed trace remains an unchanged prefix when C runs.

## Paired setup

Each case uses its own temporary databases. A and C share one session and database within a case. A asks `calculate 15 * 37`; the actual ToolCaller/ToolRegistry execute `print(15 * 37)` once and return `555`. The deterministic A reply is `The result is 555.`. C asks `Please acknowledge the previous exchange.` and receives the fixed reply `Acknowledged.`. Memory is explicitly enabled only before C.

The wrapper targets exactly A's assistant `INSERT INTO messages`. In the failure case it raises `RuntimeError` before calling the real `Writer.write`. The initial session write, A's user row, C's user row, C's assistant row, and all other ordinary writes use the canonical real writer. The successful-store case uses the same observer wrapper and delegates the target INSERT normally.

This fault location is narrower than an actual SQLite, disk, timeout, or commit-then-error failure. It establishes the route's behavior when the assistant write fails before it is attempted by the writer. It does not establish storage-system failure rates, ambiguous commit handling, or a repair strategy.

## Observed producer and consumer behavior

| Observation | Successful store | Injected A assistant-write failure |
|---|---|---|
| A actual tool result | `555`, successful | `555`, successful |
| A HTTP status | 200 | 200 |
| A returned reply | `The result is 555.` | Same |
| A HTTP `voice_ok` / `tool_used` | `true` / `python_exec` | Same |
| A generic trace output `status` | `produced` | `produced` |
| A trace `assistant_store_status` | `committed` | `failed` |
| A trace `assistant_message_id` | Exact committed row ID | `null` |
| A assistant-row write trace event | Present, bound to exact row | Absent |
| A output parents | Sanitizer, committed writer event, gate event | Sanitizer and gate event |
| Rows after A | User question and assistant answer | User question only |
| C's captured history lines | A question and answer | A question only |
| C new tool calls | 0 | 0 |
| C assistant write | Committed | Committed |
| Final stored messages | A question, A answer, C question, C answer | A question, C question, C answer |

The response body exposes neither `assistant_store_status` nor `assistant_message_id` in either case. The generic trace status `produced` therefore must not be read as proof of assistant-row persistence; the separate store-status field carries that observation.

In both cases, A's exact selected model-candidate ID remains the sanitizer parent, and the actual tool execution remains in the final output's ancestry. Candidate, sanitized and final output digests match the correct fixed reply. The storage failure changes the committed-row edge and later transcript transport without changing the selected reply in this fixture.

C's prompt-assembly digest and byte length match the actual user-message payload passed to the model transport. The claim about A's missing answer is scoped to the captured history block; this does not assert absence from every conceivable context surface. Absence of A's original `Tool used: python_exec\nResult: 555` wrapper is separately checked across all C model messages. There are no retries and no new C tool execution.

## Validation and boundaries

An independent reviewer inspected the fault target, real-write delegation, stored rows, exact trace parents and model-request observations, then reran both cases. The semantic projection matches the original receipt. Root also reran the retained script and produced the JSON identified above. The runtime remains clean; all six examined source files are unchanged.

Zero connection attempts were observed through the guarded Python socket methods during fixture execution. This is not an operating-system network audit. The fixture uses temporary state and deterministic model replies; it measures no live-host, real-model, browser or acoustic behavior. No actual SQLite/disk/commit ambiguity is reproduced.

The intended product contract for successful delivery with failed conversation persistence remains unresolved. This observation does not select a retry, rollback, warning, outbox, schema or response-status policy. It remains an evidence-gap entry rather than a newly approved production fix.

## Reproduction and next consumer

Use the project test environment and a clean disposable worktree:

```bash
git worktree add --detach /tmp/nex-store-505 997d8dac1a2272ba2a8219f2a966a1bda84abba8
python research/experiments/exp_chat_reply_store_failure_2026_11_30.py \
  --code /tmp/nex-store-505 \
  --output /tmp/nex-store-history.results.json
```

The standalone script is not CI-collected. The next read-only review locates the conversation reload/history consumer to distinguish a delivered response from a reply reconstructed from persisted history. Native-browser evidence remains bounded by the previously recorded access restriction. Phase 0 / Gate 0 remains unchanged.
