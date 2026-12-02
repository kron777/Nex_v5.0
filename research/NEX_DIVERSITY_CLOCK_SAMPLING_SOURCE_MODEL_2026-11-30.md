# G-81: Notification counter and sampled consolidation watermark

30 November 2026. Phase 0 / Gate 0 pending. Distinct from active G-80 pending-consumer work and the actual G-59 prompt-only study. No repair or definition of a fire selected.

## Evidence scope

The prior G-81 audit identified four Fountain counter increment sites versus one notification site. This follow-up examines what a notification deficit or a coarse sampling jump means at the actual extracted clock scheduler. The canonical checkout and virtual environment remain absent; Git network resolution failed. This is an exact-source execution of two small Python excerpts, with deliberately synthetic producer totals, callback hooks and stop state. No full Fountain fire, actual DiversityLoop thread, real clock callback body, database, model, browser or host executed. No independent reproduction is claimed.

Source locator 997d8dac1a2272ba2a8219f2a966a1bda84abba8. The following blobs were identical at the pinned source and publication-parent head 11683e446c27003b57fad7e5bfa6afbfff497876:

- theory_x/diversity/loop.py: 186a1979283394a53154b609855b80f1fcfe0247. Extract lines 12–21 (counter and original functions); SHA-256 3a22d29a884bd46543b161ab54d3fca992829f5e06933fc6bffa64d916e3d71c, no terminal newline.
- theory_x/diversity/consolidation.py: 4449cf1b9e20912ed57d7a0a99b3ccef0879db3e. Extract lines 14–50 (thresholds, original constructor and tick); SHA-256 3212aab112d80eb170904a847c01898241fc5583173e943a94dfeb3560f40385, no terminal newline.
- theory_x/stage6_fountain/generator.py: 26061914b1dd80858c3568217cd1ef0c49ce2c51.

The source excerpts were separately retrieved by line-boundary extraction and compared to the instrument. Only the two excerpts execute; original function bodies are unchanged, callback methods are substituted after construction.

## Producer and consumer source map

Fountain increments _total_fires in substrate voice (1561), quiescent (1907), voice fallback (2592), and normal core pair path (2888). The first three return without the later notify_fire site. The normal core path can also return after its increment but before notification when shutdown is observed (2892–2893,2921–2922,2928–2929); notify_fire import/call is separately caught at 2930–2934. Thus even restricting the population to the normal path does not prove a one-for-one mapping; that is source reasoning, not measured shutdown or injected import failure.

DiversityLoop._run samples current_fire_count() after groove detection and dormancy scanning, and waits 60 seconds per iteration; this fixture invokes tick directly and does not measure that interval or the number of fires between actual samples. ClockRunner's fast/medium/slow thresholds are 20/200/2000 notifications since their last sampled watermarks. Each uses a single if, not a loop. The watermark is assigned the sampled input after the callback returns unless stop is observed. Fast calls decay, dormancy scan and wake_one; medium reads groove/branch summaries; slow calls GraderEvolver. _record writes consolidations with fire_count_at_run and catches record failure. None of these callback bodies or storage effects executes here. Fountain's reanimation consumer at 3821 independently tests _total_fires modulo the active cadence; no G-80 delivery or reanimation behavior is inferred from the scheduler observations. The prior G-81 count divergence remains an unresolved contract, not an accepted scheduling violation.

## Executed cases

Each fresh Python namespace starts the original extracted notification count and ClockRunner watermarks at zero. Calls to notify_fire are genuine executions of the extracted function; synthetic unnotified producer events increment only the declared fixture total. Each scheduled tick uses the actual returned notification count. Fast/medium/slow hooks record call type and input and optionally set a fixture stop flag, rather than executing original clock work. Full raw observations include each count, synthetic total, callback sequence, stop state and watermarks.

| Case | Observed result |
|---|---|
| Threshold controls 19/20/20/39/40 | Fast only at 20 and 40; repeated unchanged count does not rerun |
| 20 modeled Fountain outputs, 17 notifications | No clock callback until 3 more notifications; fast then at notification 20, modeled total 23 |
| Sample 41, then 60, then 61 | One fast callback at 41 (not 20 and 40); none at 60; one at 61 |
| First sample 2000, then 2000, then 2020 | One callback for each band at 2000; none on repeated sample; fast only at 2020 |
| Stop set by fast hook at sample 200 | Fast hook called, all watermarks remain 0, no medium/slow; explicit test-only clearing of stop and same-count tick calls fast and medium, then watermarks 200/200/0 |

The jump results establish coalesced scheduling at sampled counts, rather than replay of each missed threshold. The stop result establishes that completion of an instrumented callback is not by itself a watermark advance if stop is observed. No production stop is cleared, no real action retry/idempotence guarantee follows, and no conclusion about whether the intended cadence should be catch-up or coalescing follows.

## Reproduction

Archive research/experiments/diversity_clock_sampling_source_model_2026_11_30.tar.xz contains probe.py, both raw receipts and the existing-output refusal stdout/stderr. In a fresh directory run python probe.py new-output.json; do not reuse a destination. Two local runs, five cases/15 observations each, complete 3,740-byte receipts byte-identical SHA-256 7ca299a69e65720757f82c97a71a37837d9f44f542a379b5ef1ce0ce61926257. Probe SHA-256 53d05d8054dc4d6a744830dcb84c0928e6af0642fc68dfd95050ce2e44687e85. Existing-output attempt exits 1 (FileExistsError) without modifying the original. Archive SHA-256 a463e6ca434b6cefcc8ec6016515d7ee19fed963cb7701475a9e2f136e177c94; local and remote blob c685f4d1c1e257769482ab99ada2939265a58ef2. Synthetic explicit counts contain no real clock leaves; no volatile telemetry has been suppressed. No runtime files touched.

Publication-parent G-74 CI run 46472346162 was in progress at observation; no completed counts claimed for that head. Earlier ae34b1c6 completed log and exact merge/counts remain recorded in the G-74 report. CI does not execute this standalone archive.

## Next actual boundary

In an isolated canonical exact-runtime checkout, use original Fountain paths and original ClockRunner notification/clock owners, measure event rows, increments, notifications and actual recorded consolidations in paired ordinary/early-return controls; separately measure a controlled sampling gap without relying on real elapsed time. Keep G-80's pending-consumer ownership and active §200 separate. A delivery/fairness/cadence contract and live-host rates remain UNKNOWN. No remediation, flag, schema or authority change. G-81 remains OPEN.
