# Two-poll late arrival — extracted-source model (30 November 2026)

## Scope and execution boundary

Parent documentation head f141311be46e88049eb16123bfd360bb61924b8e; exact source locator 997d8dac1a2272ba2a8219f2a966a1bda84abba8. Current main's server.py and app.js blob IDs match that source: ecaa6982544e883a50dbf85c5de1e10f74180c67 and d31f136b582b4166c77a66456aedf9b132f7096f. Read the preceding three-control study and retained source-model receipt before constructing this case.

A fresh full checkout could not be acquired (GitHub DNS resolution failed in the execution environment), and Flask was not installed. Consequently this is **not the queued actual Flask/canonical Writer/Reader experiment**. Do not close that task. The narrower model executes the extracted recent handler (dedented), its unchanged SQL against a fresh temporary SQLite database with explicit commits, and unchanged polling/helper source in a persistent Node VM. Request, route registration, jsonify, transport, storage adapters and element model are explicit substitutions. No live producer, full app, native browser, native DOM, audio, real model, canonical schema, or production runtime is measured.

The four JS excerpt hashes match the independently retained §182 receipt. Source reader inspection at substrate/reader.py shows that Reader.read delegates SQL/parameters to conn.execute and fetchall; Writer.write queues a WriteRequest and waits for the future. The model does not execute that worker. The actual handler documents focus_loop's stuck-ping producer, and the actual polling source distinguishes direct sendChat replies from internal_ rows. Producer location/behavior beyond this documentation was not resolved in this run (code search returned no matches); production timestamp collision frequency and any other readers remain UNKNOWN. Existing §182 is the actual single-poll route evidence.

## Measured extracted-source results

T=1700000000; clock=T+10; initial since=T−50. Each case uses one persistent source context, two successive registered callbacks, and two committed rows by poll 2. The second request comes from the source's actual first cursor; it is not preselected as a transport input.

| Control | First: DB/returned/appended (cumulative) | Second: DB/returned/appended (cumulative) | Final cursor |
|---|---:|---:|---:|
| Internal row committed after poll 1 at T | 1/1/0 | 2/0/0 | 1700000000 |
| Internal row committed after poll 1 at T+1 | 1/1/0 | 2/1/1 | 1700000001 |
| Internal row already committed at T before poll 1 | 2/2/1 | 2/0/1 | 1700000000 |

All three cases passed on two local executions; the complete local JSON receipts were byte-identical (SHA-256 b40a22438e1f40fcde14650646bfcfbb204f6d10a2a11abb7636c42cbbf9dc64). This distinguishes late equal-timestamp omission from equal-timestamp rows already included in a batch. The strict timestamp query, not the append admission filter, excludes the late equal row in this model; the positive control demonstrates working append and the early tie control demonstrates eligibility. No assertion of a production guarantee, defect classification, native reload or remedy.

## Reproduction

Four retained files in research/experiments/chat_late_arrival_extracted_2026_11_30/: experiment.py, observe.cjs, handler-source.py, poll-source.js. Run python experiment.py from any directory with Python stdlib and Node available; stdout is the full JSON including database rows, exact SQL/parameters, source-generated requests, modeled bodies/hashes, cursor and cumulative element properties.

Local execution artifact SHA-256:
- experiment.py d72dba2dc71318e4c3694391b8823ea2405699639dfe02e13c737d7455cfb82b
- observe.cjs dc3459acf6c4be369bf2a22a680559ce123f2e91d14838cb15775d35be8446d1
- handler-source.py dcc646d8e9f2cf186af9b09713634055b1ac40619c933794be9100806886b050
- poll-source.js d5586bfd51a099a2d0187eb0660ff83174e6ea54ffec48566a21d9fb4e506dcb

These are local instrument identities, not a claim of a full-worktree run. The transferred files should be verified against the pins before attributing the local receipt to their exact bytes.

## Next bounded task

Run the queued two-poll experiment through actual create_app(state).test_client(), canonical temporary storage, explicit seeded ordinary/internal writes and real GET bodies. Use the same three controls and persistent callback exchange. Inspect the actual producer and alternate consumers when a clean checkout becomes available. Keep LIMIT-50 characterization separate. Gate 0 remains pending; no change to runtime, frozen register, schema, prompt, flags or phase authority.
