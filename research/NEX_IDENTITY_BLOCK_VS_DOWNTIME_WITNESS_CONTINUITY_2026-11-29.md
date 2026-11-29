# NEX identity continuity is composed from separate standing claims and downtime witnesses

**Source baseline:** `kron777/Nex_v5.0` main at `b0b1171dce7757daa20ce1f417de2530b789b6cc` (29 November 2026).  
**Scope:** distinguish Fountain's guaranteed Identity Block, the older identity_log statement block and the `self_downtime` witness.  
**Disposition:** source research/documentation only. No runtime change.

## 1. Identity Block is default-OFF in source but ON in the tracked launcher

`theory_x/stage6_fountain/identity_block.py::enabled()` checks `NEX5_IDENTITY_BLOCK == "1"`. The generator has an explicit conditional call to `identity_block.append()`; when the flag is OFF the block is not assembled.

The tracked `nex_keepalive.sh` launch command explicitly sets `NEX5_IDENTITY_BLOCK=1`. Therefore:
- source/default behavior is OFF if the variable is absent;
- the tracked launcher configuration enables it;
- actual live host process inheritance/overrides remain UNKNOWN until host runtime state is inspected.

Existing `tests/test_identity_block.py` exercises real prompt building with the flag off and on, the always-present floor under the ON setting, the affinity-controlled extras, self_location fallback and deferral to the identity-ablation treatment arm.

## 2. Identity Block floor is not the downtime witness

The block selects one floor claim from `source='identity'`; if no authored identity claim exists, it falls back to `source='self_location'`. The latter is written by the boot-time self-location commitment before Fountain starts. Neither query selects `self_downtime`.

Up to two extras are selected from `identity`, `identity_loop` and `self_location` with affinity >= 0.40. Affinity controls extras, not the presence of the floor. The source comment says the block is meant to guarantee continuity rather than make identity win an affinity draw.

The separate `self_downtime` block is assembled later in `FountainGenerator._build_prompt()`, beneath the heading `Before now, there was a gap:`. It expresses the observation that NEX was OFF and for how long. It is not the floor identity claim and does not replace self_location.

## 3. There is also a separate identity_log continuity block

After the optional Identity Block, `_build_prompt()` independently reads the newest `identity_log` statement and passes it through the identity-ablation adapter. This is another prompt contribution with its own store and experiment gate. It is not sourced from `self_downtime` either.

Current Fountain prompt composition can therefore contain three distinct continuity contributions in sequence:
1. **Standing Identity Block** — one authored identity claim or self_location floor, optionally plus affinity-selected self-beliefs; gated by NEX5_IDENTITY_BLOCK.
2. **Identity-log statement** — latest composed identity statement from the dynamic store, subject to the identity-ablation condition.
3. **Downtime witness** — latest self_downtime belief from the beliefs store, appended under “Before now, there was a gap:”.

These carry different semantics: who NEX says she is; what her identity loop last said; and the fact/duration of an offline gap.

## 4. Provenance distinction

`affinity_loop.PROVENANCE_BASE` explicitly maps `self_downtime` to `_WITNESSED` (0.45): observed about itself because it was OFF, not authored. Identity's floor source is authored `identity` or system `self_location`. Do not collapse those source identities or promote the downtime witness into an authored claim.

## 5. Evidence boundary

Source establishes the three prompt-construction contributions and the tracked launcher setting. Existing Identity Block tests establish the flag-controlled builder behavior in fixtures. This does not prove what effective environment a currently-running host process inherited, whether a particular host prompt included all contributions, whether the model used them, or whether identity continuity improved behavior.

**Next:** preserve the separation in architecture documentation. If stronger runtime claims are needed, observe one actual prompt assembly and capture effective flag values in a read-only host snapshot. Do not make a behavioral adjustment from this source trace.

**Boundaries:** source research and documentation only; no runtime, flags, schema, database, host state, frozen specification, roadmap, Gate 0 or Phase 1 authority changed.
