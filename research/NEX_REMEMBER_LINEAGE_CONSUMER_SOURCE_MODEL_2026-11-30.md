# G-55 — RememberLoop returned parent IDs versus lineage/scorer consumers

30 November 2026. Phase 0 / Gate 0 pending. Separate unnumbered addendum; Work §200 remains reserved. Extends existing G-55 source finding with an executed producer-to-consumer contrast rather than repeating its persistence tests. No production or policy selection.

## Source and scope

Pinned exact runtime 997d8dac1a2272ba2a8219f2a966a1bda84abba8 and starting documentation head acd8c7d43005904ee6678f97c25ad7e410e5d46c. Source blobs matching both:
- theory_x/life/remember_loop.py: 9641a4a9150435b9e7b5f966cc6bded21f5bdf09; exact lines 25–157 excerpt Git blob 03fdda459d0f1719c6a057ac5e884b697b74140e.
- theory_x/diversity/lineage.py: cf11748f51cc97f24c1d11eb687e24234b210f1c; exact lines 57–62 excerpt 07fd750516484fc517efb1f2510b9d1a801791b4.
- theory_x/stage_warrant/warrant.py: 1c7dba3f745b84e55a8598e265d3f08b27249521; exact lines 60–210 excerpt a84809d6dd7954248efd0c870a3c1e483860a63e, reused from G-54/G-75 source fixture.
- theory_x/tag_protocol/writer_wrapper.py: b015c095b04a4a69c1b879f66e0d3e09ec10f145.
- tests/test_remember_loop.py: efb172fb66aabd98e55b28738b08a59b7855bc7e.

Connector-derived exact source slices match all local excerpt hashes. Source also inspected substrate/schema/beliefs.sql (44a3f95dbf4c522d84dd030c9c825afffe760b6b) and substrate/init_db.py (494d0a86d2fc42053fd3005d6a6b4e19c376d262), which adds tags via migration. Writer.write returns lastrowid by source (788e7da09d3790a56317afa1f9a084a0e0d080fc). Normal run.py wraps beliefs Writer (8ebe33c251e874b16107428eb4e92cf6301a4621); wrapper returns inner.write immediately for caller-supplied tags, before its tag generation and intake probe. This is source-established, not an executed wrapper assertion. The RememberLoop INSERT supplies tags='[]'. Existing RememberLoop tests stub composition and check ordinary persistence/cap/duplicate handling; this new probe executes the original composition function and measures the separate ancestry/scorer readers. Source shows no original tick lineage write and a return/log with old and recent IDs; no normal boot activation established by prior backlog. Existing lineage producers record synergy or reference; this control does not select either relationship as the correct policy. Warrant reads all belief_lineage rows for parents and use timestamps, with branch-based independence and distinct-day sustain. It does not filter relationship. No other consumer is assumed absent.

Runtime checkouts unavailable (/workspace absent, Flask unavailable, direct git ls-remote DNS failure). Only exact excerpts are executed with partial synthetic in-memory SQLite schemas, Reader/Writer adapters, VoiceRequest and Voice stubs, excerpt-local fixed time, and tapped logger. No actual canonical owners, real model/HTTP, original wrapper, full modules or background loop. No claim of actual host operation. One eligible old and one eligible recent row make the original RANDOM() queries deterministic in this case without changing the SQL.

## Executed producer and downstream positive control

Fixture old T6 id1 systems created T-8 days; recent T6 id2 cognition created T-60 seconds. One pre-existing raw non-identity retrieval for id1 at T-1 day supplies one prior sustain day. At fixed T:
- Baseline: scorer has both parent scores; old has one sustain day (sustain score zero).
- Original remember_tick executes three original reads, one original composition with a captured exact prompt (both input texts), one synthetic voice response (whitespace stripped by original code), and one original INSERT through the adapter. It returns linked=true/old_id1/recent_id2/text; writer lastrowid is 3, not returned by remember_tick. The new child has tier6/confidence0.70/source remember_loop/branch cognition/tags []. Both parent scores remain exactly at baseline. Original extracted ancestors_of(3) returns [] and the complete lineage table is empty. Child indep_n=0, warrant=0.
- Explicit fixture-only two reference lineage rows (child3 to parent1 and2, weight0.5, at T): ancestors_of returns IDs 1 and 2; child independence count=1 (one distinct other branch), indep=1/3, warrant=0.06666666666666667. Old parent's use-days 1→2, warrant 0.23838270493661032→0.36305522042441807; recent parent days 0→1 still scores zero sustain under burst rule. This is a positive input-sensitivity control, not an authorized relationship/policy or original producer.
- Remove only those fixture rows: complete store snapshots, ancestry [] and full scores return to post-producer baseline.

All four consumer observations leave their before/after stores unchanged. There are 43 actual extracted consumer SQL calls (40 scorer +3 ancestry), plus three producer reads and one producer write. Full source-produced prompt and logger message, complete row snapshots, scores and SQL retained. No claim that raw references, lineage rows or downstream score must be created by RememberLoop; that contract remains unresolved. G-55 stays open. No inference about actual graph cognition or model uptake.

## Validation and integrity

Archive: research/experiments/remember_lineage_consumer_source_model_2026_11_30.tar.xz. Extract in new directory and run python probe.py /tmp/new-unique-result.json, using a nonexistent path outside the instrument. Two local runs pass, identical full raw receipts SHA-256 35705d0310f6b374f664589f2098b2531fe1f5f3c9628d1847043fda78a63e92. One pre-existing-output refusal exit2; existing receipt hash unchanged. Synthetic module bindings removed and databases closed. Exact excerpt hashes in receipt; archive SHA-256 951119e53804bcc6acd10c9c582fa09444ccfb0f0d42867117a723349c08edba; local and remote Git blob 8a793a32d41c01ed089c2999be368f925077cd08 match. Same-author repetition only; independent execution open. All timestamps are declared fixture constants, no physical clock normalization.

Parent G-54/G-75 publication acd8c7d43005904ee6678f97c25ad7e410e5d46c completed CI run 46481175220/job142068585371, exact merge checkout de328950e9c4e76401f2d8c22255e148ac38fc31 into documentation base a5648e35ba71a949259a50a898845f66ec834431 (PR base at refresh), 3079 passed, 7 skipped, 5 xfailed, 86 subtests in 251.74s, all job steps success, map30/0/12/2. Distinct from standalone research and current publication CI.

## Next boundary

Independent replay, then actual canonical temporary-store original RememberLoop tick with boot-equivalent wrapper and original ancestry/scoring readers, explicit model stub and original times; retain complete rows and actual positive-control relationship separately. No live activation, lineage policy or remedy selected. The actual recorder/scorer boundary also remains open, as does repository-wide persisted-score consumption. Work §200 and other active ownership preserved.
