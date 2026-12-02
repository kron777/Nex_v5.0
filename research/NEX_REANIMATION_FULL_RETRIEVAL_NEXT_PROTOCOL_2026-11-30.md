# Next source protocol: pending reanimation and ordinary Fountain retrieval

Date: 30 November 2026. Status: **source-only proposal; no instrument or runtime execution**. No INDEX or Supplement number is reserved. Root owns assignment and publication.

## Question and useful increment

When two original `wake_one()` calls replace the same process-local pending slot before consumption, what does the **complete original** `FountainGenerator._retrieve_context_beliefs()` return? In particular, does the first belief remain available through ordinary own-content retrieval while only the second receives the dedicated reanimation append?

The proposed observation is a single bounded sequence: two real wakes, then two complete retrieval calls. It measures the dedicated handoff and ordinary retrieval separately. It does not run a model, and its result is a returned candidate list, not proof of prompt rendering, model delivery or uptake.

The source prediction for a deliberately small two-belief cohort is:

| Observation | Pending slot | Dedicated ID lookup | Ordinary cohort | Complete returned multiplicity |
|---|---|---|---|---|
| First original wake | A | None | Not yet retrieved | No retrieval call |
| Second original wake | B replaces A | None | Not yet retrieved | No retrieval call |
| Complete retrieval at fixture counter 20 | B → `None` | B once | A and B once each | A once, B twice, plus two real seed rows |
| Complete retrieval at fixture counter 40 | `None` → `None` | None | A and B once each | A once, B once, plus two real seed rows |

These are predictions. They must be confirmed from actual original return values, healthy canonical reads, persisted rows and complete returned lists. A set of IDs is insufficient: it would hide the duplicate B and the difference between the dedicated and ordinary paths. The selected ordinary row order and the two random seed identities must remain raw; no stable tie order or complete-list equality across executions is assumed.

The distinct value is a precise limit on interpreting the earlier handoff observation: losing A from the one pending append need not remove A from the ordinary returned context. This study would establish that relation only for the stated cohort and calls. It would not refute the documented mark-before-delivery window, or establish a general delivery guarantee.

## Frozen source and governing boundary

Use an exclusive, clean worktree at runtime #505:

- Commit `997d8dac1a2272ba2a8219f2a966a1bda84abba8`.
- Tree `f5b12c89608784b851fdaff9294eb542c06cf972`.
- Source and test hashes, byte counts, Git blobs and method locations are in `source-pins-and-anchors.json`.
- Current published documentation read is pinned separately to `ae34b1c6508dde5a738240d540c39c9ff6ed6292`. All named runtime/test bytes match #505 and that documentation head.

Key source identities:

| Path | Git blob | SHA-256 |
|---|---|---|
| `theory_x/diversity/reanimate.py` | `e19ce38017cbd66ed5ab122b1a8e5ef34ad0fd18` | `27ce6f6742eeb8b03b1c4ea25c380e99ed8f2c99c07dc8dd40181946ff443f67` |
| `theory_x/stage6_fountain/generator.py` | `26061914b1dd80858c3568217cd1ef0c49ce2c51` | `56037fac0031ab394aebfa5712c3a488851b75845969ac4d37baeaa206b0f028` |
| `theory_x/diversity/dormancy.py` | `8ceae95056a9aeb1412fef18e2192e6e2c3da6c0` | `eb60850479d6a803d922491e240b3659bb097322510d8efb3f8427f8f5fc08d3` |
| `theory_x/diversity/consolidation.py` | `4449cf1b9e20912ed57d7a0a99b3ccef0879db3e` | `b388209d2aab610dd5d597966b0dcb88d368a9bb2bef8edeeda81c150175c436` |

Phase 0/Gate 0 remain unchanged. The backlog leaves G-80's delivery contract open, with no host incident established. G-73 scanner coverage/eligibility and G-81 counter semantics remain separate. No at-most-once, retry, outbox, acknowledgement, fairness, retired/paused eligibility or scheduling policy is selected. Preserve frozen specifications, Founder Sign-Off, roadmap, MIND_MAP and all prior artifacts. No runtime remedy, configuration activation, merge or deployment is proposed.

