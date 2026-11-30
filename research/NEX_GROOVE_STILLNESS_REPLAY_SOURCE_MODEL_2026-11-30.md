# G-83 — Groove alert replay, persisted-event threshold and stillness consumer

30 November 2026. Phase 0/Gate 0 pending. Unnumbered parallel evidence addendum, not a new defect ID. Work's §199 publication and reserved §200/Supplement 123 remain separate.

## Question and prior coverage

The backlog G-83 already identifies repeated consumption of one unacknowledged alert. The missing bounded observation is whether this alone can cross the persisted event-row threshold and actually reach the next crystallizer guard; distinguish the source alert IDs from the resulting event rows. Existing tests/test_metacognition.py checks one alert and acknowledged/outside-lookback controls; tests/test_stillness.py supplies mocked counts and guard rows. Neither cited test supplies this joined sequential source-model experiment. No approved distinct-source/acknowledgement or stillness policy is established by these inspected sources/tests/backlog.

## Exact source and boundary

Pinned runtime #505 997d8dac1a2272ba2a8219f2a966a1bda84abba8. The fetched current publication parent 2dd30209b276c945c863ab602734463c5d45dfa7 has identical blobs for the three principal paths below.

- theory_x/diversity/groove.py blob 1174b9001c7ffc876cec78ae677cb664481ad04e, lines 147–151, 169–174, 245–249, 354–360: original GrooveSpotter inserts alert rows. The exact-repetition branch suppresses a stale repeat of its last content (162–185); this producer suppression is not the consumer's acknowledgement. Producer inspected only; seeded fixture rows are explicit substitutions.
- theory_x/stage9_metacognition/metacognition.py blob de853bd93a11dcfe39ee8afa30a84e5c7b1f8b08: constants lines 50,59,64–66; tick prefix 242–264, detector 412–443, writer 1016–1035, stillness 1037–1090. Alert query uses strict detected_at > now-600, unacknowledged only, newest three. Event INSERT omits groove_id despite detector retaining it and narrative hook receiving it. Stillness counts event rows, not distinct source IDs, in its inclusive 1800-second window. Active expiry uses strict expires_at > now. Complete tick/cache/other detectors are not executed.
- theory_x/stage6_fountain/crystallizer.py blob c0a5cf1388825e7fc9438cf1188aedd8e2ed8959: lines 301–331 read conversations stillness and return None on active row. Archived wrapper adds a sentinel only after the guard; no quality check, belief write, trace or actual crystallization beyond this point. No claim of successful crystallization when sentinel is reached.
- gui/server.py blob ecaa6982544e883a50dbf85c5de1e10f74180c67: lines 1794–1799 call tick then prompt formatter; lines 3053–3069 read latest conversations stillness with groove_count and separately compute active. Neither HTTP route nor formatter was executed.
- theory_x/stage6_fountain/generator.py blob 26061914b1dd80858c3568217cd1ef0c49ce2c51: separate dynamic DB stillness logs around lines 1998–2042 (retrieval hold/force-fire); not this conversations-store consumer. Other groove readers at 1428,1448,3391,4963 are not executed. Do not conflate the two stillness tables.
- substrate/schema/beliefs.sql blob 44a3f95dbf4c522d84dd030c9c825afffe760b6b lines 218–227 and substrate/init_db.py blob 494d0a86d2fc42053fd3005d6a6b4e19c376d262 lines 899–908 establish columns for the alert and conversations stillness stores. Synthetic event DDL is not asserted to reproduce all production constraints.

Exact connector-generated extraction and locally executed extraction have identical Git blob identities: metacog_slice.py.txt 1891f120322ae8608244932dcc7597b6c91637e4; crystallizer_slice.py.txt a7caab0041decae4b2dc0d88b9141b02a3c37bc8. Added imports/class wrappers, renamed guard wrapper, and post-guard sentinel are explicit fixture scaffolding. Prefix retains original tick signature/docstring but deliberately omits the later tick body and return-state. Two separate in-memory SQLite stores with synchronous read/write adapters; canonical NEX Reader/Writer and initialization, full GrooveSpotter, real narrative storage, actual diagnostic channel, real clock, trace, background workers, model, HTTP and host are not used. The diagnostic tap for the guard uses a fixture-specific source label. No live writes or filesystem access outside the isolated research directory; both in-memory connections close per case.

