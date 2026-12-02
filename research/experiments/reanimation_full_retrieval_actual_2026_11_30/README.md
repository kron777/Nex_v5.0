# Actual reanimation / complete retrieval evidence

The source report is `../../NEX_REANIMATION_FULL_RETRIEVAL_ACTUAL_2026-11-30.md` and the portable frozen driver is `../exp_reanimation_full_retrieval_actual_2026_11_30.py`.

## Evidence layout

- `*.raw-receipts.tar.xz`: complete author, independent and root raw receipts, partial/integrity files, actual execution commands and stdout/stderr, plus the three destination-refusal receipts.
- `*.author-run-data.tar.xz`, `*.independent-run-data.tar.xz`, `*.root-run-data.tar.xz`: each run's 18 original canonical database/sidecar files.
- `*.source-history.tar.xz`: exact source protocol, source pins, final and never-executed initial instruments, pinned containment helper, pre-run reviews and execution/packaging programs.
- `*.final-review.tar.xz`: 18 independent review artifacts, including complete compressed leaf differences and offline parser correction history, plus the root exact-source/return review.
- Every archive has its own JSON member manifest. The final review and sixth-archive readback are also exposed directly as JSON.

These preserve actual clock, path, identity and random-seed variations. Full raw equality is not asserted. The cohort, dormant eligibility and generator counters are explicitly synthetic; only the original production methods and their canonical isolated effects are measured. G-80 remains open for the broader delivery/durability contract.

## Reproduction

Use a new clean worktree at `997d8dac1a2272ba2a8219f2a966a1bda84abba8`, a compatible environment with the repository's dependencies, and previously nonexistent output/work directories. The exact original commands are in the raw-receipts archive. Run the unchanged portable driver with `--code`, `--workdir`, `--output`, `--containment-helper`, `--protocol`, and `--source-pins`. The helper is `../exp_chat_recent_query_failure_2026_11_30.py`; protocol and pins are available in the source-history archive or the preceding source-protocol publication. Each dependency is hash-checked. Do not point the fixture at live NEX data.