## Prior coverage and ownership

The published report `research/NEX_REANIMATION_PENDING_SOURCE_CONSUMER_2026-11-30.md` and its archive are retained byte-for-byte. The archive SHA-256 is `926068f47cc7bef6432cb630b1a5b672a0313921fa1c0fc9c89f7914403b8bfc`; the complete original receipts are identical at `ffc3e749a63e88b73705807c5316b4517a2b1affaa2053205423ffd99cb092fd`. Its five cases already characterize healthy consumption, a post-pop injected lookup failure, non-cadence retention, two-wake overwrite and serialized delivery using the unchanged reanimate module plus one exact 662-byte consumer excerpt. Its two-table schema, adapters, initial empty result, counter/cadence and module-local virtual clock are synthetic. Ordinary retrieval, the complete consumer and canonical stores are absent.

The independent saved replay validates all five complete case records and qualifies its SQLite-version difference. It also corrects the historical report's method name to `DormancyScanner.pick_dormant`; this proposal preserves that additive correction and does not rewrite the report. Existing replay/source receipts are pinned in `prior-coverage-and-scope-review.json`. They are being read, not rerun here.

`tests/test_retrieval.py` already uses original `init_all`, six canonical Reader/Writer pairs and a real FountainGenerator constructor to test ordinary own/seed budgets, recency, Tier-7 selection and optional prompt rendering. Its unused voice object is made with `VoiceClient.__new__`. These are **canonical storage tests**, not fake-reader tests. They do not call `wake_one()` or `pop_reanimated()` or join an overwrite to complete retrieval. `tests/test_diversity.py` uses stubs for the inspected dormancy tests and patches wake/scanner/decay in the ClockRunner cadence tests. No fresh pass claim follows from this source review.

Exact open draft PR #102 at `2186e4f48ec9f0ef5f183fec3f610a74aec1ff2b` and #103 at `a3ffb808862546fbf88318e1fd91929129fe14f5` are reviewed as overlap. #102 proposes scanner/eligibility changes and its reanimation query test returns an empty fake-reader result. #103 tests canonical general context and other prompt channels under proposed eligibility changes. Neither inspected diff joins two original wakes to the complete current consumer with pathway multiplicities. Their changes are not adopted, approved or rerun. Full retrieved diffs and metadata are saved in `older-eligibility-pr-diffs.json`.

The read-only PR #506 ownership snapshot is in `ownership-and-remote-scope.json`. Metadata head is `ae34b1c6`, open, draft and unmerged; the initial body header is stale at `1e3dd15d`, with later updates naming `ae34b1c6`. The `web-g80-pending-20261130` marker remains the extracted-model worker's scope. Parent separately identifies `web-g76-trigger` as erosion/undo ownership; its exact literal marker is not present in this fetched body, which does not authorize taking that lane or clearing anything. Preserve every existing marker/addendum. Root must refresh live ownership before any later execution claim or publication. This document creates no remote claim.

The two remote search-result sets and four timeline entries returned by the connector are retained. This is a scoped duplication review, not proof that all branches or external work have been searched.

## Actual object graph and deliberately synthetic setup

After source/observer review and root acceptance, create a new temporary data directory with the original `init_all()`, original canonical schema/migrations and original seeded beliefs. Construct actual Reader/Writer owners for all six canonical databases, retaining their worker handles for drain and close. All state writes and observer reads use those canonical APIs; no custom SQL adapter or direct database driver is substituted.

Use a real `FountainGenerator` constructor and a real `VoiceClient` constructor. The voice request function is a rejecting guard because this protocol requires zero voice/model calls. Pass the same actual beliefs Reader and Writer to both `wake_one()` calls and the generator. Pass actual sense/dynamic owners and the actual conversations Reader to the generator. The conversations Reader is required so the original governor query is exercised rather than skipped through an absent owner.

