# Actual pending reanimation and complete Fountain retrieval

Date: 30 November 2026. Phase 0 / Gate 0 pending.

## Finding

Two actual sequential `wake_one()` calls replace the one process-local pending candidate, while both beliefs remain available through the complete ordinary Fountain retrieval path in the measured cohort. The first complete retrieval returns A once and B twice; the next returns each once. Both original `reanimated_at` marks persist and all 78 complete belief rows remain unchanged after fixture setup.

This narrows interpretation of the earlier extracted pending-consumer experiment. Replacing A in the dedicated pending slot does not, in this cohort, remove A from the ordinary returned candidates. It does not settle the G-80 durability/delivery contract or prove prompt rendering, model delivery, model reliance or a benefit.

## Source and deliberate fixture choices

The 39 named source/test pins and 49 actual imported runtime files overlap in 26, giving a 62-file union; all imported files are checked against exact runtime Git blobs. The actual runtime is pinned to commit `997d8dac1a2272ba2a8219f2a966a1bda84abba8`, tree `f5b12c89608784b851fdaff9294eb542c06cf972`. The complete original `wake_one()`, `pop_reanimated()` and `FountainGenerator._retrieve_context_beliefs()` execute, with original canonical `init_all`, six Reader/Writer owner pairs, a real FountainGenerator and a real VoiceClient constructor. Original SQL, SQLite rows, physical clocks, random seed selection and Writer workers remain intact.

The canonical beliefs Writer is passed directly to both wakes and the generator. The normal boot's optional tagging wrapper is absent, as in the existing canonical retrieval test fixture. A real conversations Reader is passed so the original governor query executes. Erosion is explicitly absent. This is a bounded constructor graph, not full application boot.

All 76 initialized seed beliefs and their values are retained. Exactly two fixture-owned Tier-6, confidence-0.7 `fountain_insight` beliefs are inserted through the canonical Writer, with branch `fixture-g80`, locked/paused both zero and actual creation times. Their actual allocated IDs in all three completed executions are A=77 and B=78. Exactly two canonical dormant rows supply synthetic eligibility: A score 0.9, B score 0.8, original creation time as last activity, actual flagged time and no reanimation mark. No DormancyScanner runs and the cohort is not naturally aged.

The only cadence control is explicit assignment of generator `_total_fires` first to 20, then 40. Those values do not represent actual fires. Inherited `NEX5_`/`NEX_` variables are removed in the disposable process; the fixture sets only its private data root and schema tripwire. The healthy empty `genius_tags` queries leave the source governor's ordinary cadence 20 in effect. Default own/seed budgets remain 7/2; both own beliefs fit the original per-source and per-branch caps.

## Observed sequence

| Original operation | Pending before → after | Dedicated lookup | Complete returned multiplicity |
|---|---|---|---|
| First wake | None → A | None | No retrieval |
| Second wake | A → B | None | No retrieval |
| Complete retrieval at fixture counter 20 | B → None | B once | A once, B twice, two actual random seeds; length 5 |
| Complete retrieval at fixture counter 40 | None → None | None | A once, B once, two actual random seeds; length 4 |

Each wake's complete logical-store comparison changes exactly its selected dormant row's `reanimated_at` from NULL to the original timestamp. The timestamp agrees with the original UPDATE parameters and falls within the recorded call interval. No belief row changes. Writer UPDATE return values are retained as actual cursor.lastrowid; the logical delta, not that return value, establishes which row changed. Each wake returns the very object placed in the module-global pending slot.

For each complete retrieval, ordinary SQL returns A and B and seed SQL returns two original seeded rows. Actual governor, residue and HOT queries succeed with empty results. The first original pop returns the same B object that was pending; the exact ID lookup succeeds. Its six-column B projection is a new dictionary, followed by the two original eight-column ordinary `sqlite3.Row` objects and the two original seven-column seed `sqlite3.Row` objects. The second pop returns None and no dedicated ID lookup occurs. Ordinary/seed row object identities are preserved through the full returned list. This preserves duplicates and projection differences that a set-of-IDs observation would conceal.

