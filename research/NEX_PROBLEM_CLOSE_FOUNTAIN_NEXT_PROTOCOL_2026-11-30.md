# Next actual protocol: a closed problem at the Fountain and normal-matcher boundary

**Prepared 30 November 2026. Status: source-reviewed proposal; no fixture execution or result is claimed.**

This is a bounded follow-through to G-59's extracted state/cooldown evidence and the unfinished faculty producer/consumer map, E-04. It asks whether one problem selected by the actual Fountain prompt builder remains selected and described as “still open” after its original `ProblemMemory.close()` transition, while the same object's normal `find_matching()` path excludes it. A final original `resume()` read tests whether inspecting that row changes this observed boundary.

The runtime source is exact #505 `997d8dac1a2272ba2a8219f2a966a1bda84abba8`, tree `f5b12c89608784b851fdaff9294eb542c06cf972`. The proposal is prepared against #506 documentation head `ddf46769502f3b2cb8a425cd3ae8caacd7a64802`; root must recheck current ownership before assigning execution. It reserves no section number. The active G-80 pending-context investigation and the separate ProblemMemory/SelfNarrative chat study remain separate work.

## Why this is a distinct question

The existing `tests/test_problem_memory.py` already checks `close()` followed by `resume()['state'] == 'closed'`, closed-row exclusion from `list_open()`, matching and formatting. `tests/test_budgie_break.py::TestProblemOverride::test_open_problem_appears_in_prompt` already constructs an actual Fountain generator and canonical ProblemMemory, opens three anchored questions and observes an open-problem prompt. That test supplies no WorldBridge owner and constructs its unused VoiceClient with `__new__`.

The extracted G-59 model separately covers six synthetic state/text controls, exact selection/render/writeback excerpts, a synthetic classifier/clock/row adapter and two cooldowns. Its original two full receipts and root's later unchanged replay are byte-identical; this proposal does not replace or reinterpret them.

The new evidence would join an original real producer transition to two real consumers on the same persisted row, including the actual outer WorldBridge empty-result predicate and real anchor classifier. It would add full prompt assembly and canonical persistence to the selected closed-state case. It would not complete the extracted open/stuck/closed × duplicate/novel matrix or execute the original generator writeback.

## Exact source boundary

| Source | Relevant behavior |
|---|---|
| `ProblemMemory.open`, `close`, `resume` | Original inserts/tag generation/open narrative; original closure and closed narrative; then a full-record read with parsed observations, with no reopening update. |
| `ProblemMemory.select_for_injection` | Recent rows in any state; actual non-template/anchor classifier; observation-tag cooldown; minimum eligible pool of three; projected result contains id/title/description only. Its SQL has no `ORDER BY`; ties must not be assigned an invented id-order rule. |
| `ProblemMemory.find_matching` / `list_open` | Actual `state='open'` SQL and at least two content-word overlaps; the original query and token results are retained. |
| `FountainGenerator._build_prompt` | Original reset of pending selection; actual context retrieval and WorldBridge call; actual global-floor predicate, selector call and “still open” wording. The original method returns the entire prompt and retrieval manifest. |
| `WorldBridgeSelector.select_and_log` | Actual canonical empty sense queries must return successfully, and the original logger must persist a `no_active_streams` row. `[]` is distinct from a caught failure's `None`. |
| Stage `SelfNarrative.write_narrative` | Three original open hooks and one original close hook share the same canonical conversations owners. These are retained producer side effects, not separate prompt-consumer claims. |
| `run.py` / `build_fountain` | Source-only shared-owner wiring. Their builders and background loops are not invoked by the proposed experiment. |

The full source hashes, relevant method/range inventory, preceding coverage and ownership search are saved beside this protocol. Named source pins are not claimed to exhaust transitive imports; execution must pin every actually imported runtime Python file separately.

## Real owners and preparation

Use a new clean worktree at the exact runtime head and a new exclusive private work directory/output path. Original `substrate.init_db.init_all()` initializes six temporary canonical stores under `NEX5_DATA_DIR`; its real Writer workers must finish and close. Open one shared canonical Reader and Writer for each store for the direct experiment, with the original boot-like `TaggingBeliefWriter` wrapping the beliefs Writer. Retain the original inner Writer handles for lifecycle checks.