This is a bounded constructor graph, not `run.py` boot or `build_fountain()` execution. Use the canonical beliefs Writer directly, as the existing retrieval fixture does; the boot-only TaggingBeliefWriter wrapper is absent and this difference must be recorded. Fixture inserts are explicit test-state setup, not a production crystallizer or tag-generation producer. Wakes and the full consumer's expected non-belief writes use the same canonical Writer directly. The unused optional crystallizer, problem memory, world bridge, condenser, mode state, drive emergence, coherence gate, competing drives and metacognition may remain absent. Set `erosion=None` explicitly: actual erosion/undo behavior is a separate owned lane and is not characterized or credited here.

Preserve every originally seeded belief and all seeded values. Add exactly two fixture-owned own-content rows through the actual Writer, using actual allocated IDs, not hardcoded IDs:

| Label | Content | Source | Tier | Confidence | Branch | Locked / paused |
|---|---|---|---|---|---|---|
| A | `Fixture amber memory 17 remains available for ordinary retrieval.` | `fountain_insight` | 6 | 0.7 | `fixture-g80` | 0 / 0 |
| B | `Fixture cobalt memory 29 remains available for ordinary retrieval.` | `fountain_insight` | 6 | 0.7 | `fixture-g80` | 0 / 0 |

Record the complete persisted rows. Use actual current `time.time()` values for creation; do not retime existing rows, patch clocks or claim these are naturally old beliefs. Require there are exactly these two own-source candidates in the constructed fixture. Both fit the original ordinary budget of seven, per-source cap of three and per-branch cap of two. The observed own-row order is retained without imposing a created-at tie order.

Add exactly two rows to canonical `dormant_beliefs` through the same Writer: A score 0.9, B score 0.8, `reanimated_at=NULL`, `last_active_at` equal to each fixture creation value, and actual current `flagged_at`. These are **synthetic eligibility facts**. The unequal scores deliberately provide a discriminating selection order. They are not outputs of `DormancyScanner`, naturally aged records, or an approved eligibility rule. Running the scanner would require a different cohort of at least ten candidate rows and would expand the question; it is not part of this protocol.

After construction, exactly two real wake calls and two real complete retrieval calls are allowed in the measured sequence. There is no setup `pop_reanimated()` or extra wake used as an observer. Observe the pending global by copying its value without mutating it; preserve the original return objects and native rows at all pass-through boundaries.

## Fixed sequence and outside-catch oracles

1. **Baseline and ownership.** Save initialized and constructed full logical stores/schema, constructor I/O and state. Require the process-local pending slot initially `None`; do not overwrite a pre-existing candidate. Record the exact shared owner identities. Require canonical `genius_tags`, residue and HOT-observer reads can succeed on the actual initialized schema. Model/network/embedding attempt lists must start empty.

2. **Original wake A.** Call the unmodified `wake_one(shared_writer, shared_reader)`. Record its complete return, the exact canonical SELECT result, the real UPDATE parameters/return, and the full stored row before and after. Require the returned row corresponds to the unique highest score A, the persisted mark is the actual original timestamp within its call interval, and `_pending_reanimation` is the same object returned by the original function. Exactly one dormant row must change; no belief row changes.

3. **Original wake B without consumption.** Call the same original function once more. Require it selects B because A is now marked, persists B's actual timestamp, and replaces the pending object with its own returned row. Preserve A's mark and both belief rows. Record pending A before and B after. No extra `pick_dormant()` or selector call is needed to prove the state.

4. **Complete retrieval at fixture counter 20.** Set only the generator's `_total_fires` to 20 as an explicitly synthetic cadence control, retaining the constructor value for restoration. Call the original complete `_retrieve_context_beliefs()` with its default own/seed budgets, seven and two. Do not extract, reimplement, replace or prepopulate its result list. Require the original governor's healthy recent `genius_tags` query returns `[]`, which leaves its source-selected cadence at 20. Observe exactly one original `pop_reanimated()` returning B and clearing the slot, followed by one healthy exact ID lookup for B. Capture all ordinary/seed/residue/HOT queries and complete native returns. Outside the source catches, require the ordinary query returns A and B, no unexpected own rows, two actual seed rows, empty residue/HOT contributions, and a returned list beginning with the six-column dedicated B projection, followed by the actual ordinary A/B rows and the actual seed rows. Expected list length five, A multiplicity one, B two. The two B projections can have different column sets; retain them in full.

