# One closed problem at two actual consumer boundaries

**30 November 2026. INDEX §200 / manual Supplement 123. All three prescribed executions and independent full-raw audit passed with the observer-alias scope qualification below. Publication scope is additive research and documentation. Phase 0 / Gate 0 remain pending.**

## Result and its boundary

One originally open problem remained the selected problem in three direct calls to the original Fountain prompt builder, including after the original `ProblemMemory.close()` transition and a subsequent original `resume()` read. The complete source-generated problem block continued to describe that persisted closed row as “still open.” The same object's normal `find_matching()` consumer returned it before closure and excluded it afterward. `resume()` returned the closed state and made no store change.

Author, root and independent executions all observed the same bounded outcome on exact runtime #505, `997d8dac1a2272ba2a8219f2a966a1bda84abba8`, tree `f5b12c89608784b851fdaff9294eb542c06cf972`. Each run used fresh canonical stores, real Reader/Writer owners and workers, original tagging and narrative hooks, original clocks and random context selection. This is an actual storage-and-prompt observation. No full Fountain fire, provider request or model uptake occurred.

| Stage | Actual selected problem | Persisted selected state | Complete “still open” block in the returned prompt | Same normal matcher's selected IDs |
|---|---|---|---:|---|
| Open cohort | ID 1, Quartz orbit 17 | `open` | 1 | `[1]` |
| After original `close(1)` | ID 1, Quartz orbit 17 | `closed` | 1 | `[]` |
| After original `resume(1)` | ID 1, Quartz orbit 17 | `closed` | 1 | `[]` |

The first actual selector established the winner; the fixture did not supply its ID. All nine selectors across the three runs realized the same order and winner. The source query has no `ORDER BY`, so these executions do not establish an ID-order guarantee or a universal tie rule.

## Prior evidence and exact question

The [frozen source protocol](NEX_PROBLEM_CLOSE_FOUNTAIN_NEXT_PROTOCOL_2026-11-30.md), SHA-256 `8fd9b525b1ed71f39382b4ef00fc93fd94dc18489656e60669f3f2c3294aa132`, defines this experiment. Its source, coverage, ownership and independent protocol-review receipts are under [the protocol receipt directory](receipts/problem-close-fountain-next-protocol/).

Existing `tests/test_problem_memory.py` already covers close/resume state and normal open-only matching. `tests/test_budgie_break.py` already supplies an actual open-problem prompt control. The separate [G-59 extracted state/cooldown model](NEX_PROBLEM_INJECTION_STATE_COOLDOWN_EXTRACTED_2026-11-30.md) covers its synthetic state/text matrix and modeled cooldown transitions, with an unchanged independent replay. Those results remain separate.

This study joins one actual original close transition to the Fountain and normal matching consumers on the same canonical persisted row. It includes the original WorldBridge empty-selection predicate and the real problem classifier. It does not extend the synthetic model into a complete actual cooldown/writeback experiment, or define the still-unresolved stuck-state lifecycle.

## Construction and the three observations

Original `init_all()` created six canonical temporary databases with all 76 initial locked, unpaused Tier-1 beliefs retained. The experiment constructed one shared original Reader and Writer per store, the boot-like `TaggingBeliefWriter` over the beliefs Writer, original Stage SelfNarrative and ProblemMemory on the shared conversations owners, an original WorldBridgeSelector, a real VoiceClient with a rejecting request callback, and an original FountainGenerator with those shared owners. Original Bonsai initialization, Membrane and DynamicState supplied the actual arguments to each prompt call. DynamicState's unused crystallizer and drive-detector fields were explicitly absent in this status-only graph.

Optional Fountain services remained absent as declared in the protocol. Neither a complete stage builder nor the application's background graph ran. Environment overrides were limited to isolated data and the original schema tripwire, with inherited `NEX5_*`/`NEX_*` names cleared in the subprocess and restored afterward. No clock, random selection, SQLite row order, canonical query, eligibility result or prompt string was replaced.

Three original `open()` calls created:

| Title | Description |
|---|---|
| Quartz orbit 17 | Why does quartz orbit 17 recur? |
| Cobalt river 29 | Why does cobalt river 29 drift? |
| Velvet signal 43 | Why does velvet signal 43 repeat? |

All three actual tag-generation calls succeeded and their complete JSON returns matched stored tags. Each original opening produced its actual persisted `problem_opened` narrative. Creation and initial touch timestamps agreed within each row; observations began as the original empty list. The real classifier accepted all three anchored titles on every selection.

After the first full prompt and matcher call, one original `close()` changed only the selected problem's `state`, `resolved_at` and `last_touched_at`; the latter two used the same original closure timestamp. It also produced the fourth persisted narrative, with trigger `problem_closed` and the selected source ID. The other two problems, all tags and observations remained unchanged.

