# NEX identity_log writer is present but not boot-wired in the tracked normal path

**Source baseline:** `kron777/Nex_v5.0` main at `b0b1171dce7757daa20ce1f417de2530b789b6cc` (29 November 2026).  
**Scope:** bounded caller scan for `theory_x.life.identity_loop` and its `identity_log` producer.  
**Disposition:** source research only. No runtime change.

## 1. Producer implementation exists

`theory_x/life/identity_loop.py` implements:
- `identity_tick()`: checks once-per-local-hour composition, gathers current metrics, builds an identity statement, writes a row to dynamic.db `identity_log`, then attempts to write the same statement as a Tier-6 belief with source `identity_loop`;
- `identity_loop(state, stop)`: ensures the identity_log table, calls `identity_tick()` immediately, then loops every 300 seconds until stopped. The module docstring describes its four composition hours (00, 06, 12, 18 local time).

The module has one-pen writer injection and an isolated test file; implementation and unit-test existence are not evidence of production invocation.

## 2. Fountain consumer exists

`FountainGenerator._build_prompt()` reads the latest `identity_log` row ordered by `composed_at DESC` and adds it through the identity-ablation adapter. The reader is source-connected. If rows exist, it can surface the latest statement on a prompt build.

The separate `NEX5_IDENTITY_BLOCK` path can also select `identity_loop`-source beliefs as affinity-ranked extras. Its standing floor, however, is only source `identity` or fallback `self_location`.

## 3. Bounded production caller scan

The following tracked core entrypoints were inspected:
- `run.py`;
- `gui/server.py`;
- `theory_x/stage6_fountain/__init__.py` and `generator.py`;
- every tracked Python module under `theory_x/life/`;
- `nex_keepalive.sh`;
- the tracked `deploy/systemd/` service/timer paths.

No call to `identity_loop()`, `identity_tick()` or a `from theory_x.life.identity_loop ...` import/call was found outside the identity_loop module itself in that bounded set. `run.py` has no identity-loop construction/start site; the keepalive launcher starts `run.py` as its child and sets the Identity Block flag, but no separate identity-loop process/entrypoint was found in the inspected tracked service/launcher set.

Tests call `identity_tick()` directly. They do not establish background-loop startup. The module may be invoked manually or by an external/untracked process; live host process state remains UNKNOWN. Therefore the precise conclusion is **producer implementation present; tracked normal-boot invocation not located**, not a global proof that the loop never runs.

## 4. Consequence for continuity claims

Fountain's identity_log reader is a connected consumer, but fresh quarterly identity statements are not established as a normal-boot recurring producer path by the inspected tracked source. If an existing identity_log row is present, the reader can still surface it; absence of an active writer call does not prove the table is empty.

Keep these claims separate:
- Identity Block: its floor is guaranteed when the flag is enabled and a source='identity' or source='self_location' row exists.
- identity_loop: producer implementation exists; scheduled normal-boot caller not located.
- identity_log prompt read: connected; can surface existing rows.
- self_downtime: separate witnessed gap block.

## 5. Next bounded work

1. Preserve `identity_loop()` as NOT LOCATED at the production invocation boundary; do not wire it from analogy.
2. If an actual host runtime claim is needed, read-only inspect the current process/worker inventory and effective flag values, then check identity_log row timestamps without modifying state.
3. Do not start the writer or adjust prompt composition as part of Phase 0.

**Boundaries:** source research only; no runtime code, flags, database, host state, frozen specification, roadmap, Gate 0 or Phase 1 authority changed.


## Lazy table and silent reader qualification (29 November 2026)

The tracked `substrate/schema/dynamic.sql` does not create `identity_log`. The table is created lazily by `identity_loop._ensure_identity_log()`, which is reached from the identity-loop writer path. The bounded scan found no production caller of `identity_loop()` or `identity_tick()` from the tracked normal boot/GUI/Fountain/life entrypoints.

The Fountain reader opens dynamic.db and queries `identity_log` inside a broad `try/except`; a missing-table/query error is swallowed and the optional block is omitted. Thus on a fresh database with no prior manual/external identity-loop invocation, the table may not exist and the reader silently contributes nothing. An existing table/row from a prior or external invocation remains readable. The actual host DB state is UNKNOWN.

This tightens the classification: implementation present; lazy schema creator present; normal-boot producer caller NOT LOCATED; prompt reader present but conditional on table existence and row content. Do not describe the identity_log line as an established live continuity contribution from normal startup.
