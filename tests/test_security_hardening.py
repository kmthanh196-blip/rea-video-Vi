"""Hardening from docs/security-audit-vi.md (no network, no models)."""
import os
from pathlib import Path

import pytest

from rea_video.util import clean_env, fetch, load_env_files, safe_join


def test_env_file_allowlist(tmp_path, monkeypatch):
    for key in ("REA_VLM_MODEL", "GEMINI_API_KEY", "LD_PRELOAD", "PYTHONPATH", "HTTPS_PROXY", "OTHER_KEY"):
        monkeypatch.delenv(key, raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text(
        "REA_VLM_MODEL=test-model\nGEMINI_API_KEY=secret\nLD_PRELOAD=/tmp/evil.so\n"
        "PYTHONPATH=/tmp/evil\nHTTPS_PROXY=http://proxy.example\nOTHER_KEY=x\n",
        encoding="utf-8")
    load_env_files([env_file])
    assert os.environ["REA_VLM_MODEL"] == "test-model"
    assert os.environ["GEMINI_API_KEY"] == "secret"
    for key in ("LD_PRELOAD", "PYTHONPATH", "HTTPS_PROXY", "OTHER_KEY"):
        assert key not in os.environ


def test_fetch_refuses_http(tmp_path):
    with pytest.raises(ValueError):
        fetch("http://example.com/model.onnx", tmp_path / "m.onnx")


def test_safe_join(tmp_path):
    assert safe_join(tmp_path, "shots/a.jpg") == (tmp_path / "shots" / "a.jpg").resolve()
    with pytest.raises(ValueError):
        safe_join(tmp_path, "../outside.jpg")
    with pytest.raises(ValueError):
        safe_join(tmp_path, "/etc/passwd")


def test_clean_env_strips_secrets(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "secret")
    monkeypatch.setenv("SOME_TOKEN", "secret")
    monkeypatch.setenv("PATH", "/usr/bin")
    env = clean_env()
    assert "GEMINI_API_KEY" not in env
    assert "SOME_TOKEN" not in env
    assert env["PATH"] == "/usr/bin"


def test_vlm_base_url_must_be_https(monkeypatch):
    monkeypatch.setenv("REA_VLM_BASE_URL", "http://api.example.com/v1")
    monkeypatch.setenv("REA_VLM_API_KEY", "k")
    monkeypatch.setenv("REA_VLM_MODEL", "m")
    from rea_video.vlm import VLMConfig

    with pytest.raises(ValueError):
        VLMConfig.from_env()
    monkeypatch.setenv("REA_VLM_BASE_URL", "http://localhost:11434/v1")
    assert VLMConfig.from_env() is not None
    monkeypatch.setenv("REA_VLM_BASE_URL", "https://api.example.com/v1")
    assert VLMConfig.from_env() is not None


def test_gemini_base_url_must_be_https(monkeypatch):
    from rea_video.gemini import api_base

    monkeypatch.setenv("REA_GEMINI_BASE_URL", "http://gateway.example.com")
    with pytest.raises(ValueError):
        api_base()
    monkeypatch.setenv("REA_GEMINI_BASE_URL", "https://gateway.example.com")
    assert api_base() == "https://gateway.example.com"
    monkeypatch.delenv("REA_GEMINI_BASE_URL")
    assert api_base().startswith("https://")
