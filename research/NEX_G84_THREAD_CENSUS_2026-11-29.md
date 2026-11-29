# G-84 — process-wide census of background-thread construction sites

**Evidence snapshot:** `main` at `b0b1171dce7757daa20ce1f417de2530b789b6cc`, 29 November 2026.

**Evidence classes:** source only, plus a static guard test (`tests/test_thread_census.py`). No process, flag, database or host was read. Runtime thread state and host SIGTERM behaviour are UNKNOWN.

## 1. Why this was opened

INDEX §58 records that the merged producer-shutdown work (#416) "is repository CI evidence, not host-level SIGTERM validation or a process-wide thread census". The backlog's G-84 entry still describes step 1 (#348) and the Writer-level fix (#280).

So it is unclear whether any background thread that writes through a shared Writer remains outside `AppState._quiesce_producers`. This note answers that from source.

## 2. Method

An AST scan of every non-test module finds:
- `Thread`, `Timer`, `ThreadPoolExecutor`, `ProcessPoolExecutor`, `start_new_thread` and `Process` constructions;
- classes that subclass `Thread`.

A text grep over the same tree finds the same set. Each site is keyed by its file and its owning class, or by its outermost function when there is no class. There are **35 sites**.

## 3. Result

| Classification | Count | Shutdown owner |
|---|---|---|
| managed | 28 | An `AppState` field that `_quiesce_producers` (`gui/server.py:835`) signals and joins, and that run.py publishes |
| scheduler | 1 | `SenseScheduler` adapter threads, joined by `Scheduler.join()` inside the same deadline |
| writer | 1 | The Writer's own worker, joined by `Writer.close()` (`substrate/writer.py:177`) |
| unreached | 3 | No production code constructs or starts them |
| unmanaged | 2 | Reachable and not quiesced; neither touches a Writer |

### Managed (28)

- **AppState fields:** `decoder_loop`, `speech_consumer`, `strike_protocol` (delayed checks through `_threads` under `_thread_lock`), `arc_loop`, `diversity_loop`, `genius_tagger`, `substrate_harmonic`, `signal_loop`, `novel_association`, `edge_generator_loop`, `affect_state`, `counterfactual_node`, `competing_drives`, `drive_emergence`, `resolver`, `predictive_substrate`, `self_maintain_shadow`, `social_presence`, `throw_net_monitor`, `persona_responder`, `self_mind_view`, `warrant_recorder`, `self_pred_loop`, `world_pred_loop`.
- **Builder states:** `dynamic`, `world_model` and `membrane` (through `_stop`/`_threads`) and `fountain` (through `stop`/`_thread`).

Each explicit start in run.py now goes through `_own_and_start()`, which publishes the field before it starts the worker.

### Unreached (3)

- **`DriveHistory.start_loop`** (`theory_x/stage_drives/drive_history.py:77`): no production caller. Its loop is `while True` with `time.sleep` and has no stop signal (`:83`), so wiring it into boot would also need a stop.
- **`WarrantPass.start_loop`** (`theory_x/stage_warrant/warrant.py:280`): no production constructor. G-75's lifecycle question stays open and is not decided here.
- **`scripts/replay_retrieval.py`**: an offline script; nothing on the boot path imports it.

### Unmanaged (2)

**`quality_synthesis.start_loop`** (`theory_x/stage_tom/quality_synthesis.py:157`)
- **When it starts:** `FountainGenerator.__init__` starts it when `NEX5_QUALITY_SYNTH=1`, which the launch line sets (`nex_keepalive.sh:225`).
- **What it reads and writes:** it reads `conversations.db` and `dynamic.db` through its own connections and writes `data/quality_signal.json`. It touches no Writer, so it is not a Writer-close hazard.
- **Residuals** (source-level; none reproduced):
  1. It has no stop signal. `_graceful_standby` ends the process with `os._exit` (`run.py:997`) wherever the thread is. Because `write_text` (`:136`) is not atomic, a kill during the write could leave a truncated file. `stage2_dynamic/attention.py::_quality_multiplier` catches the parse error and keeps its cached verdicts, which are empty, so neutral, after a restart. It does not advance its reload timestamp on failure, so it re-reads the file on every call until a valid file appears. The next pass runs 300 s after boot (`:150`).
  2. It starts while `build_fountain` constructs the generator (`theory_x/stage6_fountain/__init__.py:124`). That is before the Fountain start gate, and the builder's startup rollback does not stop it.
  3. One production `FountainGenerator` construction exists, so one loop runs per boot.

**`speech/on_demand.speak_async`** (`speech/on_demand.py:117`)
- It is the admin speech route.
- Its worker only synthesises and plays audio.
- It needs a running `SpeechQueueConsumer`, which the launch line's `NEX5_SPEECH_ENABLED=false` (`nex_keepalive.sh:214`) prevents.

## 4. Guard

`tests/test_thread_census.py` turns this census into a CI check. It fails when:
- a construction site appears that `CENSUS` does not classify, or a `CENSUS` entry has no site left;
- a managed field is missing from `AppState`, from the `_quiesce_producers` producer tuples, or from run.py's publication;
- `Scheduler.join` or `Writer.close()`'s join disappears;
- an unreached starter gains a production caller or import.

**Mutation checks** (each restored afterwards):
- adding an unclassified thread;
- dropping `competing_drives` from the registry;
- starting `genius_tagger` without publishing it;
- starting `DriveHistory` from run.py;
- removing `Writer.close()`'s join.

Each turned the intended assertion red.

**Limits:** threads started inside third-party libraries (the HTTP server, audio, model runtimes) and threads created through dynamic dispatch are invisible to a static scan.

## 5. For the founder

1. **G-84 status.** By this census, every thread construction site that writes through a shared Writer is in the quiesce registry. What remains is host-level SIGTERM validation (UNKNOWN from here) and library threads, which a static census cannot cover. Should the backlog mark G-84 closed for repository-registered producers, with host validation open? Its status is left unchanged here.
2. **`quality_synthesis`.** No fix is selected; this is on a launch-armed path that feeds attention. Options:
   - **(a)** write `quality_signal.json` atomically (temporary file, then `os.replace`);
   - **(b)** give the loop a stop event and hold it on AppState;
   - **(c)** leave it. The consequence is neutral multipliers for at least 300 s after a rare kill during the write.

## 6. Not changed here

- No runtime code, flag, launch line, database or host state.
- `INDEX.md`, its plain-text mirror, the defect backlog and `PHASE0_HANDOFF.md` are being edited by open #444, #446, #447 and #473. Their G-84 entries will be synchronised once those land.
