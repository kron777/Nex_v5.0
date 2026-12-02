# G-60 — Problem/Goal stale decay, cache visibility and side-effect boundary

30 November 2026. Phase 0 only; Gate 0 pending. Exact source pin #505 `997d8dac1a2272ba2a8219f2a966a1bda84abba8`. This is an extracted-source experiment, not a canonical application execution or a remedy. Existing G-60 scheduling question remains open; §198 explicit touch/Counterfactual and §200 close/resume/Fountain studies are separate and not repeated. Work §202 and other concurrent ownership are untouched.

## Source and prior coverage

- ProblemMemory: `theory_x/stage7_sustained/problem_memory.py`, source blob `720ff939062ffbe52ff36da926f7aff71eb701ec`, ranges 55–106, 176–232, 249–265. Decay selects open rows strictly older than 30 days by last_touched_at, writes closed/resolved/touched, invalidates cache. Explicit close writes the same logical fields for a selected ID but logs and conditionally calls the narrative hook; it does not invalidate the cache. Touch updates last_touched_at without invalidating. State uses cached rows or an empty list, and tick refreshes on None or elapsed time strictly greater than 120 seconds. List_open reads directly.
- GoalManager: `theory_x/stage8_goal_manager/goal_manager.py`, source blob `0b879a903fa499fb88153edbcb7f5c8e69bd6dfa`, ranges 32–87, 137–158, 171–190. Decay selects open rows strictly older than 60 days by last_touched_at, writes cancelled/completed/touched and invalidates cache without an INFO record. Explicit cancel writes the same logical fields for the selected ID, records INFO and invalidates. Updating even the same priority bumps last_touched_at and invalidates. Get_active reads directly when cache is None, without populating it.
- Existing `tests/test_problem_memory.py` 302–330 and `tests/test_goal_manager.py` 238–263 cover manual stale/fresh and invalidation. This model joins strict equality, refresh, post-action cache/live divergence and side-effect comparisons, not just the already tested stale/fresh boundary.
- Reviewed `run.py` 319–334, 877–878 constructs/registers/attaches; `gui/server.py` 1742–1778 uses find_matching/get_active and 4265–4486 exposes CRUD. `theory_x/__init__.py` 59 exposes all_nodes. No PM/GM tick/decay call was located in these reviewed files; not an exhaustive absence claim. Fountain generator 2380–2397 uses close/observe/touch under gated reconcile; 2638–2643 observes injection; 4745 selects injection. The any-state injection selector (PM 310–372) restricts created_at to the last 14 days, not last_touched_at; a stale close alone does not make an ordinarily timestamped row eligible. This last point is source-only, not measured in this experiment.

## Instrument and results

Four independent in-memory SQLite partial-schema stores per replay: PM decay, explicit close; GM decay, explicit cancel. Original selected class methods execute with real Python Lock and SQLite, synthetic synchronous Reader/Writer, explicit virtual time T=2,000,000,000 and captured diagnostic/narrative adapters. Initial tick; refresh stale ID4 by original touch or same-priority update; tick; action (decay(T) or explicit ID1 close/cancel); observe state and live lists; immediate tick; ticks T+120 and T+121. Four open rows per fixture (strictly stale, exact cutoff, just fresh, stale-to-be-refreshed), one nonopen control. No real canonical Writer worker, schema migrations, application boot, narrative writer, error sink, model, HTTP or scheduler. No actual host incidence inferred.

All four live open counts: 4/4/4/3/3/3/3. Post-action open IDs 2/3/4: exact cutoff, fresh and refreshed survive, nonopen unchanged. The two within-faculty decay/manual logical table comparisons are equal post-action. All four actions return None.

| Case | Cached state open_count, seven observations |
| --- | --- |
| PM decay | 4/4/4/0/3/3/3 |
| PM close | 4/4/4/4/4/4/3 |
| GM decay | 4/0/4/0/3/3/3 |
| GM cancel | 4/0/4/0/3/3/3 |

PM explicit close leaves the stale cache reporting four even after the next tick at exact TTL; +121 refreshes to three. Decay invalidates and state reports zero despite three live rows until tick. PM decay has only the preceding touch log; explicit close also logs and invokes the captured problem_closed narrative hook. GM's same-priority refresh and either transition invalidate cache; state can report zero with live rows. Get_active still returns a goal via the fallback read, then ID2 after transition. Explicit cancel records INFO, decay does not. Equal table state does not establish equal consumer or hook effects. No policy about whether decay should invoke these hooks or whether the cache should refresh is selected.

## Evidence preservation and repeat

Two local Python 3.13.5 / SQLite 3.46.1 executions, 4 cases × 7 observations each, both exit 0, full 203,084-byte JSON receipts byte-identical SHA-256 `4ff81b754f5ffa06598b3f1dd037812cb2bd98b7d5a0ce35080ae95e83ce4aaa`. All raw SQL/arguments/results, caches, complete fixture rows and captured hooks preserved. No independent execution/review is claimed. Local source extracts were independently reread from the pinned GitHub files and concatenated exact ranges; resulting Git blobs match local extract bytes: PM `3dac004d16653c92b73afda320649fc27c15577b`; GM `c7321b33a49ef1bb82ddf57a097d9ae5cf978d84`. Driver SHA-256 `fe0c1f8f8e8dcbe96a55a2e4e482e92094b992ab84d1582906b61b2adea869ec`.

[Complete archive](experiments/problem_goal_decay_cache_source_model_2026_11_30.tar.xz), 6,208 bytes, SHA-256 `3db08b8792012158b015b9a3c79de9e5e66964c33d3988237382f08b03bc2a36`, Git blob `1d221a252106bf57c9135e52b2f3cf99cc139b59`. Extract into a fresh temporary directory, run `python probe.py > replay.json` from it and compare to first.json; exact byte equality is scoped to the recorded environment. Both original complete receipts retained.

## CI and next boundary

Direct completed-log read: §201 run 46489666259/job 142098518991, actual merge cd9423d0fe7035f557d8ef4eae71b393df70b051, 3079 passed/7 skipped/5 xfailed/86 subtests in 263.57s. Earlier 60725f7f run 46503484445/job 142147605794, merge 717456b33dcebcba36652b17b42c15012a430c64, 1 failed/3078 passed/7 skipped/5 xfailed/86 subtests in 253.83s: test_static_sql_compiles_against_fresh_schema, no such column content in G73 research assertion. Concurrent owner published its bounded correction and Warrant evidence at a5f3d3bb; this does not rerun or change either. New-head CI is separate.

G-60 remains OPEN: original PM/GM instances on temporary canonical storage, same strict cohort, real narrative and diagnostics, actual cache/live consumer readbacks and explicit tick controls, with no scheduler or host claim. Separate orchestration/retention authority remains unknown. Local known workspaces/venvs absent and direct Git checkout DNS failed; connector source reads and stdlib fixture available. No production, prompt, schema, flag, specification, merge or deployment change.
