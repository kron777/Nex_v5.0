"""Core Watcher behaviour: evidence schema, runtime graph + cycles, readers,
registry, tool classification, provenance."""
import ast
import json
import re

import pytest

from watcher.adapters import classify_tool, collect as adapters_collect
from watcher.architecture import (build_runtime_graph, read_dag, read_mind_map,
                                  runtime_graph_evidence)
from watcher.evidence import Evidence, host_placeholder
from watcher.provenance import collect_repo_provenance, detect_drift
from watcher.registry import ingest_registry


# ---- evidence schema ----

def test_evidence_rejects_bad_fields():
    with pytest.raises(ValueError):
        Evidence("s", 1, origin="bogus", evidence_class="measured", source_ref="x")
    with pytest.raises(ValueError):
        Evidence("s", 1, origin="cloud", evidence_class="bogus", source_ref="x")


def test_host_placeholder_is_honest():
    e = host_placeholder("x", "host", "note")
    assert e.origin == "host" and e.evidence_class == "unknown" and e.modifier == "unverified"
    assert e.data is None  # never a guessed value


# ---- runtime graph: the two feedback loops ----

def _cycles():
    return runtime_graph_evidence(build_runtime_graph()).data["feedback_cycles"]


def test_live_learning_loop_is_test_verified_not_runtime():
    # The live learning<->beliefs loop has code AND tests, but NEX is in STANDBY,
    # so it is NOT yet runtime_observed. The three dimensions must stay distinct.
    cyc = _cycles()
    tv = [c for c in cyc if c["status"] == "test_verified"]
    assert tv, "the live learning<->beliefs loop must appear as a test_verified cycle"
    joined = [" ".join(c["cycle"]) for c in tv]
    assert any("beliefs.confidence" in j and "reconciler" in j for j in joined)
    for c in tv:
        assert "affect_state" not in c["cycle"]
        assert c["source_implemented"] and c["test_verified"]
        assert c["runtime_observed"] is False  # never claimed observed while off


def test_mood_loop_stays_hypothesis():
    cyc = _cycles()
    mood = [c for c in cyc if "affect_state" in c["cycle"]]
    assert mood, "the candidate mood loop should still be detected as a cycle"
    for c in mood:
        assert c["status"] == "hypothesis", "mood loop must never be promoted to fact"
        assert c["runtime_observed"] is False
    # the hypothesis edges carry an explicit note and are NOT source_implemented
    g = build_runtime_graph()
    hyp_edges = [e for e in g.edges if e.level == "hypothesis"]
    assert hyp_edges and all(not e.source_implemented for e in hyp_edges)
    assert any(e.note and "HYPOTHESIS" in e.note for e in g.edges)


# ---- readers (do not modify source) ----

def test_readers_parse(tmp_path):
    mm = tmp_path / "mm.yaml"
    mm.write_text("nodes:\n  - id: a\n    layer: ring\n    evidence: static\n")
    dag = tmp_path / "d.json"
    dag.write_text(json.dumps({"nodes": {"L1": {"layer": 1, "status": "built", "prereqs": []}}}))
    me = read_mind_map(str(mm))
    de = read_dag(str(dag))
    assert me.evidence_class == "static" and me.data["node_count"] == 1
    assert de.data["by_status"] == {"built": 1}


# ---- registry ----

def test_registry_flags_active_windows(tmp_path):
    obs = tmp_path / "obs"
    obs.mkdir()
    (obs / "r77.md").write_text("done")
    (obs / "r78_PREREGISTRATION.md").write_text("pending")  # prereg, no report -> active
    (obs / "r77_baselines").mkdir()
    e = ingest_registry(str(obs))
    assert "r78" in e.data["active_or_pending"]
    assert "r77" in e.data["reported"]
    assert e.data["experiments"]["r77"]["baselines"] is True


# ---- tool classification ----

def test_classify_tool_active_vs_passive(tmp_path):
    active = tmp_path / "a.py"
    active.write_text("import sqlite3\nc.execute('INSERT INTO beliefs VALUES (1)')\nc.commit()\n")
    passive = tmp_path / "p.py"
    passive.write_text('"""READ-ONLY."""\nc=connect("file:x?mode=ro")\nc.execute("SELECT 1")\n')
    assert classify_tool(str(active)).data["class"] == "active"
    assert classify_tool(str(passive)).data["class"] == "passive"


def test_adapters_collect_flags_disagreements():
    recs = adapters_collect(".")
    assert recs, "should classify known tools in the real repo"
    # probe_runner is verified active
    pr = [r for r in recs if r.subject.endswith("probe_runner.py")]
    assert pr and pr[0].data["verified_class"] == "active"


