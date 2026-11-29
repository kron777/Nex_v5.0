# G-77: Writer proxy contract and production-factory test boundary

**Evidence date:** 29 November 2026  
**Main source snapshot:** `b0b1171dce7757daa20ce1f417de2530b789b6cc`  
**Related test-only PR:** #496, commit `2568ea82ebf7b5b727117920b65e0f7c6bc6386d`  
**Related manual continuation:** PR #476, branch `docs/nex-ai-development-manual-2026-11-29`

## Scope and evidence classes

This is a remote source and GitHub evidence review. No local checkout, deployed host, live database, service, flag or runtime process was inspected. No runtime source or behaviour was changed.

- **SRC:** repository source fetched from the stated main snapshot.
- **TEST/CI:** PR #496's checked-in test file and exact-head CI run.
- **DOC:** current development-manual branch content.
- **UNKNOWN:** host deployment, live frequency and observed behaviour.

## 1. Confirmed wrapper contract gap

Production boot wraps the canonical beliefs Writer in `TaggingBeliefWriter` in both entry paths:

- `run.py` wraps `writers["beliefs"]` before the normal `build_world_model()` call.
- `gui/server.py` performs the same wrap in `build_state()`, before its optional World Model factory call.

The factory in `theory_x/stage3_world_model/__init__.py` passes that same `writers["beliefs"]` object to `ProvenanceErosion`, `BeliefPromoter`, `Harmonizer` and `BeliefSynergizer`; it also gives the promoter to `PipelineHooks`.

The wrapper explicitly implements `write`, `write_many`, `write_many_with_counts`, `queue_depth`, `close` and `start`. It does not implement `transaction()` or `submit()`, and has no `__getattr__` delegation. The wrapper class docstring says all other Writer API methods are delegated unchanged; that statement is broader than the actual method surface.

The source-traced transaction callers on the beliefs Writer are:

1. `BeliefPromoter.corroborate()`: reads and updates the belief in a transaction; after commit, a successful promotion writes its edge and invokes provenance reinforcement.
2. `BeliefPromoter.decisive_contradiction()`: reads and demotes in a transaction; after commit, it records undo information and writes contradiction edges.
3. `prose_stats.build()`: calculates corpus statistics, then uses a transaction callback with `executemany()` to upsert `token_prose_stats`.

The ordinary production wrapper has no `transaction()`, so those calls cannot run as intended on that object. The surrounding callers catch or convert failures, which can make the result appear as a no-op rather than a crash. The host's deployed revision and actual event frequency remain UNKNOWN.

## 2. What the existing PR proves — and what it does not

PR #496 is an 11-test, test-and-documentation-only change. Its tests use real temporary SQLite stores, the real Writer and wrapper, and real consumer classes. Each important path has a raw-Writer positive control and a wrapped-Writer characterization.

The PR's exact-head workflow `46285794876`, job `141418008259`, passed:

- 3,090 passed
- 7 skipped
- 5 xfailed
- 86 subtests passed
- baseline check OK

The same CI log reports 30 mind-map nodes, 0 unverified, 12 dark and 2 blocked, with the two missing doctrine-file warnings and overdue P13 marker still visible.

**Factory coverage exists, but not for the composition at issue.** `tests/test_world_model.py::TestWorldModelGUIEndpoints.setUpClass` calls the real `build_world_model()` factory. Its shared `_make_env()` creates ordinary raw Writer objects, not `TaggingBeliefWriter`. `TestWorldModelBuilderStartupRollback.test_partial_thread_start_failure_rolls_back_without_running_loops` also exercises the real factory's start gate and injected partial-start failure, again with raw Writers. Do not describe NEX as lacking World Model factory tests. The missing coverage found in this bounded inspection is the combination of the production wrapper and the real factory/consumer graph.

The PR #496 test helper itself manually constructs `ProvenanceErosion` and `BeliefPromoter` in the same way as the factory; that new test file does not call the real factory. It establishes a strong consumer/wrapper contract failure, but not the exact production-wrapper-plus-factory composition.

The user-provided Claude session transcript later reports that Q7 added a real-factory test and boot-order pin, and that 14 tests passed before Q8 mutation work began. Those later changes are not present in the pushed PR #496 commit inspected here. They must not be presented as pushed, committed or CI-verified until a subsequent branch commit and exact-head run show them. The existing raw-Writer factory tests are separate coverage and do not verify that reported Q7 composition.

## 3. Factory and lifecycle implications

The normal `build_world_model()` factory publishes a `WorldModelState`, creates a stop event and starts six daemon workers behind a start gate:

- decay
- harmonizer
- cross-domain
- provenance erosion
- synergizer
- world consolidation

Existing factory tests demonstrate both successful construction (with raw Writers) and rollback when the second worker start is forced to fail. A new composition test should preserve that lifecycle discipline while passing the actual `TaggingBeliefWriter` through the real factory. It should either replace worker bodies with controlled test functions while retaining real construction and dependency injection, or explicitly signal the returned state's stop event and join every started thread under a bounded deadline. Assert no test worker remains alive. Do not leave real loops running between tests.

A failed GUI startup is a separate lifecycle question, not merely a Writer API assertion. Open issue #445 already records the `gui.server.build_state()` partial-construction/rollback concern. Keep that resource-ownership finding separate from G-77; do not silently broaden either finding.

## 4. Transaction callback and instrumentation boundary

