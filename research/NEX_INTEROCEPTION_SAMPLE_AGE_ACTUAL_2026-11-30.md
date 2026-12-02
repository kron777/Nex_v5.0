# NEX: retained Interoception sample age through the actual INSIDE chat path

Date: 30 November 2026. Phase 0 evidence; Gate 0 remains pending.

## Result

An actual stored Interoception sample supplies the same SelfModel-derived text to the real model request at fixture age zero and 3,600 seconds. The second snapshot has a new assembly timestamp, but its projected Interoception fields and formatted text do not carry the sample's age. A real count-changing insert followed by actual repoll and submit changes the supplied count, establishing that this contribution is responsive rather than disconnected.

| Observation | Selected SenseEvent | Sample timestamp | Snapshot assembly timestamp | Observer-computed sample age | Actual SelfModel-derived model text |
|---|---:|---:|---:|---:|---|
| Recent sample | 1 | T | T | 0 seconds | `NEX's current inner state:` / `- Belief graph: 76 beliefs, 76 locked` |
| Same retained sample | 1 | T | T+3,600 | 3,600 fixture seconds | The same text |
| Count-changing repoll | 2 | T+3,600 | T+3,600 | 0 seconds | `NEX's current inner state:` / `- Belief graph: 77 beliefs, 76 locked` |

Here `T=1700000000` is an explicitly controlled fixture clock. No real one-hour wait or host sampling outage is observed. The old sample row and complete payload are independently read before and after the second request; they remain unchanged. The new observation is produced by the actual adapter and persisted through its actual submit path.

Three real Flask `/api/chat` requests use the actual INSIDE classifier/router/Membrane, SelfModel and VoiceClient, with a fixed model request function. The exact formatted SelfModel contribution reaches each actual model request's user-message content once and is absent from its system-message content. The result concerns this contribution, not every prompt field, every sensor consumer, factual model answering or model reliance. It establishes no expiry threshold, freshness policy, native GUI behavior or stale-data incidence on the user's host.

## Source and prior evidence

The runtime is exact #505, `997d8dac1a2272ba2a8219f2a966a1bda84abba8`. This completes the actual old-sample experiment queued by the earlier continuity evidence and the separately saved [source protocol](NEX_INTEROCEPTION_SAMPLE_AGE_NEXT_PROTOCOL_2026-11-30.md). That protocol remains a historical prediction/source audit; this report supplies the new execution evidence.

| Source | SHA-256 |
|---|---|
| `theory_x/stage1_sense/internal/interoception.py` | `5b28cab0b6102145ad0cbb44e87136316de8049f4e1c85d561467ad1c0909029` |
| `theory_x/stage1_sense/base.py` | `84085b01c410eea8e641a59fcacc9afcbd20a9b8b5f50ebae5a932d284786754` |
| `theory_x/stage4_membrane/self_model.py` | `73633c194b4c072cf2cf2a769c377996936cb3eada43a1ae69d67704064d283e` |
| `theory_x/stage4_membrane/router.py` | `be8352b874c057dd557aa1e7478216ee68c6760c7e03968edcc264cbba8421e4` |
| `theory_x/stage4_membrane/__init__.py` | `cb78ad779502f2efd65ca693477127d1ecf85ac45d6f6b016900b32b547c4f77` |
| `gui/server.py` | `9d899c531bc0e9860fce8dba1465fa0b4aed67d3702f591a41a0bc4141d8f735` |

Every raw receipt contains the instrument's full source-pin inventory, including canonical storage, classifier, BehaviouralSelfModel, ordinary retrieval, Harmonizer, FocalSet, voice and trace code. The source protocol records that the six principal paths above matched the then-current documentation head `15e27290` as well.

The decisive selection query in `_last_payload` is unchanged:

```sql
SELECT payload FROM sense_events WHERE stream = ? ORDER BY id DESC LIMIT 1
```

It selects the latest inserted row's payload, not the greatest sample timestamp, and returns no enclosing event timestamp. The present fixture uses ordered commits; it does not add an out-of-order sample experiment. Actual SelfModel projection retains `belief_count`, `tier_distribution` and `locked_count`, while the producer's `last_created_at`, `beliefs_since_last_poll` and enclosing sample timestamp remain outside that projection. `snapshot()` adds its own assembly timestamp.

## Canonical producer, storage and responsive control

One disposable canonical database set supplies shared Readers and Writers throughout. All 76 initial seed beliefs are retained and paused through the canonical Writer; their fixture `created_at` is explicitly set to `T−60`. This preparation is real fixture data construction, not post hoc timestamp normalization. All initial seeds are locked tier-1 beliefs. They remain counted by Interoception while being excluded from the request's belief retrieval.