# ---- provenance ----

def test_provenance_real_repo_and_host_placeholder():
    prov = collect_repo_provenance(".")
    assert any(r.subject == "checkout.HEAD" and r.data for r in prov)
    drift = detect_drift(".")
    # the deployed/home checkouts are recorded as host-only, never guessed
    host = [r for r in drift if r.origin == "host"]
    assert host and host[0].evidence_class == "unknown"

def test_git_empty_success_is_measured_but_failure_is_unknown(monkeypatch):
    from types import SimpleNamespace
    import watcher.provenance as provenance

    monkeypatch.setattr(provenance.subprocess, "run",
                        lambda *a, **k: SimpleNamespace(returncode=0, stdout="", stderr=""))
    assert provenance._git(".", "remote", "-v") == ""
    measured = provenance.collect_repo_provenance(".")
    by_subject = {r.subject: r for r in measured}
    assert by_subject["checkout.HEAD"].evidence_class == "unknown"
    assert by_subject["checkout.branch"].evidence_class == "unknown"
    assert by_subject["checkout.last_commit"].evidence_class == "unknown"
    assert by_subject["checkout.remotes"].evidence_class == "measured"
    dirty = by_subject["checkout.dirty"]
    assert dirty.evidence_class == "measured" and dirty.data is False

    monkeypatch.setattr(provenance.subprocess, "run",
                        lambda *a, **k: SimpleNamespace(returncode=128, stdout="", stderr="fatal"))
    assert provenance._git(".", "rev-parse", "HEAD") is None
    failed = provenance.collect_repo_provenance(".")
    head = next(r for r in failed if r.subject == "checkout.HEAD")
    dirty = next(r for r in failed if r.subject == "checkout.dirty")
    assert head.evidence_class == "unknown" and head.modifier == "unverified"
    assert dirty.evidence_class == "unknown" and dirty.data is None



def test_runtime_graph_edges_have_scoped_source_and_test_evidence():
    graph = build_runtime_graph()
    evidence = runtime_graph_evidence(graph)
    assert len(evidence.data["edges"]) == 16
    assert len(graph.edges) == 16  # fifteen source-backed edges + one remaining hypothesis
    source_edges = [edge for edge in graph.edges if edge.source_implemented]
    assert len(source_edges) == 15
    assert all(edge.source_ref and edge.claim and edge.scope and edge.caveat
               for edge in source_edges)
    from pathlib import Path
    repo_root = Path(__file__).resolve().parents[2]
    for edge in source_edges:
        for source_ref in edge.source_ref.split(";"):
            source_ref = source_ref.strip()
            match = re.fullmatch(r"(.+?):(.+)", source_ref)
            assert match, f"malformed source reference: {source_ref}"
            source_path, spans = match.groups()
            source_file = repo_root / source_path
            assert source_file.is_file(), f"source reference does not resolve: {source_ref}"
            line_count = len(source_file.read_text(encoding="utf-8").splitlines())
            for span in spans.split(","):
                span_match = re.fullmatch(r"(\d+)(?:-(\d+))?", span.strip())
                assert span_match, f"malformed source line span: {source_ref}"
                first = int(span_match.group(1))
                last = int(span_match.group(2) or first)
                assert 1 <= first <= last <= line_count, (
                    f"source line span is outside file: {source_ref}")

    def _test_node_exists(test_file, node_parts):
        tree = ast.parse(test_file.read_text(encoding="utf-8"))
        scope = tree.body
        for part in node_parts:
            # Ignore pytest parameter IDs; validate the underlying declared node.
            part = part.split("[", 1)[0]
            candidates = [n for n in scope if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef,
                                                               ast.ClassDef)) and n.name == part]
            if not candidates:
                return False
            node = candidates[0]
            scope = node.body if isinstance(node, ast.ClassDef) else []
        return bool(node_parts)

    for edge in source_edges:
        if edge.test_verified:
            for test_ref in edge.test_ref.split(";"):
                test_ref = test_ref.strip()
                parts = test_ref.split("::")
                assert len(parts) >= 2 and all(parts), f"malformed test reference: {test_ref}"
                test_file = repo_root / parts[0]
                assert test_file.is_file(), f"test reference does not resolve: {test_ref}"
                assert _test_node_exists(test_file, parts[1:]), (
                    f"pytest node ID does not resolve to a declared test: {test_ref}")
    assert all(edge.runtime_observed is False for edge in graph.edges)
    # Test verification is an edge-specific claim, not a blanket graph assertion.
    assert all(edge.test_ref for edge in source_edges if edge.test_verified)
    for edge in source_edges:
        if edge.test_verified:
            for test_ref in edge.test_ref.split(";"):
                test_path = test_ref.strip().split("::", 1)[0]
                assert (repo_root / test_path).is_file(), (
                    f"test reference does not resolve: {test_ref}")
    ownership_gate = next(edge for edge in source_edges
                          if edge.src == "ownership" and edge.dst == "valence_gate")
    assert ownership_gate.test_verified is True
    assert ownership_gate.test_ref == "tests/test_expectations.py::test_valence_ownership_threshold_isolated"
    assert "0.499, 0.5, and 0.501" in ownership_gate.caveat
    assert "upstream ownership derivation" in ownership_gate.scope
    # Bundled producer claims are narrowed to the evidence actually asserted.
    producer = next(edge for edge in source_edges
                    if edge.src == "beliefs.confidence" and edge.dst == "producers")
    assert producer.dst == "producers"
    assert "Internal-surprise" in producer.caveat
    affect_prompt = next(edge for edge in graph.edges
                         if edge.src == "affect_state" and edge.dst == "chat_assembly")
    assert affect_prompt.source_implemented is True
    assert affect_prompt.test_verified is False
    assert affect_prompt.source_ref == "gui/server.py:1510-1520"
    assert "not that the model uses it" in affect_prompt.caveat
    assert affect_prompt.claim and affect_prompt.scope


