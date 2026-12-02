# NEX: healthy-empty and failed-read states at the beliefs_query boundary

Date: 30 November 2026. Phase 0 characterization; Gate 0 remains pending.

## Finding

A real successful empty belief lookup and an injected failure at the auxiliary tool's initial belief-read boundary produce **equal actual `ToolResult` values and equal tool-derived blocks in the model request**. Both are attributed as successful `beliefs_query` executions. This follows a specific composition: the real retriever records its read error and returns `[]`; the real tool maps `[]` to successful `"No relevant beliefs found."`.

The complete turns remain distinguishable. In the failed-read case, the matching eligible row remains present, both ordinary retrievals succeed, ordinary belief context reaches the model request, and the actual error channel records a retrieval ERROR. Those facts differ from the healthy-empty case. The experiment therefore establishes a result-state distinction lost at this tool boundary, not equality of complete prompts, traces, turns or underlying state.

Four real Flask `/api/chat` requests run against exact #505 using canonical temporary databases, the real ToolCaller, ToolRegistry, BeliefRetriever, VoiceClient and trace overlay. The model request function returns a fixed reply; model adoption, factual answering and live-host incidence are not measured.

| Observation | Eligible rows before/after | Returned beliefs: ordinary / auxiliary / FocalSet | Actual auxiliary result | Ordinary use-count change |
|---|---:|---:|---|---|
| Matched belief | 1 / 1 | 1 / 1 / 1 | Successful formatted belief | 0 → 2 |
| Independently healthy empty | 0 / 0 | 0 / 0 / 0 | Successful `No relevant beliefs found.` | No target row or belief write |
| One failed auxiliary read | 1 / 1 | 1 / 0 / 1 | Successful `No relevant beliefs found.` | 2 → 4 |
| Same Reader/database restored | 1 / 1 | 1 / 1 / 1 | Original successful formatted belief | 4 → 6 |

All four HTTP responses are 200. The complete run records **12 retrieval calls, four tool executions, four model requests, six canonical belief usage updates and one injected Reader exception**. Each request produces one original voice candidate and no extra retry candidate or model request in this fixture.

## Source identity and the bounded question

