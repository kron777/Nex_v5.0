# Initial recent-message window and interval registration — extracted-source model (30 November 2026)

## Scope and ownership

Documentation parent d3c73dace31458dce344607a77264fed2b2573e7; main observed at b0b1171dce7757daa20ce1f417de2530b789b6cc. PR #506's Work owner explicitly retains the actual newest-50 experiment; this is a distinct initialization-window study. The actual two-poll late-arrival fixture (§184) and v3 qualification (§185) remain unchanged. No production files, runtime flags, schema, prompt, live host, browser or authority changed.

No isolated project checkout was present in the inspected container work directories. Fresh GitHub access failed DNS resolution and the available Python lacked Flask. This study therefore executes the unchanged prior extracted polling/helper source in a Node VM, extracts the exact SQL string from the hash-pinned prior handler excerpt, and queries a temporary Node SQLite database. It substitutes a virtual clock, interval registration adapter, request/JSON adapter, simplified schema and element-property model. It does **not** execute the Flask handler, canonical Reader/Writer, native browser, full application, actual HTTP GET, real producer, model or live host. Virtual tick timing is a fixture convention, not measured browser scheduling.

Repository source blobs at the parent: gui/static/app.js d31f136b582b4166c77a66456aedf9b132f7096f, gui/server.py ecaa6982544e883a50dbf85c5de1e10f74180c67. Full app.js inspection finds the only references to lastChatTs/refreshChatRecent at lines 531–547: initial cursor floor(now/1000)-60; source builds since URL, advances on strictly greater row timestamp and appends internal_ sessions; one setInterval registration at 15000 ms, no immediate invocation in that block. No claim that other scripts or native scheduling were executed. The exact recent SQL uses timestamp > ? ORDER BY timestamp DESC LIMIT 50. Source review reuses §184's producer/alternate-reader map: focus_loop and daily_life internal messages, integer-second timestamp before canonical delegation; ordinary chat occupies same query window, other session/history/repetition readers use separate queries. Rechecked producer session constants (focus_loop blob 7096072a3d347cef5844ee4d7934b62ac86fbe85, daily_life 3325a62b76aeaa50148c92706a0548e8f67448bf) and Reader.read (71451231fc9070d21a88da38ee76b9a1310f52d9) conn.execute/fetchall. Neither producer nor Reader executes here. No complete-delivery or initialization replay guarantee located in inspected evidence.

## Measured model

T=1700000000. Rows 1–5 are internal fixture rows at T−1, T, T+1, T+60, T+74. Case A initializes at T+60 with four committed rows and commits row 5 before the first virtual tick; case B initializes separately at T+75 with all five committed. Each case has one persistent VM and two sequential manually dispatched registered callbacks at virtual 15-second intervals. All five rows remain stored at both callbacks. Both cases have zero requests after excerpt evaluation and at one millisecond before their first virtual tick. The test advances the clock; it does not assume the cursor is recomputed at each tick.

| Case | Initial cursor | First virtual tick | First selected/appended IDs (descending) | Second selected IDs/new appends | Final cursor |
|---|---:|---:|---|---|---:|
| A | T | T+75 | 5,4,3 | none / 0 | T+74 |
| B | T+15 | T+90 | 5,4 | none / 0 | T+74 |

A's first query uses T, not T+15 (the first tick's time minus 60): row 3 at T+1 remains eligible despite being 74 seconds old at the simulated request. Rows at T−1 and T remain stored but omitted; row 5 committed during the first interval is appended. In fresh B, the initial cursor shifts by 15 seconds and excludes row 3 while later rows remain positive controls. The second callback in each context uses T+74, not an updated wall-clock cutoff; cumulative appends 3/3 and 2/2 mean zero new second appends. The SQL cap is never approached, so this cannot resolve the newest-50 question. This is a bounded initialization-sensitive eligibility observation, not a demonstrated native reload, permanent loss, service-level promise or defect classification.

## Integrity and reproduction

Prior excerpt blobs verified against the local recovered archive: poll-source.js c90ac57138505305002b1c5b9d8634e8ef3600c0 (SHA-256 d5586bfd51a099a2d0187eb0660ff83174e6ea54ffec48566a21d9fb4e506dcb); handler-source.py c1e88c912cc030380ecd55d882dbc2ddf683d70c (SHA-256 dcc646d8e9f2cf186af9b09713634055b1ac40619c933794be9100806886b050). Existing extracts remain unchanged. New script verifies hashes, exactly one SQL extraction, interval registration, no startup request, exact source-generated requests, selected IDs, payload hashes consumed, cursor, positive appends, cumulative/new counts and absence of caught adapter errors; assertions are outside the polling catch. Fresh temporary database per case, closed and removed on completion. Script emits stdout only; use a new output file and shell noclobber outside source/runtime.

Node v22.16.0 / SQLite 3.49.1 (experimental built-in Node SQLite). Two local executions, four callbacks each, exit 0; full JSON byte-identical. Script SHA-256 f53c52826a796587611d737514802e9765312dff74ef3899c31643023591ac6e (Git blob 3941f1cf5fb476573640734289ba85a13003e6e7); receipt SHA-256 1fcb159a386a9a1796cfef39c125509ff972b042a27a908475ebb46c03f9d403 (Git blob 959e4f72e82647ee3dabfbee3fa774738bc4f687). This is repeated local execution, not independent review or full-suite CI.

From repository root, with Node 22 supporting node:sqlite:

    set -o noclobber
    node research/experiments/chat_initial_window_2026_11_30/initial_window.cjs research/experiments/chat_late_arrival_extracted_2026_11_30 > /tmp/nex-initial-window-new.json

Next: actual application initialization-window verification remains open if warranted; use real seeded canonical storage/GET and pinned source with a virtual clock, preserving native-browser restriction. The Work-owned newest-50 actual fixture is separate and must not be duplicated. No production delivery or repair policy selected. Phase 0 / Gate 0 pending; NEX incomplete.
