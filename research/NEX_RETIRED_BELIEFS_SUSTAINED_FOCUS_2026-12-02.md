# C10-D4 — retired beliefs and sustained focus (2 December 2026)

Phase 0 / Gate 0 pending. Source pin #505 997d8dac1a2272ba2a8219f2a966a1bda84abba8. Pre-execution ledger revision 673. Founder 1 December product direction: task execution and trustworthy evidence; 2 December cadence. Prior DEV63 retired-memory text, DEV69 focus closure/row contract, §198/200 distinct selection/lifecycle paths remain credited.

## Question and causal scope

Does original no-bridge retirement leave sustained attention counting historical belief records even when ordinary retrieval eligibility excludes them? Predict that two matching A records still outrank one B record after retirement. If counts change, reject the historical-count hypothesis; a closure control tests that the original receiver can actually change selection. No governing policy equating historical engagement with currently warranted evidence is asserted.

Source: focus_loop.py (theory_x/sustained, blob 7096072a3d347cef5844ee4d7934b62ac86fbe85) _pick_focus L48–77, _update_current_focus and focus_tick. Harmonizer (theory_x/stage3_world_model/harmonizer.py, e72008ec21ad91e20cbdcfc73bacf14263e34382) resolve L308–346, no-bridge search L348–396, retirement L429–461, undo logging L725–730. Original retrieval candidate eligibility SQL L161–167 (aa3eeb15c9a4a19a24a6d328bc370cd0a4438cf3) is executed separately, not the full retriever. Stage2 factory L624–633 registers the focus loop; Stage3 factory L254–259 constructs Harmonizer with shared canonical owners. Tracked nex_keepalive.sh does not declare NEX5_HELD_TENSION, but effective host flags unknown. Original scheduler and natural conflict detection/incubation not executed.

## Observed result (two same-environment runs)

| Phase | Original selected problem | Matching counts A/B | Ordinary eligible IDs | Stored current_focus |
|---|---|---|---|---|
| Before | A (1) | 2/1 | 1,2,3 | 1 |
| After actual resolve(1,2) | A (1) | 2/1 | 3 | 1 (entire row unchanged) |
| Fixture-only close A | B (2) | A excluded/1 | 3 | 2 |

Each run used real canonical archived Writer workers and Reader row objects, partial disposable schemas, synthetic records (sensor and actuator task), actual selected constructor and methods. The healthy original synthesis query returned candidate 3 with no bridge. Original resolve returned both_deleted; rows 1/2 persisted as tier8, paused0, locked0, content prefixed [RETIRED], unchanged confidence. Row 3 unchanged. Six actual undo rows (two each paused/unpaused/demoted), one harmonizer event, one real INFO diagnostic per run. No observations or stuck ping. The final control uses a fixture state write, not ProblemMemory.close. Five unused branch helpers and two Harmonizer branch helpers fail loudly if entered; tokenizer moved into combined namespace with separately named original stopwords. No full stage, model, native GUI or external effects.

## Evidence and limits

6 original focus ticks, 2 original resolves, 76 tapped canonical reads (including observers), 6 closed DB integrity checks and selected readback comparisons passed. 14 normalized executable-span fingerprints match (docstrings/comments stripped; one tokenizer namespace rename), 9 complete archived blob hashes match pin including exact undo_log. Two raw receipts differ at 36 leaves, all timestamp fields/aliases; exact DB clock ordering and integer-second diagnostics separately checked. First auxiliary comparison incorrectly compared integer diagnostic time to fractional event time; corrected review preserves originals, not runtime failure. 46 manifest entries verified. Archive in conversation nex-c10-d4-focus-retirement.tar.gz SHA256 e1f18c5a0783de67a1d5f78c0322dd23e843671135905f9557d363bf2947b60d; repository archive upload not claimed.

Native Watcher ConnectionLedger recorded DECLARED -> SOURCE_CONFIRMED -> TEST_WRITTEN -> TEST_PASSED for local C10-D4 criterion, not independent verification by Watcher. Native RDO and Extrapolator intake/link remain OPEN (canonical checkout absent; git DNS resolution failed). Repository-wide scans, independent execution, full canonical schemas, live state, and intended relevance contract remain OPEN. No change to production or hardware.

A–E: original retirement -> retained keyword row -> unchanged focus count -> persisted focus unchanged, while ordinary eligibility drops. Control distinguishes receiver's ability to switch from the retention effect. Historical engagement is not synonymous with current warrant; no remedy is selected. Ask whether an operator-visible representation distinguishes retired support from active support; settle by tracing the exact selected focus/consumer projection and prior receipts before another fixture. Docs owner wording: add bounded historical-engagement vs eligibility finding without a new defect number; preserve current INDEX/manual/Claude mirror and active scopes. Wiring owner append bounded evidence to relevant focus/retirement edges, do not overwrite catalogue.

Prior C10-D3 publication CI 46835260745/job143302004155 completed on actual checkout 4d0690f490ed841024669195c80a889f2cad6876 merging 9e16e8c9 into a5648e35ba71a949259a50a898845f66ec834431: 3079 passed, 7 skipped, 5 xfailed, 86 subtests passed in 207.00s. Separate from this standalone probe and new publication CI.
