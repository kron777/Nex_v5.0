# C12-D4 — same-ID belief revision and new edge admission (2 December 2026)

Phase 0; no production changes. Pre-card ledger rev755; measured rev758. Credit independent source census rev738 and C12-D1 retirement-prefix counterexample. Question: can a successful ordinary-prose revision change new association eligibility depending on cache history? Benefit: evidence of whether an operator can trust current-text graph associations. No policy or remedy authorized.

## Source and scope
Pinned #505 997d8dac1a2272ba2a8219f2a966a1bda84abba8. Original Crystallizer c0a5cf1388825e7fc9438cf1188aedd8e2ed8959 L683–726 near-match, L759–808 selected upgrade; caller L350–399 checks semantic-repeat result and NEX5_BESTOFCLUSTER. Selected method text verified length1680/FNV cc99e98 and length2243/FNV 4c209b77 against connector source. Full original edge_builder 8660f820d3c9df11e31afa949cd6290e84a569e6 and embeddings e9bfae8d2636fed21c4ff21e612477cd888bb3cc, canonical archived Reader/Writer and Watcher, eleven full Git blob IDs verified. The upgrade's actual atomic write_many updates beliefs.content and fountain_crystallizations.content without changing ID. Edge builder L66–137 uses original ID-keyed embed_belief and .75 threshold. Near-match uses uncached embed and .85 threshold. Full generator, outer caller gate, actual model and calibrated score not exercised; controlled scorer .4/.8 and synthetic encoder angles 0,+40,-40, partial disposable SQLite schemas. All real timestamps retained, no live flags or production store.

## Measured result
Two local process executions, three arms each. Each has two eligible current candidates, no prior edges, warm old ID vectors. Old control executes near-match and rejects upgrade via equal scores; warm and cold execute original successful upgrade and commit both content tables. Cold alone removes cached ID1 after upgrade; ID2 untouched. Post-upgrade rows identical in warm/cold within each process, including timestamps, IDs, source and confidence.
 
| Measurement | Old/no upgrade | Revised/warm | Revised/cold |
|---|---:|---:|---:|
| Actual near-match ID | 1 | 1 | 1 |
| Upgrade return | None | 1 | 1 |
| Edge cosine, each direction | .8830222189 | .8830222189 | .5868240595 |
| New reciprocal edges | 2 | 2 | 0 |
| Edge embedding requests | 4 | 4 | 4 |
| Actual encoder calls, incl warmup and near-match | 4 | 4 | 5 |

Six integrity checks and exact closed-store readbacks pass. Each arm has two cosine calls, 2 considered, 0 skipped. Warm uses old vector although current text supplied; cold encodes revised content. 96 raw differences preserved, all numeric timestamp-role leaves, validated common fixture stamp, recent cutoff, edge timestamps; identical stdout and empty stderr; not full byte identity. Initial Watcher SOURCE_CONFIRMED rejected missing evidence_refs before any experiment; original failed attempt retained and corrected. Native Watcher criterion C12-D4:mutable-content->cached-vector->edge-admission TEST_PASSED; native RDO and Extrapolator linkage OPEN. No independent reviewer or full app/host execution.

## A–E interpretation
A trace: actual semantic match -> original same-ID update of belief and crystallization -> actual cache hit/miss -> new edge selection -> canonical persistence. B connection: current textual input is insufficient to ensure vector freshness if identity remains unchanged. C effect: two new associations admitted in warm arm but not otherwise identical cold arm; cache removal alone changes receiver decision. D remedy: none authorized; governing revision/cache contract required. E propagation questions: does a normal runtime writer or another owner invalidate cache before the next edge tick? Verify complete actual entrypoint/flag path. Does a later consumer retrieve these new edges? Need original graph consumer under fixed rows and changed edge state, checking existing evidence first. Does historic association intent permit retaining or adding edges on old representations? Founder/spec decision. Earlier retirement-prefix safeguard is not disproved because this test uses ordinary revised prose.

Archive nex-c12-d4-cache-upgrade.tar.gz (42257 bytes; SHA256 e25fcb3c61e48959c3a038d00c653ceadda795e519bbbb8e62e54a0f60cbcbfd; 49 manifest entries checked). Includes selected methods, eleven original files, pre-card, harness, failure receipt, two complete raw receipts, SQLite stores, Watcher records, comparison. Manual-owner wording: "Under selected original same-ID upgrade and edge-builder execution with controlled vectors/scoring, warm ID-keyed cache admitted two associations that cold ID1 cache did not; current rows identical. Full runtime and governing freshness requirements open." Owner integration pending. No claim of live defect, approved fix, merge or Gate0 advancement.
