# NEX self_downtime prompt bypasses ordinary belief lifecycle filters

**Source baseline:** `kron777/Nex_v5.0` main at `b0b1171dce7757daa20ce1f417de2530b789b6cc` (29 November 2026).  
**Scope:** follow the boot-created `self_downtime` belief through Stage-3 decay and the direct Fountain prompt query.  
**Disposition:** Phase 0 source study and test-only characterization in draft PR #483. No runtime changes.

## 1. Producer contract

`theory_x.memory.downtime.record_boot()` writes one belief when it can establish an offline gap of at least five seconds:
- `source='self_downtime'`;
- `tier=6`;
- `confidence=0.35`;
- `locked=0`;
- `created_at=int(now)`;
- `branch_id='systems'`.

The insert does not set `last_referenced_at`, so the schema default is NULL, and it leaves `paused` at its default 0.

## 2. Stage-3 lifecycle

The tracked `nex_keepalive.sh` launcher sets `NEX5_TIER_CLIMB=1`. The active WorldModel starts an hourly decay worker. `BeliefPromoter.decay_pass()` ages unlocked beliefs with `COALESCE(last_referenced_at, created_at)`:
- Tier 6 uses the 30-day idle window when Tier Climb is ON;
- Tier 7 uses the ordinary 48-hour idle window. Both cutoffs use the same `created_at` value; demotion does not reset the clock. Once the row exceeds 30 days, it already exceeds 48 hours, so a later hourly pass can move Tier 7 to Tier 8.

If a `self_downtime` row remains unreferenced, it can move Tier 6 → Tier 7 after 30 days and then Tier 7 (the Stage-3 decay ceiling) on the next eligible hourly pass. The Tier-7 48-hour predicate still measures from the original `created_at`; it does not start a new 48-hour clock at demotion. This is conditional on no intervening reference/other lifecycle change; no live host row was inspected.

## 3. Fountain consumer is a direct source lookup

The downtime block in `FountainGenerator._build_prompt()` runs when a beliefs Reader is available. Its query is:

```sql
SELECT content, created_at
FROM beliefs
WHERE source='self_downtime'
ORDER BY created_at DESC
LIMIT 1
```

There is no predicate for:
- age or recency;
- `tier < 8`;
- `paused = 0`;
- a non-retired `erosion_stage`;
- `last_referenced_at`.

The prompt path also does not mark the row as read/consumed or update `last_referenced_at`. It appends the exact content under `Before now, there was a gap:`.

Consequently, a Tier-8 row—or a paused row—can remain the selected downtime record and be included in subsequent prompts if it is still the newest `self_downtime` source row. A newer downtime record supersedes it by ordering, but ordinary tier/paused state does not suppress it in this direct query.

This is a separate consumer from the normal own-content candidate path and is not covered by the older PR #103 paused/retired Fountain filter proposal.

## 4. Characterization in PR #483

Draft PR #483 adds `test_tier7_paused_self_downtime_still_reaches_fountain_prompt`:
1. Creates a temporary state snapshot file whose mtime is 40 days old.
2. Calls the real `downtime.record_boot()` with controlled `now`, creating a Tier-6 source row with NULL `last_referenced_at`.
3. Calls the real `BeliefPromoter.decay_pass()` twice with `NEX5_TIER_CLIMB=1`, moving the fixture row Tier 6 → Tier 7.
4. Marks the row paused in the temporary database.
5. Builds a prompt with the real `FountainGenerator` and asserts the Tier-8 paused record is still included.

Latest test head: `874de1564abb458e0491274b13eae6e329f8b73b`; exact-head CI is pending. The test does not establish that any live host has actually injected a stale Tier-8 downtime row.

## 5. Intent remains unresolved

The source comment describes this block as a standing self-description that remains continuous across the gap, so persistent carry may be intentional. The code does not state whether the record should remain visible after lifecycle demotion, pause, age or replacement. Preserve the observation; do not invent an expiry, acknowledgement or lifecycle gate.

The design question is narrower than “should memory expire?”: should this special continuity witness be exempt from ordinary belief eligibility, or should the prompt consumer honour its tier/paused/age state? This requires the existing contract or founder authority, not a source-only guess.

## 6. Next bounded work

1. Verify PR #483 exact-head CI.
2. Check whether any approved document explicitly grants `self_downtime` standing-context exemption from normal tier/paused eligibility. If not found, retain UNKNOWN and request the governing decision only if a runtime change is proposed.
3. Keep repeated carry, lifecycle state and prompt eligibility as separate properties.
4. Do not add a TTL, unpause the row, restore tier, or change its source query as part of Phase 0 characterization.

**Boundaries:** test-only characterization and documentation; no runtime source, schema, feature flag, data, host state, frozen specification, roadmap, Gate 0 or Phase 1 authority changed.


## Decay ceiling correction (29 November 2026)

Inspection of `BeliefPromoter.decay_pass()` shows `new_tier = min(7, row["tier"] + 1)` and skips the row when the computed tier is unchanged. Ordinary Stage-3 decay therefore stops at Tier 7; it does not move a Tier-7 row to Tier 8. PR #483's corrected fixture tests a paused Tier-7 witness after one actual Tier-6 → Tier-7 pass. The direct downtime prompt query has no tier predicate, but this study does not establish any other producer of Tier-8 `self_downtime` rows.


## Exact-head fixture result — PR #483 (29 November 2026)

Workflow `46263571502` passed at head `874de1564abb458e0491274b13eae6e329f8b73b`: 3,080 passed, 7 skipped, 5 xfailed, 86 subtests. Baseline gate passed. Mind Map check: 30 nodes, 0 unverified, 12 dark, 2 blocked. The fixture proves that a Tier-7 paused downtime witness remains prompt-visible in this path; it does not prove a live host has such a record or determine the intended exemption policy.