Construct original Stage SelfNarrative and ProblemMemory on the same conversations Reader/Writer. Construct original WorldBridgeSelector with the shared sense Reader, actual temporary paths and shared beliefs Writer. Construct a real VoiceClient with a request callback that records and rejects an unexpected invocation; no model response is needed for prompt assembly. Construct the original FountainGenerator with all relevant shared sense/dynamic/beliefs/conversations owners, that same ProblemMemory and WorldBridgeSelector. Optional crystallizer, condenser, mode state, drives, Gate, erosion, competing drives and metacognition remain absent because they are unnecessary for this direct prompt boundary. This is not a claim to reproduce the complete boot graph.

For the prompt's existing dynamic-context arguments, construct the original Bonsai tree, call original `init_tree()`, and construct the original Stage-2 Membrane and DynamicState with shared canonical mappings. DynamicState's required crystallizer and drive-detector fields are explicitly `None` in this status-only graph; its original `status()` does not read them. Do not call `build_dynamic`, attend, start a faculty loop or substitute a status dictionary. Before each prompt build, obtain one actual `DynamicState.status()` return and canonical belief-count/tier queries matching the source caller's query text. Record these argument-producing observations separately from the builder's own calls. Their clocks and the initialized tree's timestamps remain real. No SelfModel is required.

Record full logical stores and schema immediately after initialization, after owner construction and after problem production. Canonical initialization's actual seeded beliefs are retained; neither a fake empty belief graph nor a fabricated count is supplied. Constructor schema effects are expected on these new stores: Fountain creates/reaps diagnostic tables and, under the default flag setting, drops/recreates its retrieval log. Do not claim constructor purity or pre/post whole-store equality.

Clear inherited `NEX5_*` and `NEX_*` experiment flags only within the fixture process before imports, set the temporary data root and explicitly enable the original `NEX5_SCHEMA_TRIPWIRE=1` diagnostic for caught schema errors. The tripwire is a declared fixture observation setting: its original connection factory logs and re-raises the same exceptions; it does not supply rows or change SQL. Record the complete removed/set key names without exposing unrelated credentials. Other behavior uses source defaults: wide modes and optional quality-synthesis/background-narrative loops are off; global workspace remains at its source default. Restore the prior environment exactly afterward. Do not patch physical clocks, `random`, SQLite random ordering, eligibility results, canonical SQL, selector outputs or prompt text.

## One cohort and exactly three observation stages

Use original `ProblemMemory.open()` exactly three times, with these authored fixture questions:

| Title | Description |
|---|---|
| Quartz orbit 17 | Why does quartz orbit 17 recur? |
| Cobalt river 29 | Why does cobalt river 29 drift? |
| Velvet signal 43 | Why does velvet signal 43 repeat? |

Digits supply a real anchor; titles do not match the source template patterns. Each title contains two distinctive content words after the original tokenizer's filtering. Observe original classifier/anchor returns inside the three selectors rather than replacing them. Observe original tag-generation returns, verify their stored JSON values and reject the caught tag fallback outside its source catch. Three actual open narrative rows must exist with the source's text, trigger and returned problem ids.

All observations are initially the source-created empty list. No historical tag timestamps, alternate states or ordering are manually written. The three recently created candidates therefore exercise the source's never-injected tie; the first actual selection establishes the measured winner **P**. Record the actual canonical query order and source result at every stage. Do not hardcode P's id or claim SQL guarantees that order across environments.

| Stage | Action before the observations | Observations |
|---|---|---|
| 1 — open cohort | Complete the three original opens. | One original full Fountain prompt build. Capture its pending winner P by value. Then call the same PM's original `find_matching(P.title)` and retain its complete result. |
| 2 — original closure | Call original `PM.close(P.id)` exactly once. Retain its real persisted row delta and fourth narrative hook. | One original full prompt build, then original `find_matching(P.title)`. |
| 3 — original resume read | Call original `PM.resume(P.id)` exactly once and retain its full parsed return. | One original full prompt build, then original `find_matching(P.title)`. |

Before/after snapshots use labelled canonical observers, not additional PM selectors or resume calls. The complete problem rows and narrative rows must be retained, along with full schema/table images. Take P from the actual first returned result; if no eligible winner is selected, preserve the failed/precondition evidence and investigate the real cause instead of supplying a candidate or widening the experiment.

Source predicts P/P/P for these three prompt builds and matcher presence 1/0/0. These are predictions, not results. The original query order, returned projection and actual classifier results must explain any realized winner. If ordering or another source condition falsifies same-winner selection, report it rather than force the predicted sequence.

