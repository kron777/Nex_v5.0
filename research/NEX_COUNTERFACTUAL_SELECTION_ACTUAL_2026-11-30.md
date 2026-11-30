# Actual CounterfactualNode selection after healthy empty retrieval

**Evidence date:** 30 November 2026. **Navigation:** INDEX §198 / manual Supplement 121. **Status:** actual author, root and independent executions complete; full independent review passed. This closes the bounded execution question in the [saved source protocol](NEX_COUNTERFACTUAL_SELECTION_NEXT_PROTOCOL_2026-11-30.md). The original protocol and all earlier artifacts remain unchanged.

**Runtime:** exact #505 commit `997d8dac1a2272ba2a8219f2a966a1bda84abba8`, tree `f5b12c89608784b851fdaff9294eb542c06cf972`. **Study documentation baseline:** #506 at `f1352fafa2e020774cf1cf8943d7c71b7afd46ea`. **Publication parent:** concurrent G-59 addendum `6b4975ffb19f26dfcd62d0a885c7b9f9ee399a53`, preserved in full. Three separate clean runtime worktrees use Python 3.12.14 and the same frozen instrument over fresh canonical temporary stores. No production source changes are involved.

## Finding and decision value

Two original `ProblemMemory.open()` calls create problems A and B, with A strictly older by `last_touched_at`. Three original direct CounterfactualNode ticks select **A, A, B**. Every selected problem receives a successful actual TimeFetch belief lookup with no eligible rows. The first two ticks leave both problem rows unchanged. Between ticks two and three, one explicitly scheduled original `ProblemMemory.touch(A)` changes only A's `last_touched_at`, making it later than B's. The third tick then selects B.

This measures the healthy-empty branch's dependency on an external timestamp writer. It establishes neither a fairness requirement nor a live starvation interval. The touch is an explicit call to an existing production method, not an execution of Fountain, a production repair or proof that a host caller runs between node ticks. The full raw [author receipt](experiments/exp_counterfactual_selection_actual_2026_11_30.results.json), [root receipt](experiments/exp_counterfactual_selection_actual_root_2026_11_30.results.json) and [independent receipt](experiments/exp_counterfactual_selection_actual_independent_2026_11_30.results.json) retain all source calls, rows, clocks and diagnostics.

| Observation | Actual selected ID | Actual belief result | Complete problem-row effect | Node tick count / problems processed |
|---|---:|---|---|---|
| First direct tick | A = 1 | Successful query, `[]` | None | 1 / 0 |
| Second direct tick | A = 1 | Successful query, `[]` | None | 2 / 0 |
| One explicit `touch(A)`, then third direct tick | B = 2 | Successful query, `[]` | Touch alone changes A's `last_touched_at`; third tick changes nothing | 3 / 0 |

Candidate-accepted and promotion counters remain zero. The state reports an interval of 300 seconds, but these are direct manual ticks: no background loop, interval wait or host scheduling behavior is measured.

## Actual producers, owners and data

The fixture constructs real SelfNarrative and ProblemMemory over the same canonical conversations Reader/Writer, and real CounterfactualNode, TimeFetch and RefinementEngine over the appropriate shared owners. The beliefs writer retains the real boot-like `TaggingBeliefWriter` wrapper; its canonical inner handle is separately retained for cleanup inspection. Gate is explicitly `None` and remains unexecuted on this empty-candidate branch. The complete ownership checks and exact runtime-source hashes are in each raw receipt and the [independent review](experiments/exp_counterfactual_selection_actual_review_2026_11_30.results.json).

A has title `nexg51alphaz` and description `nexg51emptyaz`; B has title `nexg51betaz` and description `nexg51emptybz`. Both original deterministic tag-generation calls return successfully, and their exact lists match persisted tags. Neither tag-generation fallback diagnostic appears on captured stderr. Both original SelfNarrative hooks persist actual rows with trigger `problem_opened`, source IDs 1 and 2, and the respective complete sentence `Beginning to track open problem: '<title>'`. Assertions outside the source catches verify those rows; a successful-looking caller return alone is not the oracle.

All real producer clocks are retained. Each run independently establishes:

