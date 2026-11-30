# G-76 — Provenance erosion: contribution versus trigger

**Date:** 30 November 2026. **Authority:** Phase 0 only, Gate 0 pending. Existing G-76 founder question stays open. No runtime changes.

## Source and existing evidence

Runtime locator #505 `997d8dac1a2272ba2a8219f2a966a1bda84abba8`. Fetched exact full bytes of `theory_x/stage3_world_model/erosion.py` (Git blob 93a80b9105d7510c58f793e40cecbb1364832d5b) and `undo_log.py` (53186fdd3305f79b72c0a65775618964431f96d9). Local copied bytes independently match these Git blob IDs. Erosion lines 46–55 increment use, 57–66 increment reinforcement; both invoke _erosion_check (68–109), whose readiness predicate compares reinforce_count and skips protected/locked rows. Successful advance resets reinforce_count, increments confidence up to 1, then invokes real log_undo source, which writes separately and catches its own exception. Alternate erosion_pass (111–174) uses keyset scan and same counter. Promotion.py blob 035f89c34d0bd9391bc531107f7689f14a529042 corroborate (118–187) invokes erosion.record_reinforce only after successful tier promotion; no promotion execution here. Earlier G-76 caller inventory and §194/§199 retrieval usage evidence retained; no new complete caller inventory. Existing tests/test_erosion.py blob 530191ab3252a632ec077eaed8988ae5a4819357 covers use/reinforce counts, normal threshold, protected sources, keyset, scan failure/recovery, per-row write fault. This distinct test asks whether a use invocation can trigger a ready threshold and recover an interrupted per-belief checker. Existing source claim that ordinary use does not advance must distinguish threshold contribution from trigger.

## Executed model

Exact whole module sources loaded in a separate process; synthetic two-table in-memory SQLite schema, synchronous Writer/Reader adapter, diagnostic tap substituted for real imports; real undo_log function executed against adapter; real system clock unchanged. No canonical Writer threads or init_all, complete DB schema, full app, background loops, host, actual retrieval/promoter or model. One-shot fault on first read_one in the selected case, before SQL delegation; original error caught by checker. Each case starts with one synthetic belief with confidence .6 and indicated reinforcement; one fresh connection per case, closed in finally. Complete before/after tables, SQL, params, read results, write rowcounts, returned result, diagnostics, timestamps and final snapshots retained. Assertions run outside source catches. No stdout redirection performed by driver: use new output paths only. Source copies have .py.txt to distinguish evidence from runtime/test collection.

| Case | Input and action | Observed final use/reinforcement/stage/undo count |
|---|---|---|
| Below threshold | R9, eleven uses | 11/9/external/0 |
| Positive reinforcement | R9, reinforce once | 0/0/nex_absorbed/1 |
| Ready use | R10, two uses | 2/0/nex_absorbed/1 (first use advanced) |
| Interrupted checker | R9, reinforce; one read fault; use | after fault 0/10/external/0; after use 1/0/nex_absorbed/1 |
| Alternate periodic pass | R10, pass | 0/0/nex_absorbed/1 |
| Locked | R10, use | 1/10/external/0 |
| Protected source | R10, use | 1/10/external/0 |

Successful transitions reached .62 confidence and wrote exactly one eroded undo row, with cause_ref reflecting checker versus pass. Error tap retains one expected exception in interrupted case, no unexpected errors. Two full same-environment runs: seven cases, nineteen operations each, exit 0; no independent reproduction claimed. Comparison retains all 28 raw leaf differences and accepts only actual start/end, undo at or matching SQL timestamp position, each within the corresponding case clock interval; zero stable differences. This validator is bounded, not a proof of all possible source equivalence. Raw timestamps not normalized away.

## Reproduction

Archive research/experiments/erosion_trigger_counter_source_model_2026_11_30.tar.xz (SHA-256 d27c354156dbcee4b3c9a2e5025b8740ed1974a75cd837f2a91db69303b08cc4; Git blob 7136d67463762ad1ea02970f227add1cc95c2c3b). Extract into new isolated directory; run `python driver.py.txt` to stdout or redirect into a new path; do not overwrite included receipts. `python compare.py.txt` validates the two included receipts; first.json SHA256 8c9f1d24812bd62b8aff365161f6f833d97e3ebc0d3388d874b40da88cef55c3; second.json 3b60d4fd73056ab4766fb6b9d13684d7bf20c3ecd13b83f670a4d2c514739925; comparison.json 6569a940b686885da076561f37819bd5ac87cab941396e14c21f59247894d8aa.

## Boundary and next actual task

The three known workspace checkout/venv locators are absent here; direct network clone had DNS failure and Flask is unavailable. Exact full module source model is useful but not a canonical application fixture. Next actual task: original canonical storage, original erosion object with one precisely scoped failing check Reader call after committed reinforcement and restored same Reader; subsequent original record_use; compare normal threshold, below threshold, ready use and protected/locked controls. Observe real undo storage/error, full row fields and actual callers separately. Existing §194/§199 usage tests must not be duplicated or retroactively reinterpreted. No production occurrence, desired semantics, repair, policy or host prevalence established. No change to frozen authority, schema, flags or phase.

Previous G-83 publication CI 46457924515/job141985889389 completed on merge 7b8926e85aed7964009a8a5d50d21beb9b340e60 into a5648e35ba71a949259a50a898845f66ec834431: 3079 passed/7 skipped/5 xfailed/86 subtests, 178.20s, zero intentional deselections, baseline/map pass. This is parent CI, not these standalone model runs.
