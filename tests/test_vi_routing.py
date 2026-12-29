"""OCR/ASR Vietnamese routing and prefs/CLI validation (no models, no network)."""
import os

import pytest

from rea_video.util import ASR_LANGS, OCR_LANGS


def test_vi_in_lang_choices():
    assert "vi" in OCR_LANGS
    assert "vi" in ASR_LANGS


def test_prefs_lang_normalised(tmp_path, monkeypatch):
    monkeypatch.setenv("REA_VIDEO_HOME", str(tmp_path))
    from rea_video.memory import load_prefs, set_pref

    set_pref("lang", "vi-VN")
    assert load_prefs()["lang"] == "vi"
    set_pref("lang", "en-US")
    assert load_prefs()["lang"] == "en"
    with pytest.raises(ValueError):
        set_pref("lang", "fr")


def test_prefs_ocr_asr_vi_accepted(tmp_path, monkeypatch):
    monkeypatch.setenv("REA_VIDEO_HOME", str(tmp_path))
    from rea_video.memory import load_prefs, set_pref

    set_pref("ocr_lang", "vi")
    set_pref("asr_lang", "vi")
    prefs = load_prefs()
    assert prefs["ocr_lang"] == "vi"
    assert prefs["asr_lang"] == "vi"
    with pytest.raises(ValueError):
        set_pref("ocr_lang", "xx")
    with pytest.raises(ValueError):
        set_pref("asr_lang", "xx")


def test_ocr_vi_pinned_model_spec():
    from rea_video.overlay import _REC_DICTS, _REC_MODELS

    name, url, sha = _REC_MODELS["vi"]
    assert name == "ppocrv5_vi_rec.onnx"
    assert "/resolve/6bf8e49a3e20eefc3b1f719b49038d22cba57706/" in url  # pinned commit, not main
    assert len(sha) == 64
    dname, durl, dsha = _REC_DICTS["vi"]
    assert dname == "vi_dict.txt" and len(dsha) == 64 and "6bf8e49a" in durl


def test_ocr_vi_download_blocked_offline(monkeypatch, tmp_path):
    monkeypatch.delenv("REA_OCR_REC_MODEL", raising=False)
    monkeypatch.delenv("REA_OCR_REC_KEYS", raising=False)
    monkeypatch.setenv("REA_VIDEO_OFFLINE", "1")
    monkeypatch.setenv("REA_VIDEO_MODELS", str(tmp_path))
    from rea_video.overlay import rec_dict, rec_model
    from rea_video.util import OfflineError

    with pytest.raises(OfflineError):
        rec_model("vi")
    with pytest.raises(OfflineError):
        rec_dict("vi")


def test_ocr_vi_with_user_model_path(monkeypatch, tmp_path):
    model = tmp_path / "vi_rec.onnx"
    model.write_bytes(b"fake")
    monkeypatch.setenv("REA_OCR_REC_MODEL", str(model))
    monkeypatch.delenv("REA_OCR_REC_KEYS", raising=False)
    from rea_video.overlay import rec_dict, rec_model

    assert rec_model("vi") == model
    assert rec_dict("vi") is None  # embedded character list assumed
    keys = tmp_path / "vi_dict.txt"
    keys.write_text("a\n", encoding="utf-8")
    monkeypatch.setenv("REA_OCR_REC_KEYS", str(keys))
    assert rec_dict("vi") == keys


def test_asr_vi_pinned_model_spec():
    from rea_video.speech import VI_PINNED_BASE, VI_PINNED_FILES

    assert "fe418359e096585707032c023cb4c0b0ff67f43e" in VI_PINNED_BASE  # pinned commit
    assert [name for name, _, _ in VI_PINNED_FILES] == [
        "encoder.int8.onnx", "decoder.int8.onnx", "joiner.int8.onnx", "tokens.txt"]
    assert all(len(sha) == 64 for _, sha, _ in VI_PINNED_FILES)


def test_asr_vi_download_blocked_offline(monkeypatch, tmp_path):
    monkeypatch.delenv("REA_ASR_VI_MODEL_DIR", raising=False)
    monkeypatch.setenv("REA_VIDEO_OFFLINE", "1")
    monkeypatch.setenv("REA_VIDEO_MODELS", str(tmp_path))
    from rea_video.speech import ensure_vi_models
    from rea_video.util import OfflineError

    with pytest.raises(OfflineError):
        ensure_vi_models()


def test_asr_vi_incomplete_model_dir_refuses(monkeypatch, tmp_path):
    (tmp_path / "encoder.onnx").write_bytes(b"fake")  # missing decoder/joiner/tokens
    monkeypatch.setenv("REA_ASR_VI_MODEL_DIR", str(tmp_path))
    from rea_video.speech import transcribe, vi_model_dir

    assert vi_model_dir() is None
    assert transcribe("whatever.wav", language="vi")["reason"] == "vi_model_not_configured"


def test_asr_unknown_language_rejected():
    from rea_video.speech import transcribe

    result = transcribe("whatever.wav", language="xx")
    assert result["ok"] is False
    assert "unsupported speech language" in result["reason"]


def test_cli_help_vietnamese(capsys):
    from rea_video.cli import main

    with pytest.raises(SystemExit) as exc:
        main(["--lang", "vi-VN", "--help"])
    assert exc.value.code == 0
    out = capsys.readouterr().out
    assert "Phân tích ngược video" in out
    assert "vi (mặc định)" in out


def test_cli_help_english(capsys):
    from rea_video.cli import main

    with pytest.raises(SystemExit):
        main(["--lang", "en", "--help"])
    out = capsys.readouterr().out
    assert "Reverse-engineer a video" in out


def test_cli_rejects_unknown_lang():
    from rea_video.cli import main

    with pytest.raises(SystemExit) as exc:
        main(["--lang", "fr", "--help"])
    assert exc.value.code == 2