The author run's first IDs are `[78,78,77,41,39]` and second `[78,77,38,36]`. Those seed choices and ordinary order are raw observations, not cross-run invariants or an ordering contract. Each execution retains its complete native type inventory, rows and diagnostic text.

## Effects, diagnostics and cleanup

The author execution records 1,593 canonical API calls and 4,893 canonical statement outcomes. The significant API counts distinguish production-method work from the observers:

| Phase | Actual Reader.read | Actual Writer.write | Actual Writer.write_many |
|---|---:|---:|---:|
| Canonical initialization | 0 | 368 | 2 |
| Generator construction | 1 | 24 | 0 |
| Declared fixture inserts | 0 | 4 | 0 |
| Two original wakes | 2 | 2 | 0 |
| First original complete retrieval | 6 | 1 | 0 |
| Second original complete retrieval | 5 | 0 | 0 |

Full-store/schema observer reads account for most remaining reads. Total original profiles include 399 Writer.write, 2 write_many, 401 submit, 1,192 Reader.read and 1,209 canonical connects. Twelve original Writer lifecycles comprise initialization's six and the fixture's six shared owners; every lifecycle closes. The six fixture queues drain and worker references clear.

The first complete retrieval executes the real empty-residue reaper DELETE and advances `residue._last_reap` using the real clock. The second remains within the source throttle and does not write. No residue is fabricated, saved or consumed. Both complete logical stores and schemas remain equal across each retrieval; all original seed beliefs and the two fixture beliefs stay unchanged. Each run has 119 logical tables after construction: 115 initialized tables and four added by the real constructor. Six databases per run pass canonical closed-Reader logical/schema readback with unchanged main-file bytes before/after readback. All 18 database/sidecar files per run are retained; sidecar lifecycle is not claimed byte-invariant.

The author has zero canonical API or statement exceptions, zero captured central error events and an absent error file with no sink-failure latch. Original code-object profiles separately establish zero `errors.record`, `_to_disk` and `_disk_sink` entries in the measured interval. Empty rings or an absent file alone would not prove these call counts. Original actual logger/diagnostic outputs remain recorded; the source retrieval-history file is redirected to the private evidence directory with normal file behavior.

Profiles establish two original wakes, two pops and two complete retrievals. They establish zero original prompt builds, generate/_generate calls, VoiceClient.speak, readiness scoring, associative recall, scanner calls, ClockRunner tick or secondary-slot getter, notify_fire or DiversityLoop construction/start/run. All three embedding entry points are separately rejecting guarded and their original code-object counts are zero. Model/embedding/socket attempt lists are empty.

Every installed binding has original/resolved/own-attribute and restored identities recorded; 32 bindings restore. Pending candidate, residue reaper value and synthetic generator counter restore explicitly. The constructed VoiceClient's captured request guard is replaced by the original source transport binding during cleanup, with its identities recorded. The full generator attribute snapshot, notification slot, environment, working directory, logger handlers and profiles restore; no new threads remain. A census of 49 loaded runtime modules and 1,235 global bindings finds no installed wrapper remaining. No late-import wrapper alias is encountered in the author run. This is a measured namespace and touched-attribute statement, not universal process restoration.

The complete inventory of 1,101 runtime entries, including ignored paths, is unchanged. All 24 named external path snapshots are unchanged. This is named-path containment, not global host monitoring.

## Execution and review record

The pre-run candidate `15d156a9c6e59eae165716bf1b0be9fc4e4ebc7315b404653794811693bc2db9` was never executed. Independent source review identified that guarding `get_model` alone would miss `embed('')` and a cached `embed_belief` return. The corrected frozen instrument guards all three entry points and profiles their original code objects, and adds explicit pending/reaper/counter/constructed-voice identity receipts. The initial candidate and correction history remain retained.

Accepted frozen driver: SHA-256 `162028f3877f2713e01592abbafa823cfc0db551d5ee9b7fd377f27ee7453ff9`. Final protocol SHA-256 `82eb42d5e7b99b8953c76dd7e47a2e188bedf7dca9ddc2f6faabb416b0ccad1a`. The reused error-containment/runtime-inventory helper is pinned to `1716370ab08fb91e899c34b5ae10dbe9875a7f6fd436017be92a56603954e1b7`; only its git, runtime_snapshot and IsolatedErrorChannel utilities are used.