After the second prompt/matcher pair, one original `resume()` returned the exact nine-column source projection, parsing observations and retaining state `closed`. Tags are not part of that API return; the complete stored row and tags were checked separately. Before/after logical stores were equal and no write was observed for this control. Writer return values are retained as returns, without treating SQLite lastrowid as an affected-row count.

The final prompt/matcher pair repeated the measured consumer difference. Every builder-owned PM selection and every normal matcher query succeeded. The matcher used the original `state='open'` query and token processing; it had three candidate rows before closure and two afterward.

## The outer WorldBridge predicate was a healthy empty result

Every prompt build called the original `select_and_log(mark_injected=True)`. Its two actual sense queries succeeded with empty results, and the method returned `[]`. Each call persisted one real `world_bridge_log` row with empty selected events, selection count 0, empty streams, `injected=0`, `notes='no_active_streams'`, a real timestamp and a null fountain-event ID. The stored `injected=0` is the original empty-branch behavior despite the caller's `mark_injected=True` argument.

The result therefore does not rely on a caught WorldBridge failure being misread as empty. The PM selection query returned all three recent rows, including the closed one, with ID/title/description/observations; the method returned only ID/title/description. Complete canonical row snapshots establish the selected row's actual state separately.

The prompt oracle checked the entire narrow source block: its preamble, selected title, description with the original 400-character operation, and one-step footer together. That block occurred exactly once in each complete returned prompt. A title elsewhere in context could not satisfy this check.

## Real surrounding effects and honest variation

Each build obtained one original DynamicState status and two canonical belief-count/tier reads as separately labelled argument observations. The resulting count was 76 and tier distribution was `{"1": 76}`. No Bonsai attendance or background pipeline run occurred.

Original prompt construction performed six self-binding units per run: `format_for_prompt()` and the builder's separate `perturbation()` path each reached the original binder on every build. These units updated `self_state` and appended six real `self_state_history` rows. The attention read selected the newest non-closed problem, Velvet signal 43, throughout this cohort; it was distinct from the measured Fountain winner.

There were also six real belief-activation calls per run and one first-use residue reap. Original random seed selection changed complete prompt text, retrieval manifests and activation rows. The author run revisited one belief and ended with five activation rows; root and independent runs selected six distinct beliefs and ended with six. These are retained source effects.

| Run | Open prompt bytes | Closed prompt bytes | Resumed prompt bytes | Selected seed IDs by stage |
|---|---:|---:|---:|---|
| Author | 2,850 | 3,816 | 3,898 | `[13,46]` / `[50,35]` / `[50,57]` |
| Root | 3,265 | 3,716 | 3,049 | `[35,47]` / `[50,28]` / `[25,76]` |
| Independent | 3,294 | 3,113 | 3,212 | `[31,34]` / `[47,27]` / `[70,14]` |

The narrow problem block agrees; full prompts and full receipts differ. Physical timestamps, SQL parameters, cache values, activation decay, random identities, schema/table snapshots, diagnostics and file hashes remain in the original data. The semantic digest `d0764f7a3a32a7ebb26e96f806b84def58a8dc295b653e8d0f1b10a5bf1f3aaa` covers only the named central outcomes/counts and ownership/restoration flags. It is not a hash of a normalized complete receipt.

The independent full-raw audit reconstructs all nine complete prompts byte-for-byte from the pinned source, actual selected seed rows, allowed sampled drift examples and observed time footer. It verifies full retrieval manifests/log segments, activation SQL and decay trajectories, captured timestamp relationships, the complete close/resume transition, every central consumer result and the recorded surrounding writes and errors. Original per-stage files and partial transcripts also match their complete raw counterparts.

| Complete comparison | Recorded structural differences | After literal runtime/work-directory prefix remapping |
|---|---:|---:|
| Author versus independent | 20,588 | 4,459 |
| Author versus root | 20,548 | 4,419 |

Every raw JSON value participates in these comparisons, and complete added/removed/changed values are retained. A structural difference can represent a subtree, so these counts are not described as leaf counts. The second view changes only path prefixes; it does not normalize time, random choices, prompts, activation state or conditional imports. The retained differences are consistent with the per-run source/capture checks stated above. No common full-data digest or blanket zero-difference claim is made.

## Observation counts and source coverage

Each accepted run recorded the following identical counts. These categories have different scopes and must not be added together as independent operations.

