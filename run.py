#!/usr/bin/env python3
"""NEX 5.0 — unified boot.

Starts the full stack in order:
  1. init_db (all 6 DBs, WAL mode, schema, keystone seeds, migrations)
  2. self-location commitment (Tier 1 locked belief)
  3. sense scheduler (28 adapters; external feeds auto-start during construction)
  4. dynamic formation (A-F pipeline, bonsai, crystallization)
  5. world model (belief retrieval, promotion, harmonizer)
  6. membrane (inside/outside classifier, self-model, router)
  7. fountain ignition (spontaneous thought loop)
  8. GUI server (Flask cockpit on port 8765)

All subsystems are wired into AppState before the GUI starts.
"""
from __future__ import annotations

import atexit
import types
import logging
import os
import signal
import threading
import time as _time

import nex_config
from alpha import ALPHA
from substrate import Reader, Writer, db_paths
from substrate.init_db import init_all

from theory_x.stage5_self_location.commitment import SelfLocationCommitment
from theory_x.stage1_sense import build_scheduler
from theory_x.stage2_dynamic import build_dynamic
from theory_x.stage3_world_model import build_world_model
from theory_x.stage4_membrane import build_membrane
from theory_x.stage6_fountain import build_fountain
from theory_x.stage_drives.competing_drives import CompetingDrives
from theory_x.memory.snapshot_writer import StateSnapshotWriter
from theory_x.memory.resumption import ResumptionSeeder
from theory_x.world_bridge.selector import WorldBridgeSelector
from theory_x.stage6_fountain.readiness import FOUNTAIN_CHECK_INTERVAL_SECONDS
from theory_x.modes import build_mode_state
from speech.voices import build_voice_state
from gui.server import AppState, create_app, _SHUTDOWN_TOTAL_BUDGET_S
from gui.shutdown_gate import ShutdownGate
from voice.llm import VoiceClient


def _own_and_start(state: AppState, field: str, worker, start_method: str,
                   stop_method: str):
    """Publish a worker to AppState before starting it; rollback a failed start.

    Builders that start internally must provide their own transactional rollback.
    This helper covers the explicit run.py start sites.
    """
    setattr(state, field, worker)
    try:
        _abort_if_boot_shutdown_requested(state)
        getattr(worker, start_method)()
        _abort_if_boot_shutdown_requested(state)
    except BaseException:
        stop = getattr(worker, stop_method, None)
        if callable(stop):
            try:
                stop()
            except Exception as exc:
                logging.getLogger("nex5.boot").error(
                    "%s stop after startup failure failed: %s", field, exc
                )
        thread = worker if isinstance(worker, threading.Thread) else getattr(worker, "_thread", None)
        if isinstance(thread, threading.Thread) and thread.ident is not None:
            if thread is not threading.current_thread():
                try:
                    thread.join(timeout=1.0)
                    if thread.is_alive():
                        logging.getLogger("nex5.boot").error(
                            "%s worker survived startup rollback", field
                        )
                except Exception as exc:
                    logging.getLogger("nex5.boot").error(
                        "%s join after startup failure failed: %s", field, exc
                    )
        raise
    return worker


def _abort_if_boot_shutdown_requested(state: AppState) -> None:
    requested = getattr(state, "_boot_shutdown_requested", None)
    if requested is not None and requested.is_set():
        raise SystemExit(1)


