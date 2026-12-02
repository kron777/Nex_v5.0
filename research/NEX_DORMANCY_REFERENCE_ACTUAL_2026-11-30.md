# G-73 — Actual reference producer, scanner and stored dormant selection

30 November 2026. Phase 0 / Gate 0 pending. Unnumbered canonical follow-through to the preserved G-73 source model and reference-writer audit.

## Finding

In one retained canonical state per execution, a successful original use update leaves the reference timestamp unchanged. A subsequent original below-threshold corroboration returns `False` while committing a fresh reference timestamp and incremented corroboration count. The later original scanner skips the now-fresh target, but the original picker still returns its previously stored dormant row. A real locked Tier-1 control also returns `False`, with a successful transaction read and no row update.

The same frozen instrument completed in author, root and independent isolated exact #505 checkouts. The measured relation is:

| Observation | Original scan result | Original picker | Target use count | Target corroboration count | Target reference timestamp |
|---|---:|---|---:|---:|---|
| Baseline | 1 | A | 0 | 0 | NULL |
| After original use | 1 | A | 1 | 0 | NULL |
| After original corroboration | 0 | A | 1 | 1 | Actual integer source time |

All three allocate target A=77, support rows 78–86 and select actual initialized locked control L=1. The IDs are observed, not assumed. The complete final dormant row equals the row after the second scan, including its older `last_active_at`, score 1.0, physical `flagged_at` and NULL reanimation mark. The final scanner and picker leave the complete stores unchanged.

This is a bounded actual producer/result-state/consumer relation. It does not select a definition of “reference,” a freshness or eligibility policy, a cache invalidation rule, a repair, a new defect identifier or a host-frequency claim. G-73 remains open at those boundaries.

## Direct raw-owner scope and existing G-77 evidence

The measured `BeliefPromoter` is deliberately supplied its supported original **raw canonical Writer**. The scanner and erosion objects share that same Writer and Reader. The promoter shares the same erosion object. No method or result is fabricated.

This is not normal wrapped-boot reachability. The existing [G-77 production-factory characterization](NEX_G77_WRITER_PROXY_PRODUCTION_FACTORY_TEST_BOUNDARY_2026-11-29.md) already records the tagging wrapper's missing transaction delegation and the real factory path. That evidence is reused; no paired wrapper/raw test is repeated and no delegation is added. The direct producer's committed timestamp can be characterized without claiming that the unresolved wrapped factory path completes it in deployment.

The [frozen source-reviewed protocol](NEX_DORMANCY_REFERENCE_CANONICAL_NEXT_PROTOCOL_2026-11-30.md), SHA-256 `4748f34628da9192fca7cc705c075fbef3f7c539dde656c12761b1651646ad56`, retains its historical NOT EXECUTED label. This later report records its separate actual execution. The old 50-row population-window, synthetic reference update and wake/pop experiments remain separate and are not repeated.

## Canonical cohort and original clock roles

Runtime: `997d8dac1a2272ba2a8219f2a966a1bda84abba8`, tree `f5b12c89608784b851fdaff9294eb542c06cf972`. Original `init_all()` creates all six canonical stores, migrations and seeds and closes six real Writer workers. Six new shared Writer/Reader pairs then own the fixture. No extra schema bootstrap is needed; the final stores contain 115 logical tables.

All 76 initialized seed beliefs are retained. The initial scanner and average-gap pools are confirmed empty through successful canonical queries. Ten explicitly labelled fixture rows are then committed and read back: one unlocked Tier-6 `fountain_insight` target at `int(setup_time)-30*86400`, and nine recent `behavioural_observation` support rows at distinct `int(setup_time)-i` timestamps. Counts begin at zero, reference times at NULL and erosion stage at external. One real locked Tier-1 seed is selected as the excluded control.

Ten rows satisfy the scanner's original minimum. Only the target belongs to its two-source average-gap pool, so the real successful query returns n=1 and the unchanged function uses its 86,400-second fallback. The original multiplier gives a 345,600-second threshold. The declared old target saturates the score at 1.0, while the nine recent controls remain below threshold. These are deliberate stored ages derived from an actual setup observation, not thirty days of elapsed execution or an empirically measured population gap.

No clock binding is replaced. Setup time, stored historical ages, each floating scanner time, each integer corroboration time, callback/observer intervals, initialization clocks and close timings remain distinct in raw evidence. Root's final scanner observes target silence `0.8510358333587646` seconds against threshold 345,600. That is an original-clock calculation inside this fixture, not a browser delay, deployment latency or stable cross-run constant.

