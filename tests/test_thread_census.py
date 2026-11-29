"""G-84 census: every background-thread construction site has a named shutdown owner.

AppState.close() quiesces a bounded registry of producers before the Writers
close (gui/server.py ``_quiesce_producers``). That registry only protects the
threads it names. This test makes the census of thread construction sites
explicit, so a new background thread cannot be added without deciding who
stops it.

The scan is static (AST) over every non-test module in the repository. It
finds ``Thread``/``Timer``/executor/``Process`` constructions and ``Thread``
subclasses, and keys each by file and owning class (or outermost function).
Each key must appear in ``CENSUS`` with one classification:

- ``managed``   -- an AppState field that ``_quiesce_producers`` signals and
                   joins, and that run.py publishes on AppState;
- ``scheduler`` -- SenseScheduler adapter threads, joined by Scheduler.join();
- ``writer``    -- the Writer's own worker, joined by Writer.close();
- ``unreached`` -- no production caller constructs or starts it;
- ``unmanaged`` -- reachable, not quiesced, and touches no Writer (reason given).

Limits: threads started inside third-party libraries (HTTP server, audio,
model runtimes) and threads created through dynamic dispatch are not seen.
This is source evidence, not a runtime thread inventory; host state is
UNKNOWN.
"""
from __future__ import annotations

import ast
import unittest
from pathlib import Path

from tests import _bootstrap  # noqa: F401

_ROOT = Path(__file__).resolve().parents[1]
_THREAD_CALLS = {"Thread", "Timer", "ThreadPoolExecutor", "ProcessPoolExecutor",
                 "start_new_thread", "Process"}

# key: "path::Owner" -> (classification, detail)
CENSUS: dict[str, tuple[str, str]] = {
    # Producers held by AppState and quiesced before the Writers close.
    "run.py::main": ("managed", "decoder_loop"),
    "speech/queue_consumer.py::SpeechQueueConsumer": ("managed", "speech_consumer"),
    "strikes/protocols.py::StrikeProtocol": ("managed", "strike_protocol"),
    "theory_x/arcs/loop.py::ArcLoop": ("managed", "arc_loop"),
    "theory_x/diversity/loop.py::DiversityLoop": ("managed", "diversity_loop"),
    "theory_x/genius/tagger.py::GeniusTagger": ("managed", "genius_tagger"),
    "theory_x/harmonic/substrate_harmonic.py::SubstrateHarmonic": ("managed", "substrate_harmonic"),
    "theory_x/signals/loop.py::SignalLoop": ("managed", "signal_loop"),
    "theory_x/stage10_imagination/novel_association.py::NovelAssociation": ("managed", "novel_association"),
    "theory_x/stage2_dynamic/__init__.py::build_dynamic": ("managed", "dynamic"),
    "theory_x/stage3_world_model/__init__.py::build_world_model": ("managed", "world_model"),
    "theory_x/stage3_world_model/edge_generator.py::EdgeGeneratorLoop": ("managed", "edge_generator_loop"),
    "theory_x/stage4_membrane/__init__.py::build_membrane": ("managed", "membrane"),
    "theory_x/stage6_fountain/__init__.py::build_fountain": ("managed", "fountain"),
    "theory_x/stage_affect/affect_state.py::AffectState": ("managed", "affect_state"),
    "theory_x/stage_counterfactual/counterfactual_node.py::CounterfactualNode": ("managed", "counterfactual_node"),
    "theory_x/stage_drives/competing_drives.py::CompetingDrives": ("managed", "competing_drives"),
    "theory_x/stage_drives/drive_emergence.py::DriveEmergence": ("managed", "drive_emergence"),
    "theory_x/stage_gate/resolver.py::HoldingZoneResolver": ("managed", "resolver"),
    "theory_x/stage_prediction/predictive_substrate.py::PredictiveSubstrate": ("managed", "predictive_substrate"),
    "theory_x/stage_self_maintain/shadow.py::SelfMaintainShadow": ("managed", "self_maintain_shadow"),
    "theory_x/stage_social/social_presence.py::SocialPresence": ("managed", "social_presence"),
    "theory_x/stage_throw_net/monitor.py::ThrowNetMonitor": ("managed", "throw_net_monitor"),
    "theory_x/stage_tom/persona_responder.py::PersonaResponderLoop": ("managed", "persona_responder"),
    "theory_x/stage_tom/self_mind_view.py::SelfMindView": ("managed", "self_mind_view"),
    "theory_x/stage_warrant/recorder.py::WarrantRecorder": ("managed", "warrant_recorder"),
    "theory_x/stage_world/self_prediction.py::SelfPredictionLoop": ("managed", "self_pred_loop"),
    "theory_x/stage_world/world_loop.py::WorldPredictionLoop": ("managed", "world_pred_loop"),
    # Joined by their own owners rather than the producer registry.
    "theory_x/stage1_sense/scheduler.py::_AdapterThread": ("scheduler", "Scheduler.join()"),
    "substrate/writer.py::Writer": ("writer", "Writer.close()"),
    # Constructed or started by no production code on current main.
    "theory_x/stage_drives/drive_history.py::DriveHistory": ("unreached", "DriveHistory"),
    "theory_x/stage_warrant/warrant.py::WarrantPass": ("unreached", "WarrantPass"),
    "scripts/replay_retrieval.py::main": ("unreached", "replay_retrieval"),
    # Reachable and not quiesced; neither touches a Writer.
    "speech/on_demand.py::speak_async": (
        "unmanaged",
        "admin speech route: synthesises and plays audio only; needs a running "
        "SpeechQueueConsumer, which NEX5_SPEECH_ENABLED=false on the launch line prevents",
    ),
    "theory_x/stage_tom/quality_synthesis.py::start_loop": (
        "unmanaged",
        "started by FountainGenerator.__init__ when NEX5_QUALITY_SYNTH=1 (set on the "
        "launch line); reads conversations.db and dynamic.db through its own connections "
        "and writes data/quality_signal.json with a non-atomic write_text; no stop signal",
    ),
}


