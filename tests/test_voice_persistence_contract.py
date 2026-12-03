"""Voice setting must agree with the last committed configuration.

Exercise the actual authenticated GUI route, canonical Writer/Reader, and
fresh factory. Use only disposable databases and explicit controlled faults.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from threading import Event
from unittest.mock import patch

import pytest
from tests import _bootstrap  # noqa: F401


@pytest.fixture
def voice_app(tmp_path, monkeypatch):
    monkeypatch.setenv("NEX5_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("NEX5_ADMIN_HASH_FILE", str(tmp_path / "admin.argon2"))
    monkeypatch.setattr("speech.voices.registry._find_voice_dir", lambda: None)

    from substrate.init_db import init_all
    init_all()
    from admin.auth import set_password
    from substrate import Reader, Writer, db_paths
    from speech.voices.state import build_voice_state
    from voice.llm import VoiceClient
    from gui.server import AppState, create_app

    set_password("unit-test-pw")
    paths = db_paths()
    writers = {name: Writer(path, name=name) for name, path in paths.items()}
    readers = {name: Reader(path) for name, path in paths.items()}
    state = AppState(
        writers=writers,
        readers=readers,
        voice=VoiceClient(request_fn=lambda url, payload: {
            "choices": [{"message": {"content": "mocked"}}]
        }),
    )
    try:
        writers["beliefs"].write(
            "INSERT OR REPLACE INTO config (key, value, updated_at) "
            "VALUES ('current_voice', 'am_adam', 0)"
        )
        state.voice_state = build_voice_state(writers, readers)
        client = create_app(state).test_client()
        assert client.post("/api/admin/login", json={"password": "unit-test-pw"}).status_code == 200
        yield state, client
    finally:
        state.close()


def _saved(state):
    return state.readers["beliefs"].read(
        "SELECT value FROM config WHERE key='current_voice'"
    )[0]["value"]


def _fresh(state):
    from speech.voices.state import build_voice_state
    return build_voice_state(state.writers, state.readers).current_name()


def test_refused_voice_write_is_not_acknowledged_and_can_retry(voice_app):
    state, client = voice_app
    writer = state.writers["beliefs"]
    writer.write(
        "CREATE TRIGGER refuse_voice BEFORE INSERT ON config "
        "WHEN NEW.key='current_voice' AND NEW.value='bf_emma' "
        "BEGIN SELECT RAISE(ABORT, 'fixture refusal'); END"
    )
    response = client.post("/api/voice/set", json={"id": "bf_emma"})
    assert response.status_code == 503
    assert response.get_json() == {
        "error": "voice persistence failed", "current": "am_adam",
    }
    assert state.voice_state.current().id == _saved(state) == _fresh(state) == "am_adam"
    assert client.get("/api/voice/current").get_json()["id"] == "am_adam"

    writer.write("DROP TRIGGER refuse_voice")
    response = client.post("/api/voice/set", json={"id": "bf_emma"})
    assert response.status_code == 200
    assert response.get_json() == {"changed": True, "current": "bf_emma"}
    assert state.voice_state.current().id == _saved(state) == _fresh(state) == "bf_emma"
    assert client.get("/api/voice/current").get_json()["id"] == "bf_emma"

    with patch.object(writer, "write", wraps=writer.write) as tapped:
        response = client.post("/api/voice/set", json={"id": "bf_emma"})
        assert response.status_code == 200
        assert response.get_json() == {"changed": False, "current": "bf_emma"}
        assert client.post("/api/voice/set", json={"id": "zz_nonexistent"}).status_code == 400
        tapped.assert_not_called()


def test_overlapping_voice_changes_cannot_reverse_persistence_order(voice_app):
    state, _ = voice_app
    voice = state.voice_state
    writer = state.writers["beliefs"]
    original_write = writer.write
    first_entered = Event()
    release_first = Event()
    second_started = Event()
    second_entered = Event()

    def controlled_write(sql, params=()):
        if params == ("bf_emma",):
            first_entered.set()
            if not release_first.wait(10):
                raise AssertionError("test did not release first writer")
        elif params == ("bf_isabella",):
            second_entered.set()
        return original_write(sql, params)

    def second_change():
        second_started.set()
        return voice.set_voice("bf_isabella")

    with patch.object(writer, "write", side_effect=controlled_write):
        with ThreadPoolExecutor(max_workers=2) as pool:
            first = pool.submit(voice.set_voice, "bf_emma")
            try:
                assert first_entered.wait(5)
                # Speech readers still see the previous committed voice.
                assert voice.current().id == "am_adam"
                second = pool.submit(second_change)
                assert second_started.wait(5)
                assert not second_entered.wait(0.2)
            finally:
                release_first.set()
            assert first.result(timeout=5) is True
            assert second.result(timeout=5) is True
    assert second_entered.is_set()
    assert voice.current().id == _saved(state) == _fresh(state) == "bf_isabella"
