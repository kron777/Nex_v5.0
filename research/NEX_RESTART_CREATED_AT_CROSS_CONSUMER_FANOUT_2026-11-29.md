# NEX restart `created_at` rewrite: cross-consumer temporal fan-out

**Source baseline:** `kron777/Nex_v5.0` main at `b0b1171dce7757daa20ce1f417de2530b789b6cc` (29 November 2026).  
**Scope:** enumerate bounded, source-verified consumers affected when `ResumptionSeeder` rewrites a selected belief's `created_at`.  
**Disposition:** Phase 0 research plus one deterministic test-only characterization in draft PR #482. No runtime change.

## 1. The mutation

At boot, `StateSnapshotWriter._fetch_recent_belief_ids()` selects up to five IDs from `fountain_insight`, `synergized` and `auto_probe`. `ResumptionSeeder._promote_beliefs()` then writes `created_at = now - 1` for those IDs. It does not update `last_referenced_at`, `paused`, tier or `erosion_stage`.

The operation deliberately makes selected historical rows appear recent to consumers that sort or filter by `created_at`. That is not a local Fountain-only effect.

## 2. Fountain candidate retrieval and optional text rendering

As recorded in INDEX §91, the three sources are in Fountain's own-content source set and the current own-content query uses `tier < 8` without `paused = 0` or `erosion_stage != 'retired'`. Resumed rows can therefore be candidates even when paused. Text rendering for these source types is separately gated by `NEX5_OWN_CONTENT_RENDER=1` (source comment says default OFF; tracked launcher does not set it). The generator bumps activation for retrieved beliefs before this text-render gate.

## 3. DriveEmergence: active candidate and scoring consumer

`run.py` constructs and starts DriveEmergence at about line 478, before the resumption seeder at about line 732. Its background loop runs `_background_tick()` immediately, then waits 600 seconds. There is no boot barrier between this worker and ResumptionSeeder: its first candidate read can occur before or concurrently with the timestamp rewrite, so it is not correct to claim that the initial tick necessarily sees the promoted values. Later ticks after the 600-second wait read the post-resumption store if those rows remain eligible.

Each background tick selects up to 200 beliefs with:
- `confidence >= 0.15`;
- `paused = 0`;
- `created_at >= now - 14 days`;
- descending `created_at`.

It then embeds and clusters candidates. Repetition scoring uses the number of cluster members whose `created_at` is inside the most recent 7 days:

```python
recent_n = sum(1 for b in cluster if (b.get("created_at") or 0) > recency_cutoff)
recency_weight = recent_n / len(cluster)
repetition_score = (sum(use_count) / len(cluster)) * recency_weight
```

A row moved by resumption can therefore:
- enter the 14-day candidate pool if it was older than the window;
- become one more “recent” member inside an existing candidate cluster;
- alter the repetition score and whether the cluster clears the 0.30 minimum, without changing content, use_count, confidence or branch identity.

Draft PR #482 adds a controlled worker-level fixture. It calls the actual `DriveEmergence._background_tick()` twice with a fixed candidate list and deterministic embeddings. With one of four members inside the 7-day window and use_count 1 each, the score is 0.25 and the worker does not write a drive row. Rewriting one additional member's `created_at` to `now - 1` changes the score to 0.50; the branch convergence score remains 0.50, and the worker now writes the drive row. This proves the worker's scoring/qualification path can change under those fixed fixture inputs. The test does not exercise the candidate SQL filter, establish that a qualifying cluster occurs in production or prove a live drive is formed.

### Own-voice corpus for topic synthesis

When `NEX5_DRIVE_CONTENT=1`, `_own_voice_df()` loads up to 2,000 `fountain_insight` and `synergized` beliefs ordered by `created_at DESC`. The tracked `nex_keepalive.sh` launcher sets `NEX5_DRIVE_CONTENT=1`. A resumed old Fountain insight/synergized row can therefore move into this bounded corpus and change document-frequency weights used for drive-topic synthesis. The size and semantic effect of any such change are not measured.

### Downstream Fountain prompt connection

The active DriveEmergence object is passed into Fountain. `FountainGenerator._build_prompt()` calls `format_for_prompt()`, which reads the current `drives` row and returns `Drawn lately to: {topic}`; the line is appended to the focus block. The generator also offers the line to Global Workspace arbitration when that flag is enabled. Thus the source has a complete potential path from a changed belief timestamp, through a DriveEmergence candidate score/topic, into a later Fountain prompt. The path is source-wired; no causal behavioral effect is claimed.

## 4. Stage-3 belief decay: known bounded side effect and active loop

`run.py` builds the WorldModel at about line 301, before the resumption seeder at about line 732. The WorldModel starts `_decay_loop`; that loop waits 3600 seconds before its first `BeliefPromoter.decay_pass()`. The usual first decay pass is therefore later than resumption, although there is no explicit boot barrier if startup were to exceed that initial one-hour wait. That query uses `COALESCE(last_referenced_at, created_at)` as the idle-age clock.

The source comment in `promotion.py::decay_pass()` already acknowledges the ResumptionSeeder rewrite: for up to five beliefs whose `last_referenced_at` is NULL, the artificial recent `created_at` delays the decay window after promotion. The comment says this affects at most five beliefs per boot and delays, but does not prevent, decay. It is a known documented consequence, not a newly discovered defect. If `last_referenced_at` is non-NULL, the COALESCE expression uses that field and the resumption rewrite does not change this decay age.

The tracked launcher sets `NEX5_TIER_CLIMB=1`, so Tier 6 uses a longer 30-day decay threshold; Tier 5 and Tier 7 keep the 48-hour threshold. That configuration changes the practical tier-specific window, not the shared-field dependency.

