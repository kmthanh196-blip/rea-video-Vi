"""Offline mode: no automatic model downloads, no external model calls."""
import os

import pytest

from rea_video.util import OfflineError, fetch, offline_mode, require_online


@pytest.fixture(autouse=True)
def _offline(monkeypatch):
    monkeypatch.setenv("REA_VIDEO_OFFLINE", "1")


def test_offline_env_values(monkeypatch):
    assert offline_mode()
    for value in ("true", "YES", "on"):
        monkeypatch.setenv("REA_VIDEO_OFFLINE", value)
        assert offline_mode()
    for value in ("0", "false", "off", ""):
        monkeypatch.setenv("REA_VIDEO_OFFLINE", value)
        assert not offline_mode()


def test_fetch_blocked_before_network(tmp_path):
    dest = tmp_path / "model.onnx"
    with pytest.raises(OfflineError):
        fetch("https://example.com/model.onnx", dest)
    assert not dest.exists()


def test_face_models_do_not_download(tmp_path, monkeypatch):
    monkeypatch.setenv("REA_VIDEO_MODELS", str(tmp_path))
    from rea_video import face_mesh, faces

    assert faces._ensure_model() is None
    assert face_mesh._ensure_model() is None
    assert list(tmp_path.iterdir()) == []


def test_other_model_downloaders_blocked(tmp_path, monkeypatch):
    monkeypatch.setenv("REA_VIDEO_MODELS", str(tmp_path))
    monkeypatch.delenv("REA_OCR_REC_MODEL", raising=False)
    from rea_video import overlay, speech, stems

    with pytest.raises(OfflineError):
        overlay.rec_model("en")
    with pytest.raises(OfflineError):
        speech._ensure_vad()
    with pytest.raises(OfflineError):
        stems.ensure_model()


def test_cached_model_still_usable_offline(tmp_path, monkeypatch):
    monkeypatch.setenv("REA_VIDEO_MODELS", str(tmp_path))
    import hashlib

    from rea_video import stems

    payload = b"cached-model"
    (tmp_path / "m.onnx").write_bytes(payload)
    sha = hashlib.sha256(payload).hexdigest()
    assert stems.ensure_file("m.onnx", "https://example.com/m.onnx", sha, "1 B") == tmp_path / "m.onnx"


def test_external_vlm_and_gemini_blocked_localhost_allowed(monkeypatch):
    from rea_video.gemini import GeminiClient
    from rea_video.vlm import VLMClient, VLMConfig

    cfg = VLMConfig(base_url="https://api.example.com/v1", api_key="k", models=["m"])
    with pytest.raises(OfflineError):
        VLMClient(cfg)._require_online()
    local = VLMConfig(base_url="http://localhost:11434/v1", api_key="k", models=["m"])
    VLMClient(local)._require_online()  # localhost endpoint stays usable

    gemini = GeminiClient(key="k")
    with pytest.raises(OfflineError):
        gemini._call("GET", "https://generativelanguage.googleapis.com/v1beta/models")


def test_agent_reader_blocked(monkeypatch):
    monkeypatch.setenv("REA_VLM_READER", "claude")
    from rea_video.vlm import make_client

    with pytest.raises(OfflineError):
        make_client()


def test_require_online_noop_when_off(monkeypatch):
    monkeypatch.setenv("REA_VIDEO_OFFLINE", "0")
    require_online("download x")


def test_cli_offline_flag_both_positions(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("REA_VIDEO_HOME", str(tmp_path))
    monkeypatch.delenv("REA_VIDEO_OFFLINE", raising=False)
    from rea_video.cli import main

    assert main(["--offline", "prefs"]) == 0
    assert os.environ["REA_VIDEO_OFFLINE"] == "1"
    monkeypatch.delenv("REA_VIDEO_OFFLINE")
    assert main(["prefs", "--offline"]) == 0
    assert os.environ["REA_VIDEO_OFFLINE"] == "1"
    capsys.readouterr()


def test_prefs_offline_validation(tmp_path, monkeypatch):
    monkeypatch.setenv("REA_VIDEO_HOME", str(tmp_path))
    from rea_video.memory import set_pref

    assert set_pref("offline", "on")["offline"] == "on"
    with pytest.raises(ValueError):
        set_pref("offline", "maybe")