_NOT_SOURCE = {"tests", "venv", "node_modules", "site-packages", "__pycache__"}


def _production_files():
    for path in sorted(_ROOT.rglob("*.py")):
        rel = path.relative_to(_ROOT)
        if any(part.startswith(".") or part in _NOT_SOURCE for part in rel.parts[:-1]):
            continue
        yield rel.as_posix(), ast.parse(path.read_text(), rel.as_posix())


def _thread_sites() -> dict[str, list[int]]:
    """Map "path::Owner" to the line numbers of its thread constructions."""
    sites: dict[str, list[int]] = {}

    def visit(node, stack, rel):
        for child in ast.iter_child_nodes(node):
            scope = stack
            if isinstance(child, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                scope = stack + [child]
            hit = False
            if isinstance(child, ast.Call):
                func = child.func
                name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", None)
                hit = name in _THREAD_CALLS
            elif isinstance(child, ast.ClassDef):
                hit = any(ast.unparse(b).split(".")[-1] in {"Thread", "Process"}
                          for b in child.bases)
            if hit:
                classes = [s.name for s in scope if isinstance(s, ast.ClassDef)]
                funcs = [s.name for s in scope if not isinstance(s, ast.ClassDef)]
                owner = classes[-1] if classes else (funcs[0] if funcs else "<module>")
                sites.setdefault(f"{rel}::{owner}", []).append(child.lineno)
            visit(child, scope, rel)

    for rel, tree in _production_files():
        visit(tree, [], rel)
    return sites


def _appstate_class() -> ast.ClassDef:
    tree = ast.parse((_ROOT / "gui" / "server.py").read_text())
    return next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "AppState")


