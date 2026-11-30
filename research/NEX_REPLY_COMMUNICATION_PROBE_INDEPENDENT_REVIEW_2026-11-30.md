# Independent review of the reply-communication experiment

**Date:** 30 November 2026
**Reviewed documentation/artifacts:** #506 `670c42eb68792099aceefc04ec9b50d2a850394e`, preserving C's work introduced at `04940bca41b309cb765a75781e97f2e0e7bfc75c`.
**Executed runtime checkout:** #505 `997d8dac1a2272ba2a8219f2a966a1bda84abba8`.
**Scope:** Independent Phase 0 assessment requested by the founder. Original C artifacts and runtime source remain unchanged.

## Assessment

The experiment is useful and reproducible, but the communication checker has a demonstrated false positive and the reported mutation total is incorrect. Retain the real-route, empty-reply, trace and mutation evidence. Qualify the checker as a research heuristic whose successful verdict does not establish that the delivered text asserts the verified result.

The strongest new counterexample is a signed answer: actual `python_exec` returns `555`, while the route returns and stores `The result is -555.`. C's original post-hoc checker calls this `consistent`. Its number expression drops the minus sign and compares the resulting token `555`. A second real-route case returns and stores `Is the result 555?`; the checker again calls it `consistent`, although asking about a value does not establish an assertion of that value.

This does not identify a new production verifier defect: the checker is test-only and nothing in the production route reads its verdict. It identifies a limitation of the research instrument and the claims made from it. It also reinforces C's valid distinction between execution and communication.

## What independently reproduced

The original probe and mutation runner were executed on the exact requested #505 checkout. The six runtime files named in C's note match main `b0b1171dce7757daa20ce1f417de2530b789b6cc`: `gui/server.py`, `theory_x/stage_capability/tool_caller.py`, `theory_x/stage_capability/tools.py`, `influence_trace.py`, `theory_x/stage_world/expectations.py` and `voice/llm.py`.

| Item | Independent result |
|---|---|
| Original probe baseline | **16 passed** |
| Actual retained mutation definitions | **12**, not 13 |
| Retained mutations detected | **12 of 12** |
| Original tests failed by at least one mutation | **16 of 16** |
| Runtime checkout after mutation restoration | Clean |
| Original probe SHA-256 | `29c711eb80732f531130235637a71371b73e9d408b973923d3e40fca5980d8da` |
| Original mutation runner SHA-256 | `4f1a834b94683bd6995b96c040b8803c898f8d1b8b4809610f7db2b8c722c51c` |

Both the retained dictionary and C's mutation table contain twelve entries: five MK, five MP and two MW. No thirteenth retained mutation was located. The corrected reproducible statement is **16 original tests pass; 12 retained mutations are detected**. A historical thirteenth run would need its own artifact and receipt; it must not be invented to reconcile the count.

The detailed failure sets are retained in `research/experiments/exp_reply_communication_independent_review_2026_11_30.mutation_results.json`. Their counts match C's table: 6, 1, 1, 2, 1, 11, 4, 1, 2, 1, 1, 1.

Mutation sensitivity validates those selected perturbations. It does not prove that the classifier has no false positives outside the fixture set. The new signed-answer case demonstrates that distinction directly.

## New boundary evidence

| Reply | Original extracted token(s) | Original verdict | What this establishes |
|---|---|---|---|
| `The result is 555.` | `555` | consistent | Positive fixture |
| `The result is -555.` | `555` | consistent | Incorrect positive: the sign is lost |
| `Is the result 555?` | `555` | consistent | A matching token is treated as an assertion |
| `The result is 555.0.` | `555.0` | inconsistent | Disclosed representation false negative |
| `The result is 5.55e2.` | `5` | inconsistent | Scientific notation is only partially tokenized |

The first two new adverse cases were also passed through the original `probe()` using real Flask, ToolCaller, ToolRegistry, SQLite and trace code, with deterministic model replies. Both execute `print(15 * 37)` successfully, return/store the exact supplied text with tool-use attribution, mark execution `confirmed`, and mark communication `consistent` / `sole_numeric_claim_matches`. Their actual response, stored rows and trace digests are retained in `research/experiments/exp_reply_communication_independent_review_2026_11_30.route_results.json`.

The smaller reproducible helper review is `research/experiments/exp_reply_communication_boundary_review_2026_11_30.py`, with its JSON receipt alongside it. It pins the original artifact hashes, calls the original helper without modification, inventories the mutation dictionary with AST parsing, and compares these dimensionless fixture literals with `Decimal`. It does not execute the route, a browser, a live model or the mutating runner. The real-route receipt and helper-only receipt have different evidence scopes.

No frequency, real-model behavior, live-host outcome, general natural-language accuracy or acoustic output is measured.

## Which conclusions stand

C's distinction between a correct operation result and a correct communicated answer stands. The original negative fixture, empty-reply assertion and wrong-stub case reproduce. The stored reply equals the delivered response in these fixtures. Empty model text is returned and stored empty after a successful tool operation; the tested voice-exception path supplies the fallback.

