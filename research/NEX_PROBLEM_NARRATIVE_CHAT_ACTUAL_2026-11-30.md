# One original problem producer, two actual chat-context consumers

**Evidence date:** 30 November 2026. **Navigation:** INDEX §199 / manual Supplement 122. **Status:** author, root and independent actual executions and complete independent review passed. **Runtime:** exact #505 `997d8dac1a2272ba2a8219f2a966a1bda84abba8`, tree `f5b12c89608784b851fdaff9294eb542c06cf972`, Python 3.12.14. Documentation was prepared on the preserved #506 successor `ddf46769502f3b2cb8a425cd3ae8caacd7a64802`.

The [saved protocol](NEX_PROBLEM_NARRATIVE_CHAT_NEXT_PROTOCOL_2026-11-30.md) identifies the prior evidence and the new integration question. Its original reviewed Markdown is preserved in a separate archive; replacing three Markdown hard-breaks with paragraph separators for publication changed no substantive instruction or prediction. Earlier reports and frozen artifacts remain unchanged.

## Result and its meaning

One original `ProblemMemory.open()` creates a real open-problem row and its original persisted `problem_opened` SelfNarrative hook. Three actual Flask requests, using the same app, owners and stored rows, ask for the exact title, add a natural prefix, then restore the exact title. The original ProblemMemory matcher selects the same problem in all three. Its separately formatted problem block appears once in every actual VoiceClient user-role message.

The original SelfNarrative query returns the stored narrative for the exact title, no row for the prefixed request, then the same row for the restored title. The complete stored sentence appears **1 / 0 / 1** times in the actual user-role payloads and zero times in all system-role messages. Both measured source rows remain unchanged. These results reproduce in the author, root and independent runs; complete receipts preserve the actual source calls, SQL, payloads, traces, stores and cleanup.

| Request | Actual prompt | Original PM selected ID | Actual narrative rows | Complete narrative sentence in user message | Separate PM block in user message |
|---|---|---:|---:|---:|---:|
| Exact title | `your attention continuity` | 1 | 1 | 1 | 1 |
| Prefixed request | `Tell me about your attention continuity` | 1 | 0 | 0 | 1 |
| Restored title | `your attention continuity` | 1 | 1 | 1 | 1 |

The measured sentence is `Beginning to track open problem: 'your attention continuity'`. Title presence alone would be an invalid oracle: the raw prompt and the separate problem block contain the title in every case. The result concerns two actual contributions from the same producer. It does not establish global problem loss, model uptake, conversational benefit or a new relevance requirement.

The prefix also changes ordinary belief retrieval and the whole model request. The first and third user messages contain 861 UTF-8 bytes; the middle contains 1,011. The same-condition complete model-request arrays match exactly across the three reproductions. That observed equality does not imply general whole-prompt invariance, and the middle request is different from the controls.

## Incremental evidence and actual source chain

This is not the first test of the narrative filter or positive route delivery. The source protocol and its history receipt credit #449, #450, #452, #493 and #497. Those earlier assertions cover reflective parallel formatters, positive actual narrative-to-model delivery, literal-topic controls, and ProblemMemory chat context from a different producer setup. Their tests are inspected prior evidence, not newly rerun results here. The incremental observation joins **one original ProblemMemory producer and its real hook to both original consumers in the same actual requests**, preserving the parallel problem context.

Boot source constructs Stage-SelfNarrative with the shared conversations Reader/Writer, passes it into ProblemMemory, and attaches both to AppState. The alternate `create_default_state` convenience path omits that narrative relationship; the fixture explicitly reproduces the relevant shared ownership rather than relying on that default. It is not full boot execution.

The one original open uses title `your attention continuity` and description `Track attention continuity across successive exchanges.` Its original deterministic tag-generation result succeeds and matches persisted tags. The actual narrative row has trigger `problem_opened` and source ID equal to the returned problem ID. Complete canonical readback verifies both effects outside the production catches. No row or narrative text is directly seeded to manufacture this contribution.