def main() -> None:
    # One authority for logging (D-C): root INFO, third-party quieted, central
    # error handler installed. Replaces the old basicConfig + install_handler.
    nex_config.setup_logging()
    log = logging.getLogger("nex5.boot")

    # Surface mistyped / unparsable NEX5_* flags at boot. Warn-only by default
    # (a typo'd flag is otherwise silently ignored, doing nothing); set
    # NEX5_CONFIG_STRICT=1 to make these fatal instead.
    nex_config.validate()

    log.info("NEX 5.0 booting")
    log.info("Alpha: %s", ALPHA.lines[0])

    # The client is inert until speak()/health_check(); create it before any
    # producer so AppState can exist before the first worker starts.
    voice = VoiceClient(
        url=os.environ.get("NEX5_VOICE_URL", "http://localhost:11434/v1/chat/completions"),
        model=os.environ.get("NEX5_VOICE_MODEL", "qwen2.5:3b"),
    )

    # 1. Init databases
    log.info("Initialising databases...")
    init_all()

    # 2. Build writers/readers. Writers start their own daemon threads in
    # __init__, so partial construction has its own bounded cleanup owner.
    paths = db_paths()
    writers = {}

    _partial_shutdown_deadline = None

    def _close_partial_writers() -> None:
        deadline = (
            _partial_shutdown_deadline
            if _partial_shutdown_deadline is not None
            else _time.monotonic() + _SHUTDOWN_TOTAL_BUDGET_S
        )
        for _writer in list(writers.values()):
            _raw = getattr(_writer, "_inner", _writer)
            try:
                _raw.close(timeout=max(0.0, deadline - _time.monotonic()))
            except Exception as _close_error:
                log.error("Partial Writer cleanup failed: %s", _close_error)

    atexit.register(_close_partial_writers)
    _partial_shutdown_requested = threading.Event()

    def _partial_boot_shutdown(signum, frame):
        nonlocal _partial_shutdown_deadline
        if _partial_shutdown_deadline is None:
            _partial_shutdown_deadline = _time.monotonic() + _SHUTDOWN_TOTAL_BUDGET_S
        _partial_shutdown_requested.set()
        log.warning("Shutdown during Writer construction; cleanup requested")

    signal.signal(signal.SIGTERM, _partial_boot_shutdown)
    signal.signal(signal.SIGINT, _partial_boot_shutdown)

    try:
        for _name, _path in paths.items():
            writers[_name] = Writer(_path, name=_name)
            if _partial_shutdown_requested.is_set():
                raise SystemExit(1)
    except BaseException:
        _close_partial_writers()
        raise

    try:
        readers = {name: Reader(p) for name, p in paths.items()}
        # Tag Protocol — wrap beliefs writer so new INSERTs auto-generate tags
        from theory_x.tag_protocol.writer_wrapper import TaggingBeliefWriter as _TBW
        writers["beliefs"] = _TBW(writers["beliefs"])
        if _partial_shutdown_requested.is_set():
            raise SystemExit(1)
        state = AppState(writers=writers, readers=readers, voice=voice)
    except BaseException:
        _close_partial_writers()
        raise

    if _partial_shutdown_requested.is_set():
        raise SystemExit(1)
    atexit.unregister(_close_partial_writers)
    atexit.register(state.close)

    def _boot_shutdown(signum, frame):
        if not state._boot_shutdown_requested.is_set():
            state._boot_shutdown_deadline = _time.monotonic() + _SHUTDOWN_TOTAL_BUDGET_S
            log.warning("Shutdown during NEX boot; cleanup requested")
            state._boot_shutdown_requested.set()
        # Return instead of closing underneath a builder. The current startup
        # operation completes, publishes its owner, then the next checkpoint
        # unwinds to AppState.close() via atexit.
        return

    signal.signal(signal.SIGTERM, _boot_shutdown)
    signal.signal(signal.SIGINT, _boot_shutdown)
    if _partial_shutdown_requested.is_set():
        state._boot_shutdown_requested.set()
    _abort_if_boot_shutdown_requested(state)

    # 3. Self-location commitment
    log.info("Committing self-location...")
    commitment = SelfLocationCommitment()
    belief_id = commitment.commit(writers["beliefs"], readers["beliefs"])
    log.info("Self-location committed (belief id=%d)", belief_id)

    # 4. Pre-load Kokoro on main thread BEFORE any worker threads spawn.
    #    Loading inside a background thread races against other torch-importing
    #    threads and causes Python's _ModuleLock to deadlock every boot.
    from speech.config import SpeechConfig as _SpeechCfg
    from speech.kokoro_backend import KokoroBackend as _KokoroBackend
    _speech_cfg_pre = _SpeechCfg.from_env()
    _kokoro_backend: "_KokoroBackend | None" = None
    if _speech_cfg_pre.enabled:
        log.info("Pre-loading Kokoro on main thread...")
        try:
            _kokoro_backend = _KokoroBackend(
                voice=_speech_cfg_pre.voice,
                speed=_speech_cfg_pre.speed,
            )
            _kokoro_backend.load()
            log.info("Kokoro pre-loaded successfully")
        except Exception as _ke:
            log.error("Kokoro pre-load failed (speech will be disabled): %s", _ke)
            _kokoro_backend = None
    else:
        log.info("Speech disabled — skipping Kokoro pre-load")

    _abort_if_boot_shutdown_requested(state)

    # 5. Mode state (must be before scheduler + fountain)
    log.info("Initialising mode state...")
    mode_state = build_mode_state(writers, readers)
    log.info("Mode state ready — current mode: %s", mode_state.current_name())

    voice_state = build_voice_state(writers, readers)
    log.info("Voice state ready — current voice: %s", voice_state.current_name())

    _abort_if_boot_shutdown_requested(state)
    state.mode_state = mode_state
    state.voice_state = voice_state

    # 5. Sense scheduler (external feeds auto-start during construction)
    log.info("Starting sense scheduler (external feeds auto-start)...")
    scheduler = build_scheduler(writers, readers, mode_state=mode_state)
    state.scheduler = scheduler
    _abort_if_boot_shutdown_requested(state)
    log.info("Sense scheduler constructed — 28 adapters wired (4 internal, 24 external)")

    # 9b-pre. SelfNarrative — autobiographical accumulation (Phase 26)
    # Constructed early so CoherenceGate, ProblemMemory, and NovelAssociation
    # can receive it as a write-trigger target.
    from theory_x.stage_self_narrative.self_narrative import SelfNarrative
    self_narrative = SelfNarrative(writers["conversations"], readers["conversations"])
    try:
        from theory_x import register as _tx_register_sn
        _tx_register_sn(self_narrative)
    except Exception:
        pass

    # 5a. Coherence Gate + Holding Zone + TriggerDetector (Phase 22–25a)
    from theory_x.stage_gate.coherence_gate import CoherenceGate
    from theory_x.stage_gate.holding_zone import HoldingZone
    from theory_x.stage_gate.resolver import HoldingZoneResolver
    from theory_x.stage_throw_net.trigger_detector import TriggerDetector
    _holding_zone = HoldingZone(writers["beliefs"], readers["beliefs"])
    _resolver = HoldingZoneResolver(_holding_zone, beliefs_writer=writers["beliefs"])
    _trigger_detector = TriggerDetector(writers["beliefs"], readers["beliefs"])
    log.info("Throw-net trigger detector ready — observing gate REJECT and gap deflection paths")
    coherence_gate = CoherenceGate(
        beliefs_reader=readers["beliefs"],
        beliefs_writer=writers["beliefs"],
        conversations_reader=readers["conversations"],
        holding_zone=_holding_zone,
        resolver=_resolver,
        trigger_detector=_trigger_detector,
        self_narrative=self_narrative,
    )
    _resolver.set_gate(coherence_gate)
    try:
        from theory_x import register as _tx_register_resolver
        _tx_register_resolver(_resolver)
    except Exception:
        pass
    log.info("Coherence gate ready — holding zone active")

    # 5. Dynamic formation
    log.info("Starting dynamic formation...")
    dynamic = build_dynamic(writers, readers, coherence_gate=coherence_gate)
    state.dynamic = dynamic
    _abort_if_boot_shutdown_requested(state)
    log.info("Dynamic started — bonsai tree active")

    # Voice health check
    if voice.health_check():
        log.info("Voice endpoint reachable: %s", voice.url)
    else:
        log.warning("Voice endpoint NOT reachable at %s — chat will return fallback message", voice.url)

    # 5b. Reshape Transformer (Phase 24) — wired after voice is available
    from theory_x.stage_gate.transformer import ReshapeTransformer
    _transformer = ReshapeTransformer(voice)
    _resolver.set_transformer(_transformer)
    _own_and_start(state, "resolver", _resolver, "start_loop", "stop_loop")
    log.info("Reshape transformer ready — reshape path active, resolver loop started")

    # 7. World model
    log.info("Starting world model...")
    world_model = build_world_model(writers, readers, dynamic_state=dynamic, voice_client=voice, coherence_gate=coherence_gate)
    state.world_model = world_model
    _abort_if_boot_shutdown_requested(state)
    log.info("World model started")

    # 8. Membrane
    log.info("Drawing membrane...")
    membrane = build_membrane(
        writers, readers,
        dynamic_state=dynamic,
        world_model_state=world_model,
        coherence_gate=coherence_gate,
    )
    state.membrane = membrane
    _abort_if_boot_shutdown_requested(state)
    log.info("Membrane drawn — inside/outside boundary active")

    # 9. Problem memory (needed by fountain for task-bearing override)
    from theory_x.stage7_sustained.problem_memory import ProblemMemory
    problem_memory = ProblemMemory(
        writers["conversations"],
        readers["conversations"],
        self_narrative=self_narrative,
    )

    # 9b. Goal manager — explicit goal stack with priority arbitration (Phase 15)
    from theory_x.stage8_goal_manager.goal_manager import GoalManager
    goal_manager = GoalManager(
        writers["conversations"], readers["conversations"],
        narrative=self_narrative,
    )
    try:
        from theory_x import register as _tx_register_gm
        _tx_register_gm(goal_manager)
    except Exception:
        pass

    # 9c. Metacognition — self-pattern observation (Phase 16)
    from theory_x.stage9_metacognition.metacognition import Metacognition
    metacognition = Metacognition(
        writers["conversations"],
        readers["conversations"],
        readers["beliefs"],
        narrative=self_narrative,
    )
    try:
        from theory_x import register as _tx_register_mc
        _tx_register_mc(metacognition)
    except Exception:
        pass

    # 9d. Novel Association — cross-branch synthesises edge generation (Phase 17)
    novel_association = None
    try:
        from theory_x.stage10_imagination.novel_association import NovelAssociation as _NovelAssoc
        novel_association = _NovelAssoc(
            writers["beliefs"],
            readers["beliefs"],
            self_narrative=self_narrative,
        )
        _own_and_start(state, "novel_association", novel_association, "start_loop", "stop")
        try:
            from theory_x import register as _tx_register_na
            _tx_register_na(novel_association)
        except Exception:
            pass
        log.info("Novel association loop started")
    except Exception as _na_err:
        log.warning("Novel association failed to start (non-fatal): %s", _na_err)

    # 9e. Throw-net monitor — autonomous throw-net cycle (Phase 25a TN-5)
    log.info("Wiring throw-net monitor...")
    _throw_net_monitor = None
    try:
        from theory_x.stage_throw_net.time_fetch import TimeFetch as _TimeFetch
        from theory_x.stage_throw_net.refinement_engine import RefinementEngine as _RefinementEngine
        from theory_x.stage_throw_net.throw_net_engine import ThrowNetEngine as _ThrowNetEngine
        from theory_x.stage_throw_net.monitor import ThrowNetMonitor as _ThrowNetMonitor
        _time_fetch = _TimeFetch(readers["beliefs"], problem_memory)
        _refinement_engine = _RefinementEngine(readers["beliefs"])
        _throw_net_engine = _ThrowNetEngine(
            beliefs_writer=writers["beliefs"],
            beliefs_reader=readers["beliefs"],
            trigger_detector=_trigger_detector,
            time_fetch=_time_fetch,
            refinement_engine=_refinement_engine,
            coherence_gate=coherence_gate,
        )
        _throw_net_monitor = _ThrowNetMonitor(_throw_net_engine)
        state.throw_net_monitor = _throw_net_monitor
        # RETIRED 2026-10-05 (repair queue item 4): in five months its sessions
        # produced 4 beliefs (one sentence x4), ~21k held-zone churn, re-gated
        # existing beliefs (ACCEPT writes nothing) and re-triggered itself via its
        # own "redundant" REJECTs; no trigger since 09-13. The loop is no longer
        # started; trigger telemetry (gate / gap / user_query rows) is still
        # logged. NEX5_THROWNET=1 restores the loop.
        if os.environ.get("NEX5_THROWNET") == "1":
            _own_and_start(state, "throw_net_monitor", _throw_net_monitor, "start_loop", "stop")
            log.info("Throw-net monitor ready — autonomous cycle every 300s when triggers pending")
        else:
            log.info("Throw-net monitor RETIRED — loop not started (NEX5_THROWNET=1 restores); triggers still logged")
    except Exception as _tn_err:
        log.warning("Throw-net monitor failed to start (non-fatal): %s", _tn_err)

    # 9f. Substrate harmonic — coherence metric daemon (CHORD §4 deliverable C)
    # Log-only phase 1; reads beliefs/dynamic/conversations and writes to
    # conversations.db.substrate_coherence. No behavioral effect on other nodes.
    log.info("Wiring substrate harmonic...")
    _substrate_harmonic = None
    try:
        from theory_x.harmonic import SubstrateHarmonic as _SubstrateHarmonic
        _substrate_harmonic = _SubstrateHarmonic(
            conversations_writer=writers["conversations"],
            conversations_reader=readers["conversations"],
            beliefs_reader=readers["beliefs"],
            dynamic_reader=readers["dynamic"],
        )
        _own_and_start(state, "substrate_harmonic", _substrate_harmonic, "start_loop", "stop_loop")
        try:
            from theory_x import register as _tx_register_harmonic
            _tx_register_harmonic(_substrate_harmonic)
        except Exception as _reg_err:
            log.warning("Substrate harmonic registry failed (non-fatal): %s", _reg_err)
        log.info("Substrate harmonic ready — coherence metric every 300s, log-only")
    except Exception as _sh_err:
        log.warning("Substrate harmonic failed to start (non-fatal): %s", _sh_err)

    # 9g. Genius tagger — auto-tagger that scores every fountain fire with
    # the v2 weights (GENIUS_SCORE_v2.md §7). Backfills last 14d on first
    # run, then ticks every 60s. Reads dynamic + beliefs; writes to
    # conversations.db.genius_tags. Log-only phase 1.
    log.info("Wiring genius tagger...")
    _genius_tagger = None
    try:
        from theory_x.genius import GeniusTagger as _GeniusTagger
        _genius_tagger = _GeniusTagger(
            conversations_writer=writers["conversations"],
            conversations_reader=readers["conversations"],
            dynamic_reader=readers["dynamic"],
            beliefs_reader=readers["beliefs"],
        )
        _own_and_start(state, "genius_tagger", _genius_tagger, "start_loop", "stop_loop")
        try:
            from theory_x import register as _tx_register_genius
            _tx_register_genius(_genius_tagger)
        except Exception as _reg_err:
            log.warning("Genius tagger registry failed (non-fatal): %s", _reg_err)
        log.info("Genius tagger ready — v2 score auto-tag every 60s, log-only")
    except Exception as _gt_err:
        log.warning("Genius tagger failed to start (non-fatal): %s", _gt_err)

    # Phase 25b — CounterfactualNode (needs coherence_gate + problem_memory)
    _counterfactual_node = None
    try:
        from theory_x.stage_counterfactual import CounterfactualNode as _CN
        from theory_x.stage_throw_net.time_fetch import TimeFetch as _TFcn
        from theory_x.stage_throw_net.refinement_engine import RefinementEngine as _REcn
        _tf_cn = _TFcn(readers["beliefs"], problem_memory)
        _re_cn = _REcn(readers["beliefs"])
        _counterfactual_node = _CN(
            beliefs_reader=readers["beliefs"],
            beliefs_writer=writers["beliefs"],
            conversations_reader=readers["conversations"],
            conversations_writer=writers["conversations"],
            coherence_gate=coherence_gate,
            time_fetch=_tf_cn,
            refinement_engine=_re_cn,
        )
        _own_and_start(state, "counterfactual_node", _counterfactual_node, "start_loop", "stop")
        log.info("CounterfactualNode ready — autonomous cycle every 300s")
    except Exception as _cn_err:
        log.warning("CounterfactualNode failed to start (non-fatal): %s", _cn_err)

    # Phase 29 — DriveEmergence (constructed before VoiceEngine; passed to both)
    _drive_emergence = None
    try:
        from theory_x.stage_drives.drive_emergence import DriveEmergence as _DriveEmergence
        _drive_emergence = _DriveEmergence(
            writers["conversations"],
            readers["conversations"],
            readers["beliefs"],
        )
        _own_and_start(state, "drive_emergence", _drive_emergence, "start_loop", "stop")
        try:
            from theory_x import register as _tx_register_de
            _tx_register_de(_drive_emergence)
        except Exception:
            pass
        log.info("DriveEmergence ready — background tick every 600s")
    except Exception as _de_err:
        log.warning("DriveEmergence failed to start (non-fatal): %s", _de_err)

    # NEX5_WARRANT_RECORD (default OFF) — start RECORDING earned-ness so warrant
    # can be re-validated (it failed its 2026-09-26 gate for lack of signal).
    # Append-only side tables in beliefs.db, background thread only; nothing on
    # the fire/chat path. See theory_x/stage_warrant/recorder.py.
    _warrant_recorder = None
    if os.environ.get("NEX5_WARRANT_RECORD") == "1":
        try:
            from theory_x.stage_warrant.recorder import WarrantRecorder as _WarrantRecorder
            _warrant_recorder = _WarrantRecorder(
                writers["beliefs"], readers["beliefs"], readers["dynamic"])
            _own_and_start(state, "warrant_recorder", _warrant_recorder, "start_loop", "stop")
            log.info("WarrantRecorder ready — use-days every 900s, survival checks every 3600s")
        except Exception as _wr_err:
            log.warning("WarrantRecorder failed to start (non-fatal): %s", _wr_err)

    # Phase 29b — CompetingDrives (5-drive tension)
    _competing_drives = None
    try:
        _competing_drives = CompetingDrives(
            conversations_writer=writers["conversations"],
            conversations_reader=readers["conversations"],
            beliefs_reader=readers["beliefs"],
            dynamic_reader=readers.get("dynamic"),
        )
        _own_and_start(state, "competing_drives", _competing_drives, "start_loop", "stop")
        log.info("CompetingDrives ready — 5-drive tension every 600s")
    except Exception as _cd_err:
        log.warning("CompetingDrives failed to start (non-fatal): %s", _cd_err)

    # Phase 29c — DriveHistory REMOVED 2026-09-09: hourly voice_profile analyzer
    # whose output was read back only by its own state() (never registered, never
    # in AppState) — a dead loop shaping nothing. The intended voice-shaping
    # consumer was never built; module retained on disk if that is built later.

    # Phase 30 — VoiceEngine (substrate-as-voice)
    _voice_engine = None
    try:
        from theory_x.stage_throw_net.voice_engine import VoiceEngine as _VoiceEngine
        _voice_engine = _VoiceEngine(
            beliefs_reader=readers["beliefs"],
            problem_memory=problem_memory,
            beliefs_writer=writers["beliefs"],
            drive_emergence=_drive_emergence,
            conversations_reader=readers["conversations"],
        )
        log.info("VoiceEngine ready — min_score=%.2f", _voice_engine.min_score)
    except Exception as _ve_err:
        log.warning("VoiceEngine failed to start (non-fatal): %s", _ve_err)

    # Phase 27 — AffectState (substrate-resident affect; background tick 300s)
    _affect_state = None
    try:
        from theory_x.stage_affect.affect_state import AffectState as _AffectState
        _affect_state = _AffectState(
            writers["conversations"],
            readers["conversations"],
            readers["beliefs"],
            dynamic_reader=readers["dynamic"],
        )
        _own_and_start(state, "affect_state", _affect_state, "start_loop", "stop")
        try:
            from theory_x import register as _tx_register_as
            _tx_register_as(_affect_state)
        except Exception:
            pass
        log.info("AffectState ready — background tick every 300s")
    except Exception as _as_err:
        log.warning("AffectState failed to start (non-fatal): %s", _as_err)

    # Phase 35 — PredictiveSubstrate (predictive engine; 300s autonomous tick)
    _predictive_substrate = None
    try:
        from theory_x.stage_prediction import PredictiveSubstrate as _PS
        _predictive_substrate = _PS(
            dynamic_reader=readers["dynamic"],
            dynamic_writer=writers["dynamic"],
            beliefs_reader=readers["beliefs"],
            conversations_reader=readers["conversations"],
            sense_reader=readers["sense"],
            drive_emergence=_drive_emergence,
        )
        _own_and_start(state, "predictive_substrate", _predictive_substrate, "start_loop", "stop")
        log.info("PredictiveSubstrate ready — autonomous cycle every 300s")
    except Exception as _ps_err:
        log.warning("PredictiveSubstrate failed to start (non-fatal): %s", _ps_err)

    # Phase 37b — PersonaResponder (the SENDING half of the dialogue loop).
    # Layer 4 SOCIAL (generator.py, env-gated on NEX5_SOCIAL_N) already reads
    # external.other_mind and tells NEX "another mind responded, answer back" —
    # but nothing ever generated that other mind's side, so it fired once
    # (2026-06-14) then went silent. This closes the loop: a genuinely distinct
    # persona (different system prompt, higher temperature) periodically reads
    # NEX's recent thoughts and writes a reply as external.other_mind. Additive
    # only — writes to sense_events, touches no beliefs/genius/fountain directly.
    # Both halves must be on for dialogue to flow: this loop writes the other
    # mind's turn, NEX5_SOCIAL_N (set separately) lets the fountain read it back.
    _persona_responder = None
    if os.environ.get("NEX5_PERSONA_RESPONDER", "0") == "1":
        try:
            from theory_x.stage_tom.persona_responder import PersonaResponderLoop as _PRL
            _persona_interval = int(os.environ.get("NEX5_PERSONA_INTERVAL", "600"))
            _persona_responder = _PRL(
                interval=_persona_interval,
                dynamic_writer=writers["dynamic"],
                sense_writer=writers["sense"],
                conversations_writer=writers["conversations"],
                conversations_reader=readers["conversations"],
            )
            _own_and_start(state, "persona_responder", _persona_responder, "start_loop", "stop")
            log.info("PersonaResponder ready — separate mind answering NEX every %ds",
                      _persona_interval)
        except Exception as _pr_err:
            log.warning("PersonaResponder failed to start (non-fatal): %s", _pr_err)

    # Phase 37 — SelfMindView (queryable self-view + snapshot history)
    _self_mind_view = None
    try:
        from theory_x.stage_tom import SelfMindView as _SMV
        _self_mind_view = _SMV(
            dynamic_reader=readers["dynamic"],
            dynamic_writer=writers["dynamic"],
            beliefs_reader=readers["beliefs"],
            conversations_reader=readers["conversations"],
            drive_emergence=_drive_emergence,
        )
        _own_and_start(state, "self_mind_view", _self_mind_view, "start_loop", "stop")
        log.info("SelfMindView ready — autonomous cycle every 300s")
    except Exception as _smv_err:
        log.warning("SelfMindView failed to start (non-fatal): %s", _smv_err)

    # Stage C — World prediction loop (grounding). NEX makes its own falsifiable
    # crypto-direction calls + a random control, scored against the live price.
    # Env-gated, default OFF. See theory_x/stage_world/.
    # Kept for AppState so shutdown can stop and join them (G-84).
    _world_pred_loop = None
    _self_pred_loop = None
    if os.environ.get("NEX5_WORLD_PRED") == "1":
        try:
            from theory_x.stage_world.world_loop import WorldPredictionLoop as _WPL
            _world_pred_loop = _WPL(
                conversations_writer=writers["conversations"],
                conversations_reader=readers["conversations"],
                beliefs_reader=readers["beliefs"],
            )
            _own_and_start(state, "world_pred_loop", _world_pred_loop, "start_loop", "stop")
            log.info(
                "WorldPredictionLoop ready — voice+random calls, interval=%ss horizon=%ss",
                _world_pred_loop._interval, _world_pred_loop._horizon,
            )
        except Exception as _wpl_err:
            log.warning("WorldPredictionLoop failed to start (non-fatal): %s", _wpl_err)

    # Self-prediction loop (REAL column): NEX predicts its own firing, checks itself.
    if os.environ.get("NEX5_SELF_PRED") == "1":
        try:
            from theory_x.stage_world.self_prediction import SelfPredictionLoop as _SPL
            _spl_interval = int(os.environ.get("NEX5_SELF_PRED_INTERVAL", "900"))
            _self_pred_loop = _SPL(
                interval=_spl_interval,
                conversations_writer=writers["conversations"],
                beliefs_writer=writers["beliefs"],
                conversations_reader=readers["conversations"],
                dynamic_reader=readers["dynamic"],
                beliefs_reader=readers["beliefs"],
            )
            _own_and_start(state, "self_pred_loop", _self_pred_loop, "start_loop", "stop")
        except Exception as _spl_err:
            log.warning("SelfPredictionLoop failed to start (non-fatal): %s", _spl_err)

    # Self-maintenance SHADOW regulator (Phase A, log-only): hourly, records what an
    # active-set regulator WOULD pause into dynamic.db self_maintain_shadow. Pauses
    # nothing; nothing reads the table. Env-gated, default OFF.
    # Spec: nex5_research_log/self_maintenance_spec.txt.
    _self_maintain_shadow = None
    if os.environ.get("NEX5_SELF_MAINTAIN_SHADOW") == "1":
        try:
            from theory_x.stage_self_maintain.shadow import SelfMaintainShadow as _SMS
            _self_maintain_shadow = _SMS(writers["dynamic"], readers["beliefs"],
                                         readers["dynamic"], readers["sense"])
            _own_and_start(state, "self_maintain_shadow", _self_maintain_shadow, "start_loop", "stop")
            log.info("SelfMaintainShadow ready — log-only, first tick in 600s, then hourly")
        except Exception as _sms_err:
            log.warning("SelfMaintainShadow failed to start (non-fatal): %s", _sms_err)

    # Phase 38 — SocialPresence (her own social presence; 300s autonomous tick)
    # CUT 2026-05-30 (loop cuts round 1), removed 2026-07-27: writes
    # social_presence_snapshots, which has zero readers outside its own
    # tests -- no GUI, no chat path. Metacognition._sp is set to None below;
    # both call sites (Metacognition._detect_drift, topic_diversity_collapse
    # and vocab_narrowing) are guarded `if self._sp is not None:`, confirmed
    # graceful no-op. Nothing else references SocialPresence or
    # social_presence_snapshots outside theory_x/stage_social/ itself.
    # Recoverable at commit c63ebfe (commented-out form) or further back at
    # whichever commit last had it live.
    _social_presence = None

    # Phase 40 — wire drift history nodes into Metacognition now that both are live
    metacognition._smv = _self_mind_view
    metacognition._sp = _social_presence

    # 10. Fountain ignition
    log.info("Igniting fountain...")
    log.info(
        "Speech governor: min_gap=%ss, base_prob=%.2f",
        os.environ.get("NEX5_SPEECH_MIN_GAP", "180"),
        float(os.environ.get("NEX5_SPEECH_PROB", "1.0")),
    )
    # 2026-07-26: GrooveBreaker instantiation removed (session 49 continued)
    # -- theory_x/auto_probe/groove_breaker.py has had ENABLED=False (module
    # constant, disabled 2026-05-02, see catalogue d9ce4b7) for the whole
    # time it was still being wired up here; every method it exposes has
    # been a no-op since. File itself is untouched -- flip ENABLED=True and
    # restore this wiring (recoverable at commit edbddff) to re-enable.
    # round 11 (item 1): record this boot's downtime as a WITNESSED belief, so the
    # identity anchor can represent that NEX was OFF (continuity across the gap, not
    # just within a session). Fail-safe: never blocks boot.
    #
    # MUST run before the resumption seeder below: both read the same
    # state_snapshot.json, but the seeder *consumes* it (renames to
    # .consumed) as part of its own run(). Read-before-consume was
    # verified live (R1 drill, 2026-10-31) to matter: with the seeder
    # first, record_boot()'s unclean fallback always hit a missing file
    # and silently fell through to "first_boot" / no row at all -- the
    # unclean branch was dead code on every boot that had a snapshot to
    # resume from, which is the normal case.
    try:
        from theory_x.memory import downtime as _downtime
        _dt_res = _downtime.record_boot(
            beliefs_writer=writers["beliefs"],
            data_dir=str(paths["beliefs"].parent),
            snapshot_path=str(paths["beliefs"].parent / "state_snapshot.json"),
        )
        log.info("Downtime: %s", _dt_res)
    except Exception as e:
        log.warning("Downtime record failed: %s", e)

    # Phase B: resumption seeder (Memory Layers v0.2)
    # Runs once on boot, promotes prior beliefs if snapshot is recent
    try:
        seeder = ResumptionSeeder(
            beliefs_db_path=str(paths["beliefs"]),
            probes_db_path=str(paths["probes"]),
            snapshot_path=str(paths["beliefs"].parent / "state_snapshot.json"),
            beliefs_writer=writers["beliefs"],
            probes_writer=writers["probes"],
        )
        resume_result = seeder.run()
        log.info("Resumption: %s", resume_result)
    except Exception as e:
        log.warning("Resumption boot failed: %s", e)

    # Phase A: state snapshot writer (Memory Layers v0.2)
    snapshot_writer = StateSnapshotWriter(
        beliefs_db_path=str(paths["beliefs"]),
        dynamic_db_path=str(paths["dynamic"]),
        probes_db_path=str(paths["probes"]),
        snapshot_dir=str(paths["beliefs"].parent),
    )
    snapshot_writer.attach_mode_state(mode_state)
    # Phase A: world bridge selection logger (Design v0.2)
    world_bridge_selector = WorldBridgeSelector(
        sense_db_path=str(paths["sense"]),
        beliefs_db_path=str(paths["beliefs"]),
        sense_reader=readers["sense"],
        beliefs_writer=writers["beliefs"],
        beliefs_reader=readers["beliefs"],
    )
    fountain = build_fountain(writers, readers, voice, dynamic_state=dynamic,
                              problem_memory=problem_memory, mode_state=mode_state,
                              snapshot_writer=snapshot_writer,
                              world_bridge_selector=world_bridge_selector,
                              coherence_gate=coherence_gate,
                              drive_emergence=_drive_emergence, erosion=world_model.erosion, competing_drives=_competing_drives,
                              metacognition=metacognition)
    state.fountain = fountain
    _abort_if_boot_shutdown_requested(state)
    log.info("Fountain lit — loop running at %ds interval", FOUNTAIN_CHECK_INTERVAL_SECONDS)

    # 11. Strike protocols
    log.info("Arming strike protocols...")
    from strikes.catalogue import StrikeCatalogue
    from strikes.protocols import StrikeProtocol
    catalogue = StrikeCatalogue()
    strike_protocol = StrikeProtocol(
        voice=voice,
        dynamic_state=dynamic,
        beliefs_reader=readers["beliefs"],
        sense_writer=writers["sense"],
        catalogue=catalogue,
        membrane_state=membrane,
        dynamic_reader=readers["dynamic"],
        sense_reader=readers["sense"],
    )
    log.info("Strike protocols armed — 5 strikes available")

    # 12. Tool use
    log.info("Wiring tool use...")
    from theory_x.stage_capability.tools import ToolRegistry
    from theory_x.stage_capability.tool_caller import ToolCaller
    tool_registry = ToolRegistry(beliefs_reader=readers["beliefs"])
    tool_caller = ToolCaller(tool_registry)
    log.info("Problem memory + tools ready (Stage B)")

    # 12. Speech consumer
    speech_consumer = None
    try:
        from speech.queue_consumer import SpeechQueueConsumer
        from speech.config import SpeechConfig
        speech_cfg = SpeechConfig.from_env()
        if speech_cfg.enabled:
            speech_consumer = SpeechQueueConsumer(
                writer=writers["beliefs"],
                reader=readers["beliefs"],
                config=speech_cfg,
                voice_state=voice_state,
                backend=_kokoro_backend,
            )
            _own_and_start(state, "speech_consumer", speech_consumer, "start", "stop")
            log.info("Speech consumer started (voice=%s)", speech_cfg.voice)
        else:
            log.info("Speech disabled via NEX5_SPEECH_ENABLED=false")
    except Exception as e:
        import traceback
        log.error("Speech consumer failed to start: %s\n%s",
                  e, traceback.format_exc())

    # 13. Signal detection layer (LLM-free)
    log.info("Starting signal detection loop...")
    from theory_x.signals import build_signal_loop
    signal_loop = build_signal_loop(writers, readers)
    state.signal_loop = signal_loop
    _abort_if_boot_shutdown_requested(state)
    log.info("Signal loop ready — detectors running every 60s")

    # 14. Diversity ecology (LLM-free, sentence-transformers)
    log.info("Starting diversity ecology loop...")
    from theory_x.diversity import build_diversity_loop
    diversity_loop = build_diversity_loop(writers, readers)
    _own_and_start(state, "diversity_loop", diversity_loop, "start", "stop")
    log.info("Diversity loop ready")

    # 15. Arc reader (LLM-free, retrospective arc detection)
    # CUT 2026-05-30 (loop cuts round 1), removed 2026-07-27. The original
    # cut comment claimed a schema mismatch (writes to dynamic.db, table in
    # beliefs.sql) -- re-checked 2026-07-27 and that claim does NOT hold:
    # ArcLoop/ArcReader (theory_x/arcs/loop.py, detector.py) both use
    # writers["beliefs"], and arcs/arc_members/arc_closers are all defined
    # only in substrate/schema/beliefs.sql and exist only in beliefs.db --
    # code and schema agree. The second reason still stands: detector.py is
    # the only writer of these three tables anywhere in the codebase, and
    # since this loop is the only caller and has been disabled since
    # 2026-05-30, no integrity errors have been possible in that window
    # either. Zero downstream consumers confirmed (no GUI panel, no chat
    # path, build_arc_loop referenced nowhere else). Recoverable at commit
    # c63ebfe (commented-out form).
    arc_loop = None

    # 16. Belief edge generator (Tropic Gradient Phase 1)
    log.info("Starting edge generator loop...")
    from theory_x.stage3_world_model.edge_generator import build_edge_generator_loop
    edge_generator_loop = build_edge_generator_loop(writers, readers)
    _own_and_start(state, "edge_generator_loop", edge_generator_loop, "start", "stop")
    log.info("EdgeGeneratorLoop started (tick=30min)")

    # 17. Probe archaeology (Lens Theory)
    probe_runner = None
    probes_reader = readers.get("probes")
    try:
        from theory_x.probes.probe_runner import ProbeRunner
        probe_runner = ProbeRunner(
            probes_writer=writers["probes"],
            beliefs_reader=readers["beliefs"],
            dynamic_reader=readers["dynamic"],
            sense_reader=readers["sense"],
        )
        log.info("Probe runner ready — Lens Theory archaeology online")
    except Exception as _probe_err:
        log.warning("Probe runner failed to start (non-fatal): %s", _probe_err)

    # 18. Wire AppState and start GUI
    # Complete the early AppState with the non-worker services. Worker fields
    # were attached before their start calls above, so a failed boot already has
    # a complete shutdown owner.
    state.strike_protocol = strike_protocol
    state.catalogue = catalogue
    state.problem_memory = problem_memory
    state.goal_manager = goal_manager
    state.metacognition = metacognition
    state.self_narrative = self_narrative
    state.novel_association = novel_association
    state.tool_registry = tool_registry
    state.tool_caller = tool_caller
    state.speech_consumer = speech_consumer
    state.mode_state = mode_state
    state.voice_state = voice_state
    state.signal_loop = signal_loop
    state.diversity_loop = diversity_loop
    state.arc_loop = arc_loop
    state.probe_runner = probe_runner
    state.probes_reader = probes_reader
    state.coherence_gate = coherence_gate
    state.resolver = _resolver
    state.world_pred_loop = _world_pred_loop
    state.self_pred_loop = _self_pred_loop
    state.edge_generator_loop = edge_generator_loop
    state.trigger_detector = _trigger_detector
    state.throw_net_monitor = _throw_net_monitor
    state.counterfactual_node = _counterfactual_node
    state.voice_engine = _voice_engine
    state.affect_state = _affect_state
    state.drive_emergence = _drive_emergence
    state.predictive_substrate = _predictive_substrate
    state.self_mind_view = _self_mind_view
    state.social_presence = _social_presence
    state.substrate_harmonic = _substrate_harmonic
    state.genius_tagger = _genius_tagger
    state.warrant_recorder = _warrant_recorder
    state.competing_drives = _competing_drives
    state.persona_responder = _persona_responder
    state.self_maintain_shadow = _self_maintain_shadow

    # Decoder daemon — tokenizes each fountain output, logs substrate state.
    # NB 2026-05-30: was briefly cut as "cosmetic" but it feeds /api/decoder/recent
    # which is the LIVE column in the GUI — must stay running.
    _decoder_stop = None
    try:
        import threading as _t_decoder
        from theory_x.coincidence.decoder_loop import decoder_loop
        _decoder_stop = _t_decoder.Event()
        _decoder_thread = _t_decoder.Thread(
            target=decoder_loop, args=(state, _decoder_stop),
            daemon=True, name="decoder_loop",
        )
        _decoder_owner = types.SimpleNamespace(
            start=_decoder_thread.start,
            stop=_decoder_stop.set,
            _thread=_decoder_thread,
        )
        atexit.register(lambda: _decoder_stop.set())
        # Reuse the same owner-before-start rollback contract as every other
        # explicit run.py producer; the decoder's stop Event is its stop method.
        _own_and_start(state, "decoder_loop", _decoder_owner, "start", "stop")
        log.info("Decoder loop started — tokenizing fountain outputs every 30s")
    except Exception as _dec_exc:
        log.warning("decoder_loop failed to start: %s", _dec_exc)

    # --- graceful standby on SIGTERM (power switch / supervisor) ---------
    # The power pill and nex_keepalive.sh put NEX to sleep with SIGTERM so
    # the RX6600's VRAM frees for gaming. Python does NOT run atexit on
    # SIGTERM by default, so we handle it explicitly: let any in-flight fire
    # submit its writes, drain every Writer queue (persist), shut the
    # scheduler, then exit -- process death releases the model/GPU. Nothing
    # dies mid-write because Writer.close() drains its queue whole-request.
    shutdown_gate = ShutdownGate()
    shutdown_started = False

    def _graceful_standby(signum, frame):
        nonlocal shutdown_started
        if shutdown_started:
            log.warning("Duplicate shutdown signal ignored; shutdown is already in progress")
            return
        shutdown_started = True
        log.warning("Shutdown signal received -> STANDBY: draining requests and releasing GPU/VRAM")
        # One monotonic deadline covers HTTP request drain, producers and Writers.
        deadline = _time.monotonic() + _SHUTDOWN_TOTAL_BUDGET_S
        try:
            request_report = shutdown_gate.begin_shutdown(deadline)
        except Exception as _e:
            request_report = {
                "success": False, "active_requests": -1, "exception": str(_e),
            }
        if not request_report.get("success", False):
            log.error(
                "STANDBY request drain incomplete; no clean-shutdown marker will be written: %s",
                request_report,
            )
            os._exit(1)
        try:
            if _decoder_stop is not None:
                _decoder_stop.set()
        except Exception:
            pass

        try:
            report = state.close(deadline=deadline)
        except Exception as _e:
            report = {"success": False, "exception": str(_e)}
        if not report.get("success", False):
            log.error(
                "STANDBY cleanup incomplete; no clean-shutdown marker will be written: %s",
                report,
            )
            os._exit(1)

        try:
            from theory_x.memory import downtime as _downtime
            marked = _downtime.mark_clean_shutdown(str(paths["beliefs"].parent))
        except Exception as _e:
            marked = False
            log.error("STANDBY clean-shutdown marker failed: %s", _e)
        if not marked:
            log.error("STANDBY Writers stopped but clean-shutdown marker was not persisted")
            os._exit(1)

        log.info("STANDBY: producers stopped, Writers drained, clean marker persisted")
        os._exit(0)  # frees the VRAM held by torch/kokoro in this process
    _abort_if_boot_shutdown_requested(state)
    app = create_app(state, shutdown_gate=shutdown_gate)
    _abort_if_boot_shutdown_requested(state)

    # Only switch to clean-shutdown semantics after the application object is
    # fully constructed. Earlier signals remain boot-abort requests.
    signal.signal(signal.SIGTERM, _graceful_standby)
    signal.signal(signal.SIGINT, _graceful_standby)
    _abort_if_boot_shutdown_requested(state)

    host = os.environ.get("NEX5_HOST", "127.0.0.1")
    port = int(os.environ.get("NEX5_PORT", "8765"))
    log.info("NEX 5.0 ready — GUI at http://%s:%d", host, port)
    log.info("External feeds started — STOP button in GUI pauses them")

    app.run(host=host, port=port, debug=False, use_reloader=False, threaded=True)


if __name__ == "__main__":
    main()
