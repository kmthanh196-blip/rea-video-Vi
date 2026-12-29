#!/usr/bin/env python3
"""Measure Vietnamese translation coverage without running the package.

Parses rea_video/*.py with ast, collects T()/U() calls whose English text is a
string literal, and reports how many are translated in locales/vi.py (or via an
explicit vi= argument). Dynamic strings (f-strings) cannot be catalogued and
are counted separately; they fall back to English in a Vietnamese report.
"""
from __future__ import annotations

import ast
import collections
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from rea_video.locales.vi import VI  # noqa: E402


def main() -> int:
    per_file: dict[str, collections.Counter] = {}
    unique_en: set[str] = set()
    unique_done: set[str] = set()
    for path in sorted((ROOT / "rea_video").rglob("*.py")):
        if "locales" in path.parts:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        counter = per_file.setdefault(str(path.relative_to(ROOT)), collections.Counter())
        for node in ast.walk(tree):
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id in ("T", "U")):
                continue
            counter["calls"] += 1
            en = node.args[1].value if len(node.args) > 1 and isinstance(node.args[1], ast.Constant) \
                and isinstance(node.args[1].value, str) else None
            has_vi = any(kw.arg == "vi" for kw in node.keywords)
            if en is None:
                counter["dynamic"] += 1
            elif has_vi or en in VI:
                counter["translated"] += 1
                unique_en.add(en)
                unique_done.add(en)
            else:
                counter["fallback_en"] += 1
                unique_en.add(en)
    total = collections.Counter()
    for counter in per_file.values():
        total.update(counter)
    print(f"T()/U() calls: {total['calls']}  translated: {total['translated']}  "
          f"fallback to English: {total['fallback_en']}  dynamic (f-string): {total['dynamic']}")
    if total["calls"]:
        print(f"call coverage: {total['translated'] / total['calls']:.1%}")
    if unique_en:
        print(f"unique English strings: {len(unique_en)}  translated: {len(unique_done)} "
              f"({len(unique_done) / len(unique_en):.1%})")
    print("\nper file (translated/calls):")
    for name, counter in sorted(per_file.items(), key=lambda kv: -kv[1]["calls"]):
        if counter["calls"]:
            print(f"  {name}: {counter['translated']}/{counter['calls']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