def _quiesced_fields() -> set[str]:
    """AppState fields named in ("label", self.<field>, ...) tuples in AppState methods."""
    fields = set()
    for node in ast.walk(_appstate_class()):
        if (isinstance(node, ast.Tuple) and len(node.elts) >= 2
                and isinstance(node.elts[0], ast.Constant) and isinstance(node.elts[0].value, str)
                and isinstance(node.elts[1], ast.Attribute)
                and isinstance(node.elts[1].value, ast.Name) and node.elts[1].value.id == "self"):
            fields.add(node.elts[1].attr)
    return fields


def _run_py_published_fields() -> set[str]:
    """Fields run.py sets on AppState: _own_and_start(state, "<f>", ...) or state.<f> = ..."""
    tree = ast.parse((_ROOT / "run.py").read_text())
    fields = set()
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call) and getattr(node.func, "id", None) == "_own_and_start"
                and len(node.args) >= 2 and isinstance(node.args[1], ast.Constant)):
            fields.add(node.args[1].value)
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if (isinstance(target, ast.Attribute) and isinstance(target.value, ast.Name)
                        and target.value.id == "state"):
                    fields.add(target.attr)
    return fields


class TestThreadCensus(unittest.TestCase):
    def test_every_thread_site_is_classified(self):
        sites = _thread_sites()
        unclassified = sorted(set(sites) - set(CENSUS))
        self.assertEqual(
            unclassified, [],
            "new background-thread site(s) "
            + ", ".join(f"{k} (line {sites[k]})" for k in unclassified)
            + ": hand the producer to AppState so _quiesce_producers stops it before "
              "the Writers close, or classify it in CENSUS with source evidence",
        )
        stale = sorted(set(CENSUS) - set(sites))
        self.assertEqual(stale, [], f"CENSUS entries with no thread site: {stale}")

    def test_classifications_are_known(self):
        kinds = {kind for kind, _ in CENSUS.values()}
        self.assertLessEqual(kinds, {"managed", "scheduler", "writer", "unreached", "unmanaged"})

    def test_managed_producers_are_quiesced_and_published(self):
        quiesced = _quiesced_fields()
        published = _run_py_published_fields()
        declared = {node.target.id for node in _appstate_class().body
                    if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name)}
        for key, (kind, field) in CENSUS.items():
            if kind != "managed":
                continue
            with self.subTest(site=key, field=field):
                self.assertIn(field, declared, f"AppState has no field {field!r}")
                self.assertIn(field, quiesced,
                              f"_quiesce_producers never signals or joins self.{field}")
                self.assertIn(field, published, f"run.py never publishes state.{field}")

    def test_scheduler_and_writer_threads_are_joined_by_their_owners(self):
        close = (_ROOT / "gui" / "server.py").read_text()
        self.assertIn('getattr(self.scheduler, "join"', close)
        writer = ast.parse((_ROOT / "substrate" / "writer.py").read_text())
        writer_cls = next(n for n in writer.body if isinstance(n, ast.ClassDef) and n.name == "Writer")
        close_fn = next(n for n in writer_cls.body if isinstance(n, ast.FunctionDef) and n.name == "close")
        self.assertIn(".join(", ast.unparse(close_fn), "Writer.close() no longer joins its worker")

    def test_unreached_starters_have_no_production_caller(self):
        for key, (kind, symbol) in CENSUS.items():
            if kind != "unreached":
                continue
            defining = key.split("::")[0]
            callers = []
            for rel, tree in _production_files():
                if rel == defining:
                    continue
                for node in ast.walk(tree):
                    if isinstance(node, ast.Call):
                        func = node.func
                        name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", None)
                        if name == symbol:
                            callers.append(f"{rel}:{node.lineno}")
                    elif isinstance(node, (ast.Import, ast.ImportFrom)):
                        names = [a.name for a in node.names] + [getattr(node, "module", None) or ""]
                        if any(n == symbol or n.endswith("." + symbol) for n in names):
                            callers.append(f"{rel}:{node.lineno}")
            with self.subTest(site=key):
                self.assertEqual(
                    callers, [],
                    f"{symbol} is now reachable from {callers}: register its thread with "
                    "AppState or reclassify it",
                )


if __name__ == "__main__":
    unittest.main()