## Successful transactions distinguish the two False results

The original `record_use(A)` commits only `use_count+1`. Its real checker reads the target as external, unlocked and reinforcement count zero, with threshold ten, and does not advance its stage. The complete target row differs only in use count. No ordinary retrieval or full Fountain retrieval runs; their source relationship to record_use is reused from earlier evidence, including the separately active G-76 scope.

The later original `corroborate(A)` reads count zero at Tier 6, computes count one below threshold five, and commits a count/reference update. Its nested original callback returns `None`; the canonical transaction returns `None`; the public method returns `False` because no promotion occurred. Those three returns are separately retained.

The original `corroborate(L)` reads the existing locked Tier-1 control and returns from its callback without an UPDATE. Its transaction still succeeds and commits; both callback and transaction return `None`, and the public result is again `False`. The complete locked row remains identical.

| Original transaction on real Writer worker | Target A | Locked L |
|---|---|---|
| BEGIN IMMEDIATE | Observed | Observed |
| Actual original SELECT | Successful row | Successful row |
| Corroboration UPDATE | Exactly one | Zero |
| COMMIT | Observed | Observed |
| Original callback / transaction return | None / None | None / None |
| Public result | False | False |
| Committed row change | Count and reference timestamp | None |

The callback executes on `Writer(beliefs)` using its original code object and real canonical connection. Complete transaction SQL, successful API delegation, actual rows, callback locals and observer intervals are retained outside production catches. A nominal False/None or a function counter is not used as the health oracle. No promotion edge, reinforcement follow-up or undo event occurs.

The next scanner measures the fresh target below threshold and executes zero upserts. Its source fresh-row branch continues without deleting the existing dormant entry. The picker reads that entry without a current-reference filter and returns A. Source-inspected alternate consumers include promotion decay, wake_one and the two scanner owners; none executes here. No stage builder, scheduler, wake, reanimation mark, model, HTTP, native browser or host operation is claimed.

## Execution identities and bounded validation

Accepted instrument SHA-256: `5f261fe8dee63e601b784c91fed5f474c0443db6443fa2eedf713f94063dba61`. It preserves inherited activation/configuration variables and changes only the disposable `NEX5_DATA_DIR` within a restored fixture context. An earlier unexecuted candidate copied a broader environment-reset pattern; independent review caught the protocol mismatch before any actual run. Both sources and review receipts remain preserved. There is no failed actual runtime attempt in this lane.

| Execution | Complete receipt bytes | SHA-256 |
|---|---:|---|
| Author | 6,217,839 | `3047c7f332a54f70c1c7ea8e85184a219021c7662d8a55a6a6949bace2b23b7d` |
| Root | 6,207,981 | `4dfdf1ed2bb65da5bbbbff49ac8fe6ce9cfcb401a16d8eae3d9251c954615c19` |
| Independent | 6,217,869 | `7c8aa8e6822b805018bddf3afee35bd977d0665cf13b11fe5eb2f539f2a7c816` |

All three exit zero with empty stderr. Each records three scans, three average-gap queries, three pickers, one use call/checker, two corroborations and two original transaction callbacks. The overall observations include 1,366 canonical API calls, 2,531 SQL trace statements and 998 connections, including initialization and full-store observers. The 38 named pins and 35 actual imported runtime files match exact Git bytes, with overlap 22 and a 51-file union. Forty-nine distinct runtime functions are profiled.

Twelve real Writer lifecycles close; all 76 seeds and nine support rows remain unchanged. Sixteen observed bindings restore by identity; no connect observer alias, extra thread, observer failure or network attempt remains. Original error recording/disk function counts are zero during the installed profile interval. Empty rings/absent sink and the reused helper's historical execution-label qualification remain separate observations. Containment is bounded to the measured paths and bindings, not universal host monitoring.

All 1,101 runtime entries, including ignored paths, and 15 named outside paths remain unchanged. The first canonical read-only audit leaves all six main database files unchanged but creates twelve real WAL/SHM sidecars; complete temporary-directory equality is correctly false. Three root output refusals cover an existing receipt, a new path inside runtime and the instrument source; all exit 3 before a deliberately missing helper is loaded, preserving runtime and protected-file hashes.

## Complete independent comparison and retained evidence