`A.created_at = A.initial_last_touched_at < B.created_at = B.last_touched_at < A.after_touch_last_touched_at`.

The original selection query filters `state='open'` and orders `last_touched_at ASC LIMIT 1`, with no secondary tie-breaker. Strict actual ordering makes this fixture discriminating; no timestamp is patched or rewritten to force it. Full before/after rows establish that title, description, tags, state, plan, observations, created time and B's entire row remain unchanged after the explicit touch. Narrative rows also remain unchanged through all three ticks and the touch.

Each tick makes exactly two actual Reader calls: selected-problem query and TimeFetch's source-generated belief query. Both problem-specific keyword lists are nonempty. Separate eligibility queries, successful actual Reader exception fields and the complete closed beliefs store corroborate that the matching pool is genuinely empty. The canonical 76 seeded beliefs remain unchanged. TimeFetch's caught-error `[]` path cannot count as this healthy-empty result.

The underlying touch `Writer.write` returns **2**, because that API returns `cursor.lastrowid`; this is **not a two-row mutation count**. `ProblemMemory.touch` returns `None`. The complete row comparison, rather than the writer's return value, proves the one-field effect.

## Execution scope and observed calls

The instrument pins **38 named source files** before execution and records **36 imported runtime Python files**. Those lists overlap in 30 files, yielding **44 distinct files**. Six imported files are additional to the named preflight list: `stage_gate/{__init__,holding_zone,resolver,transformer}.py` and `stage_world/{__init__,frozen_at_made}.py`. Independent review checks all six against exact #505 Git blobs and the complete inventories. Gate imports define classes without constructing those components. The world initializer is empty; `frozen_at_made` supplies helpers used by canonical schema initialization. Do not describe the imported files as a subset of the 38 named pins.

Scoped Python profiling observes 38 named original methods from after imports through initialization, measured actions and cleanup, on the main thread and newly created Python threads. The receipt retains the method-qualified call records and phase ownership.

| Observed method group | Count and interpretation |
|---|---|
| Canonical Writer construction, workers and close | 12 of each: six initialization owners and six shared state owners; all drain and close |
| `Writer.write` / `write_many` / `submit` | 373 / 2 / 375; 368 ordinary writes belong to initialization, with five producer writes afterward |
| Five producer writes | Two problem inserts, two narrative inserts, one touch |
| Profiled `Reader.read` | 381 total: 363 full-store observer reads, 12 other observer reads, six actual tick-owned reads |
| ProblemMemory | Two `open`, one `touch`; no observe, plan update, close, decay or tick |
| SelfNarrative and tag generation | Two narrative writes, two original tag-generation calls; no narrative tick |
| CounterfactualNode | Three ticks, three processing calls, three state calls and three constraint constructions |
| TimeFetch | Three actual beliefs fetches; five keyword extractions include two explicit observers; no full `run` or problem-memory fetch |
| Downstream candidate path | Zero refinement run/score, Gate check, candidate insertion, promotion, belief-wrapper write or node loop start |
| Error instrumentation | Zero named error-record/sink calls in the profiled interval; captured error state and stderr are separately checked |

Closed-store audit reads occur after profiling is restored and are separate from the 381 count. Python profiling and the socket guards have the stated scope; they are not universal native I/O monitoring. A profiler return event alone does not prove a successful operation. External assertions check actual canonical I/O exceptions, exact results, persistence, expected sequence and error/stderr state.

No HTTP/model request, native GUI, Fountain execution, stage builder or background faculty loop occurs. Canonical Writer workers remain real. No refinement, Gate, candidate or promotion outcome is inferred from an uncalled object.

## Failed first author attempt and accepted executions

The first author process, 14:48:05–14:48:06 UTC, exited 1 with `AttributeError: 'TaggingBeliefWriter' object has no attribute '_thread'`. Instrument cleanup tried to inspect a private worker field on the wrapper instead of the retained canonical inner handle. This is an instrument defect, not a production failure. No final result was emitted, and it is excluded from the three accepted observations and the three-run comparison.

