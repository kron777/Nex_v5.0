# NEX downtime observation to Fountain prompt continuity

**Source baseline:** `kron777/Nex_v5.0` main at `b0b1171dce7757daa20ce1f417de2530b789b6cc` (29 November 2026).  
**Scope:** trace a restart-time downtime record from production into the Fountain prompt builder and VoiceClient request construction.  
**Disposition:** Phase 0 source study plus test-only characterization in draft PR #480. No runtime remediation.

## 1. Producer: restart downtime observation

`run.py` invokes `theory_x.memory.downtime.record_boot()` before `ResumptionSeeder.run()`. The downtime recorder:
- prefers the clean-shutdown marker for an exact offline start;
- otherwise uses the `state_snapshot.json` modification time as a best-effort unclean-shutdown estimate;
- records one tier-6, confidence-0.35, unlocked belief with source `self_downtime` when the inferred gap is at least five seconds;
- writes through the shared beliefs Writer.

This record is a persisted belief, not a separate event database. Boot ordering matters because ResumptionSeeder subsequently consumes/moves the same JSON file.

## 2. Consumer: Fountain prompt construction

`FountainGenerator._build_prompt()` contains the Round 11 downtime-neighbourhood block. When a beliefs Reader is supplied, it executes:

```sql
SELECT content, created_at FROM beliefs
WHERE source='self_downtime'
ORDER BY created_at DESC LIMIT 1
```

If a row exists, the builder appends:
- the heading `Before now, there was a gap:`;
- the row's exact content.

This is a genuine producer-to-consumer path: the boot-time observation is read from the beliefs substrate and placed inside the Fountain prompt parts.

## 3. Persistence semantics of the prompt carry

The query has no age cutoff and does not mark the row as used, acknowledged or consumed. The same latest record is therefore selected again on every later `_build_prompt()` call until a newer `self_downtime` belief supersedes it or the row otherwise ceases to be available.

This is not one-shot resumption. It is a persistent carry-forward of the most recent downtime observation. The source comment frames it as continuity across the gap, but does not state a recency or one-shot policy. Whether indefinite repetition is intended remains UNKNOWN. Do not infer it is a defect or add a TTL/consumption mechanism without the governing contract.

## 4. Downstream model request

In the normal LLM-generation branch, `_generate()` calls `_build_prompt()` and passes the assembled string to `self._voice.speak(VoiceRequest(prompt=prompt, register=PHILOSOPHICAL, ...), beliefs=None)`.

`VoiceClient.speak()` puts `req.prompt` in the user-role message of the provider payload; the separately built system prompt is the system-role message. Thus source establishes the downtime carry's route to the model-facing request payload. It does not establish that the model semantically attends to the record, that the record changes subsequent behavior, or that the output is beneficial.

## 5. Characterization in PR #480

Draft PR #480 adds an isolated test in `tests/test_fountain.py`:
1. Create a temporary JSON snapshot with a controlled old modification time.
2. Call the real `downtime.record_boot()` against the existing temporary beliefs Writer.
3. Construct the real FountainGenerator against the same temporary beliefs Reader.
4. Build a Fountain prompt and assert the heading and exact recorded downtime belief appear.
5. Build a second prompt and assert the same record appears again, characterizing non-consuming repeated carry.

The test uses temporary substrate files and a mocked VoiceClient; it does not boot the host or call a live model. Latest test head `a94c85511d4eee6aa3eb1e9cfbb9ce7dea4d68f1`; exact-head CI is pending. A preceding PR #480 head had workflow run `46260982127`, but it is superseded by the new head and must not be used as final evidence.

## 6. Evidence status

| Edge | Evidence | Limit |
|---|---|---|
| run.py → downtime recorder | Source-inspected boot call | No new full boot integration test |
| downtime recorder → beliefs row | Source + existing downtime unit fixtures | No live host restart in this pass |
| beliefs row → Fountain prompt | Source query + new temporary-fixture prompt assertion | Exact-head CI pending |
| repeated prompt inclusion | Source query lacks filter/consume + second-build test | Exact-head CI pending |
| Fountain prompt → VoiceRequest → user-role payload | Source-inspected caller and VoiceClient serialization | No provider execution or model uptake |
| behavioural influence | UNKNOWN | No semantic/behavioural experiment |

## 7. Next bounded study

1. Verify PR #480 exact-head CI.
2. Keep the current no-age/no-consume behavior as observed; do not add an expiry or acknowledgement design on this source trace alone.
3. Establish the intended lifetime of a downtime record: persistent standing context, first-post-restart context, or bounded recent event. This is a design/authority question if the existing contract does not answer it.
4. If a behavioural claim is desired later, design a separate controlled observation comparing prompt inclusion against a pre-registered outcome. Prompt delivery alone is not evidence of semantic uptake.

**Boundaries:** no runtime code, schema, flags, databases, host state, frozen S-01–S-25/M1.8, Master Roadmap, Gate 0 or Phase 1 authority changed.


## Exact-head fixture result — PR #480 (29 November 2026)

Workflow `46261098808` passed at head `a94c85511d4eee6aa3eb1e9cfbb9ce7dea4d68f1`: 3,080 passed, 7 skipped, 5 xfailed, 86 subtests. Baseline gate and disposable sandbox probe passed. Mind Map check reported 30 nodes, 0 unverified, 12 dark, 2 blocked. This validates the two successive prompt-build assertions in temporary fixtures only; it does not establish live prompt frequency, model uptake or behavioural effect.


## Lifecycle eligibility boundary

A deeper pass found that the direct `self_downtime` Fountain prompt query filters only by source and ordering; it does not filter tier, paused state, age or retirement marker and does not update `last_referenced_at`. The Stage-3 decay path can age an unreferenced Tier-6 row to Tier 7 and then Tier 8 under the tracked `NEX5_TIER_CLIMB=1` policy, yet the direct prompt can still select it. See `research/NEX_DOWNTIME_PROMPT_LIFECYCLE_FILTER_GAP_2026-11-29.md` and INDEX §93. Draft PR #483 characterizes this with a real recorder/decay/prompt fixture; exact-head CI pending. The source comment calls the witness a standing self-description, so intended exemption remains UNKNOWN.