The Writer's `transaction(callback)` executes the callback on the Writer's worker thread after `BEGIN IMMEDIATE`, then commits or rolls back and re-raises exceptions. Its contract explicitly forbids calling that same Writer's synchronous methods from inside the callback because that would deadlock the worker. The callback must use the supplied SQLite connection and must not retain the connection/cursors after it returns.

The three current callers use the supplied connection for their transaction work:

- corroboration and contradiction callbacks issue SQL through `conn`;
- the prose-statistics callback uses `cx.executemany()`.

No same-Writer synchronous call was found inside those three callbacks in the inspected source.

There is a separate instrumentation boundary. `TaggingBeliefWriter.write()` performs tag injection and the optional intake-resonance probe for eligible `INSERT INTO beliefs` statements. The wrapper's `write_many()` delegates directly to the inner Writer, and a delegated raw transaction callback also receives the underlying SQLite connection. A future transaction callback that inserts beliefs would therefore bypass the wrapper's `write()` instrumentation unless explicitly handled. The current three transaction callbacks do not insert belief rows, so this is a forward-compatibility constraint, not proof that today's callbacks lose tags.

Do not add a generic `__getattr__` fallback merely to make the surface appear complete. That would forward future methods without reviewing whether they preserve tagging, intake probing, lifecycle ownership or transaction semantics. A named delegation, if later authorised, needs an explicit contract and tests for what it intentionally does and does not instrument.

## 5. Separate semantic issue: retirement followed by demotion

`Harmonizer._apply_synthesis()` writes both original beliefs to tier 8 and prefixes their content with `[RETIRED]`, then calls `decisive_contradiction()` on one of them. The promoter's current arithmetic is `min(7, current + 2)`, which maps tier 8 to tier 7.

PR #496 demonstrates that the wrapper failure currently masks this older behaviour: a raw Writer permits the 8→7 update; the wrapped Writer causes the demotion call to return False and leaves the row at tier 8.

This is not the same defect as the missing wrapper method and predates the change that introduced the transaction call. The intended precedence between retirement and contradiction demotion has not been established by authoritative policy in this review. Do not resolve it as a side effect of fixing G-77.

## 6. Test-method lesson

For every critical dependency boundary, distinguish these test levels:

1. **Unit:** does the component's own algorithm work with controlled inputs?
2. **Adapter/wrapper integration:** does the real caller work through the real wrapper or adapter?
3. **Factory wiring:** does the actual production factory pass the intended object and dependencies to the consumer?
4. **Lifecycle integration:** are any workers created by the factory stopped and joined, including partial-start failure paths?
5. **End-to-end/runtime:** does the deployed pathway execute and produce the claimed downstream effect? This requires separate runtime evidence; CI alone cannot supply it.

A mocked consumer test can validate the consumer algorithm while bypassing the real projection or wrapper. A hand-built graph can validate component interaction while missing factory injection. A passing isolated transaction test validates the raw Writer, not every wrapper that is expected to expose that contract.

For each integration test, state exactly which boundary it crosses and which it bypasses. Use real temporary persistence where persistence is the subject. Add raw positive controls, wrapped/factory conditions, rollback/error tests, concurrency checks where relevant, and targeted mutations that show the tests detect the failure modes they claim to guard.

## 7. Current disposition

- PR #496: OPEN, test/documentation only; exact-head CI green at `2568ea82`.
- Runtime fix: not implemented or authorised.
- Tier-8 retirement/demotion semantics: separate, unresolved.
- Real `build_world_model()` factory test: not present in the inspected pushed PR #496 commit; later session-reported work needs commit and CI verification.
- GUI `build_state()` rollback: separate open issue #445.
- Host revision, live failures, event frequency and actual behavioural effects: UNKNOWN.
- Governance: Phase 0 / Gate 0 only. Frozen S-01–S-25/M1.8, roadmap and approval authority remain unchanged.


## 8. Exact-head follow-up — production factory composition committed

The earlier note above records the state of the pushed PR #496 test file before the later factory test was committed. That historical statement is superseded by the current PR head `b2be201aad9b0f696b8dda5b48119ff3062fa892`.

The current `tests/test_tagging_writer_transaction_contract.py` contains 12 tests. The added factory test calls the real `build_world_model()` with the same production `TaggingBeliefWriter` used at boot. It verifies object identity at `world_model.promoter._writer`, confirms the factory-registered `PipelineHooks` callback on the supplied dynamic state, and invokes that callback against an isolated belief. It preserves real factory construction, start gate, six worker creation and returned worker registry while replacing the six loop bodies with no-ops. Cleanup sets the real stop event, joins each worker with a bounded timeout, and asserts no worker survives.

Seven targeted mutations were caught: transaction forwarding, generic `__getattr__`, suppressed corroboration, removed hook exception handling, altered demotion arithmetic, prose-statistics `write_many()` substitution, and disabled tier escalation in the raw synthesis arm.

Exact-head workflow `46289206034` completed successfully on `b2be201aad9b0f696b8dda5b48119ff3062fa892`: **3,091 passed, 7 skipped, 5 xfailed, 86 subtests**; sandbox and full baseline passed. PR #496 remains open and unmerged. This verifies the factory test and test suite at that exact commit; it does not establish deployed-host revision, live failure frequency or authorize the runtime repair. The missing wrapper `transaction()` remains unresolved pending founder decision. The tier-8 retirement/demotion interaction is a separate semantic question.
