"""Report and CLI language: Vietnamese first, English fallback, Chinese legacy.

This fork prioritises Vietnamese and English for its primary user (an agent
working in Vietnamese), while keeping the upstream Chinese strings working:

  T("中文", "English")            legacy call: zh source + en next to it
  T("中文", "English", vi="...")  explicit Vietnamese at the call site
  LangDict(zh={...}, en={...}, vi={...})

When the report language is Vietnamese and a call site has no explicit
``vi=`` text, the string is looked up in the Vietnamese catalog
(``rea_video/locales/vi.py``), which is keyed by the English text. Anything
not translated yet falls back to English, never to Chinese, so a Vietnamese
report degrades to Vietnamese + English instead of Vietnamese + Chinese.
Fallback chain: vi -> en -> zh. English: en -> zh. Chinese: zh.

The language is set once per run (`set_lang`), from `--lang` / prefs, and
stored in breakdown["lang"] so `finalize` / `summary` / `apply-review`
render later in the same language. Default: vi.
"""
from __future__ import annotations

import contextlib
import contextvars
import re
from collections.abc import Mapping
from typing import Iterator

LANGS = ("vi", "en", "zh")
DEFAULT_LANG = "vi"
LANG_NAMES = {"vi": "Tiếng Việt", "en": "English", "zh": "中文"}
# Fallback order per language; the first entry is the language itself.
FALLBACKS = {"vi": ("vi", "en", "zh"), "en": ("en", "zh"), "zh": ("zh", "en")}
_lang: contextvars.ContextVar[str] = contextvars.ContextVar("rea_video_lang", default=DEFAULT_LANG)
_ui_lang: contextvars.ContextVar[str] = contextvars.ContextVar("rea_video_ui_lang", default=DEFAULT_LANG)

_vi_catalog: dict[str, str] | None = None


def _catalog() -> dict[str, str]:
    """Vietnamese translations keyed by English source text (lazy, cached)."""
    global _vi_catalog
    if _vi_catalog is None:
        try:
            from .locales.vi import VI
        except Exception:  # catalog must never break a run; fall back to English
            VI = {}
        _vi_catalog = dict(VI)
    return _vi_catalog


def normalize_lang(lang: str | None) -> str | None:
    """'vi-VN' / 'en_US' / 'zh-CN' -> 'vi' / 'en' / 'zh'; unknown -> the raw prefix."""
    if not lang:
        return None
    low = lang.strip().lower().replace("_", "-")
    if low in LANGS:
        return low
    prefix = low.split("-", 1)[0]
    return prefix


def _norm_lang(lang: str | None) -> str | None:
    return normalize_lang(lang)


def set_lang(lang: str | None) -> str:
    norm = _norm_lang(lang) or DEFAULT_LANG
    if norm not in LANGS:
        raise ValueError(f"unsupported report language {lang!r} (choose from {', '.join(LANGS)})")
    _lang.set(norm)
    return norm


def lang() -> str:
    return _lang.get()


@contextlib.contextmanager
def using(lang: str | None) -> Iterator[None]:
    """Render a block in another language (a prompt for a model that wants English inside a Vietnamese report)."""
    norm = _norm_lang(lang)
    tok = _lang.set(norm if norm in LANGS else _lang.get())
    try:
        yield
    finally:
        _lang.reset(tok)


def _pick(current: str, zh: str, en: str | None, vi: str | None) -> str:
    texts = {"zh": zh, "en": en, "vi": vi}
    if current == "vi" and vi is None and en is not None:
        texts["vi"] = _catalog().get(en)
    for code in FALLBACKS.get(current, (current, "en", "zh")):
        text = texts.get(code)
        if text is not None:
            return text
    return zh


def T(zh: str, en: str | None = None, vi: str | None = None, **kw) -> str:
    """Text for the current report language; kwargs are applied with str.format."""
    s = _pick(_lang.get(), zh, en, vi)
    return s.format(**kw) if kw else s


def set_ui_lang(lang: str | None) -> str:
    """Language of CLI help and diagnostics. Separate from the report language, so it never changes what is written."""
    norm = _norm_lang(lang)
    chosen = norm if norm in LANGS else DEFAULT_LANG
    _ui_lang.set(chosen)
    return chosen


def ui_lang() -> str:
    return _ui_lang.get()


def U(zh: str, en: str, vi: str | None = None, **kw) -> str:
    """CLI help / diagnostic text for the current CLI language."""
    s = _pick(_ui_lang.get(), zh, en, vi)
    return s.format(**kw) if kw else s


def model_name(name: str | None) -> str | None:
    if not name or _lang.get() == "zh":
        return name
    return re.sub(r"\s*（([^）]*)）", lambda m: "" if re.search(r"[\u3400-\u9fff]", m[1]) else f" ({m[1]})", name)


def sep() -> str:
    """List separator: 、 in Chinese, ", " in Vietnamese and English."""
    return "、" if _lang.get() == "zh" else ", "


def join(items) -> str:
    return sep().join(str(x) for x in items)


def shot_ids(ids) -> str:
    """Shot numbers as a short list: runs of three or more become a range, "#5, #8–#24"."""
    ids = sorted({int(i) for i in ids or []})
    if not ids:
        return "—"
    runs, out = [[ids[0], ids[0]]], []
    for i in ids[1:]:
        if i == runs[-1][1] + 1:
            runs[-1][1] = i
        else:
            runs.append([i, i])
    for a, z in runs:
        out += [f"#{a}–#{z}"] if z - a >= 2 else [f"#{i}" for i in range(a, z + 1)]
    return join(out)


def semi() -> str:
    """Clause separator: ； in Chinese, "; " in Vietnamese and English."""
    return "；" if _lang.get() == "zh" else "; "


class LangDict(Mapping):
    """code -> display text, resolved per language with vi -> en -> zh fallback.

    Keys and iteration follow the zh table (upstream behaviour), so existing
    ``X_ZH[code]`` lookups and ``*_zh`` breakdown fields keep working; their
    content follows the report language.
    """

    def __init__(self, zh: dict, en: dict | None = None, vi: dict | None = None):
        self._zh = dict(zh)
        self._en = dict(en or {})
        self._vi = dict(vi or {})

    def __getitem__(self, key):
        tables = {"zh": self._zh, "en": self._en, "vi": self._vi}
        if _lang.get() == "vi":
            if key in self._vi:
                return self._vi[key]
            # Vietnamese catalog lookup by English text, for tables not yet given vi=
            if key in self._en:
                translated = _catalog().get(self._en[key])
                if translated is not None:
                    return translated
        for code in FALLBACKS.get(_lang.get(), ("en", "zh")):
            if key in tables[code]:
                return tables[code][key]
        return self._zh[key]

    def __iter__(self) -> Iterator:
        return iter(self._zh)

    def __len__(self) -> int:
        return len(self._zh)

    def __contains__(self, key) -> bool:
        return key in self._zh

    def __repr__(self) -> str:
        return f"LangDict({dict(self.items())!r})"