5. **Complete retrieval at fixture counter 40.** Set `_total_fires` to 40, again explicitly synthetic. Call the same original full method with unchanged default budgets and unchanged stores except legitimate first-call effects. Require a second healthy empty governor query, one original `pop_reanimated()` returning `None`, no dedicated reanimation ID lookup, ordinary A/B once each and two actual seeds. Expected list length four, A and B each once. No retry/wake, manual pending reset, restored mark or fixture repair is inserted between calls.

6. **Closed state and cleanup.** Both original marks remain persisted and both complete belief rows are unchanged from setup. All originally seeded beliefs remain unchanged. Pending is `None`. Capture complete generator state and all stores before closure. Drain and close canonical Writer workers, record queue state, and perform a final canonical Reader-based logical/schema audit with main database hashes before/after readback. Retain sidecars without claiming their lifecycle is byte-invariant. Restore all instrument changes and verify them as described below.

Only the assignment to `_total_fires` is a cadence control; it does not mean 20 or 40 fires happened. `generate()`, `_generate()`, `_build_prompt()`, readiness evaluation, `notify_fire()`, ClockRunner ticks and background DiversityLoop do not execute. A named original-function profile and the observed transport boundary must establish zero calls on these excluded paths; source absence alone is insufficient for an execution claim. The separate ClockRunner-local `_reanimated_belief` / `get_reanimated_belief()` slot is not this module-global pending consumer and remains untested.

The initial two fixture beliefs plus two dormant records are declared setup writes. The two `wake_one()` UPDATEs are the actual producer writes under study. The full consumer can perform the original empty-residue reaper DELETE and change `residue._last_reap` at real time. Capture those effects, all constructor migrations/reapers and any original logs. With only two ordinary rows selected, no oversampled-unpicked residue should be saved. Do not stub residue merely to make it quiet; healthy empty reads and actual Writer observations must establish this outcome. Erosion is absent, so no use-count transition is credited.

No exact wall-clock equality, cross-run seed identity, full returned-list hash or diagnostic timestamp equality is required. Validate actual timestamps against their recorded source call bounds and stored parameters. Preserve all random seed choices and all raw differences. The narrow comparable semantic projection is only the stated pending/lookup/cohort multiplicity/store-invariance relation, owner identity relationships and verified cleanup scope. Compare the relationships (for example, the generator and wake use the same Reader), not literal process-local object IDs across runs. Retain raw object IDs separately alongside the logical owner labels and relationship checks; they remain raw process-local evidence.

## Observation, error handling and containment

Use pass-through observers that invoke the original Reader/Writer/functions and return their exact original objects. Record operation, phase, SQL, parameters, native result rows, success/exception, and source caller. Separate fixture setup and observer full-store reads from the two wake calls and two consumer calls. Count original source entries with code-object profiling; an installed wrapper or preserved binding is not evidence that a method ran.

The complete retrieval method catches failures in several branches. Assertions inside those catches could themselves be swallowed. Store exception/guard/observer events and validate them outside the source call. A healthy empty SQL result must be observed as a successful `[]`, not inferred from an empty returned candidate list. Refuse a run with a canonical central-query error, unexpected model/network/embedding attempt, unclassified side effect or incomplete observer. Record original error-channel events and logger records separately. If an optional constructor fallback occurs, retain it explicitly and assess its effect before claiming the central result; do not fabricate schema or silence original diagnostics to obtain a clean run.

Use an isolated error-channel destination with original `errors.record` and disk functions preserved. The inherited helper's legacy execution flag is only binding-preservation evidence; actual profiles establish invocation counts. Do not require fabricated ERROR/DEBUG records if this narrower consumer naturally emits none.

Before runtime import, remove inherited `NEX5_` and `NEX_` variables in the disposable process, then set only the temporary data root and `NEX5_SCHEMA_TRIPWIRE=1`. This is declared fixture configuration, not a deployed flag change. It leaves associative recall, edge weighting, optional Stage-TOM narrative/background quality loops and tag feedback unarmed by their source defaults. It leaves the original governor enabled so its healthy query runs. No clocks, SQLite randomness, Python random draws, native cursor results or source SQL are patched.