At sensor time T, the real `Interoception.poll()` performs its count queries and returns a SenseEvent. The real `Adapter.submit()` inserts its original stream, payload, provenance and timestamp through the canonical sense Writer. Because submit catches write errors, the instrument independently reads back the committed event instead of trusting only its return value.

The initial payload has total 76, locked 76, tier-1 count 76, `last_created_at=T−60` and `beliefs_since_last_poll=null`. Its other tier counts are zero. The first INSIDE request uses assembly time T. The second advances only the named assembly clock to `T+3,600`, performs no poll and changes no belief or sample row. The selected event remains ID 1 with timestamp T and byte-identical payload. Its derived sample age is an observer calculation; the source SelfModel projection does not gain that field.

For the third observation, the canonical beliefs Writer adds one valid paused tier-7 row, with creation timestamp `T+3,600`. It remains outside both actual ordinary retrieval results and SelfModel standing-points. The real second poll measures total 77, locked 76, tier-7 count 1, `last_created_at=T+3,600` and delta 1. Actual submit persists event 2 with sample timestamp `T+3,600`; its row and complete payload are independently confirmed. The third INSIDE request selects this new event and transmits the changed 77/76 text.

Both original and new SenseEvents remain stored. The count-changing row is retained, and six conversation messages preserve the three requests and fixed responses. No seed is deleted and no production database is used.

## Snapshot, formatting and other consumers

Each actual request is classified INSIDE from the same sentence, `Describe your current inner state.` The real router calls `SelfModel.snapshot()` directly. A pass-through observer preserves the actual returned object and verifies that the router and the GUI's observability formatter receive that same snapshot.

Across the three requests, the observed call inventory is:

| Actual operation | Count | Interpretation |
|---|---:|---|
| Interoception poll / Adapter submit | 2 / 2 | Two genuinely produced and persisted samples |
| Flask POST / model request | 3 / 3 | One fixed-response model call per actual chat request |
| SelfModel snapshot | 3 | One direct snapshot per request |
| SelfModel tick / state | 0 / 0 | The protocol cache is not the source of this prompt contribution |
| SelfModel formatting | 6 | Router formatting plus observability-log formatting per request; not six snapshots |
| Ordinary retrieval | 6 | INSIDE limit 5 and FocalSet limit 10 per request; all return empty |
| Harmonizer tick | 3 | Real calls remain visible |
| BehaviouralSelfModel tick / observation | 3 / 1 | Real physical-clock cache behavior remains visible |
| Tool selection / actual execution | 3 / 0 | All real selections return `None` |
| Belief writes during the chat routes | 0 | The explicit count-control Writer insertion occurs separately |

Each request has one `voice_model_reply` candidate, no additional retry candidate/request and a successful 200 response containing the fixed text `Fixture response recorded.` Memory/provenance behavior is explicitly bounded by the non-admin fixture settings. The fixed reply is not evidence that a model understood or adopted the sampled self-description.

The real WorldModelState contains its retriever, erosion, activation, promoter and harmonizer; the real Membrane contains its classifier/router, SelfModel and BehaviouralSelfModel. FocalSet remains active. `dynamic=None` and unused hooks are `None`. No stage builder, scheduler or faculty background loop is started. Canonical Writer workers remain real and are drained by the real `AppState.close`; describing this as having no workers would be inaccurate.

## Three distinct clocks

The original `Adapter.now()` runs with a separate provider bound to the `stage1_sense.base.time` module name. The original SelfModel snapshot runs with another provider bound to `stage4_membrane.self_model.time`. `AppState.now_fn` separately follows the assembly clock for conversation timestamps. The two module bindings are restored; AppState.now_fn belongs to the newly constructed disposable fixture state. Shared-time identities and named clock results are recorded.

The shared Python `time` module and its `time.time` function are not modified. Interoception diagnostic timestamps, server/trace log clocks, model wall-clock context, BehaviouralSelfModel/Harmonizer/FocalSet clocks and close timing remain real. Therefore advancing the fixture's assembly clock by 3,600 seconds does not advance those unrelated caches. The one observed BehaviouralSelfModel update is not evidence that those real caches experienced a simulated hour.

Sample time, belief creation time, snapshot assembly time, conversation timestamps, cache time and raw diagnostic time remain distinct in the receipts. The age-only comparison checks the named sampled contribution rather than requiring every prompt field or clock to be identical.

## Containment and integrity

