# C15-D1 — conflict-resolution pause and consolidation eligibility (2 December 2026)

Phase 0 only; advance card shared continuity ledger revision 792; measured receipt revision 794. Runtime source pin #505 997d8dac1a2272ba2a8219f2a966a1bda84abba8. Prior §100–106/#486 and C14-D4 credited; AUD-090 paused-consolidation source candidate tested without repeating previous metadata comparisons. Question: does the actual committed conflict pause isolate the same belief from both promotion paths? Benefit: establish what pause means for suspect sensor beliefs and their subsequent cognitive eligibility.

## Source and experiment

Harmonizer.resolve (harmonizer.py e72008ec, stripped spans 307–347, 463–524) commits pause before selecting held-tension or retirement. Original undo.py 53186fdd; world_consolidation.py 192550c2 selects unlocked, nonretired T7 without paused predicate; PipelineHooks 6750bb42 excludes paused; promotion.py 035f89c3 spans 20–43,69–189 does not guard paused in its actual corroboration transaction. Exact ordinary eligibility query from retrieval.py aa3eeb15 excludes paused and tier>6. WorldModel factory a7647f8a L87–105/250–265 and tracked launcher e357073f L225 source-confirm shared promoter and conditional consolidation reachability; G77 wrapper caveat remains.

Two separate processes each ran three disposable matched cohorts, three T7 belief rows at count2. IDs1/2 conflicting text, ID3 active control. Actual selected Harmonizer.resolve(1,2), real pause undo, synchronous interposition after committed original undo write, original armed WorldConsolidator.tick versus matching PipelineHooks.on_pipeline_event versus dry consolidation, real corroboration transactions, original held-tension completion. Original clocks. Explicit fixture flag NEX5_HELD_TENSION=1; no default retirement claim. Synthetic embeddings (equal vectors), metadata magnitude .8, partial schemas, raw archived canonical Reader/Writer, erosion absent, isolated namespace/environment, contained diagnostics. Full boot/factory not executed.

| Condition | IDs promoted during pause | Paused IDs1/2 tiers while paused | Exact ordinary eligibility after unpause |
|---|---|---|---|
| Armed consolidation | 3,1,2 | 6,6 | 1,2,3 |
| Matching pipeline hook | 3 | 7,7 | 3 |
| Dry consolidation | none | 7,7 | none |

All six resolve calls return held_tension. Pause flags 1,1,0 during consumer; all 0 after resolution. Four original undo rows, one held tension and one harmonizer event per cohort. During pause eligibility [3]/[3]/[]; promoted rows reset count to zero; others retain 2. All active controls discriminate. Exact eligibility SQL only, not full retrieval ranking/model request. This is controlled synchronous scheduling, not observed natural concurrency.

## Verification, benefit and remaining questions

Eight stripped spans and eight full archived Git blobs verified. 12/12 closed DB integrity checks and fixture table readbacks. Native archived ConnectionLedger DECLARED→SOURCE_CONFIRMED→TEST_WRITTEN→TEST_PASSED for both runs, criterion C15-D1-ConflictPause; it records evidence, not test execution itself. Native RDO and Recursive Extrapolator unavailable, linkage open. 167 raw differing leaves retained: at60, last_promoted_at24, last_referenced_at24, promotion_log24, created_at19, ts9, timestamp7. Changed numeric timestamps checked within actual execution interval; nested promotion logs agree on event/from/to and differ only in ts. No byte-identical receipt claim. Independent replay, full checkout, repository-wide scans and live behavior remain open.

A–E: pause producer, consolidation/hook eligibility difference, actual tier mutation and post-unpause eligibility observed, no remedy selected. The result demonstrates bounded preservation of ordinary exclusion during pause but not universal promotion exclusion. Reversed outcome would have supported an effective promotion guard. No factual corroboration, defect policy or safety guarantee inferred. Next question: do actual later held-tension reprice/resolution readers use those changed tiers to alter a decision, or is the demonstrated effect confined to ordinary eligibility? Check existing coverage and ownership; do not retest known paths.

Full archive nex-c15-d1-conflict-pause.tar.gz SHA256 9827a5351b80c233234e1f6793eb78d1d869b8d3514761911236259d1a005324, 68/68 manifest entries checked, delivered separately in conversation. Manual-owner integration pending; preserve §202 reservation and all other workers.

Prior C14-D1 independent archive audit: 84/84 manifest entries, eight full Git blobs, eleven separately refetched stripped source signatures, 18/18 archived canonical Reader copy integrity checks, 48/48 fixture table readbacks; original DB bytes unchanged. Both IDs1/2 producer fire/correct after restoration with expectation unresolved. Not a producer replay or extra DEV credit. Review archive SHA256 fc21e75035996f07c08f02027f24786de177416cfb9371fe77d733105146d457. Exact prior publication ec70bee8 CI run46889260706/job143488599328 success, actual merge2923ea0d4f487ef617798ecd1420433e70192b3f into a5648e35, 3079 passed/7 skipped/5 xfailed/86 subtests in205.61s. Separate from standalone C15-D1 experiment.

No production, hardware, flags, prompt/schema, merge, policy or Gate 0 changes.