## Outside-catch oracles

Record pass-through original calls and deep copies of arguments, return values and failures. The observer must not throw an assertion into a broad source catch and then mistake fallback for a healthy result. Evaluate success conditions after the original call returns, outside all source catches.

For each prompt build, retain both successful original WorldBridge sense queries and their exact empty results, the original `select_and_log(mark_injected=True)` return `[]`, and the actually persisted log row: empty selections, zero count, no streams, `injected=0`, `notes='no_active_streams'`, original timestamp and null fountain-event id. Source emits `injected=0` on this branch even though the caller requests `mark_injected=True`. A `None` result or missing log write is not a healthy-empty control.

Retain the PM selector's actual SQL, cutoff argument, ordered raw results, actual classifier decisions and projected return. Verify all three eligible rows remain within the real lookback, with no injection-tagged observations and with the minimum pool still satisfied after closure. The selector projection's omission of state must be established from the actual return, while the complete persisted selected row supplies its actual state.

Retain each entire returned prompt string and retrieval manifest. Independently reconstruct only the narrow expected problem block from the captured selected title/description and exact source wording; verify that complete block appears exactly once in the actual returned prompt. Match the preamble, title, description and final one-step sentence together. Title presence alone is insufficient because another context block can carry the same title. Do not normalize or replace the complete prompt or claim the remaining context is equal across stages. Preserve the original formatter's 400-character description operation, even though these descriptions are shorter.

Retain each original normal matcher's query/result, the original tokenizer results for the chosen query and candidate text, and its complete return. A healthy absent match must be supported by successful original `state='open'` retrieval and the complete closed row still present in the canonical store. Do not infer global forgetting or universal unreachability from this one consumer.

For `close`, verify the exact source update parameters and actual row delta: only state, resolved_at and last_touched_at change in P; the latter two share the same original close timestamp. Other problem rows, their tags and observations remain unchanged. Verify four actual narrative rows and successful original write returns, despite both hook layers having catches. For `resume`, compare the complete returned dictionary with the stored row projected onto its exact nine selected columns (`id`, `title`, `description`, `state`, `created_at`, `last_touched_at`, `plan`, `observations`, `resolved_at`), parsing the observations JSON as the original method does. Its return does not include stored tags; retain the complete raw row and unchanged tags separately. Verify this read adds no problem/narrative writes or state transition. Writer return values are method returns, not affected-row counts; use actual before/after rows for mutation claims.

## Prompt-only scope, clocks and legitimate surrounding effects

This is **three direct prompt builds, not three Fountain fires**. Original `_build_prompt()` resets and reselects pending each time. Original `generate()` / `_generate()` never run, so `_last_problem_injection_ts` remains its constructor value `0.0`, `_total_fires` stays zero and no full generator observation writeback occurs. Preserve these values before/after each stage, plus `_last_fire_ts`, pending selection and any context caches/manifests. The current real clock satisfies the first-use global floor; this protocol does not measure before/at 2,400 seconds, an eight-hour elapsed boundary, repeated live retry behavior or a cooldown bypass. The source reanimation branch also requires positive total fires; it is not executed here, and sharing the retrieval function does not constitute a G-80 observation.

Keep original open/close/narrative/select/log/snapshot clocks raw. Verify actual temporal relationships and aliasing, including open creation/touch equality, closure's same timestamp in resolved/touched fields and subsequent resume identity. Do not inject sleeps to manufacture age, backdate rows, substitute `time.time()` or demand byte identity for real-time receipts.

Full prompt construction has additional original effects. Each build calls `recursive_self.format_for_prompt()` and `recursive_self.perturbation()`, each reaching original `self_binding.bind()` with the shared dynamic Writer. Source predicts six bind units, each updating self_state and appending self_state_history. Retain every result/write, timestamp and actual row; do not suppress these effects. Its attention reader uses `state!='closed' ORDER BY id DESC LIMIT 1`, so it can change after closing P only if P was that query's chosen row. Observe whichever occurs.

Original belief retrieval may randomly select seeds/spectrum/drift examples, consume residue and bump activation. Actual context selections, token order, SQL results, side effects, complete manifests and full prompts may therefore differ across stages or independent executions. The independently tested narrow block can remain equal without making the whole prompt invariant. Stage SelfNarrative's four producer rows are distinct from Fountain's optional Stage-TOM narrative component, which stays disabled under this fixture configuration.