def test_runtime_graph_preserves_distinct_directed_cycles_with_same_members():
    from watcher.architecture import Edge, RuntimeGraph

    records = [
        ("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"),
        ("A", "C"), ("C", "B"), ("B", "D"),
    ]
    graph = RuntimeGraph()
    for src, dst in records:
        graph.add(Edge(
            src, dst, f"{src}->{dst}",
            source_implemented=True, test_verified=False,
            runtime_observed=False, source_ref=f"source:{src}->{dst}",
        ))

    cycles = graph.find_cycles()

    def canonical(cycle):
        nodes = cycle[:-1]
        return min(tuple(nodes[index:] + nodes[:index])
                   for index in range(len(nodes)))

    four_member = {
        canonical(item["cycle"]) for item in cycles
        if len(item["cycle"]) == 5
        and set(item["cycle"][:-1]) == {"A", "B", "C", "D"}
    }
    assert four_member == {
        ("A", "B", "C", "D"),
        ("A", "C", "B", "D"),
    }
    assert len(four_member) == 2


def test_runtime_graph_cycle_output_is_stable_when_edge_order_changes():
    from watcher.architecture import Edge, RuntimeGraph

    records = [
        ("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"),
        ("A", "C"), ("C", "B"), ("B", "D"),
    ]

    def build(edges):
        graph = RuntimeGraph()
        for src, dst in edges:
            graph.add(Edge(
                src, dst, f"{src}->{dst}",
                source_implemented=True, test_verified=False,
                runtime_observed=False, source_ref=f"source:{src}->{dst}",
            ))
        return graph.find_cycles()

    assert build(records) == build(list(reversed(records)))

def test_grounded_consumer_edges_do_not_claim_a_live_feedback_loop():
    graph = build_runtime_graph()
    retrieval = next(e for e in graph.edges
                     if e.src == "beliefs.confidence" and e.dst == "belief_retrieval")
    arousal = next(e for e in graph.edges
                   if e.src == "surprise_events" and e.dst == "affect_state.arousal")
    for edge in (retrieval, arousal):
        assert edge.source_implemented and edge.test_verified
        assert edge.level == "test_verified"
        assert edge.runtime_observed is False
        assert not edge.runtime_ref and edge.runtime_origin is None
        assert edge.claim and edge.scope and edge.caveat
    assert "test_confidence_multiplies_relevance_ordering" in retrieval.test_ref
    assert "No upstream learning execution" in retrieval.caveat
    assert "Mock dynamic-reader" in arousal.scope
    assert "not a real-database test" in arousal.caveat
    # Field-specific terminal nodes avoid fabricating a path from arousal to
    # the valence-only prompt formatter, or from retrieval to a model decision.
    assert not any(e.src in {"belief_retrieval", "affect_state.arousal"}
                   for e in graph.edges)
    assert all("belief_retrieval" not in c["cycle"]
               and "affect_state.arousal" not in c["cycle"]
               for c in graph.find_cycles())