The trace experiment also stands at its stated post-hoc level. The route completes before the probe appends `tool_verification` and `communication_check`. The communication event joins the verification event and the route's output by parent IDs, and its reply digest matches that output. The strengthened ancestry assertion separately verifies the route-only chain; both ancestry mutations reproduce. This shows representation after delivery, not production enforcement or verification before output.

C appropriately records the trace's default-off/fail-silent behavior, unchecked parents, repeated sequence numbers from a second context, key-dependent numeric sanitization and non-atomic reply/trace persistence. A trace can faithfully record an unsound check; an event label and ancestry do not themselves certify the check's semantic validity.

## Claims requiring qualification

**Deterministic scope.** The evidence establishes limits of this implementation. It does not establish that only its present narrow slice can be checked without a model. Signs, decimal/scientific equivalence and a deliberately restricted assertion grammar can be handled deterministically under an explicit contract. General prose, units, target association and ambiguity require further design/evidence; a model judge does not follow from these fixtures.

**Abstention.** The claim that the checker abstains whenever semantics are needed is falsified by the question case. The claim that natural replies mostly fall into the abstention region is also unmeasured; C's own note lists the real-reply distribution as UNKNOWN. Preserve it as a possible outcome to measure, not an observed majority.

**Mutation instrument.** The original runner prints its baseline but does not require that baseline to pass before processing mutations. It parses stdout failure names without inspecting subprocess return codes. A failed baseline or collection failure therefore requires independent checking before interpreting its summary. This reproduction explicitly confirmed the clean baseline, twelve expected perturbations, their failure sets and restoration, so that instrument weakness did not invalidate the result reported here.

**CI exclusions.** C's sentence suggesting that the twenty-nine embedding-dependent tests were excluded in CI is incorrect. Workflow [46359858414](https://github.com/kron777/Nex_v5.0/actions/runs/46359858414), job `141652345647`, logs zero known-intentional deselections and **3,079 passed, 7 skipped, 5 xfailed, 86 subtests**, then baseline OK. Its actual checkout was synthetic merge `aacf7d57ba19458e41f66163c0c9bd8970c2d750` of `04940bca` into documentation base `a5648e35`. The separate historical local result was 3,050 passes plus twenty-nine cache-dependent failures. Its exact historical failure set was not independently recreated in this review. The 16-case research probe and mutation runner are not CI-collected; the green full suite does not certify their correctness.

**Identifiers.** C explicitly admitted inventing the suffix of a partially checked blob hash. That is a material evidence-reporting error. Its correction is verifiable: INDEX and its exact mirror at `04940bca` both have blob `cef44dee613f016ba849ae742d837411971bb6e5`. Derive exact identifiers from the repository or tool output, or give an explicitly shortened verified prefix. This finding does not establish motive or justify a claim that C is obstructing the project.

## Next bounded research work

1. Reconcile the twelve retained mutations with every current thirteen-mutation claim, preserving historical receipts and reporting an absent thirteenth artifact as not located.
2. Add signed-value and non-assertion controls before describing successful communication verdicts as reliable. Keep numerical equivalence separate from whether a sentence asserts the value for the requested operation.
3. Make the research runner enforce a clean, complete baseline and distinguish expected assertion failures from execution/collection errors.
4. Continue C's typed-result experiment as research: signed finite numeric values, decimal/scientific notation, explicit result types/units and abstention on unsupported forms. Do not select a production gate, model judge or runtime policy from these fixtures.
5. Keep exact-head CI and standalone research receipts separate. Passing CI or awaiting a draft-docs review does not establish that NEX or Phase 0 is complete.

The founder's continued-work instruction permits these bounded, reversible evidence tasks. A production behavior or authority decision remains subject to the existing Phase 0/Gate 0 boundary. Original C artifacts remain available unchanged for reproducibility; this review qualifies their claims rather than replacing their experiment.

## Reproduction

Use an isolated checkout of `997d8dac1a2272ba2a8219f2a966a1bda84abba8` and the documented original commands in `research/NEX_REPLY_COMMUNICATION_VERIFICATION_PROBE_2026-11-29.md`. The mutation runner edits its `--code` checkout temporarily: use a disposable worktree not shared with another executing task. Inspect the original baseline and each mutation's result rather than relying only on its exit code.

Run the non-mutating helper review from the documentation checkout:

```sh
python research/experiments/exp_reply_communication_boundary_review_2026_11_30.py --repo /path/to/documentation-checkout
```

For the two route counterexamples, import the original probe while the exact #505 checkout is on `PYTHONPATH`. For each reply, create a fresh temporary directory and `pytest.MonkeyPatch()`, invoke `probe(directory, monkeypatch, reply=reply)`, assert the captured tool output, returned/stored text and recorded verdict, then undo the monkeypatch. These calls use the unchanged route and controlled model transport; they append verification/check events only after delivery.