## Results

T=1000000 is a virtual clock, not elapsed measured time. Each step records complete before/after tables, SQL/parameters/results, selected source IDs, narrative tap, pre/post guard and diagnostic messages. No caught error is accepted as a healthy step.

| Case | Selected source IDs by tick | Stored event counts | Stillness result |
|---|---|---|---|
| One unacknowledged row | [1], [1], [1], [1], [1] | 1,2,3,4,5 | first active at T+3, no second row at T+4, exact expiry T+63 permits guard passage before tick, same source then re-engages with count5 |
| Acknowledgement after first | [1], [], [] | 1,1,1 | none; acknowledgement is an external fixture action, not a selected remedy |
| Three distinct alert IDs | [3,2,1] | 3 | active count3; descriptions/source/severity equal across three event rows |
| Strict alert-age boundary | [1], [] at T+599,T+600 | 1,1 | none |
| Empty pool | [] | 0 | none |

The first case retains one original unacknowledged source row unchanged. Three event rows suffice to engage stillness even when the detector selected the same source ID every time. The guard changes from sentinel to None, without requiring a new alert. A fourth repeat during active stillness adds an event but no second stillness row. At exact expiry the guard permits continuation before the next manually scheduled tick; that tick re-engages with five event rows. This proves the joined extracted-source relationship under this controlled schedule, not a deployed recurrence, measured rate, native display, actual model uptake, broad loss claim or intended violation. The persisted event projection loses the original alert ID; narrative calls are only captured arguments, not persisted narrative rows. Acknowledgement and distinct-ID cases are controls, not a proposed production fix.

## Reproduction and evidence

[Archive](experiments/groove_stillness_replay_source_model_2026_11_30.tar.xz), Git blob 1bf7ca1be009f6af8b950c5564e21158e938d220, SHA-256 8cca9a18796a82b163c411323fe0d05c5a79573197015933fb62c258af5bf451. Contains the exact source excerpts, driver, and both complete 98,561-byte raw JSON receipts. Five cases per run, 12 prefix ticks and one observer-only step per run, 26 total steps over two executions; complete receipts byte-identical SHA-256 8a8f524869aa1416b62b329cabbb97deda9d4828516756c43c43b669614ef9e1. Virtual time is explicitly declared; no physical timestamps suppressed or normalized. Independent execution/review not yet claimed.

Extract into a new isolated directory; run `python driver.py.txt` to stdout (use a new output path with shell noclobber, never a source or existing receipt). Archive is a standalone research model with synthetic direct SQLite access, not a canonical-access-compliant production test. The source checkout locators and test venv are absent in this environment, Flask missing, and direct Git DNS failed; connector read and archive publication were available. Full runtime and independent canonical-store validation are open.

## CI and next boundary

Earlier publication ddf46769502f3b2cb8a425cd3ae8caacd7a64802 completed run 46449347103/job 141955440570; this execution re-read its raw log: actual checkout 600fe5199e66f213b5c06dfb5e6a615e1f262ebe into documentation base a5648e35ba71a949259a50a898845f66ec834431; 3079 passed, 7 skipped, 5 xfailed, 86 subtests, 200.08s; baseline OK and mind-map 30/0/12/2. The newer §199 parent 2dd30209 had run 46456683166 in progress at observation. Neither count is new-publication CI or collection of this archive.

Next: actual canonical temporary stores, original GrooveSpotter positive producer (or separately labelled seed), original Metacognition.tick with complete other consumers and original FountainCrystallizer guard; compare one unacknowledged row across three ticks with three distinct-alert and acknowledgement controls, inspect actual persisted source/event/narrative rows and guard. Keep actual source/host and contract unknown until verified. No policy, threshold, acknowledgement, flag, prompt, schema, production behavior, merge or Gate 0 change.