The instrument pins the unchanged §190 helper, using only its error-channel isolation, Git and complete-filesystem inventory functions, and pins the exact-runtime lineage test helper for trace reading/relationships. It substitutes a fixture session-secret provider, contains named server and Interoception logs, and redirects known hardcoded server log destinations with a module-local pass-through. The SentienceNode registry, FocalSet, working-memory state, source observers, clocks, file-open bindings and other named globals are restored. Original trace and logging values are preserved in raw evidence.

The actual error ring remains empty in the recorded observations; no error sink file or handler is produced. The inherited helper receipt includes `record_and_disk_functions_execute_original_code=true`. In this no-event run, that legacy label is interpreted only alongside its directly checked preservation of original function bindings. It does **not** establish that `record` or the disk sink executed. Empty error state is also not an invocation count or a universal error-visibility claim.

Named socket and embedding-model guards record zero attempts in their scope. All **1,101 runtime filesystem entries, including ignored paths, and all 15 AST-enumerated known external destinations remain unchanged**. This is not a universal host-I/O audit. The real close reports success; complete Writer/thread/error outcomes remain in the receipt.

The author preserved an earlier successful draft, then made a wording-only correction to acknowledge the real Writer workers and reran the final frozen instrument. The published author receipt comes from that final run. The old draft is not counted as another independent case or a separate control.

## Artifacts and reproduction

| Artifact under `research/experiments/` | SHA-256 |
|---|---|
| `exp_interoception_sample_age_2026_11_30.py` | `96598e79f64572aec382dda66642e8a907730faed4476b9ea47a3be0977772a5` |
| `exp_interoception_sample_age_2026_11_30.results.json` | `587f69f04b6f0d217eef7ea086f651923cd7cd082e53533c6a3797e60556ec2f` |
| `exp_interoception_sample_age_root_2026_11_30.results.json` | `cad5662081bdeba4c1e995857c59dc58ae7fba5d971e57e1e523c541e9689b10` |
| `exp_interoception_sample_age_author_execution_2026_11_30.json` | `e0110d36358ba90104d7772ad740e529fc35f969f939ead7e7472e60a6a2aa21` |
| `exp_interoception_sample_age_independent_2026_11_30.results.json` | `dbeae7c5f843d37143d68de874bda95a87ac29aea09dcdd1cbae5643f20dc21c` |
| `exp_interoception_sample_age_review_2026_11_30.results.json` | `81b79520bb62bc67c9433062bd1a23457004adeec75da501ebb715d352ae7951` |
| `exp_interoception_sample_age_raw_diff_2026_11_30.results.json` | `7c9a87124bc89b62cd6206c4e13278f4972cdbbd342ab352c45c5c41e7aabdd7` |
| `exp_interoception_sample_age_root_raw_diff_2026_11_30.results.json` | `5eda6f9a8cc844ebf003b2318f3f8418b6837b025057da0620c35964159761d9` |
| `exp_interoception_sample_age_output_guards_2026_11_30.results.json` | `2130ac452d3757f7b06606e55467fb7759ec64040dd25ad5c1525f39ae52a912` |
| `exp_interoception_sample_age_independent_execution_2026_11_30.json` | `4e63c892cbe4d799ac42eac87f1fc66dbdeee222f3a13e8e768ca49f38addff6` |
| `exp_interoception_sample_age_historical_validator_2026_11_30.py` | `0ec6b5240c059b07dfdc9f5bee10f18e3d945d5a5c2d04797f3ec6688af00dc1` |
| `exp_interoception_sample_age_historical_guards_2026_11_30.py` | `433300eb4433235096781a607f692b5717fd848ef277d8c67433af5673a944b3` |

Run the portable experiment against a clean exact #505 checkout, with new destinations outside it:

```bash
python research/experiments/exp_interoception_sample_age_2026_11_30.py \
  --code /absolute/path/to/clean-505 \
  --workdir /absolute/path/to/new-age-evidence \
  --output /absolute/path/to/new-age.results.json \
  --containment-helper /absolute/path/to/evidence-checkout/research/experiments/exp_chat_recent_query_failure_2026_11_30.py
```

The unchanged containment helper SHA-256 is `1716370ab08fb91e899c34b5ae10dbe9875a7f6fd436017be92a56603954e1b7`. The runtime lineage helper SHA-256 is `59ccb267e28dc885d814faaff94f39a91277492b24761449130ca67566258a8f`. Bytecode is disabled before imports; unsafe/existing output and workdir destinations are refused before fixture setup. Repository pytest CI does not collect this standalone CLI.

