# DA50 — Conditional per-fire activation attribution (2 December 2026)

Cycle 6 DEV3, Phase 0. Source #505 997d8dac1a2272ba2a8219f2a966a1bda84abba8; initial PR506 head b33c27903a564de2dd7dc27a1215ccba24160dd3. Advance card in shared ledger block 254c42c5-a628-409b-92de-4a1e936b0f90. Prior DEV49 established persistence divergence/recovery, not ID attribution.

## A–C: Trace, connection, measured effect

CompetingDrives.compute_now (624–693) discards canonical Writer.write's inserted ID and reads latest activation ID. Original Fountain generator captures returned ID at 1780–1787; link helper 1379–1394 reads latest event and invokes attach_event (695–704). Five link call sites at 1542/1904/2083/2589/2882. run.py 508–520 and 764 instantiate/wire CompetingDrives; GUI source had no matching constructor. Background _tick_once does not create per-fire activation. Existing test_competing_drives.py 283–295 covers serial cases; default-branch connector code search returned no hits, not exhaustive. Natural second concurrent producer/reachability unestablished.

Two disposable cohorts: selected original CompetingDrives constructor, selected sense/weight/tension/compute/state and attach methods; canonical Reader/Writer, partial schemas, 11 fixed unrelated metrics, synthetic sense rows. A inputs and synthetic event 42 held fixed. B has a distinct fixed open-problem metric. Explicit pre-read intervention invokes B.compute_now after A's real insert commits, before A's latest-ID read. B has separate Reader and shares Writer. Original link helper runs on fixture object. Writer tap returns original values.

| Cohort | Writer insert IDs | A returns | B returns | Stored event IDs by activation ID |
|---|---|---|---|---|
| Serial | 1 | 1 | absent | 42 |
| Explicit interleaving | 1,2 | 2 | 2 | null,42 |

A coherence 0.222222 in both; B activation coherence 1.0. Only fountain_event_id changes during link; pending ID clears. No central diagnostic records at measured checkpoints. Two same-environment runs: 6 original compute calls, 4 original link calls, 12 closed-store integrity checks, 4 complete activation readbacks. Matching stdout projection; 9 raw differences all timestamp/computed_at leaves, preserved, not full byte equality. Eight archived complete storage/Watcher/error blobs rehashed against existing pins, compute and link spans match; first run attach prefix checked, second entire attach span checked without changing its source. Native Watcher criterion DA50-C1 TEST_PASSED; native RDO/Extrapolator BLOCKED. Full application, natural overlap, real Fountain event producer, host, independent reproduction, complete repository scans and manual-owner integration OPEN. No new behavior, policy or remedy.

## D–E: Remedy authority and propagation

Conditional dependence on serialization confirmed; no deployed race established. Had A retained 1, close concern; measured mismatch instead warrants checking actual caller ownership/serialization before contemplating a change. Writer already supplies inserted identity. Could legitimate per-fire callers overlap? Settle with complete entry-point, scheduler and ownership audit. Could the separate latest-event read misattribute event identity even if activation identity is correct? Requires distinct source/contract check; do not conflate the two. Next Cycle6 DEV4 candidate: original problem lifecycle → operational pressure → actual drive eligibility. Reuse §199/200 and refresh ownership before testing; do not duplicate prior studies. No change to Gate0.

## Evidence and owner wording

Local reproducible archive nex-cycle6-dev3-50.tar.gz SHA256 3ef0896c5c42d82f6b0b490a95f841d083ceb5565612e67abdfc51a9368d58f3, 60 checked manifest members. Contains selected methods, adapters, native Watcher receipts, advance card, two raw results and raw difference list. Manual-owner wording: explicit conditional interleaving can misattribute an activation; actual concurrent reachability and governing contract remain open. No numbered supplement reservation. Parent CI 46796231707/job143170996172 verified from completed log: actual merge 41710e7d81e21fe3fb38fc5964904852e40e2ef3 into a5648e35ba71a949259a50a898845f66ec834431, 3079 passed/7 skipped/5 xfailed/86 subtests in 174.15s. This is not independent replay or new-head CI.
