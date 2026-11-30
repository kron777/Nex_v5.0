# NEX restart-resumed belief candidates versus actual Fountain prompt text

**Source baseline:** `kron777/Nex_v5.0` main at `b0b1171dce7757daa20ce1f417de2530b789b6cc` (29 November 2026).  
**Scope:** trace `StateSnapshotWriter` belief selection → `ResumptionSeeder` timestamp promotion → Fountain own-content candidate retrieval → text-render gate.  
**Disposition:** Phase 0 source trace and test-only characterization in draft PR #481. No runtime changes.

## 1. Snapshot selection is broader than an eligibility decision

`StateSnapshotWriter._fetch_recent_belief_ids()` selects up to five most recent beliefs where source is one of:
- `fountain_insight`
- `synergized`
- `auto_probe`

The query does not filter `paused`, `tier` or `erosion_stage`.

## 2. Resumption changes recency, not lifecycle state

`ResumptionSeeder._promote_beliefs()` updates `created_at = now - 1` for the selected IDs through the beliefs Writer. It does not change the row's `paused` state, tier or `erosion_stage`.

This is a recency promotion. It does not unpause the belief, promote its tier or restore a retired row to an active lifecycle state.

## 3. Fountain own-content candidate query

`FountainGenerator._retrieve_context_beliefs()` defines own-content sources including all three snapshot sources. Its main own-content query filters:
- `source IN _OWN_CONTENT_SOURCES`;
- `tier < 8`.

The query does not include `paused = 0` or `erosion_stage != 'retired'`. Therefore a paused, non-Tier-8 row from one of the snapshot sources remains eligible for the current own-content candidate list; a lower-tier row carrying the independent retired marker is also not blocked by this particular query. This is a source-level overlap with the wider paused/retired Fountain eligibility issue already proposed in older-base draft PR #103. That PR's base is `claude/nex-continuity-wire`, not current `main`; it is not a current-main validation or authorization to transplant its runtime fix.

## 4. Candidate selection does not equal text rendering

`_build_prompt()` splits the retrieved context into:
- `own_sense`, which is rendered in a separate “Things you've been reading about lately” block;
- distilled own-content sources, rendered in a separate “Some of what you've been thinking recently” block only when `NEX5_OWN_CONTENT_RENDER == "1"`.

The three sources saved for restart resumption are own-content sources, not `precipitated_from_sense`, so they do not use the always-rendered `own_sense` block. Their direct text rendering is behind the separate own-content flag. The code comments specify that this flag defaults OFF; the tracked `nex_keepalive.sh` command does not explicitly set it. The effective live host environment remains UNKNOWN and could inherit an external override.

Regardless of whether the text-render flag is enabled, `_build_prompt()` bumps activation for each belief in `context_beliefs` before the optional rendering gate. The exact downstream decision consumers of that activation value were not established by this bounded trace; do not describe activation as equivalent to text injection.

## 5. Actual continuity interpretation

There are two independent restart-related carry mechanisms:

1. **Downtime observation:** the latest `self_downtime` belief is read by a separate unconditional Fountain prompt block under “Before now, there was a gap”. Its no-age/no-consume semantics are in §89.
2. **Prior Fountain belief recency:** selected `fountain_insight`, `synergized` and `auto_probe` IDs are promoted at restart and can enter the own-content candidate pool. Their actual text appears in the prompt only when the own-content render flag is ON. Candidate selection, activation bump and language-model prompt inclusion must be reported separately.

This qualifies the ResumptionSeeder docstring's claim that the prior thoughts enter a “recent-context slot”: they are made recent candidates, but that alone does not establish that their content is rendered to the default prompt.

## 6. Characterization in PR #481

Draft PR #481 adds one isolated test in `tests/test_fountain.py`:
- inserts a tier-6 `fountain_insight` belief with `paused=1`;
- writes its ID into a temporary snapshot and invokes the real `ResumptionSeeder`;
- verifies recency is promoted while `paused` stays 1;
- verifies `_retrieve_context_beliefs()` returns the row;
- verifies prompt text is absent with `NEX5_OWN_CONTENT_RENDER=0` and appears with the flag set to 1.

Latest head `15c63eeacafb4ac6144bf26618be12609fd381c3`; exact-head CI is pending. It uses temporary SQLite and mocked VoiceClient; no live host or model is used.

## 7. Next bounded work

1. Verify PR #481 exact-head CI.
2. Keep the three contracts separate: snapshot selection, lifecycle eligibility, and prompt text rendering.
3. Revalidate the older PR #103 paused/retired filter proposal against current main before considering any implementation; do not merge its old-base changes as-is.
4. Locate the actual readers of `belief_activation` before claiming a candidate-only row has or lacks downstream influence.
5. Establish the intended restart-memory policy: candidate warming, text rendering, or both. No configuration change is authorized by this source study.

**Boundaries:** no runtime code, schema, feature flags, data, host state, frozen S-01–S-25/M1.8, Master Roadmap, Gate 0 or Phase 1 authority changed.


## Exact-head fixture result — PR #481 (29 November 2026)

Workflow `46261700858` passed at head `15c63eeacafb4ac6144bf26618be12609fd381c3`: 3,080 passed, 7 skipped, 5 xfailed, 86 subtests. Baseline gate and disposable sandbox probe passed. Mind Map check reported 30 nodes, 0 unverified, 12 dark, 2 blocked. The fixture proves candidate selection and OFF/ON prompt rendering for a paused Tier-6 resumed belief under explicit environment settings; it does not prove the actual host's inherited flag value.