The PM matcher uses cleaned title/description words and requires at least two shared tokens. All three actual requests match the same row. The route separately passes the stripped prompt's first 100 characters as `current_topic` to SelfNarrative. The original narrative SQL uses `LOWER(content) LIKE LOWER(?)`, descending creation time and limit 5. The observed parameters are `('%your attention continuity%', 5)`, `('%Tell me about your attention continuity%', 5)`, then the first pair again. Each canonical query succeeds; the middle empty result is not an exception swallowed into empty text.

The route appends nonempty narrative text separately to `belief_text`; original VoiceClient construction places the resulting prompt in the model payload's user message. All chosen strings are shorter than the prefix cap and contain no SQL wildcard characters. This observation therefore does not characterize wildcard escaping, truncation, all paraphrases, the five-row cap or prevalence in natural conversations.

## Fixture boundary and retained surrounding behavior

One temporary canonical substrate supplies the shared owners. The fixture retains real WorldModelState, BeliefRetriever, erosion, activation, promotion and Harmonizer; real Membrane/classifier/router/SelfModel/BehaviouralSelfModel; real FocalSet/WorkingMemory; actual ToolCaller/ToolRegistry; and the original Flask/AppState/VoiceClient graph. Dynamic and unrelated optional faculties, including VoiceEngine, are absent in the declared graph. No stage builder or background faculty loop runs.

Each request uses a fresh non-admin session on the same app and source rows, the ordinary Philosophical path and no `is_probe` or threshold bypass. All three actual classifications/routes are INSIDE. The model transport callback returns the neutral fixed text `Observation recorded.`; it contains neither title nor narrative sentence. Original `VoiceClient.speak` still constructs the real request. The three POSTs, three speak calls and three transport callbacks all complete, with no extra candidate or retry. This is model-request construction, not external provider acceptance or model reliance.

The isolated environment leaves optional memory, provenance retry, semantic retrieval, tag feedback, ablation/workspace and unrelated operator/faculty flags off or unset as recorded. Incoming environment state is restored. A fixed session-secret provider, isolated error sink, named log destinations and socket/embedding-entry guards are disclosed containment measures. They do not establish live host configuration or authentication behavior. Ordinary local Python, Flask, file I/O and canonical database operations are real activity.

No clock is patched, and seed beliefs are neither paused nor retimed. All original source clocks, AppState's default clock, raw age strings, cache values, IDs and timestamps remain in the receipts. The same-source-row condition applies to the measured problem and narrative, not to every database row in an active chat request.

| Actual surrounding activity | Exact observation |
|---|---|
| Ordinary INSIDE retrieval | Three calls, limit 5, returning 1 / 2 / 1 rows |
| FocalSet retrieval | Three calls, limit 10, returning 10 / 10 / 10 rows |
| Original belief usage increments | 11 / 12 / 11, totaling 34 writes through the real tagging Writer wrapper |
| Actual sessions/messages | Three sessions and six messages persisted through nine writes |
| Producer | One problem insert and one actual narrative insert |
| Canonical Writer APIs | 413 `write`, 2 `write_many`, 415 `submit`; 368 ordinary writes are initialization, 45 occur afterward |
| Writer lifecycle | 12 constructions, workers and closes: six initialization owners plus six shared fixture owners |
| Reader APIs | 626 `read` and 64 `read_one` entries: 605 full-store observer reads plus 85 API reads during the requests; these are not 690 independent consumer queries |
| Other actual consumers | Three SelfModel snapshots, three Harmonizer ticks, three BSM ticks, one BSM observation, three FocalSet updates and 12 WorkingMemory adds |
| Tools and error functions | Three actual tool selections, zero executions; zero named error-record/disk calls in the stated profile interval |

Both Reader APIs use the canonical connection helper, and the observers also read complete stores. Canonical connect/connection SQL internals are outside the pass-through API inventory; closed-store readback is separately recorded after profiling restores. Do not describe these observations as universal SQL or native I/O monitoring.

The driver has **60 named preflight pins**, **73 actually imported runtime Python sources**, and a union of **85** files (48 overlap). Every actual import is checked against its exact runtime Git blob. Named pins are not an exhaustive import list. The profile inventory targets 56 named original entry points, some with zero calls. Its scope is the main and subsequently started Python threads, from after imports through `AppState.close`. Zero named calls apply to that scope; the inherited error-helper preservation flag alone does not prove a call or universal error absence.

## Instrument failure and corrected oracle

