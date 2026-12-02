# Drive attachment refusal boundary — AT54

2 December 2026; Cycle7 DEV2; Phase 0 evidence only, Gate0 pending. Advance card saved in continuity ledger before test, block 8eb239fb-0eb1-46c8-bf43-5be99dfe58cf. Curiosity candidate parked: tracked nex_keepalive.sh has NEX5_STAKES_DEEP=1 but no explicit NEX5_CURIOSITY=1; source default off; host effective flags unknown. No flag forced.

## A/B — trace and question
Runtime source pin #505 997d8dac1a2272ba2a8219f2a966a1bda84abba8. [CompetingDrives.attach_event L695–704](https://github.com/kron777/Nex_v5.0/blob/997d8dac1a2272ba2a8219f2a966a1bda84abba8/theory_x/stage_drives/competing_drives.py#L695-L704) silently catches the UPDATE exception and returns None. [Fountain link helper L1379–1394](https://github.com/kron777/Nex_v5.0/blob/997d8dac1a2272ba2a8219f2a966a1bda84abba8/theory_x/stage6_fountain/generator.py#L1379-L1394) reads latest event ID, invokes attachment, clears pending activation ID. DA50 covered interleaved activation IDs; this uses exactly one activation and one event in each cohort, no interleaving, distinct from held/resume owner. Prior normal attachment test and DA50 serial receipt establish positive control. Exact-term search of pinned INDEX, manual, handoff, backlog found no separate attachment-refusal receipt; not exhaustive.

Prediction: real compute_now supplies activation ID1; fixture event ID42. Healthy attachment writes 42 and clears pending. Precise refusal before canonical Writer UPDATE delegation leaves NULL and also clears pending, so restored repeat cannot attempt UPDATE. Opposite: if link succeeds or pending survives, trace return and reconsider recovery. Stop after positive and refusal/restoration control. Operator benefit: determine if reference loss can be distinguished/recovered by existing consumer, not invent policy.

## C — effect
Actual selected original compute_now, attach_event, link helper, archived canonical Reader/Writer; partial disposable schemas; eleven unrelated metric values fixed, three synthetic sense values, event42 explicitly synthetic. Link fixture substitutes constructor, not actual Fountain generation. One exact SQL refusal raised before delegation; restore refusal switch then repeat same helper.
| Cohort | Activation | Event | Link after first | Pending after first | Link after restore/repeat | UPDATE attempts | Error ring |
|---|---:|---:|---|---|---|---:|---:|
| healthy | 1 | 42 | 42 | None | 42 | 1 | 0 |
| refused | 1 | 42 | NULL | None | NULL | 1 | 0 |

Two same-environment runs; 4 compute calls, 8 link calls, 4 attempts (2 refused), 12 integrity checks, 8 closed activation/event readbacks. Other activation fields unchanged within cohort; event42 retained. Printed projections identical; six raw differing timestamp leaves retained, not normalized away. Eight archived full source Git blob checks, inherited selected span receipts plus three checked spans. Prior DA50 manifest verified. Original Watcher ConnectionLedger local AT54-C1 records TEST_PASSED characterization; native RDO intake and Extrapolator BLOCKED. No independent replay, actual runtime, scheduler, production, hardware, or full scans.

## D/E — remedy and propagation
The selected consumer loses its pending reference after a swallowed failure. Restored access alone did not restore the attachment in this control. Not proof of permanently lost link in the full application or of governing retry violation. Compare DP49 ordinary recomputation which repairs current-row persistence: recovery must be tested through each actual consumer. Does another real path repair NULL links? Requires complete caller/reader scan and actual lifecycle evidence. Does operator attribution rely on this reference? Trace a real existing consumer before proposing remedy. No behavior change authorized. Manual-owner integration pending; separate documentation research only.

Archive nex-cycle7-dev2-54.tar.gz SHA256 9985b44aeaab52ff48aeb5e27acce77c2da30b007857adcd91c467ac4540344d; 61 manifest entries. Replay: extract, cd dev54, sha256sum -c MANIFEST.sha256, PYTHONDONTWRITEBYTECODE=1 python probe.py fresh-run. Raw receipts preserved.