| Scope | Count per run |
|---|---:|
| Named original profiling targets | 69 |
| Pass-through component method records | 148 |
| Canonical Reader/Writer API records | 1,529 |
| Original tripwire execute/executemany/script outcome records | 5,046 |
| Observed original canonical connections | 1,182 |
| `Writer.write` / `Writer.write_many` / `Writer.submit` entries | 422 / 8 / 430 |
| `Reader.read` / `Reader.read_one` entries | 1,097 / 2 |
| Original Writer constructor/worker/close lifecycles, including initialization | 12 each |
| Builder-owned canonical API records by stage | 27 / 26 / 26 |

The API totals include full-store observers and schema reads. They are not all product-consumer reads. Specifically, the 1,097 `Reader.read` records comprise 1,036 full-store/schema observers, 51 builder reads, six argument reads, three matcher reads and one constructor read. The two `read_one` records are the close and resume controls. The 422 writes comprise 368 initialization, 24 constructor, six problem/narrative production, 22 builder and two close/narrative writes; the eight batches comprise two initialization and six binding-schema calls. The direct statement observer retained the original connections and cursors and recorded execute outcomes without fetching or substituting rows; it is not universal observation of every direct cursor fetch. Component returns and canonical API results provide the separately stated row evidence.

The executable preflight pins 48 named source files. Author and independent runs imported 88 runtime Python files, with 40 overlapping the named pins and a 96-path union. Root imported 90, with the same overlap and a 98-path union. Root's additional files are `theory_x/coincidence/__init__.py` and `theory_x/coincidence/tag_retrieval.py`, reached by the original probabilistic tag-feedback import branch. The flag remained unset. Their bytes are retained and verified against exact #505; no common imported-file count is claimed. The frozen protocol's broader provenance inventory is a separate scope.

The Fountain constructor made 25 actual canonical API calls. Existing tables retained their row contents, while four empty dynamic tables and seven indexes were added. Complete schema and logical-store mappings therefore differ after construction. The prompt builds then created/updated the separately reported context state.

## Diagnostics and containment

All runs retained twelve actual caught ancillary schema exceptions: three absent `momentum` reads, six absent `affect_state` reads on the original fallback path, and three absent `identity_log` reads. The original schema tripwire logged these errors. Central PM, matcher and WorldBridge queries succeeded; no canonical Reader/Writer API exception was observed.

The central error channel separately contained three original DEBUG Fountain-context records. Profiling recorded three `errors.record` and three `_to_disk` entries, and zero `_disk_sink` entries. No central logging bridge was installed; original DEBUG filtering left the isolated disk sink absent. The twelve logger errors and three channel records are distinct channels with distinct counts.

The fixture redirected only the known absolute retrieval-history destination into its private directory and retained the complete original log. It preserved real Writer workers, drained/closed all six direct owners, and tracked native canonical connections by weak reference. Cleanup found 1,174 already released connections, six already closed handles and two remaining native handles, which the fixture closed. This is a cleanup observation, not a measurement of production leaks.

All 1,101 runtime entries including ignored files and 24 named external paths remained unchanged in each run. No network, embedding-model or model-request attempt was observed. Environment, working directory, profilers, recorded observer bindings and named containment bindings passed their stated restoration checks. Independent source review identifies a narrower alias limit: modules present before execution are tracked and restored, but root's subsequently imported `tag_retrieval` module can retain the observer's `connect` alias until the isolated subprocess exits. Its flag-off path introduces no database retrieval, as established from source; those functions were not dynamically profiled among the 69 targets. The restoration booleans do not prove universal restoration of every later imported alias. The frozen driver and original receipts remain unchanged.

Original `generate()` / `_generate()`, VoiceClient `speak()`, reanimation consumption, PM observe/touch/update-plan and background builders recorded zero entries within the named profile scope. The generator retained `_total_fires=0`, `_last_problem_injection_ts=0.0` and `_last_fire_ts=0.0`. This observes a first-use prompt path, not elapsed 2,400-second or eight-hour cooldown boundaries.

Independent canonical audits read all 121 logical tables and complete schemas across six closed stores in each of the three runs. They match the final saved images. Main database bytes are unchanged; the separately recorded WAL/SHM before/after images also agree in these audits, and all 18 retained files per run still match those recorded hashes. The audit helper's general guarantee concerns main database bytes, while sidecar behavior remains an observed result. Three exclusive-destination controls also passed: existing output, destination inside runtime, and dirty runtime each refused with exit 3 and preserved the target/runtime state. These checks execute no additional observation sequence.

## Instrument review and complete evidence

The frozen driver is `exp_problem_close_fountain_actual_2026_11_30.py`, SHA-256 `b071eb08a09172ab0e9d0fb8e40863dcc3d0a2ec32b5f206bffd8311aeeee99b`, 78,155 bytes. Its unchanged containment helper is `exp_chat_recent_query_failure_2026_11_30.py`, SHA-256 `1716370ab08fb91e899c34b5ae10dbe9875a7f6fd436017be92a56603954e1b7`.