The first executed author attempt failed after the exact-title request when an extra trace assertion compared `trace.metadata.prompt` with the complete user text. The pinned trace implementation deliberately projects text-bearing metadata into a dictionary containing SHA-256, UTF-8 byte length and `value_type='str'`. The recorded trace had that valid representation. Direct VoiceRequest/transport equality and the measured PM/narrative contribution assertions had already passed, but no complete accepted receipt existed. This is an instrument assertion failure, not a production trace failure, and contributes zero accepted observations.

The pre-run independent review missed that assertion error and records its correction. The first reviewed candidate was `c94d13b1fff3ee5944b7a1645d00b996e8e9dfb3ba8fecd0235f8744cae1f28e`. Two disclosed result-key/scope-wording changes produced executed source `a3e05c1a7ed11fdcd357138c2a5cefc086af80267b3cfcb7c99b0521cdca97e0`; they changed no observation logic. The original candidate is archived with its reconstruction provenance and verified original hash. Both exact diffs, failed source, execution, trace and integrity receipt are retained. The [reviewed-candidate-to-first-attempt diff](experiments/exp_problem_narrative_chat_actual_review_to_first_2026_11_30.diff.json) is archived as verbatim JSON text because its meaningful space-only context lines fail the repository whitespace check as added plain text; the decoded original hash remains unchanged.

The corrected frozen driver, SHA-256 `b06a6ad4640345690ddc85cbdbd92573da2b1d1e66d6e344c058ce66925fdc0c`, changes only that trace oracle to compare the independently computed hash, byte length and type of the full captured user message. It retains the direct payload equality and role-specific sentence checks. Author, root and independent executions use that same frozen driver and fresh workdirs, with the same three requests. No production code, trace behavior or result text is altered to pass the instrument.

The [author manifest](experiments/exp_problem_narrative_chat_actual_author_manifest_2026_11_30.json) inventories all revisions, accepted commands and private partial files. The [failed execution](experiments/exp_problem_narrative_chat_actual_failed_execution_2026_11_30.json), [failed source archive](experiments/exp_problem_narrative_chat_actual_failed_source_2026_11_30.json), [actual failed trace](experiments/exp_problem_narrative_chat_actual_failed_trace_2026_11_30.jsonl), [integrity receipt](experiments/exp_problem_narrative_chat_actual_failed_integrity_2026_11_30.json) and [oracle correction](experiments/exp_problem_narrative_chat_actual_oracle_correction_2026_11_30.diff) are separate artifacts. Inventory hashes of private partial stores are not embedded copies of those database bytes.

## Raw comparison and reproduction

The declared semantic projection agrees across the three accepted runs: `ccc48bd67463905e02bf3a94aaff9b5b0501c73e05b9a8282720f7f6f1998911`. That digest covers its named producer/consumer outcomes, central counts, ownership and restoration. It does not cover every raw cache, ordering or elapsed activation value.

Complete comparison retains every raw difference. Author versus independent has 4,480 recorded differences, or 3,688 after only literal runtime-root mapping; author versus root has 4,488 / 3,696; independent versus root has 4,481 / 3,689. Corresponding full model-request arrays and all six retrieval result arrays match exactly across the reproductions. FocalSet observer order, WorkingMemory item order and elapsed activation values, real cache ages and other raw telemetry differ. Those actual differences are preserved; complete raw or normalized-receipt equality is not claimed.

All 1,101 runtime entries, including ignored files, and 15 named external paths remain unchanged in the accepted runs. Original bindings, registry, environment, logger paths, guards and shared time function restore. Original `AppState.close` drains all six shared owners; the 12 initialization/fixture Writer lifecycles close and no new Python thread remains. The three independent destination refusals reject runtime-contained output, an existing sentinel and a dangling symlink before accessing a nonexistent helper, with runtime and targets unchanged. They are preflight controls, not additional chat observations.

The main portable entry is [the frozen driver](experiments/exp_problem_narrative_chat_actual_2026_11_30.py), using a clean exact-505 checkout and absent workdir/output paths. Its helper remains the unchanged `exp_chat_recent_query_failure_2026_11_30.py`, SHA-256 `1716370ab08fb91e899c34b5ae10dbe9875a7f6fd436017be92a56603954e1b7`.