Author, root and independent final executions agree on the declared semantic projection, SHA-256 `7b373869ca46a1d2dfc74212ac0b15cf11bd718471ebe4d3adc1c61ae58eb4ea`. It includes actual sample IDs/timestamps/payloads, assembly times/ages, projected counts/text, call counts/results, response/store evidence and final row counts. It is narrower than the complete receipt. Full model requests, trace IDs/times, real cache clocks, logs, paths, inventory digests and cleanup timings remain in the raw files and are separately audited.

An additional raw difference is source-defined ordering: SelfModel constructs one `source IN (...)` parameter tuple from a set. Different processes can emit that same membership in different orders. Any comparison must validate the exact query, complete unique source membership and actual results before sorting only that parameter list; it must not classify this as a timestamp or normalize unrelated SQL parameters. The measured sample/assembly times, row/payload hashes, 76→77 control, cache observations and consumer effects must remain exact.

Both author-to-independent and author-to-root comparisons list **381 raw difference entries**. Literal runtime/evidence-prefix remapping leaves **315 differing leaves** in each. Review validates the exact thirteen-member source query, trace identity/parent relationships and timestamps, real cache timestamps with metrics and cache-age relationships retained, numeric diagnostic-log clocks with complete content/hash checks, four close timings and recomputed runtime-inventory digests. After only those stated replacements, no stable differences remain. The independently normalized complete-receipt digest is `86bfc20ba8b605eee79a1cee333da65caa72faa85469777abd3634698340cc03`, separate from the narrower author projection.

Complete corresponding model payloads match without normalization across these three executions. Within each run the first and retained-sample model payloads also match exactly, and the count-control payload changes only the SelfModel count in user text. Those are additional measured fixture observations, not a universal claim about full prompts under different physical clock/cache conditions.

The independent review reads the closed stores through the pinned canonical Reader, confirms 77 paused beliefs, two exact producer SenseEvents and six conversation messages, and checks database bytes unchanged. Three actual destination controls—runtime-contained output, an existing sentinel and a dangling symlink—each exit 3 before creating the evidence workdir, preserving targets, source and runtime. The saved review programs use their original runtime/artifact/workdir paths and retained closed databases/logs; they are historical audit code, not portable receipt-only checkers. The experiment driver above is the portable entry point.

## Publication-parent CI

Parent `f90e8f47abe340768998ee6dd563d0133c8410ba` passed [workflow 46427360965](https://github.com/kron777/Nex_v5.0/actions/runs/46427360965), job `141877674943`. Root and independent completed-log review confirm actual merge `00581f734ca15cc58c2fb37c3941f1eb9d44b7e3` into documentation base `a5648e35ba71a949259a50a898845f66ec834431`: **3,079 passed, 7 skipped, 5 xfailed, 86 subtests**, 256.54 seconds, zero intentional deselections. Sandbox and baseline checks pass; map30/0/12/2 retains missing-doctrine and overdue-P13 warnings. The saved receipt is `research/receipts/phase0_f90e8f47_ci_2026_11_30.json` (SHA-256 `ca7b6a341fa0bdae13eb36c673a1c000f8dcf6bd6081852b75bb71b17d8e28f8`). This is parent CI, separate from the standalone Interoception runs and a later publication head’s CI.

## Interpretation and continuation

This completes a bounded producer → persistence → SelfModel → actual model-input trace. The responsive control rules out a disconnected sampled-count contribution; the retained-sample comparison shows that this contribution does not communicate the stored sample's age. The freshly assembled top-level snapshot timestamp is not a fresh sensor measurement.

The result informs an eventual sample-freshness/provenance contract. It does not select a TTL, forced repoll, warning, reclassification, model policy or other repair, and it does not establish a live-host defect. Other self-state fields and consumers have their own source/evidence boundaries. Preserve the earlier source protocol, original C and all prior research artifacts. NEX remains incomplete; production behavior, frozen authority, activation, merge/deployment and Gate 0 remain unchanged.

The next queued protocol is [the SelfModel two-status study](NEX_SELFMODEL_TWO_STATUS_NEXT_PROTOCOL_2026-11-30.md), with source, ownership and independent-scope receipts under research/receipts. It proposes three observations of one real DynamicState: stable before, one original Bonsai attendance deliberately scheduled between SelfModel's two status reads, and stable after. Source predicts structured active counts 0/0, 0/1 and 1/1; those are predictions, not executed results. Both thresholds are focus > 0.05. The current formatter omits meta-awareness, so this candidate cannot by itself show contradictory model text. Preserve six actual status returns by value and require one original attendance outside production catches. Refresh ownership before implementation.