The [failed-attempt receipt](experiments/exp_counterfactual_selection_actual_failed_attempt_2026_11_30.json) preserves the command, traceback and failed source identity. The author manifest separately inventories retained private partial stores; their bytes are not embedded in that execution receipt. The [separate integrity receipt](experiments/exp_counterfactual_selection_actual_author_integrity_2026_11_30.json) records the unchanged runtime and named external paths for both author attempts. The [historical source archive](experiments/exp_counterfactual_selection_actual_failed_source_2026_11_30.json) retains its exact original source, SHA-256 `95f3ffec09f8915b66d83fe1723f9fc865f064c44baec7fcacc40a4a2b741e94`. The corrected instrument retains canonical handles and attempts cleanup independently for every handle. Runtime and named external inventories remain unchanged in both attempts.

The accepted author run completed 14:50:00.961182–14:50:02.147965 UTC, exit 0 with empty external stderr. Root reproduced the frozen instrument at 14:53:22.448578–14:53:23.583024 UTC, exit 0; the independent reviewer separately reproduced it in a third exact runtime worktree. Their execution receipts are preserved beside the raw results. No production method was changed to make these runs pass.

## Complete comparison and containment

The [historical full validator](experiments/exp_counterfactual_selection_actual_historical_review_2026_11_30.py) and [independent audit receipt](experiments/exp_counterfactual_selection_actual_review_2026_11_30.results.json) distinguish the declared semantic projection from complete raw comparison.

| Compared with author | Differing raw leaves | After literal runtime-prefix remapping | Stable differences after validated treatment |
|---|---:|---:|---:|
| Independent run | 567 | 514 | 0 |
| Root run | 567 | 514 | 0 |

Both complete raw-diff files are retained. Before cross-run replacement, the review checks every problem/narrative/touch timestamp role and alias in persisted rows, producer arguments, SQL parameters, selected projections and duplicate case evidence. It establishes the strict ordering above in each run. It does **not** remove all `last_touched_at` values without validation: those clocks implement the observed mechanism.

The review separately validates every unchanged seed store and the 76 belief-creation times, 20 blacklist-added times and one SQLite installation time in each complete store image. It validates six finite nonnegative close durations and both recomputed worktree inventory digests. Before replacing the two timestamp-bearing beliefs/conversations database hashes, it hashes all six actual closed databases, reads every table through the pinned canonical `Reader.connection`, confirms each reported final table and verifies unchanged main-database bytes. Database sizes and the four other hashes remain exact. No selection ID, SQL, tag order, row order, return value, counter, error value or other stable field is normalized.

**Full normalized receipt SHA-256:** `b15350ffbf9e5214a6992ca265eed3bdec054cda871cdc9febdee95186c469ef`.

**Declared semantic projection SHA-256:** `875f431bc0ce7c63e25c0e404850a5e61999a14adbe2a3a1d1e5b150826578e7`.

All 1,101 runtime entries, including ignored paths, and 15 named external paths remain unchanged in each accepted run. Original method/profile/environment/time/error bindings restore, all workers drain, and no new Python thread remains. Empty error-ring/disk/stderr observations and zero guarded network attempts are retained with their instrumentation scope.

Three actual [destination refusals](experiments/exp_counterfactual_selection_actual_output_guards_2026_11_30.results.json) pass: output under the runtime, an existing sentinel, and a dangling symlink. Each exits 3 before helper access or setup while preserving runtime and target bytes. These refusal controls are distinct from actual Counterfactual observations.

## Reproduction and artifact identity

The portable entry point is [the frozen driver](experiments/exp_counterfactual_selection_actual_2026_11_30.py). Supply a clean exact-505 checkout, an absent temporary work directory and absent output path, and the unchanged canonical containment helper. The driver rejects unsafe/existing destinations before setup.

```sh
PYTHONDONTWRITEBYTECODE=1 python research/experiments/exp_counterfactual_selection_actual_2026_11_30.py \
  --code /absolute/path/to/clean-exact-505 \
  --workdir /absolute/path/to/new-temporary-run \
  --output /absolute/path/to/new-result.json \
  --containment-helper /absolute/path/to/research/experiments/exp_chat_recent_query_failure_2026_11_30.py
```

