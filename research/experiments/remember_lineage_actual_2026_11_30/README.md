# G-55 canonical lineage research evidence package

Exact application runtime: `997d8dac1a2272ba2a8219f2a966a1bda84abba8` (#505). Corrected frozen experiment source SHA-256: `66a12ef41a2c31972eccba93d8b7225ed5245588cc094a5195182526dfb75ef9`. Phase 0 / Gate 0 pending.

Four archives preserve 160 original files (60,948,466 uncompressed bytes). Every archive has an adjacent complete manifest containing each member's original absolute path, preserved relative member path, byte length, SHA-256, file mode and original modification time. A separate post-build readback checks all 160 members directly against both manifest and original file bytes; nothing is extracted or executed by that readback. Real timestamps in receipts and other file contents are retained unchanged.

| Archive | Contents | Members |
|---|---|---:|
| `nex_g55_source_history_2026_11_30.tar.xz` | Frozen actual runner, prior runner sources, original source/scope/pre-run reviews, audit source code, and exact pinned containment helper | 18 |
| `nex_g55_actual_complete_evidence_2026_11_30.tar.xz` | Three complete actual receipts, commands/stdout/stderr, partial observer/integrity records, both failed-oracle attempts, root canonical/readback/refusal audits | 32 |
| `nex_g55_canonical_stores_2026_11_30.tar.xz` | All three successful canonical stores and their audit-created sidecars (54 files), plus both failed-attempt store cohorts (12 files), separated by original role/case paths | 66 |
| `nex_g55_final_review_and_prior_model_ci_2026_11_30.tar.xz` | Complete raw pairwise differences, full per-run validations, final reviews, original source-model independent replay and preceding-head CI evidence, selected starting documentation/ownership | 44 |

Runtime checkouts and private Git metadata are excluded. The separate active G-73 task/report is excluded. Every other selected G-55 original remains byte-identical; failed attempts and historical sources are preserved separately from successful results.

## Result and its boundary

One original RememberLoop tick commits child 79 from old/recent parents 77/78 through original canonical Writer/Reader and the real TaggingBeliefWriter. Original ancestry is empty. Two later original `record_reference` control calls make both parents visible and change the child's independent-other-branch count 0→1; removal restores it to 0 while retaining all 79 beliefs. Parent use days are 0→1→0, with sustain score zero throughout under the one-day burst rule. Four scorer calls and three ancestry calls give 43 original consumer SELECTs. The fixture supplies an explicitly synthetic in-process Voice response; it makes no provider, HTTP, background loop, native-browser or host claim. Three exact existing Fountain CREATE literals initialize a missing scorer-input table in disposable data; Fountain itself is not executed.

All three complete raw comparisons retain 8,296 differing leaves; literal root remapping leaves 2,617. Every remaining difference is source-validated (separate clocks/aliases, exact score formulas, SQLite numeric rendering, physical close durations, and verified Gitfile/database hashes), leaving no unexplained stable differences. The full normalized digest is `484c544efdb863fefd1d0d5af1fb92b7bf6c8d354af98b0d89a01e8a2c0c2ea0`; complete raw receipts are not equal.

The original failed numerical oracle used chained floating additions instead of the source's Python built-in sum. It failed before the producer ran; the correction changes only the research oracle. Both failed attempts, unchanged original source and precise failure analysis remain present. Do not treat this as a newly broken runtime.

## Reproduction

Extract the four archives into a new directory; their role-prefixed members do not overlap. The actual runner and helper can be invoked from the extracted source-history packet with a clean exact-runtime checkout and fresh destinations:

```bash
/path/project-venv/bin/python -B \
  g55-author/exp_remember_lineage_actual_2026_11_30.py \
  --code /path/clean-exact-997d8dac-checkout \
  --workdir /path/new-disposable-evidence \
  --output /path/new-result.json \
  --containment-helper dependencies/exp_chat_recent_query_failure_2026_11_30.py
```

The successful executions used project Python 3.12.14. Preserve original clocks and the current precise source pins. The runner refuses existing destinations and paths inside the runtime. It closes real Writer workers and records complete source/filesystem integrity. Its own read-only database audit can create WAL/SHM sidecars; the false directory-equality result and those actual sidecars are intentional preserved observations, not a failed result. Original main database hashes remain unchanged during the audit.

The offline independent audit source preserves the actual absolute workspace input paths used for its completed execution. It is historical executable source rather than a claimed portable archive wrapper; any future relocated audit needs explicit reviewed path rebinding. No extra actual study replay is needed merely to consume this packet.

Current-head publication CI, expected-head fast-forward publication, continuing research ownership and Gate authority are separate from these standalone research archives.
