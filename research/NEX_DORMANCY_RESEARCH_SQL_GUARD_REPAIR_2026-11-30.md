# G-73 research-driver SQL assertion and schema-guard repair

30 November 2026. Phase 0 research instrumentation only. The original three G-73 executions and their frozen source remain historical evidence; this records a separate validation revision and one additional execution.

## Observed publication failure

PR #506 head `60725f7fd4dbeb6eb21eaebcf88bf3e37cbb14fd` failed workflow `46503484445`, job `142147605794`. The complete checkout log identifies actual tested merge `717456b33dcebcba36652b17b42c15012a430c64` into base `a5648e35ba71a949259a50a898845f66ec834431`. The sandbox probe passed. The suite completed with **1 failed, 3,078 passed, 7 skipped, 5 xfailed and 86 subtests in 253.83 seconds**, with zero intentional deselections. No subsequent map result is claimed because the test command stopped at the failure.

The only failure was `tests/test_schema_indexes.py::TestEveryStaticStatementCompilesOnFreshInit::test_static_sql_compiles_against_fresh_schema`. It reported `no such column: content` for the G-73 portable research driver. The complete decoded log is preserved in [the metadata/log receipt](receipts/g73_schema_guard_repair_2026_11_30/head60725f7f-failed-ci.complete.json) and its gzip copy: 165,895 decoded UTF-8 bytes, SHA-256 `c425638cd3f5830a207c5760d69c5b2acd3cffaa6869ac3940b3ad09a3820be9`.

## Cause and bounded change

The schema guard visits Python string literals in research files as well as production files. The G-73 driver's post-execution trace assertion supplied a string prefix beginning `SELECT content, tier, corroboration_count, locked`. That prefix lacks a `FROM` clause. It is a valid Python selector for a recorded trace string, but SQLite interprets it as a standalone query and cannot resolve the unqualified columns. The original production query in `theory_x/stage3_world_model/promotion.py` already includes `FROM beliefs WHERE id = ?` and is unchanged.

The only executable-source change appends ` FROM beliefs` to that assertion's prefix. This strengthens the recorded-trace check by naming the actual table and makes the literal a complete, valid query for the unchanged schema guard. No schema test, exclusion, allowlist, production query or database schema changes.

| Instrument | SHA-256 | Evidence attribution |
| --- | --- | --- |
| Original frozen driver | `5f261fe8dee63e601b784c91fed5f474c0443db6443fa2eedf713f94063dba61` | The three previously published author/root/independent executions |
| Revised portable driver | `005d6c3ff876833be6a40e5657d21d18a5182e6a82a21c4e2b0a36f258a7169a` | One additional execution described here |

The [original driver bytes](receipts/g73_schema_guard_repair_2026_11_30/original_frozen_driver_5f261fe8.source.json) are preserved as exact JSON-encoded text and unmodified inside the original G-73 archive and the additional-run archive. JSON encoding preserves the original terminal newlines without introducing an added-file whitespace failure; the decoded source bytes are checked against the original hash. This is a historical source record, not another current executable entry point. Existing raw receipts, archives, source pins and original accepted-protocol SHA remain unchanged. The current portable entry point now has the revised hash; the older report's description of the then-unchanged runner is a historical publication statement.

## Validation

The original schema failure was reproduced locally before the edit. After the one-line repair, the complete unchanged `tests/test_schema_indexes.py` file passed **10 tests in 2.95 seconds**. Its existing AnyIO/Pytest deprecation warning is retained. This is targeted validation; no full-suite pass is assigned to this proposed revision.

The [complete original-receipt predicate audit](receipts/g73_schema_guard_repair_2026_11_30/original-three-receipts-predicate-audit.json) parses every value in all three original raw receipts. Old and revised predicates select identical full path/value arrays in each receipt: four matches including the two transaction-witness copies. Each original transaction has exactly one matched query under either predicate. All six witness selections remain unchanged, and the pinned original production query begins with the strengthened prefix. The audit also verifies byte-for-byte that extending this one constant is the only driver edit. Its runnable audit source is included beside its output.

One additional execution used the revised driver on a pristine clone of pinned runtime `997d8dac1a2272ba2a8219f2a966a1bda84abba8`, original containment helper `1716370ab08fb91e899c34b5ae10dbe9875a7f6fd436017be92a56603954e1b7`, original clocks, six temporary canonical stores and original raw Writer/Reader owners. It exited 0 with empty stderr in approximately 2.44 seconds. Scans were **1/1/0**, picks **77/77/77**, and both original corroboration calls returned False. The two strengthened transaction assertions executed successfully. Complete result SHA-256 is `6738debab3a784dee0b0203fdd86f5fb04c7227b0876fc1d790be53803fe172b`.

The additional execution retains all 115 canonical tables across six databases. Original canonical readback equals the final logical store; closed database bytes stay unchanged. All twelve Writer lifecycles close, sixteen bindings restore, and no network attempt or observer failure is recorded. The measured runtime and named external-path inventories stay unchanged. Three separate destination-refusal controls return 3 and preserve the complete evidence file inventory. These are measured containment checks, not universal host monitoring.

The [additional-run archive](receipts/g73_schema_guard_repair_2026_11_30/revised-driver-run-data.tar.xz) preserves every created run-data file, full raw result, six database files and their sidecars, exact revised/original driver sources, helper, complete execution metadata and the runtime source union. Its manifest records **77 regular members / 14,422,328 original bytes**, all fully reread and hash checked. Compressed size is 392,800 bytes, SHA-256 `1c6129811909b84217c9f02deb62d90aa099cfbd1305469c163670dd0b39e800`.

This additional run is separate from the three original frozen executions. No full cross-run normalized-receipt identity, independent revised-driver reproduction, live-host incidence, normal-wrapper corroboration, freshness policy or repair of G-73/G-77 is claimed. No production behavior, authority, runtime flag, frozen specification, merge or Gate 0 state changes.