```sh
PYTHONDONTWRITEBYTECODE=1 python research/experiments/exp_problem_narrative_chat_actual_2026_11_30.py \
  --code /absolute/path/to/clean-exact-505 \
  --workdir /absolute/path/to/new-temporary-run \
  --output /absolute/path/to/new-result.json \
  --containment-helper /absolute/path/to/research/experiments/exp_chat_recent_query_failure_2026_11_30.py
```

The [author raw receipt](experiments/exp_problem_narrative_chat_actual_2026_11_30.results.json), SHA-256 `73caceb69029f57203feac4ae9831b9c61fac8aa872f8f2cc52f3cc5007aebca`, and [root raw receipt](experiments/exp_problem_narrative_chat_actual_root_2026_11_30.results.json), SHA-256 `18d3e1f145f46dbc69f3f54d1cee8b8b73f5c87d786df6717db9d06d66578b60`, retain complete actual evidence. Independent raw SHA-256 is `75e46f0d3d9b35fcc77c915584dc950cc73b4c8b61efdf5061898d307a180eba`. The [complete independent receipt](experiments/problem_narrative_chat_actual_2026_11_30/independent.results.json), [full review](experiments/problem_narrative_chat_actual_2026_11_30/independent-full-review.json) and [artifact manifest](experiments/problem_narrative_chat_actual_2026_11_30/independent-artifact-manifest.json) are saved with the full raw and identity-mapped differences. The report records publication-parent CI separately below.

The bounded question concerns the same actual producer's two consumer paths. It supplies no new defect identifier, autobiographical completeness requirement, host frequency, general memory-loss claim, relevance policy or selected repair. Phase 0 / Gate 0 and frozen S-01–S-25/M1.8 remain unchanged. Continue into a distinct unfinished source/producer/consumer question while preserving current worker ownership and the complete prior evidence.


## Publication-parent CI and separate follow-through

