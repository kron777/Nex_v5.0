# NEX Identity Block floor and extras bypass ordinary belief lifecycle filters

**Source baseline:** `kron777/Nex_v5.0` main at `b0b1171dce7757daa20ce1f417de2530b789b6cc` (29 November 2026).  
**Scope:** characterize floor and affinity-extra selection in `theory_x/stage6_fountain/identity_block.py`.  
**Disposition:** Phase 0 source study and test-only characterization in draft PR #485. No runtime change.

## 1. Two selection queries

When the tracked launcher enables `NEX5_IDENTITY_BLOCK=1`, the generator calls `identity_block.append()`.

The block's floor query selects one row from `source IN ('identity', 'self_location')`. If any authored `identity` claim exists, a claim is used; otherwise it falls back to the boot-written `self_location` commitment. This floor is not selected by affinity and is described in source comments as a guaranteed standing claim.

The extras query selects up to two rows from `identity`, `identity_loop` and `self_location`, requiring affinity >= 0.40 and ordering by affinity. Affinity controls extras, not floor availability.

Neither query includes:
- `paused = 0`;
- `tier < 8`;
- a non-retired `erosion_stage`;
- a recency cutoff.

Thus a paused, Tier-8 or retired identity row can remain eligible for the floor and/or affinity extras if its source and (for extras) affinity still match. The queries do not refresh or change lifecycle state.

## 2. Why this is not automatically a defect

The Identity Block is explicitly designed to preserve a standing self-claim independently of ordinary affinity arbitration. A stale identity statement may be retained deliberately as a stable identity anchor, or the absence of lifecycle predicates may be an omission. The source alone does not settle that policy.

Do not collapse this into the separate downtime path:
- Identity Block floor: authored identity or self_location.
- Identity Block extras: affinity-selected identity/self_location/identity_loop sources.
- identity_log reader: optional latest composed statement; its producer has no tracked normal-boot caller located (§§96–97).
- self_downtime: witnessed offline-gap record, a separate prompt section.

## 3. Characterization in PR #485

Draft PR #485 adds a real prompt-builder fixture:
1. Seed the five existing authored identity claims.
2. Mark source='identity' rows paused=1, tier=8, erosion_stage='retired'.
3. Enable the flag and build a Fountain prompt.
4. Assert one floor plus two affinity extras remain in the identity-block slot and prompt.

Latest head and exact-head CI are pending. The test establishes the query behavior under explicit fixture state; it does not establish the effective host environment, whether stale identity claims exist in the live database, or whether the standing-floor exemption is intended.

## 4. Next bounded work

1. Verify PR #485 exact-head CI.
2. Locate any approved specification or founder decision defining whether the standing identity floor is exempt from pause/retirement.
3. If the contract is absent, preserve NOT LOCATED / UNKNOWN. Do not add lifecycle filtering or weaken the floor without authority.
4. Any later lifecycle change must distinguish the floor from affinity extras; they have different responsibilities.

**Boundaries:** source study and test-only characterization. No runtime, schema, flag, database, host state, frozen specification, roadmap, Gate 0 or Phase 1 authority changed.