Guard model transport, Python socket entry points and embedding entry points. The chosen path does not require an embedding/model result; do not substitute vectors or a fabricated generation to continue. Redirect only the generator's exact `/tmp/nex5_retrieval_history.log` diagnostic file to the private work directory while preserving normal file behavior. Save its full contents and all open observations. Snapshot the complete runtime inventory, including ignored entries, and the explicitly identified external paths before/after. Describe this as named-path containment, not universal host monitoring.

Destination preflight must reject the established three occupied/unsafe output conditions before helper/runtime import or mutation. A clean exact-head/source-pin check precedes actual execution. Source review and freeze precede the first measured runtime. A failed attempt must retain its frozen source/hash, command, full partial evidence and exit; a corrected instrument receives a new identity and independent review before retry. No failure is silently turned into an additional accepted observation or variant.

### Restoration requirement learned from the previous study

Save and restore `_pending_reanimation` and `residue._last_reap` explicitly, preserving original object identity where relevant. Do not call original producer/consumer functions to clean them up. Restore the synthetic generator counter and check all other constructor/fire state that the measured methods should leave unchanged. Drain real workers before final checks. Restore instance observers by deleting observer-created own attributes when resolution originally came from the class.

The previous frozen G-59 driver recorded a root-only late import whose `from substrate import connect` captured an observer wrapper after a one-time alias scan. Its tracked-binding booleans did not prove restoration of that new alias. The additive qualification is `problem-close-fountain-evidence/lazy-connect-alias-restoration-qualification.json`, SHA-256 `89c53592042d7c71c3d8488550fe50dc425633721d9fba65bdf8f112924c9924`. Preserve that historical limit; do not modify or rerun its driver.

Every installed observer and guard wrapper must be inventoried by identity, including canonical connection, function, model, embedding, network and file guards where used. Before instrumentation, save attribute existence, the original own-attribute value and the resolved original identity for each instrumented module, class and instance. At cleanup restore those identities and delete any instrument-created own attribute that was originally absent, preserving original class-method resolution. Verify a restored bound method by its underlying `__func__` and receiver `__self__` identities together with original own-attribute presence/absence, rather than comparing the transient bound-method objects returned by two `getattr` calls. Record the checks rather than infer success from an emptied tracking list.

Inventory aliases introduced by subsequent imports that capture any known wrapper, restore the correct original binding (or explicitly restore/remove a newly introduced module), and perform a final census of the globals of every loaded runtime module whose file is inside the pinned checkout. Verify that no global in that measured namespace holds a known installed observer or guard wrapper. Retain the exact modules/globals examined, late aliases found, restoration actions, original/restored identities and any module lifecycle changes. Also check the individually instrumented external module/class/instance attributes, such as socket guards. This is a measured namespace and touched-attribute restoration claim, not universal restoration of every object, closure or local variable in the process. A statement about a flag-disabled function remains source-established unless its actual entry/return is observed; do not inflate profiles to cover uninstrumented lazy imports.

## Reviewable evidence and limits

The eventual complete evidence should include the frozen protocol/instrument/helper/source pins, exact command/environment, full canonical initialization and constructor effects, every setup/wake/retrieval/observer I/O, pending before/after values and identity relations, complete returned lists with native row types, all logical/schema snapshots, closed-store checks, error/log/guard records, full runtime/external containment, restoration identities and retained failure artifacts if any. Independent and root executions must use fresh exact-head worktrees and destinations on the same frozen bytes. Compare every raw leaf; classify justified clocks, paths and random seed choices without deleting differences or claiming universal normalized equality.

A successful result would characterize two sequential wakes and two complete retrievals in one fresh isolated canonical cohort. It would upgrade the earlier extracted append boundary and show how the ordinary path changes interpretation. It would not establish a naturally produced dormant cohort, a deployed schedule or counter population, a crash/restart outcome, a post-pop failure result, concurrent race frequency, lifecycle eligibility, prompt text/model delivery, model reliance, production benefit, a required delivery contract or an approved repair. G-80 stays open for its broader contract and durability question.

This proposal is saved for root review. No implementation, experiment, additional test variant, repository edit or remote action has been performed for it.