Root and an independent reviewer read the completed parent log for ddf46769502f3b2cb8a425cd3ae8caacd7a64802: [run 46449347103](https://github.com/kron777/Nex_v5.0/actions/runs/46449347103), job 141955440570. The actual tested merge is 600fe5199e66f213b5c06dfb5e6a615e1f262ebe into documentation base a5648e35ba71a949259a50a898845f66ec834431. Result: 3,079 passed, 7 skipped, 5 xfailed, 86 subtests, 200.08 seconds, zero intentional deselections. Sandbox and baseline pass; map 30/0/12/2 passes with the existing missing-doctrine/P13 warnings. See [the parent receipt](receipts/phase0_ddf46769_ci_2026_11_30.json). These standalone research modes are not collected by ordinary repository CI, and this parent result does not establish a later head's CI.

The intervening G-51 head 6d47d318 run 46449164056 / job 141954623820 was cancelled during disposable-image build. Its full-baseline/sandbox step was skipped. The log states cancellation without identifying its cause; no test counts or passing result are assigned to that head. The [cancellation receipt](receipts/phase0_6d47d318_ci_2026_11_30.json) retains the actual tested checkout aed40f101770df7ec2733d0be4ec3380f1170597. Earlier 6b4975ff passed 3,079/7/5/86 in 256.56 seconds; [its separate receipt](receipts/phase0_6b4975ff_ci_2026_11_30.json) and [G-51 publication review](receipts/phase0_g51_publication_review_2026_11_30.json) are retained without changing historical artifacts.

The concurrent G-59 portable extracted-source probe now also has one independent root execution: six cases, exit zero, empty stderr, complete 34,321-byte output identical to both originals, SHA-256 db9c6a4933bb9a604fad642c8343ad98b238e3a68ed1567f93b712dbbaeb96a8. All four source slices occur exactly once in their pinned complete files. The [new raw replay](experiments/problem_injection_state_cooldown_2026_11_30/independent.results.json) and [execution receipt](experiments/problem_injection_state_cooldown_2026_11_30/independent.execution.json) are separate from this narrative study. This adds independent execution of the unchanged synthetic row/clock/classifier model; it does not become actual canonical storage or Fountain execution. The original report/archive remain byte-identical. G-80's separate source-consumer addendum is also preserved; no independent replay of that artifact is claimed here.


## Final independent audit follow-through

The complete [independent review](experiments/problem_narrative_chat_actual_2026_11_30/independent-full-review.json), SHA-256 5eefdec0f6ab0f0c3b3c8b92cc4b68213c4de710c92a1f48948e8d39b17db448, validates all three accepted runs, every difference category and the actual stored-data effects. The remaining raw differences are explicitly retained.

| Comparison | Complete raw differences | After runtime-root mapping only | After validated path and identity mapping | Full receipts equal? |
|---|---:|---:|---:|---|
| Author / independent | 4,480 | 3,688 | 2,179 | No |
| Author / root | 4,488 | 3,696 | 2,179 | No |
| Independent / root | 4,481 | 3,689 | 2,193 | No |

Identity mapping is bijective and checked against actual session, trace and event relationships. It does not suppress clock or cache values. The remaining categories cover original clocks and write parameters, actual narrative age arguments, behavioural-cache age, the source's thirteen-member set-derived SQL IN order, logical table order after identity mapping, FocalSet set iteration, WorkingMemory ordering/elapsed decay, complete diagnostic text and hashes, original trace/database hashes, actual close clocks/durations and verified runtime-inventory digests. Every retained difference is classified; none is unexplained. Full normalized receipt equality is deliberately not asserted.

A separate logical-store projection replaces only named timestamp columns in seven tables, maps validated session IDs by case and re-sorts logical table rows after mapping. All actual SQL return order and raw stores remain. Only that narrower projection agrees at SHA-256 986f1db7e8514c6e80e7578e659c413cf8ffb906a8d2448ac8cba48e622a60d1. This is distinct from the semantic contribution digest and from a complete receipt.

Independent canonical Reader audits make 121 SELECTs per run, one per recorded table listing/table read across all six databases, matching each actual final store and saved closed readback. All 18 data/sidecar files per run remain byte-unchanged by those audits. The review reconciles 82 pass-through original-method call records and 1,105 canonical Reader/Writer API records with the 56 named original entry points targeted by profiling. The 56 entries are method identities, not 56 total invocations. 605 full-store observer reads are separate from 85 request API reads, and the independent closed-store audit is later.

The exact-title and restored-title user messages are equal in these runs, SHA-256 fc4904d7f26c7fbe8b2db1ab67e6ee7068c27c8f3bb98dda4a7396a35d568620, with original age text `0m ago`. The prefixed user message has SHA-256 0e13e7be8c48d93292f8e7692f923164429890fad2534c64ab179d9b55d0bea8. These actual short-run equalities do not promise invariance after time or state changes.

The independent correction follow-through and integrity/diagnostic audit are saved alongside the review and pinned in its manifest. Audit programs retain their documented evidence/runtime/store dependencies; the main frozen experiment remains the portable reproduction entry. The separate G-59 [source and full-raw review](experiments/problem_injection_state_cooldown_2026_11_30/extracted-source-and-raw-review.json) independently verifies all four exact source slices, all six complete synthetic cases and the root replay's byte identity, without another probe execution. It does not upgrade the source model to actual NEX storage or a generator run.


## Next assigned bounded work


Next assigned actual protocol: research/NEX_PROBLEM_CLOSE_FOUNTAIN_NEXT_PROTOCOL_2026-11-30.md is frozen at SHA-256 8fd9b525b1ed71f39382b4ef00fc93fd94dc18489656e60669f3f2c3294aa132, with source, prior-coverage, ownership and independent-review receipts plus their manifest under research/receipts/problem-close-fountain-next-protocol/. Root has read and accepted its bounded scope. Actual implementation is assigned to formatter_followthrough, independent source/reproduction review to two_status_fixture, and reproduction/publication to root, reserved INDEX §200 / Supplement 123. Three original full prompt builds surround one original close and one resume of the first actually selected winner P; the same original normal matcher runs alongside. P/P/P and matcher1/0/0 remain predictions. Actual WorldBridge empty queries/logs, real classifier, narrative hooks, dynamic argument producers, original clocks/random context, self-binding writes and ancillary SQL fallbacks must remain visible. This is not a full fire, cooldown/writeback, stuck-state or G-80 upgrade. No actual result is claimed by the source protocol.