Pre-execution review corrected three instrument assumptions before the first actual run: `write_many` records do not have a single `sql` field; WorldBridge writes reach the inner Writer through the tagging wrapper; and the canonical module does not export `ProgrammingError`. Cleanup now uses its exported error base with precise closed-handle validation. All three prescribed executions passed on their first actual attempt with the same frozen bytes. There is no failed execution being discarded or counted as accepted evidence.

| Complete raw receipt | Bytes | SHA-256 |
|---|---:|---|
| Author | 9,120,202 | `db26751d05414f5137f10b3391ed7452444dc36bf34f761c0da54dc67c66ae44` |
| Root | 9,045,429 | `3897132cb996cf8e6cc8cf04444ed3681156ef68eeebc91b405403d4349194d3` |
| Independent | 9,119,677 | `dee8eb6ff7ae95957ecea40184e6e23bd4f2397c2630099590837a999fa6676f` |

The three [run-data archives and manifests](experiments/problem_close_fountain_actual_2026_11_30/) preserve complete raw receipts, per-stage observations, partial transcripts, execution/integrity records and final database/sidecar bytes. They contain 88 regular-file members totaling 54,048,221 original content bytes. Root has read every archived member back and compared it with the exact original bytes. Archive header mode/owner/mtime are standardized and separately disclosed; file contents retain all physical timestamps. Comparison detail and readable review receipts accompany the run archives. Driver and review code remain standalone. The final independent manifest is `independent-final-manifest.json`, SHA-256 `6b9799e9d654e67564fba451ee90869350647cf1ac50430a4e800bfec690f0e7`; the final review is `independent-final-review.json`, SHA-256 `9562ba74e0b460ab26291a490439e5d2c2710edfa27d1d47598fd32844710c9a`. The complete audit receipt is `full-raw-audit.json`, SHA-256 `34bcef552071e4e01396a69fa7f5142c7c36ef926140c6007df6dfa6d6c98765`, with standalone validator SHA-256 `7417467d0d28707a58760e76a777829eb1d37167e16586e1b0daf2151342f08c`. No fields or genuine differences are removed to reduce file size.

| Run-data archive | Members | Original content bytes | Archive SHA-256 |
|---|---:|---:|---|
| `author.data.tar.xz` | 29 | 18,099,825 | `8e55d00cd14cfce450b1f1018387563c77c9707c4bdaec0d56d6f1eb800de597` |
| `root.data.tar.xz` | 27 | 17,856,645 | `876b6f2d1f4470c3c81a35274e4e2be31c4380b75b6b006611ade2412eb9bea4` |
| `independent.data.tar.xz` | 32 | 18,091,751 | `8a39113f1c0414877f6a05f11c1c790f5d76cd995f2e1903393abb1883997df7` |

## Publication verification

The local publication checks pass: one canonical-access scan plus three repository-wide static schema/SQL scans, **4 passed** in 3.38 seconds. The pytest plugin reports its existing deprecation warning. The mind-map checker exits 0 with 30 nodes / 0 unverified / 12 dark / 2 blocked, retaining the shallow-history, missing doctrine-file and past-due P13 warnings. The initial positional `check` CLI spelling was rejected at argument parsing; the saved successful invocation uses `--check`. Commands and complete logs are in [the publication receipt directory](receipts/problem-close-fountain-publication/). These checks are separate from the three actual experiments and from full-suite CI.

The completed predecessor workflows are recorded in INDEX §200 and the [CI receipts](receipts/): `2dd30209` run 46456683166, `1e3dd15d` run 46457924515, and earlier verified publication `ae34b1c6` run 46460032979. Each passed 3,079 tests / 7 skipped / 5 xfailed / 86 subtests with zero intentional deselections on its own recorded synthetic merge. Those results do not stand in for a later publication head or for uncollected research execution. The full suite was not rerun locally.

## Consequence and next boundary

This establishes different actual eligibility rules for two consumers of the same closed problem, including the prompt wording selected by the source. The result alone does not choose a lifecycle or wording policy, classify a new defect, prove a deployed occurrence or establish model adoption. The original G-63 duplicate rationale remains resolved. Full Fountain firing/writeback, stuck-state behavior, cooldown timing, reanimation and current host frequency remain separate questions.

The [next actual producer/consumer protocol](NEX_REANIMATION_FULL_RETRIEVAL_NEXT_PROTOCOL_2026-11-30.md) has been source-reviewed and assigned: two original reanimation wakes followed by two complete Fountain retrieval calls, distinguishing the dedicated pending append from ordinary membership. Its implementation is underway; no actual G-80 result is claimed. Production behavior, prompts, schemas, flags, frozen authority, merge/deployment and Gate 0 are unchanged.
