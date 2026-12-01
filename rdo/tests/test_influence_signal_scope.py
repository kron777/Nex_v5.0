"""Unsupported influence subjects must not borrow the genius evidence table."""
import json

import pytest

from rdo import knowledge
from rdo import __main__ as cli


@pytest.mark.parametrize("signal", ["confidence", "surprise_score", "cpu_percent", "", "Genius"])
def test_unsupported_signal_refused_before_source_lookup(monkeypatch, signal):
    def forbidden():
        pytest.fail("unsupported subject reached the genius consumer table")

    monkeypatch.setattr(knowledge, "genius_consumers", forbidden)
    with pytest.raises(ValueError, match="unsupported influence signal"):
        knowledge.genius_authority_audit(".", signal)


@pytest.mark.parametrize("signal", ["confidence", "surprise_score", "cpu_percent"])
def test_cli_rejects_unsupported_signal_without_receipt(monkeypatch, capsys, signal):
    def forbidden(*args, **kwargs):
        pytest.fail("unsupported subject reached the audit")

    monkeypatch.setattr(cli, "genius_authority_audit", forbidden)
    with pytest.raises(SystemExit) as exc:
        cli.main(["influence", "--signal", signal])
    assert exc.value.code == 2
    captured = capsys.readouterr()
    assert not captured.out
    assert "invalid choice" in captured.err


@pytest.mark.parametrize("args", [[], ["--signal", "genius"]])
def test_cli_default_and_explicit_genius_preserve_subject(monkeypatch, capsys, args):
    seen = []

    def audit(repo, signal):
        seen.append((repo, signal))
        return {"signal": signal}

    monkeypatch.setattr(cli, "genius_authority_audit", audit)
    assert cli.main(["influence", *args]) == 0
    assert seen == [(".", "genius")]
    assert json.loads(capsys.readouterr().out) == {"signal": "genius"}


def test_supported_audit_passes_only_grounded_rows(monkeypatch):
    from rdo import reconcile, tension

    row = {"anchor": "fixture_anchor", "file": "fixture.py"}
    monkeypatch.setattr(knowledge, "genius_consumers", lambda: [dict(row)])
    monkeypatch.setattr(reconcile, "_grep", lambda *args: ["fixture source"])
    monkeypatch.setattr(knowledge, "genius_feedback_hypothesis", lambda: "fixture feedback")
    seen = []

    def assess(consumers, signal):
        seen.append((consumers, signal))
        return {"signal": signal}

    monkeypatch.setattr(tension, "assess_signal_authority", assess)
    result = knowledge.genius_authority_audit(".")
    assert seen == [([dict(row, verified=True, verified_evidence="fixture source")], "genius")]
    assert result == {"signal": "genius", "feedback_hypothesis": "fixture feedback"}