## 5. Dormancy scanning: scan order and age calculations

`run.py` constructs and starts the DiversityLoop at about line 829, after ResumptionSeeder at about line 732. The DiversityLoop's first `_run()` pass calls its own `DormancyScanner.scan_incremental()` immediately, before its first 60-second wait. It also invokes `ClockRunner.tick()`; every 20 Fountain fires, ClockRunner's fast path constructs another scanner and calls `scan_incremental()`. Thus the normal first DiversityLoop dormancy scan is post-resumption; the fast ClockRunner scan happens later when its fire-count gate is reached.

Each scan:
- selects up to 50 `fountain_insight`, `synergized` and `behavioural_observation` rows ordered by `created_at ASC`;
- uses `last_referenced_at` where present, otherwise `created_at`, for per-row silence;
- calculates its dormancy threshold from the min/max span of `created_at` across `fountain_insight` and `synergized` rows.

For resumed Fountain insight/synergized rows:
- if `last_referenced_at` is NULL, moving `created_at` to now makes that row appear recently active for dormancy purposes;
- the row can move out of the oldest-50 scan batch, changing which rows receive a scan pass;
- moving one timestamp can also change the global min/max span used by `_average_gap()`, and thus the computed threshold.

These are deterministic consequences of the current inputs and formulas. The net direction or magnitude of the resulting ecology-level effect is not established; no host dormancy distribution was measured.

## 6. Interoception payload

Stage-1 Interoception computes `MAX(created_at)` over beliefs and stores it as `last_created_at` in the periodic sense payload. A resumption promotion can change this value. Stage-4 SelfModel currently discards `last_created_at` and does not show it in the formatted prompt line. This proves the sampled payload changes, not a downstream user-visible effect. Other potential consumers were not exhaustively enumerated in this bounded pass.

## 7. Temporal-semantics map

| Consumer | Uses `created_at` for | Effect of resumption rewrite |
|---|---|---|
| Fountain own retrieval | Candidate recency / ordering | Moves selected ID into current own pool |
| Fountain own-content render | Candidate text after separate flag | Text only if render flag ON |
| DriveEmergence | 14-day candidate window + 7-day recency weight | Can change candidate population and repetition score |
| Drive topic DF | Latest 2,000 generated beliefs | Can change own-voice corpus/topic weighting |
| Stage-3 promotion decay | Fallback idle timestamp when `last_referenced_at` NULL | Delays decay for selected unreferenced rows (known bounded caveat) |
| DormancyScanner | Oldest-50 ordering, fallback silence time, global average gap | Changes row age, scan ordering and threshold inputs |
| Interoception | Maximum belief creation timestamp | Alters payload field; SelfModel currently drops it |

## 8. Disposition and next work

The field is serving several distinct temporal roles: original creation time, restart recency proxy, retrieval ordering, drive-detection freshness, dormancy age and sampled graph recency. Resumption intentionally repurposes it for some of these roles. This creates cross-consumer coupling, but does not by itself prove the policy is wrong.

1. Verify PR #482 exact-head CI.
2. Keep the source-derived fan-out documented; do not change `created_at` schema or add a new timestamp field on this evidence alone.
3. If the design later needs separate birth time and last-surfaced time, first establish all writers/readers, migration/recovery semantics and founder-approved intent. A new field would affect ranking, decay, retention and evidence interpretation.
4. Measure any claimed drive/dormancy effect with a pre-registered isolated probe or approved host observation; prompt inclusion and algorithmic scoring are not evidence of beneficial behavior.

**Boundaries:** source research and test-only characterization. No runtime code, schema, feature flag, database, host state, frozen specification, roadmap, Gate 0 or Phase 1 authority changed.


## Test pointer — PR #482

Draft PR #482 at head `6f81f5adc34cb462c7fdd4af19c97bce88ee0bc6` runs the actual `DriveEmergence._background_tick()` twice with a fixed candidate list and deterministic embeddings. The first pass does not write a drive; after the resumption-style timestamp rewrite, the same worker writes a drive row. Exact-head workflow `46262504654` passed at head `6f81f5adc34cb462c7fdd4af19c97bce88ee0bc6`: 3,080 passed, 7 skipped, 5 xfailed, 86 subtests; baseline gate passed; Mind Map check 30 nodes, 0 unverified, 12 dark, 2 blocked. This is a controlled worker-level fixture, not evidence of a live qualifying cluster or host drive formation.


## Startup timing correction — exact run.py order (29 November 2026)

Current main line-order trace:
- `build_world_model()`: run.py around line 301. Its decay thread immediately waits 3600 seconds before the first decay pass.
- `DriveEmergence` construction/start: around lines 478–483. Its thread calls `_background_tick()` immediately, then waits 600 seconds. This is BEFORE the resumption seeder around line 732. Its first read can race the seeder; no startup barrier establishes whether it sees old or partly/newly promoted timestamps. Later ticks run after the seeder under ordinary uptime.
- `ResumptionSeeder.run()`: around lines 729–746.
- `DiversityLoop` construction/start: around lines 827–830, AFTER the seeder. Its `_run()` calls `dormancy.scan_incremental()` before its first 60-second wait, so the first main-loop dormancy scan sees the post-resumption records.

This temporal ordering is important: don't describe all consumers as reading the same post-resume snapshot. The DriveEmergence first tick is race-ordered, the first DiversityLoop dormancy scan is ordered after resumption, and the WorldModel decay loop's first pass is delayed by its initial one-hour wait.