The complete raw comparisons are retained before any mapping. Each pair has 7,938 raw differing entries and 2,987 differing leaves after literal runtime/evidence-root mapping. All 2,987 are source-validated: 2,527 original-clock/derived aliases, 454 exact SQL-bound-clock differences, two actual Git-pointer hashes and four retained database-hash aliases. Zero differences remain unexplained. Root independently recomputed all three complete raw/mapped arrays and every classification witness; the full values agree with the peer review, not merely the counts. Full receipts remain unequal; no full normalized digest is claimed. The explicitly narrower semantic projection is `a5c93f0164beac9145d383c601f874d5a7b1a759a00da26bf0ba7f066486ad29`.

The first offline checker omitted the original SQLite `undo_log_meta.installed_at` clock from its alias inventory. Its source and stopped review are preserved. The additive checker validates the exact original initializer SQL, successful Writer call/trace, singleton row, physical initialization interval and every alias. This is a reviewer coverage correction, not an application failure. Neither the application nor its canonical readback was repeated to resolve it.

Independent canonical Reader audits on copies verify all 18 retained stores and 115 tables per run against the complete receipts. Original evidence bytes, all copied main database bytes and the existing copy-sidecar inventory remain unchanged. The complete independent receipt is `ae4d30d339c5a799027a29a95a5a664f658d71de67a9bf9f6811d0d361d7534f`; root's full-difference check is `d51712f1c941d75f2f08bc1394e1bc3c80f0331eb1a16fd49be90177445636ec`.

The complete archive contains 217 safe regular members, including all three executions, 18 original databases/36 sidecars, the 51-file runtime source union, complete difference arrays, both checker versions, source/protocol history and refusal reviews. Every member was read completely by the packager and then independently by root, matching its payload bytes and manifest. The archive is 976,220 bytes, SHA-256 `3fba7d7df157d1f16832188911fa4da327de277c2db4c017c77a29c629623823`. Fifty-four duplicate audit-copy files are explicitly excluded after byte comparison to the included originals; runtime checkouts/private Git metadata are also excluded. No unique fixture evidence is removed.

The unchanged runner and complete source/history/receipt/store/review package are saved under `research/experiments/exp_dormancy_reference_actual_2026_11_30.py` and `research/experiments/dormancy_reference_actual_2026_11_30/`. The exact original containment helper SHA remains `1716370ab08fb91e899c34b5ae10dbe9875a7f6fd436017be92a56603954e1b7`. Use a clean exact-runtime checkout and fresh outside-runtime `--workdir`/`--output` paths with the recorded project Python. The complete commands, actual start/end times and both successful and unexecuted source histories are retained.

Full-suite publication CI is a separate checkout/result record. It does not collect these standalone research executions or establish host activation. Current G-73/G-77 contract and remedy decisions remain unresolved, and actual host state/external clients remain UNKNOWN. No production behavior, prompt, schema, activation flag, frozen specification, phase authority, merge or deployment changes are made.


## Published predecessor CI and next distinct task

G55 publication `6165b8a362db868db69c697ac9e925ffbbbeba47` passed run `46497956761` / job `142127833585` on actual checked-out merge `aa74dcba3c201fa18d3bab25f84543de8da28b1d` into `a5648e35ba71a949259a50a898845f66ec834431`: 3,079 passed, 7 skipped, 5 xfailed, 86 subtests in 166.49 seconds, zero intentional deselections; sandbox/baseline/map 30/0/12/2 pass with original warnings retained. Root and independent completed metadata/log retrievals agree on the complete decoded log, SHA-256 `ca9235a8fce503e9135bdcd225ee8e37bd0d9ac97ab905a8e0cd17e4d89a7ee0`. [Publication and CI receipts](../research/receipts/g55_completed_publication_2026_11_30/) keep this predecessor result separate from the G73 standalone executions and later publication CI.

The next distinct owned task is [actual Warrant Recorder output versus Scorer input](NEX_WARRANT_RECORDER_CANONICAL_NEXT_PROTOCOL_2026-11-30.md). Its source-reviewed protocol is frozen at `b52bc8deecd4a205b493ce7c8ef39b7cdc39b0d33889ec65cee86e4854efbf7e`: two original use cycles and three original score calculations around exact temporary raw-row removal/restoration, retaining actual Recorder summaries. The protocol has 33 source pins/29 SQL contracts and independent review; a separate instrument is being prepared and must pass source review before execution. No actual Warrant result is claimed here. Work's separate G-76 §202/Supplement125 reservation and all other ownership remain untouched.
