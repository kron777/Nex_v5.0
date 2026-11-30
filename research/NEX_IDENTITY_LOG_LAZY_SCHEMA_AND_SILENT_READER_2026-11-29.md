# NEX identity_log lazy schema and silent Fountain reader

**Source baseline:** `b0b1171dce7757daa20ce1f417de2530b789b6cc`.  
**Scope:** schema ownership and failure behavior for the `identity_log` prompt reader.  
**Disposition:** source study only.

## Findings

1. The tracked `substrate/schema/dynamic.sql` does not create the `identity_log` table.
2. `theory_x/life/identity_loop.py::_ensure_identity_log()` creates the table and indexes lazily. It is reached through the identity-loop writer functions.
3. The bounded normal-boot caller scan recorded in INDEX §96 found no call to `identity_loop()` or `identity_tick()` from `run.py`, `gui/server.py`, the Fountain builder or other tracked `theory_x/life/` modules. The keepalive launcher starts `run.py`; no separate tracked identity-loop service/script entrypoint was located.
4. `FountainGenerator._build_prompt()` queries the latest `identity_log` row inside a broad `try/except`. A missing table or query error is swallowed; the optional identity-log prompt block is skipped.
5. Therefore a fresh database without a prior manual/external identity-loop invocation may have no `identity_log` table and the Fountain reader contributes nothing. A table/row left by a prior or external invocation remains readable. Live host DB contents are UNKNOWN.

## Consequence

Identity Block (controlled by the tracked launcher flag), identity_log reader and self_downtime witness are three separate prompt-construction paths. The first can use the boot-written self_location floor. The second has a producer whose normal boot invocation is not located and whose storage table is lazy. The third is sourced from beliefs.db and has separate witnessed provenance.

Do not wire the identity loop or claim the identity_log is currently active based on its reader alone. Verify actual host state read-only if a runtime claim becomes necessary.

**Boundaries:** no runtime code, schema, flags, data, host state or action authority changed. Phase 0/Gate 0 only.