The first prescribed author run exits 0 in 4.228 seconds, with empty stderr; complete 10,479,536-byte receipt SHA-256 `ac20485d0f278b2626ce9223d9e454e8b3ca7112c865b31069e809f566c75564`. The unchanged independent replay exits 0 in 4.378 seconds with empty stderr; complete receipt SHA-256 `c3ba2bf4fafbd259716d4c82c8a90bb9706a3ff3365baa1ff8fc0e9791ce0834`. The narrow semantic projection matches at `89d237ad0d279f090635eae5de7c7b5f79d1c0cfda15d6a7d93c6a5dfa9c5898`. No failed runtime attempt precedes these runs.

The projection includes only explicit pending/lookup/cohort multiplicities, store invariance and owner/restoration relationships. It does not assert equality of full receipts. The unchanged root reproduction exits 0 in 4.326 seconds with empty stderr; complete 10,452,168-byte receipt SHA-256 `2a8e85eea7bc5893fecb5bf8603d6eb0f49c1904de791b3c6aae0d6ec4c1d4a1`. Its narrow projection matches the same digest. Three destination refusals pass: existing output, existing work directory and output inside runtime each exit 3 with exact expected JSON and empty stderr. Deliberately nonexistent helper/protocol/pin arguments establish that refusal precedes dependency loading; complete runtime and protected-file inventories remain unchanged. The independent reviewer checked those control sources and full receipts without repeating them.

The final independent review is **PASS_WITH_STATED_LIMITS**, SHA-256 `7a3f9d386e73ba3e32b0a915d13646a3a87d0d0da69bc72e26e319a19cf390b9`. Complete pairwise comparisons retain every differing leaf and classify every difference; no full normalized-receipt equality is claimed.

| Complete receipt pair | Raw differing leaves | Differences remaining after literal path remapping |
|---|---:|---:|
| Author / independent | 27,120 | 12,872 |
| Author / root | 27,110 | 12,862 |
| Independent / root | 27,120 | 12,872 |

For each pair the remaining differences comprise 5,483 validated source-clock values, 7,310 process identities, three time-bearing beliefs-database hashes, two separate-checkout metadata hashes, three validated diagnostic renderings and six measured close durations. Validated random-seed projections account for 65 additional differences in each pair involving the independent run and 55 in the author/root pair. Original clocks and random choices were preserved, and repeated projections of selected seed rows were checked against their respective canonical returns. The complete raw comparisons and their classifications are retained as three compressed JSON artifacts.

Offline review encountered two parser assumptions: canonical schema entries may legitimately have `sql=null`, and some profile records identify only a method. Both failing reviewer sources and errors are retained under `raw-review-v1` and `raw-review-v2`. The corrected v3 review passed; v4 additionally checks every repeated random-seed projection and the explicit pending/reaper/counter/voice identity receipts. These are offline audit corrections, not failed or repeated measured runtime attempts. The frozen accepted driver remained unchanged throughout all three actual executions.

The independent post-execution audit used the original `substrate.Reader.connection` and read-only queries on its canonical connection to reread all 18 databases across the three runs. Complete logical stores and schemas match the retained snapshots. All 54 retained database/sidecar files remained byte-identical during that readback. This specific audit observation does not extend to arbitrary SQLite lifecycle operations. Independent archive readback also verified every one of the 97 members in the original five archives against both manifest hashes and original bytes. A separate final-review archive preserves the 18-file independent review packet and the root's exact-source/returned-candidate review. Its additional independent readback verifies all 19 members and 1,454,385 uncompressed bytes against originals and manifest; that separate readback receipt has SHA-256 `e709660891d1f76ca896ffe49c2a9c557cfba74950ea9f21f58353dd9d8f53b8`.

## Preserved artifacts and reproduction

The six immutable archives use prefix `reanimation_full_retrieval_actual_2026_11_30` and each has an adjacent `.manifest.json` recording every member's original source path, byte length and SHA-256. The first five archives contain the original measured evidence and source history; the sixth contains final review evidence. They are independent archives, not successive replacements.

