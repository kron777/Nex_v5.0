# Drive temporal-witness boundary — SW55

2 December 2026; Cycle7 DEV3; Phase0 only. Advance ledger block 7582521d-606b-4041-bae3-b2e3ad1b204b saved before execution. Runtime #505 997d8dac1a2272ba2a8219f2a966a1bda84abba8. 

## A/B — trace and question
Prior AT54 shows conditional lost pending attachment. [Original snapshot helper L1574–1629](https://github.com/kron777/Nex_v5.0/blob/997d8dac1a2272ba2a8219f2a966a1bda84abba8/theory_x/stage6_fountain/generator.py#L1574-L1629) reads live CompetingDrives._weights and passes the explicit event ID to [capture_snapshot](https://github.com/kron777/Nex_v5.0/blob/997d8dac1a2272ba2a8219f2a966a1bda84abba8/theory_x/snapshots/snapshots.py#L51-L107), which inserts the snapshot into dynamic.db. Main generator call L2924, source only. Alternate substrate voice path separately conditional. INDEX L2672–2699 cites earlier main mocked-fire snapshot existence test PR478, distinct from this relation. gui/server.py pinned source has no explicit drive activation read found; code search for drive_activations/active_conflicts/drives_competing returned no hits, not exhaustive. No UI claim.
 
Question: can independent temporal witness remain when activation attachment fails? Reuse AT54 control with one new original downstream capture per cohort. Same event42, same weight vector; only exact attachment UPDATE refusal varies. Prediction: both witnesses persist event42 and equal live weights while refused link stays NULL. If missing/different, inspect dependency. Stop after selected consumer/readback, no assumption about recovery contract.

## C — measured effect
Two repeated disposable runs, original selected compute_now/attach/link/capture helper and capture function, canonical Reader/Writer. Eleven unrelated metrics fixed, synthetic sense rows and event42, partial schemas; actual Fountain constructor/generation not executed. Source checked: new helper span 2409 chars FNV 2d417560, new snapshot capture prefix 3530 chars FNV fa2dc29b; inherited three spans and eight full archived Git blobs checked. Prior AT54 manifest verified.
| Cohort | Activation ID | Link after restored repeat | Snapshot event | Snapshot coherence drive | Snapshot curiosity drive |
|---|---:|---|---:|---:|---:|
| healthy | 1 | 42 | 42 | .22222222222222227 | .7777777777777778 |
| refused | 1 | NULL | 42 | .22222222222222227 | .7777777777777778 |

Each cohort has one actual snapshot, equal to the live vector, other three drives zero; retention tier NULL. Activation row not changed by snapshot. Four compute calls, eight link calls, four capture calls, twelve integrity checks and twelve closed table readbacks. Printed projections identical across two runs; eight raw timestamp leaves retained. No independent reproduction. Original Watcher ConnectionLedger local SW55-C1 records characterization passed; native RDO and Extrapolator blocked.

## D/E — remedy and implications
The independent per-event witness survives the tested attachment loss, but it is evidence of captured live weights, not proof of which activation ID caused an event or repair of that missing reference. Not a live or full-generation result. Operator should not collapse the two evidence types. Open question: which actual downstream reader consumes that witness, and is timestamp/cause represented? Complete repository scan and real caller evidence needed. No runtime/hardware/policy/flag change, no approval of remedy. Manual owner integration pending. Gate0 pending.

Archive nex-cycle7-dev3-55.tar.gz SHA256 678e215537218518e9489a1f477c383b7de77c255807de6d3ce48575775043c0, 63 manifest entries. Extract and run sha256sum -c MANIFEST.sha256, then PYTHONDONTWRITEBYTECODE=1 python probe.py fresh-run. Raw results retained; scoring/pruning, actual GUI/HTTP and full app not tested.