The frozen driver SHA-256 is `eb31455e5a0f2af3a6807e521f1792f55fe930310a2a2371ece28a80e5cf3946`; the helper remains `1716370ab08fb91e899c34b5ae10dbe9875a7f6fd436017be92a56603954e1b7`. The historical audit programs retain original runtime, evidence and closed-store paths. They document the performed audit and are not portable CLIs. The [independent manifest](experiments/exp_counterfactual_selection_actual_independent_manifest_2026_11_30.json) and [author manifest](experiments/exp_counterfactual_selection_actual_author_manifest_2026_11_30.json) preserve artifact identities and private original locations.

| Artifact | SHA-256 |
|---|---|
| Author complete raw receipt | `b568a72bc201f075259189c6a1433fbace276addfc4c743dc00bf0ca5bb64c0a` |
| Root complete raw receipt | `057c6192f5eb7417b1f73e03eb7a4df24b195d19ada60f16eb0366bf735c036e` |
| Independent complete raw receipt | `459f0e2328c1c2d7b87a1d1229a35a02ce245da5d28907ed6267924c5ee2fd80` |
| Independent full review | `7669d5dec58fbe202f1be0242063680608eca3bfa179d83f33b24e502b2544ce` |
| Historical full validator | `8f0ee43f916df732bbbcdb7d632b393f0ea23a5bcd760f9834457290cd6f90da` |
| Destination-refusal receipt | `d74d48c1b2d88cc3f3952693b42046caccfbc265c207026db1cc5dcb944b7051` |
| Author/independent raw diff | `95d46270653cc3bef692f6f9d61648076bff8c26eafeba1e7aec0e5e72bb858e` |
| Author/root raw diff | `272ade7aa802e2eb04a46bcf77175888c01f0cd79c009f7f8c438bb5b614c81c` |

## Earlier CI, interpretation and continuation

Root and an independent reviewer read the completed earlier-head CI log for `f1352fafa2e020774cf1cf8943d7c71b7afd46ea`: [run 46442776471](https://github.com/kron777/Nex_v5.0/actions/runs/46442776471), job `141931985116`, actual merge `ea1d7cc4f7c506ab1fda6866aee1b662b98f125a` into documentation base `a5648e35ba71a949259a50a898845f66ec834431`. Result: **3,079 passed, 7 skipped, 5 xfailed, 86 subtests**, 257.52 seconds, zero intentional deselections. Sandbox, baseline and map checks pass; the map retains 30 nodes / 0 unverified / 12 dark / 2 blocked and existing doctrine/P13 warnings. The runner's Node20 deprecation warning is retained. See the [complete earlier-head receipt](receipts/phase0_f1352faf_ci_2026_11_30.json). Earlier-head CI, standalone actual execution and publication CI are distinct; ordinary CI does not collect these research CLI modes.

This result refines existing G-51. Other writers can update touched time; TimeFetch's full multi-source path is different from the node's belief-only call. No behavior after nonempty candidates, nonbuildable results or Gate decisions is established. The historical specification has both a locked-design header and an amended-draft footer awaiting review; approval status remains unresolved. Preserve both statements. Source differences do not select a fairness policy, demote governing material or authorize a remedy. The [separate protocol review follow-through](receipts/counterfactual-selection-next-protocol.scope-review-followthrough.json) records those qualifications without changing the earlier receipts.

Continue with a distinct unfinished producer/consumer question after saving this completed study. The [next assigned protocol](NEX_PROBLEM_NARRATIVE_CHAT_NEXT_PROTOCOL_2026-11-30.md), with five source/history/ownership/scope receipts under research/receipts, is original ProblemMemory production into both ProblemMemory and SelfNarrative chat consumers. Its source and duplication review is complete and actual implementation is in progress; its predicted 1/0/1 complete narrative-sentence pattern is not yet a result. Earlier positive transport and literal-filter studies must be retained; any new experiment must add the shared actual producer and parallel-consumer distinction, rather than repeat those results. The concurrently published G-59 extracted state/cooldown addendum is preserved; its author now owns the distinct G-80 pending-overwrite audit. NEX remains incomplete; Phase 0 / Gate 0, frozen S-01–S-25/M1.8, production, schemas, prompts, flags, deployment and merge state are unchanged.