The original builder always calls `errors.record(..., level='DEBUG')` for its context. Retain that real channel and its original disk filtering; an empty ring or zero `errors.record` calls would be the wrong oracle. Collect logging, stderr, central records and isolated disk state. Reject central producer/selector/WorldBridge errors outside their catches. Ancillary context reads have separate broad fallbacks; for example, the fresh canonical initializer does not declare identity_log, while the builder queries it through direct canonical `connect`. The enabled original schema tripwire can therefore log an ERROR even when prompt assembly completes through the source catch. Retain and attribute these diagnostics and any other observed ancillary exceptions, distinguishing them from healthy-empty central queries. Do not manufacture extra schema to silence a source fallback or claim every SQL operation was healthy.

## Containment, audit and cleanup

The implementation must reuse the inspected exclusive-output/workdir and clean-worktree guards with exact helper pins, not rely on a projection-only receipt. Snapshot all runtime entries including ignored files and all identified external paths before imports and after cleanup. Audit imports/constructors and the actual runtime-loaded source inventory, including modules that the named preflight list did not anticipate.

`_retrieve_context_beliefs()` writes `/tmp/nex5_retrieval_history.log` through `open`. Redirect only that exact known destination to a new private file through a declared pass-through I/O binding, retain its full bytes and restore the original binding. Audit all other named file destinations, including source-derived `/tmp/nex5*` paths, and require original outside paths unchanged. Run from the private work directory with bytecode disabled. Preserve real error-channel record and disk functions, redirect only their destinations, and separately profile actual invocations; binding preservation alone is not proof a function executed.

Observe canonical Reader and Writer calls, labelled by producer, consumer and observer phase. Also account for direct canonical `connect` paths used by identity/recursive-self context; Reader API logs alone are not universal SQL tracing. Use a declared pass-through connection/exception observer if needed, retaining the real connection and source SQL. A connection trace is evidence of a statement attempt, not by itself proof of successful fetch or persistence. Keep observer checks outside source catches and report any unobserved scope precisely.

Use zero-attempt network and model-entry guards. No external HTTP/provider, embedding model, Flask, GUI, complete stage builder, full Fountain generation or background faculty loop is needed. Retain original canonical Writer workers and drain/close every owned Writer even if an observer fails. Verify no experiment-started thread remains, queues drain, environment/profilers/call bindings/path redirects restore exactly and the runtime checkout stays clean. Reopen every closed canonical store via the original Reader connection; compare complete logical tables and confirm readback leaves main DB bytes unchanged. Retain any WAL/SHM artifacts and describe their lifecycle rather than discarding evidence.

## Counts, independent review and reporting

Expected central calls for the single proposed run are three PM opens, three tag-generation calls for those opens, one PM close, one explicit PM resume, four Stage SelfNarrative writes, three full prompt builds, three builder-owned selectors, three WorldBridge selections and three normal matcher calls. Record actual totals and all extra observer calls separately. No PM observe/touch/update_plan, no attend, no full generator fire/writeback, no model request and no stage-loop start is authorized by this question. Count six self-binding units only if actually observed.

Preserve the complete author result, per-stage raw calls/SQL/returns, full prompts, all store snapshots, physical clocks, logs, output, failed attempts and containment receipts. Freeze the implementation with an exact hash and command before root and independent reproductions. Each reproduction gets its own clean exact runtime and exclusive paths. Do not add experimental variants for optional testing. Preflight refusal checks may use existing-output, inside-runtime and dirty-runtime controls without executing another observation sequence.

A small stable projection may aid comparison but must not replace full raw review. Validate timestamp relationships and all real random selection/side-effect identities before any narrowly justified comparison normalization. Retain source-defined row/set order, all genuine differences and any qualified ancillary fallback. Never force matching receipts by discarding unexplained fields.

The report must separate actual bounded results from predictions, historical source comments and unmeasured behavior. G-59's stuck-state lifecycle remains unresolved; this closed-state observation does not define it. No fairness rule, approved lifecycle/wording requirement, defect classification, chosen repair, model uptake, current host frequency, production change, merge, deployment or Gate 0 advancement follows. The original G-63 duplicate rationale remains resolved, and the unexecuted full cooldown/writeback question remains open.
