# G-95 — F-write failure versus accumulator flush evidence (30 November 2026)

**Bounded owner:** scheduled Phase 0 continuation, source-extract lane; no numbered section reserved. Local isolated directory; no other worker's checkout or marker touched. Scope completed; actual canonical follow-through is unassigned. PR #506 remains draft. Work §202, Warrant and G-83 and Web G-67/G-80 scopes remain separate.

**Runtime source pin:** `997d8dac1a2272ba2a8219f2a966a1bda84abba8` (#505), inspected at this exact ref. Prior cross-stage trace and remediation study (29 November) establish the unconsumed flush and distinct Stage-3 hook; this study asks a different question: can an ordinary F log failure leave identical accumulator entries and an identical later flush INFO while F returns 0 and the post-F hook receives nothing? No concurrent lost-update replay, actual feedback implementation or change to G-95 policy.

## Executed scope

Five source excerpts were manually transcribed and verified against the connector-returned pinned text by length and FNV-1a over Unicode code units (not a cryptographic byte-identity proof). The runner contains those excerpts. The source blobs were:
- `theory_x/stage2_dynamic/membrane.py` blob `650f3a62f41726424a77220d696ed9a24d3173e7`: complete Membrane class, 2117 characters / 5f03abc4.
- `theory_x/stage2_dynamic/pipeline.py` blob `fbac28e96ffc34dbf59c60242d3ac635835e6e06`: _log_event (545 / f5fd5d80), step_F (600 / 24c2019f), run_pipeline (1732 / 6fa837da).
- `theory_x/stage2_dynamic/__init__.py` blob `b1740d7957953ca06b54133f67af821bdc76200e`: _accumulator_loop (968 / 3d391538).

Original F, pipeline orchestration, log arguments, accumulator methods and one direct worker iteration run; the original A–E functions, Bonsai implementation, Writer/Reader, diagnostic sink, Stage-3 consumer and scheduling are **not** executed. A–E are explicit adapters with fixed branch magnitudes 0.6 and 0.8, bypassing real aperture scaling. The Tree logs calls only, Writer records attempted/successful calls in memory and refuses exactly branch B's F call before recording success. These are not SQL commits. The virtual clock is fixed at 1000 for this model. Stop is a one-iteration fixture. A pass-through tap retains the complete returned batch, then is removed. The first iteration's cadence refresh is called on the synthetic Tree. The namespace source label changes from pipeline to dynamic between the separate calls. No real time, thread, DB, model, HTTP, native client, environment/flag change, or host state is exercised. The three cases use fresh objects; the final healthy case removes the fixture fault, not an autonomous retry. No production code changes.

Five explicit baseline accumulator entries at 0.99 plus the two F inputs create seven entries at total weight 6.35. The ordinary worker applies 10% decay before threshold checking, so all seven remain above the per-entry removal cutoff and total 5.715 (floating representation retained). It then clears the accumulator. The row has an explicitly empty provenance and a nonempty stream.

| Observation | Healthy | B F-write refused | Healthy control |
|---|---:|---:|---:|
| Return from run_pipeline | 2 | 0 | 2 |
| Tree attention calls | 2 | 2 | 2 |
| Attempted log calls (B/D/E/F) | 8 | 8 | 8 |
| Successful adapter log calls | 8 | 7 | 8 |
| Successful adapter F calls | 2 | 1 | 2 |
| Post-F hook calls | 2 | 0 | 2 |
| Pre-worker accumulator entries | 7 | 7 | 7 |
| Complete flush batch length | 7 | 7 | 7 |
| Post-worker entries | 0 | 0 | 0 |

Both complete pre-worker arrays and all complete returned batches match between healthy and fault. Both F attendance calls reach the Tree adapter before the exception. F A's successful adapter record remains, yet the entire pipeline returns 0 and no hook fires. Fault diagnostics retain the caught pipeline error in addition to the same worker INFO “accumulator flushed 7 entries”; the healthy cases have only that INFO. The empty provenance also yields empty accumulator source for both new entries; the F log and healthy hook use the stream fallback. Therefore the batch count alone cannot certify F log or hook delivery, nor does its source field necessarily carry the same fallback label as F. This is a controlled extracted-source observation, not a real failure incidence or causal claim about actual belief corroboration.

## Complete receipts and replay

[Archive](experiments/membrane_flush_f_write_boundary_2026_11_30.tar.gz) contains the runnable probe and both complete raw JSON outputs. Two separate local Python runs exit 0, all assertions pass, and the complete 24,697-byte outputs are byte-identical (SHA-256 `b422dbc5ae8323bc97c39a02fce8d025d7c32eff04e9ffeee21c3d23958e2d7b`). Driver 9,809 bytes, SHA-256 `b1653195c2ea06af3a57a9dc2748ea78cfcd40fad7b0430f2fb96c2a407c74ac`. Archive 4,580 bytes, SHA-256 `c3994a5e7fd47f2423f42b76152dcb5dda90b0a883b00fcfe34816af0fb8fd64`, local Git blob and uploaded blob both `03e0ee6692f43ed42baeb3dabad5919febacdad0`. Extract in a fresh temporary directory; run `python probe.py > fresh.json`, compare with first.json. No independent reviewer or separate output-refusal test is claimed; the harness itself only prints JSON and creates no output file. No runtime checkout was present in this execution environment. It is a narrower source fixture, not a full application experiment.

## Source-only adjacent path and next test

The original _sense_poll_loop at the same pin calls run_pipeline, ignores its return, then assigns last_id, increments _pipeline_runs and reads_since_save, and saves the cursor after 50 reads (also at shutdown). The extracted experiment does not run that loop. Thus a caught F failure returning 0 is not, by itself, a source-level stop/retry signal to that caller. Do not infer a live cursor advance from this fixture.

Next distinct canonical protocol (not executed): in a fresh isolated exact-runtime checkout, create real Sense, Dynamic, and Beliefs owners and boot-like Stage-3 hook; use a source-derived two-branch fixture with an ordinary successful control and a single precisely targeted pre-delegation F-log refusal. Retain original A–E, Bonsai attendance returns, actual canonical F rows, accumulator entry identities/weights, complete hook invocations and caught diagnostics. Drive one original controlled _sense_poll_loop iteration and separately one original accumulator iteration, with explicit no-thread/stop adapters if needed and real clock roles preserved. Check cursor persistence, actual belief effects and post-close complete stores, not just F count. Require a fresh healthy control and full independent comparison. This protocol needs source review and clean runtime availability before execution. Do not assume hook threshold reachability without checking the actual fixture. A zero return, persisted cursor, flush INFO, successful attendance and belief corroboration are distinct observations; no new contract, replay semantics, atomicity, feedback implementation or repair is selected. G-95 remains OPEN / contract unknown; no Gate 0 change.

Separate CI: predecessor `6165b8a362db868db69c697ac9e925ffbbbeba47` job 142127833585 / run 46497956761 was read in full by this continuation: actual synthetic checkout `aa74dcba3c201fa18d3bab25f84543de8da28b1d` into `a5648e35ba71a949259a50a898845f66ec834431`, 3079 passed / 7 skipped / 5 xfailed / 86 subtests in 166.49 seconds, zero deselections, sandbox/baseline/map 30/0/12/2 passed. Prior §201 run 46489666259 / job 142098518991 independently re-read: actual merge `cd9423d0fe7035f557d8ef4eae71b393df70b051`, same base and counts, 263.57 seconds. Current parent G-73 head `801db2d05bda6497c0a93ff82cbedf815c8acf5e` published while this fixture was being executed; its CI is not claimed here. All these full-suite outcomes are separate from the six extracted observations above.
