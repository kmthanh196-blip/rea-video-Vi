"""Vietnamese-first i18n: defaults, normalisation, fallback chain, catalog."""
import pytest

from rea_video.i18n import (DEFAULT_LANG, LANGS, LangDict, T, U, normalize_lang,
                            set_lang, set_ui_lang, ui_lang, using)


@pytest.fixture(autouse=True)
def restore_lang():
    yield
    set_lang("vi")
    set_ui_lang("vi")


def test_vietnamese_is_default():
    assert DEFAULT_LANG == "vi"
    assert LANGS == ("vi", "en", "zh")


@pytest.mark.parametrize("raw,expected", [
    ("vi", "vi"), ("vi-VN", "vi"), ("vi_VN", "vi"), ("VI-vn", "vi"),
    ("en", "en"), ("en-US", "en"), ("zh", "zh"), ("zh-CN", "zh"),
    ("", None), (None, None),
])
def test_normalize_lang(raw, expected):
    assert normalize_lang(raw) == expected


def test_set_lang_accepts_locale_forms():
    assert set_lang("vi-VN") == "vi"
    assert set_lang("en-US") == "en"
    assert set_lang("zh-CN") == "zh"
    assert set_lang(None) == "vi"


def test_set_lang_rejects_unknown():
    with pytest.raises(ValueError):
        set_lang("fr")


def test_fallback_vi_to_en_never_zh_when_en_exists():
    set_lang("vi")
    # not in catalog -> English, not Chinese
    assert T("中文", "some untranslated string") == "some untranslated string"
    # in catalog -> Vietnamese
    assert T("结论", "Verdict") == "Kết luận"
    # explicit vi= wins over catalog
    assert T("结论", "Verdict", vi="Phán quyết") == "Phán quyết"
    # no English at all -> Chinese legacy
    assert T("只有中文") == "只有中文"


def test_english_and_chinese_still_work():
    set_lang("en")
    assert T("结论", "Verdict") == "Verdict"
    assert T("只有中文") == "只有中文"
    set_lang("zh")
    assert T("结论", "Verdict") == "结论"


def test_format_kwargs_preserved():
    set_lang("vi")
    assert T("结论", "Verdict") == "Kết luận"
    assert "shot" in T("x", "Low confidence: {n}/{m} shots below 0.6, review them all", n=1, m=2)


def test_ui_lang_separate_from_report_lang():
    set_lang("en")
    set_ui_lang("vi-VN")
    assert ui_lang() == "vi"
    assert U("错误", "error") == "error"  # untranslated UI string falls back to English
    assert U("结论", "Verdict") == "Kết luận"
    set_ui_lang("fr")  # unknown UI language falls back to Vietnamese default
    assert ui_lang() == "vi"


def test_using_context_manager():
    set_lang("vi")
    with using("en"):
        assert T("结论", "Verdict") == "Verdict"
    assert T("结论", "Verdict") == "Kết luận"


def test_langdict_fallback_chain():
    table = LangDict({"a": "甲", "b": "乙", "c": "丙"},
                     en={"a": "live action", "b": "untranslated label"},
                     vi={"c": "chỉ tiếng Việt"})
    set_lang("vi")
    assert table["a"] == "quay thật"          # via catalog lookup on English text
    assert table["b"] == "untranslated label"  # vi -> en
    assert table["c"] == "chỉ tiếng Việt"      # explicit vi table
    set_lang("en")
    assert table["a"] == "live action"
    assert table["c"] == "丙"                  # en missing -> zh legacy
    set_lang("zh")
    assert table["a"] == "甲"


def test_shot_labels_vietnamese():
    from rea_video.classify import LABEL_ZH

    set_lang("vi")
    assert LABEL_ZH["live_action"] == "quay thật"
    assert LABEL_ZH["ai_video"] == "video do AI tạo"
    set_lang("en")
    assert LABEL_ZH["live_action"] == "live action"


def test_catalog_placeholders_subset_of_source():
    """Every placeholder in a Vietnamese string must exist in its English key
    (dropping English plural-suffix placeholders like {us} is allowed)."""
    import re

    from rea_video.locales.vi import VI

    placeholder = re.compile(r"\{([^{}!:]+)(?:![rsa])?(?::[^{}]*)?\}")
    for en, vi in VI.items():
        assert set(placeholder.findall(vi)) <= set(placeholder.findall(en)), (en, vi)
        assert vi.strip() or not en.strip(), en


def test_phase2_detail_strings_translated():
    from rea_video.locales.vi import VI

    # report / videomd / generation / plan / aspects samples from phase 2
    assert VI["subject"] == "chủ thể"
    assert "ánh sáng" in VI["Keep everything else the same (preserve every cut timestamp, camera movement, subject orientation, pose motion, outfit, props, scene and lighting unchanged)"]
    assert VI["screen recording"] == "quay màn hình"
