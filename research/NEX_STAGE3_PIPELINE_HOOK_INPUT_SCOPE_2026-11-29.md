# Stage-3 pipeline-hook input scope and corroboration effects — 29 November 2026

**Repository:** `kron777/Nex_v5.0`  
**Source snapshot:** main `b0b1171dce7757daa20ce1f417de2530b789b6cc`  
**Related test:** draft PR #486, candidate head `41d7a1c2f8be09abaece63efaef78f3bb10da522`; exact-head CI not yet reported.  
**Status:** Phase 0 source/fixture characterization; no policy or runtime change.

## 1. The data available at each boundary

Stage 1's `SenseEvent` carries four separate fields: `stream`, `payload`, `provenance` and `timestamp`. The base Adapter persists all four into `sense_events`.

Stage 2's Step F receives `stream` and `provenance` separately. Its pipeline-event Writer call stores:
- `sensation_source = provenance or stream`;
- `branch_id`, `magnitude`, and `valence`;
- `meta = {"stream": stream}`.

But the optional post-F callback receives a smaller dictionary:
- `sensation_source = provenance or stream`;
- `branch_id`;
- `magnitude`;
- `valence`.

It does **not** receive the original event payload, a separate stream field, the timestamp, or an attendance-success result. The stream is present in the persisted F-row meta, but is omitted from the callback envelope whenever provenance is available.

## 2. Representative provenance is source metadata, not event content

The Stage-1 Adapter contract describes provenance as a source URL or descriptor. For example, the tracked ArxivAI adapter sets provenance to the constant endpoint `https://export.arxiv.org/api/query`; individual article title, link, summary, publication date, authors and tags live in the separate payload. The internal Temporal adapter uses the fixed descriptor `substrate://clock`.

Therefore, on these normal adapter paths, the Stage-3 hook does not receive the article's actual title/summary or the temporal payload. It receives the stable source descriptor and the branch ID.

## 3. What PipelineHooks actually matches

`PipelineHooks.on_pipeline_event()`:
1. rejects magnitude below 0.6;
2. tokenizes `sensation_source` and `branch_id`;
3. reads up to 50 newest candidate beliefs with `tier <= 7`, `paused = 0`, `locked = 0`;
4. when `NEX5_TIER_CLIMB=1`, it also adds up to 500 Tier-6 candidates not already in the first set;
5. tokenizes each belief's content and corroborates when overlap divided by the event-token count is at least 0.7.

The callback path contains no payload text and no explicit stream field for this match. The match is based on provenance/stream fallback and branch metadata, not direct comparison with the event's observed content.

There is no episode-level deduplication or cooldown in this hook. Each qualifying callback can call the promoter again for each matching belief row.

## 4. The downstream effect is not merely a read

The real `BeliefPromoter.corroborate()` performs a Writer transaction. It increments `corroboration_count` and refreshes `last_referenced_at`; when the source-tier threshold is reached, it resets the count and promotes the belief one tier. Existing `tests/test_world_model.py` verifies that three corroborations promote a Tier-7 belief to Tier 6; the source threshold table also specifies five for Tier 6 → 5.

This means that repeated qualifying F callbacks can, conditionally, affect belief lifecycle and promotion even when Bonsai attendance for a particular callback returned `None`. The callback's matching input is metadata rather than the raw payload. The combined production frequency, candidate distribution and intent of that evidence contract remain unmeasured/UNKNOWN.

## 5. Test boundary and interpretation

PR #486's fixture now checks that the callback contains exactly `sensation_source`, `branch_id`, `magnitude` and `valence`, with no payload/stream field, while it runs the real PipelineHooks implementation against a controlled synthetic belief reader and recording promoter. The test uses a payload title with no token overlap with the synthetic belief; the controlled provenance/branch tokens are sufficient for the hook threshold. This isolates the hook's current input contract.

The fixture still uses test doubles for the pipeline-event Writer, belief Reader and promoter. It does not establish a real database row, corroboration count increment, tier promotion, live-host event frequency or model uptake. Existing World Model tests independently verify the real promoter's threshold behavior.

**Disposition:** an important evidence-provenance and consumer-contract question, not yet a defect verdict. A feed descriptor and branch label may intentionally represent source-level corroboration, but the frozen specification/roadmap contract for that choice has not been located. Do not silently add payload text, pass a new stream field, deduplicate events, change thresholds or alter promotion behavior. First establish what kind of corroborating evidence the contract intends and whether source-level repetition is supposed to count independently.

**Next bounded study:** trace the active producers and their provenance values as a set, then determine whether the same fixed provenance/branch token combination can repeatedly match the same belief population under the current source-tier policy. Use controlled fixtures only; no live database/host mutation. Phase 0/Gate 0 remains; Phase 1 is not authorized.