| Archive suffix | Bytes | Members | Contents |
|---|---:|---:|---|
| `.raw-receipts.tar.xz` | 823,808 | 26 | All three complete receipts, exact execution commands, stdout/stderr, retained partial and integrity observations, retrieval logs, author summary and three refusal receipts |
| `.author-run-data.tar.xz` | 28,540 | 18 | Author's six canonical databases and retained sidecars |
| `.root-run-data.tar.xz` | 28,580 | 18 | Root's six canonical databases and retained sidecars |
| `.independent-run-data.tar.xz` | 28,528 | 18 | Independent run's six canonical databases and retained sidecars |
| `.source-history.tar.xz` | 49,848 | 17 | Exact accepted driver, protocol and 39 source pins, pinned helper, unexecuted initial candidate, freezes, command/refusal/packaging wrappers and pre-run reviews |
| `.final-review.tar.xz` | 715,712 | 19 | Final independent review, complete raw comparisons, offline parser corrections, canonical-store/archive/refusal audits, and root source/return review |

Archive SHA-256 values, in the same order, are:

```text
200b4be2823bbd29fa41c0db1f71f45d0ecb65cc59d5f7b41185dbfd3e2c542e
3bcd2ae31acc171a1d4a3096faa0e382c63179ee7cb299b2ce29422e10cbbe9e
30fe949440d622ab509b32a80718a8a3ef107834821a6096066b9b61b543cdb8
5e4306467abe147cb203861033e4c40a04b3b2ef097c8f64570024e93cd734a0
6aa0946ba3c001a0d191c71b76151ebefe7bfea31137932e588725dcbbf14c73
7430fb574782ede22091845a28609dc3c7b1ecae7ae6d517e7502fbb73d92e6c
```

The exact three executed commands and environment overrides are preserved in the raw-receipts archive. A new reproduction requires the unchanged accepted bytes and a clean disposable runtime checkout at the commit/tree above. Unpack the source-history archive into `G80_BUNDLE`; point `G80_RUNTIME` at that checkout and `G80_EVIDENCE` at a separate evidence directory. The selected `run-new` directory and result file must not already exist. The accepted run used Python 3.12.14 from the existing project environment; no new dependency installation is required in the recorded workspace.

```bash
PYTHONDONTWRITEBYTECODE=1 /workspace/scratch/1b942bb52323/nex-test-venv/bin/python \
  "$G80_BUNDLE/author/exp_reanimation_full_retrieval_actual_2026_11_30.py" \
  --code "$G80_RUNTIME" \
  --workdir "$G80_EVIDENCE/run-new" \
  --output "$G80_EVIDENCE/reproduction.results.json" \
  --containment-helper "$G80_BUNDLE/dependencies/exp_chat_recent_query_failure_2026_11_30.py" \
  --protocol "$G80_BUNDLE/author/NEX_REANIMATION_FULL_RETRIEVAL_NEXT_PROTOCOL_2026-11-30.md" \
  --source-pins "$G80_BUNDLE/author/source-pins-and-anchors.json"
```

This command is a reproducibility record, not a fourth measured execution. The prescribed author, independent and root runs are complete.

## Interpretation and remaining work

The older extracted pending-consumer finding remains valid within its stated scope. This complete consumer shows why a dedicated-slot loss must be distinguished from general ordinary availability, and why multiplicities matter when two paths retrieve the same belief. It does not establish that a marked belief will recover after a crash, that a post-pop failed lookup will retry, or that ordinary retrieval always includes the overwritten belief.

G-80 stays OPEN for its broader delivery/durability contract. Naturally produced dormancy, oversubscribed ordinary cohorts, lifecycle eligibility, real counter populations, deployed schedule/frequency, prompt rendering, model delivery and uptake remain outside this observation. The separate ClockRunner-local reanimated slot is untested. No retry, outbox, acknowledgement, fairness, scheduling, eligibility or remediation policy is selected, and there is no production code/prompt/schema/flag change, merge, deployment or Gate 0 advancement.
