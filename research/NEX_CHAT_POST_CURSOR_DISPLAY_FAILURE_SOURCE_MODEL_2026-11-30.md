# Post-cursor display failure: source model

30 November 2026. Phase 0 / Gate 0 pending. Source and documentation parent `0bed696e9d35ac165f1829f650eef9d1a8a5fe91`; app.js blob `d31f136b582b4166c77a66456aedf9b132f7096f`, server.py blob `ecaa6982544e883a50dbf85c5de1e10f74180c67`. Work owns the distinct actual-query failure/restoration experiment; this study never injects a query or non-OK HTTP response.

## Question and observed result

Can an exception *after* a successful body is consumed and the cursor advances cause a different omission from a failed GET? The unchanged polling loop (app.js 531–547) advances the cursor at line 537 before calling appendChat. The outer catch at 545 encloses the entire batch. appendChat (650–659) inserts the element at 657, then updates scrollTop at 658. We model one exception at each of those operations and compare an unfaulted case.

Two distinct internal rows, IDs 1 and 2 at T+1/T+2, exist before poll one; model initialization T+60 yields cursor T. The adapter returns rows [2,1] in descending timestamp order. After the first callback completes, ID 3 at T+3 is added to the fixture; the second callback receives [3] in every case. All requests report mocked 200; each callback consumes one JSON body. No real HTTP/database operations.

| Case | Cursor after poll 1 | First returned | First append attempts | First appended | Second returned/appended | Final elements |
|---|---|---|---|---|---|---|
| Normal | T+2 | 2,1 | 2,1 | 2,1 | 3 | 2,1,3 |
| Throw before first appendChild effect | T+2 | 2,1 | 2 | none | 3 | 3 |
| Throw at scrollTop after first append | T+2 | 2,1 | 2 | 2 | 3 | 2,3 |

All three final cursors T+3; every row remains in the fixture array. Both injected exceptions terminate the remaining first batch via the unchanged silent catch. Even the after-insertion throw omits the older row, although the newer modeled element already exists. A later successful callback appends a new row but does not replay the old batch. This separates cursor progression, body consumption, insertion, subsequent scroll and batch completion. The model does not assert a native browser fault actually occurs or that omission is permanent.

## Method and limits

Unmodified function declarations and registration lines exactly match the fetched app.js source ranges 38–42, 44–52, 531–547 and 650–659. The in-memory adapter implements the inspected query's strict timestamp, descending order, and limit 50 (server.py 4063–4093); no SQL executes. It returns synthetic JSON, not actual Flask bodies. Date and timer registration are modeled and two callbacks manually dispatched, not measured elapsed time. Element operations are modeled, not native DOM; the fault is deliberately injected once at a precise adapter boundary. Counts, exact generated URLs, returned and consumed IDs, exception site, cursor at each insertion attempt, complete callback checkpoints, scroll completion and final elements are asserted outside the catch. Two full executions (12 callbacks across six cases) agree field-for-field. No separate independent reviewer or full runtime is available in this run. No clone at the supplied workspace locator; Flask absent in this execution environment. No alternate browser route used.

Source mapping reused the actual late-arrival, cap and overlap reports: focus_loop/daily_life internal writers, global messages query and distinct session/history readers. app.js 682 uses appendChat separately for direct user messages; latestNexText at 595–601 reads the visible log for the speech button (623), rather than retrieving missed rows. Neither constitutes a replay path; complete-delivery/recovery/pagination/exactly-once contract remains NOT LOCATED in inspected evidence. External clients and live host UNKNOWN.

## Reproduction

`research/experiments/exp_chat_post_cursor_display_failure_source_2026_11_30.cjs` reads a supplied app.js with exact Git-blob check and repeats the experiment. Run `node research/experiments/exp_chat_post_cursor_display_failure_source_2026_11_30.cjs /path/to/pinned/gui/static/app.js`. Writes no files, emits JSON to stdout; if storing output select a new path outside runtime and existing evidence. `research/experiments/exp_chat_post_cursor_display_failure_source_2026_11_30.results.json` is the complete receipt from the JavaScript fixture in this run. The standalone Node wrapper was authored but not separately executed here. No CI claim for this standalone model. Actual application display-failure fixture using canonical storage and real successful GET remains open. No production remedy, policy, frozen specification or authority change selected.