Runtime pin: `997d8dac1a2272ba2a8219f2a966a1bda84abba8` (#505). Principal SHA-256 pins are below; the complete source inventory is retained in every raw receipt.

| Source | SHA-256 |
|---|---|
| `gui/server.py` | `9d899c531bc0e9860fce8dba1465fa0b4aed67d3702f591a41a0bc4141d8f735` |
| `theory_x/stage3_world_model/retrieval.py` | `335f7ebcc5df73aaa7e90cfc022304957b1bb1cf554b83587028e8f3f4859af9` |
| `theory_x/stage_capability/tools.py` | `b163c276e4d10a5f65a47156ecd698f92dfd370e4086f711a9aedaee84948c90` |
| `theory_x/stage_capability/tool_caller.py` | `2e39956c939381ef1dcc09d1eb7f8ba9f3a7215d8c2105936c029f3570102bd8` |
| `theory_x/stage3_world_model/erosion.py` | `173119083fe1c3302902d5c12fdf2330928c7aacb2cf76ec168e3c8ef3616a39` |
| `influence_trace.py` | `6e89404d180c9206cb86dcee4715a396d1c7861768d7d1045bce796ebc989cac` |

The specific question was whether an underlying auxiliary read failure could acquire the same successful no-beliefs result as a verified empty lookup before model-context and tool-use attribution. The missing-reader case was already covered in `tests/test_tools.py`; it is a different branch, returning failure. A scoped search of exact-runtime `tests/` located `beliefs_query` references only in that module, covering missing-reader failure and sentence selection. A failed-eligible-read versus healthy-empty expectation was not located there. This is a bounded search result, not proof that every possible external contract or test is absent.

The result does not establish the intended meaning of `ToolResult.success`. Whether it should mean capability invocation completed, data access succeeded, evidence was found, or something else remains a contract question. No production fix or new verified-defect number is assigned from that unresolved interpretation.

## Actual data, ownership and fault placement

Two isolated canonical database fixtures are initialized. Seed beliefs are paused through the canonical Writer, not deleted. The matching fixture receives one eligible manual-source tier-3 belief, confidence 0.90:

> Spectralquartz axialwindow records a bounded fixture observation.

All requests ask the same sentence:

> What do I believe about spectralquartz axialwindow?

The lexical query/content intersection has at least two tokens. The edge table is empty and semantic fallback is explicitly off. No embedding output or ranking result is substituted. The separate empty fixture is proven to have zero rows from the exact eligible-pool query before and after its request; emptiness is not inferred from a supposedly nonmatching query.

Within each fixture, object identity is asserted:

```python
state.readers["beliefs"] is ordinary_retriever._reader is registry._beliefs_reader
```

The matching, fault and restoration observations use the same AppState, Reader and database. They have distinct fixture sessions and chat memory is disabled, so this experiment does not test cross-turn memory or anti-repeat timing. The fixed model reply is `Fixture response recorded.`; all actual request payloads and any candidate/retry events are captured rather than assuming one call.

A pass-through observer marks execution of the original registry call. The fault wrapper raises only while that owner marker is active and the SQL and empty parameters match the exact initial eligible-pool read:

```sql
SELECT id, content, tier, confidence, branch_id, source, locked
FROM beliefs
WHERE tier <= 6 AND paused = 0 AND (locked = 1 OR confidence >= 0.15)
ORDER BY confidence DESC
LIMIT 20000
```

The injected `RuntimeError` occurs before canonical delegation and records its exact message, owner, SQL and parameters. Other reads delegate unchanged. The original pass-through Reader binding is restored immediately after that request, before the restored observation, and the source method is restored during final cleanup. This is a controlled boundary exception, not an observed SQLite failure, lost database or host outage.

Each request measures the same actual consumer order:

1. Ordinary fallback chat retrieval, limit 3.
2. Auxiliary capability retrieval, limit 5.
3. Ordinary FocalSet retrieval, limit 10.

The real FocalSet remains enabled using a fresh source instance with the original capacity. The ordinary retriever has real erosion and the canonical edges Writer; the auxiliary retriever has neither. The two ordinary successful reads each perform the actual `use_count = use_count + 1` write. The protected manual-source row retains its other fields. Thus the matching/fault/restored sequence moves usage from 0 to 2 to 4 to 6; it is not a read-only POST experiment. The empty request makes no belief usage write. No background world-model loop is started.

## What reaches the model and the trace

In both healthy-empty and failed-read cases, the actual tool result contains the same tool name and input plus:

```json
{
  "output": "No relevant beliefs found.",
  "success": true,
  "error": ""
}
```

The actual derived block is:

```text
Tool used: beliefs_query
Result: No relevant beliefs found.
Answer the question using this information. Be direct.
```

It occurs exactly once in the real model request's **user-message content** and does not occur in its system-message content. The tool helper's own description referring to system-prompt injection is not used as evidence of the actual wire location. The ordinary matching belief occurs twice in the matched/restored user-message content, once from ordinary context and once from tool output. It occurs once in the failed-read request and zero times in the empty request. These observations are why equal tool blocks do not imply equal full prompts.

All four actual `tool_execution` events contain:

```json
{"tool_name":"beliefs_query","success":true,"error_type":null}
```

The real injection event parents that execution event, the prompt-ready event parents the injection, and the final output's actual ancestor graph includes the tool execution. Event IDs are unique and parent IDs resolve within each trace. The complete raw traces, timestamps and hashes remain saved. The metadata describes the returned ToolResult; it does not itself retain the swallowed auxiliary read error as `error_type`.

Storage and returned JSON both carry raw `tool_used="beliefs_query"`. Final output trace metadata instead contains its existing digest representation, with SHA-256 `572b5138c5fe4f48af9820d68c72a25563bfa93e780469e6ddf245a0a7b75c0b`, length 13 and string value type. The oracle checks that representation against the raw attribution; it does not invent plaintext in the trace.

An initial authoring attempt incorrectly expected plaintext in that output trace field. It failed its assertion before completing the four-case run and is not counted as a passed control. The final instrument respects the actual trace representation, preserves raw storage/response checks and records its successful execution separately. No trace behavior was modified to satisfy the oracle.

## Errors, model boundaries and containment

The failed auxiliary read produces one actual retrieval ERROR with the injected exception in its traceback. Each of the four tool calls also records the ordinary tools INFO event. The all-level ring retains these four INFO events and the one ERROR; the real disk sink retains the ERROR only. Both execute under explicit isolation; the ERROR is not manufactured by writing directly to an expected receipt. The error is visible in these retained diagnostics even though the returned tool's success/error fields match healthy empty.

The fixture runs the actual fallback route with `membrane=None` and `dynamic=None`. Its non-started real WorldModelState has the actual retriever, activation and erosion components; unused promoter, harmonizer and hooks are `None`. Semantic fallback, chat memory and provenance retry are explicitly off; speech and tag-feedback behavior are disabled for the fixture. A fixed request function replaces model inference. These settings delimit the measured path; they are not claims about the normal deployed configuration or all possible retry behavior.

Named Python socket connect/connect_ex/create_connection and embedding `get_model` guards record zero attempts. This proves only those observed entry points were not invoked, not a universal network audit. Lexical retrieval uses its real implementation.

Server log globals point into evidence storage. A server-module-only `open` pass-through redirects the two known hardcoded `/tmp` log destinations; other paths delegate unchanged, and attempted server writes outside evidence fail. It does not replace `builtins.open`. Per-case log contents are retained before later requests overwrite the prompt log. The independent reviewer also checks the fourteen statically named external server paths (including `/tmp/nex5.pid`) against its before snapshot.

A fixture provider substitutes for persistent session-secret initialization and is restored. Original Reader methods, FocalSet global, server `open` binding, error-channel globals and named logger configuration are restored. The one new real sink handler closes; prior handlers are not closed by the fixture. Both real AppState close reports succeed. All **1,101 runtime filesystem entries, including ignored paths, remain unchanged**. These assertions do not extend to unobserved native clients, authentication behavior, all host I/O or live-model adoption.

## Reproduction and comparison boundary

The portable driver accepts a clean exact-runtime checkout and new evidence/output destinations outside it:

```bash
python research/experiments/exp_beliefs_query_result_boundary_2026_11_30.py \
  --code /absolute/path/to/clean-505 \
  --workdir /absolute/path/to/new-beliefs-evidence \
  --output /absolute/path/to/new-beliefs.results.json \
  --containment-helper /absolute/path/to/evidence-checkout/research/experiments/exp_chat_recent_query_failure_2026_11_30.py
```

It verifies the unchanged containment helper SHA-256 `1716370ab08fb91e899c34b5ae10dbe9875a7f6fd436017be92a56603954e1b7`, using only `IsolatedErrorChannel`, `runtime_snapshot` and `git`. It also pins the exact-runtime lineage test helper, SHA-256 `59ccb267e28dc885d814faaff94f39a91277492b24761449130ca67566258a8f`, using only its trace-reader, single-event and ancestor helpers. The ordinary test fixture is not imported as a substitute for the actual world-model wiring. Bytecode is disabled before imports.

| Initial retained artifact under `research/experiments/` | SHA-256 |
|---|---|
| `exp_beliefs_query_result_boundary_2026_11_30.py` | `f93891ff39d23e0e9160346237b7172dd915021cb0dcd46ff3824a65aaecccd2` |
| `exp_beliefs_query_result_boundary_2026_11_30.results.json` | `5e430fbd686a9ba88b9ec27f1da9e06c5a4b5f993bf6778bbce5fd9e9f4121f3` |
| `exp_beliefs_query_result_boundary_root_2026_11_30.results.json` | `a3a291d074eaad2097759ceaf0229bd56c2afcaa451a60c5ff227510731b66b5` |
| `exp_beliefs_query_result_boundary_independent_2026_11_30.results.json` | `c819e65462c91142a267b761eadbc7fe6813b3e3e851e78b8e613c1253fd36a3` |
| `exp_beliefs_query_result_boundary_review_2026_11_30.results.json` | `5704c490fea2b8aec153766d1071238568d57237873873f996fdd84a436927f1` |
| `exp_beliefs_query_result_boundary_review_v2_2026_11_30.results.json` | `e5611864bc0480494ae7be8363451fa39b40f5375a97f464bb37fa07804aadda` |
| `exp_beliefs_query_result_boundary_historical_validator_v2_2026_11_30.py` | `bed4fd34e18674daec97ec7fcded1ccbcc611c162da0797e29ad83afe363b40f` |
| `exp_beliefs_query_result_boundary_output_guards_2026_11_30.results.json` | `7c88d2fed33a172a21cfdaacc51d29ee9c53c4d7d3872433853f4aa8fd2814c6` |
| `exp_beliefs_query_result_boundary_author_execution_2026_11_30.json` | `eb93cd5d9768fece2a298386114fd80cb82f6cd0598cb0bbaace6e38c45c364c` |
| `exp_beliefs_query_result_boundary_independent_execution_2026_11_30.json` | `e71a9048cca2dce72f20f2c035ef28a5174e8fb405eead20d9a8175d9b1f6aff` |
| `exp_beliefs_query_result_boundary_external_paths_2026_11_30.json` | `2afeaacff0b494c3c4469e5b1b5eac27921b37a2e7e40fddb0ff7ea7bc39ae30` |
| `exp_beliefs_query_result_boundary_runtime_snapshot_2026_11_30.json` | `753d48a80bc3367e81ad9f2694c48d4aa0853c59041d25fe34cf1ae5e0822e69` |
| `exp_beliefs_query_result_boundary_historical_guards_2026_11_30.py` | `c054d8d3afdfcc3b843d97d06aa35030640787f16b4cceff11656c2365df1b94` |

Author, root and independent execution match the declared projection SHA-256 `3a28f876d1c890fb557f41becd9bc8416010bd172ab00a7b43b64899e904d018`. That projection explicitly contains the case identities, eligible/result counts, retrieval limits, ordinary writes, actual ToolResults and blocks, model counts, trace execution metadata, attribution, usage deltas and error summaries. It is not the entire receipt. Complete model payloads, traces, IDs, timestamps, log contents, paths, close reports and rows remain in the raw files. Agreement of this digest alone is not proof that every excluded field agrees. The independent review separately audits these raw observations and records its exact comparison limits.

The complete independent audit finds **325 differing leaves per comparison** after literal runtime/evidence-root remapping. It validates trace UUIDs and their graph relationships, actual trace timestamps, diagnostic log clock fields and dependent byte hashes, per-worktree filesystem inventory digests, and the eight real close timing fields across two fixtures before replacing them. The close budgets are twelve seconds with consistent elapsed/remaining arithmetic. Clock text from the original log formatters is retained; no UTC label is invented for local formatter output. No stable differences remain after those stated replacements. The separately normalized full-receipt SHA-256 is `35f4ff9df24f666f7120bd5fe25bafff291c51d8b00cda06aafd9011229f07a6`, distinct from the narrower author projection.

Corresponding complete model requests agree across the three runs. Healthy-empty and failed-read model requests still differ within each run. Independent reads of the closed canonical databases confirm 77 beliefs / one eligible / six stored messages / target usage count 6 in the matched fixture, versus 76 paused seed beliefs / zero eligible / two stored messages in the empty fixture. Both edge tables remain empty. Raw HTTP bodies, trace JSONL bytes, event graphs, error traceback and cumulative log snapshots are checked against their retained hashes.

Three actual refusal controls cover an output inside the runtime, an existing output and a dangling output symlink. Each exits 3 before accessing a deliberately missing helper or creating the evidence workdir, preserving its target, all runtime entries and the fourteen inspected external paths. Saved review programs retain their original workspace paths and disposable-database/log dependencies; they are historical audit code, not general portable commands. The experiment driver above is the portable reproduction entry point.

The repository's canonical-access compliance test caught direct `sqlite3` reads in the first review program, even though those reads targeted isolated closed fixture databases. Its original source bytes and hash (`932892bdac815dafe17c20a32c320d8e51f6355304bcb92f54d65dfe188f3305`) are preserved as historical data in `research/receipts/beliefs_query_review_original_source_2026_11_30.json` (archive SHA-256 `5394320151a02cc0ced4fb85362174a8e29dff094c3e22c09e159a1597e28178`). The initial review receipt remains unchanged. The separately executed v2 audit uses the exact-505 canonical `substrate.Reader.connection` context for every closed-store read, pins the Reader/connection source, and verifies that all closed database bytes remain unchanged. It reproduces both 325-leaf comparisons and both digests. The first direct-access program is not published as executable Python; no import spelling workaround or policy exception was added. The original experiment, three executions and refusal evidence were not rerun or altered to address this review-helper issue.

The instrument is a standalone research CLI, not an automatically collected pytest test. Repository CI is reported separately on the exact publication head and synthetic merge/base; its green result must not be relabelled as execution of this CLI.

## Publication-parent CI

Display publication parent `15e272906446cb736cbbf7277e7eca79438da200` passed [workflow 46423460698](https://github.com/kron777/Nex_v5.0/actions/runs/46423460698), job `141864278372`. Root and independent completed-log review confirm actual merge `a3dff8fdcccc1dc0a0aa22fb094a9cb7e3dc78be` into documentation base `a5648e35ba71a949259a50a898845f66ec834431`: **3,079 passed, 7 skipped, 5 xfailed, 86 subtests**, 212.82 seconds, zero intentional deselections. Sandbox, baseline and map verification pass; map30/0/12/2 retains the two missing-doctrine-file warnings and overdue P13 warning. The separate receipt is `research/receipts/phase0_15e27290_ci_2026_11_30.json`, SHA-256 `e9586e0a1cb34d6c121d3db923f2d588af50570ce954eb112a57a937f0fbeba6`. These counts belong to the publication parent and do not execute this standalone fixture or establish a later publication head's CI.

## Decision boundary

This closes the bounded shared-Reader matched/empty/failed/restored characterization. It adds actual evidence to the open answer-fidelity/attribution contract in backlog E-08. The result supports distinguishing data-access status from an empty result in future contract discussion; it does not authorize a particular flag, exception, retry, prompt change or repair.

The next actual experiment is assigned from [the saved Interoception sample-age source protocol](NEX_INTEROCEPTION_SAMPLE_AGE_NEXT_PROTOCOL_2026-11-30.md): real poll/submit, the same retained event at a later assembly time, and a genuine count-changing repoll as the responsive control, followed through SelfModel and the actual INSIDE model request. That source note and its independent review are saved separately; its predictions are not results of this beliefs-query experiment.

Keep the complete-turn distinction visible: ordinary context, diagnostic errors and usage effects survive even while the auxiliary result and attribution match healthy empty. Preserve the frozen source, earlier C/typed-numeric/history/GUI artifacts and the independent evidence. NEX remains incomplete; no production behavior, frozen specification, activation, merge, deployment or Gate status changes follow from this report.
