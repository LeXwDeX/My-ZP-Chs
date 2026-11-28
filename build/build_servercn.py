#!/usr/bin/env python3
"""Build the ServerCN merged Simplified Chinese translation mod.

Static, offline build. Reads only from sources/, writes ServerCN/.
"""
from __future__ import annotations

import glob
import json
import os
import re
import sys
from collections import Counter

import zhconv

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCES = os.path.join(ROOT, "sources")
OUT = os.path.join(ROOT, "mods", "ServerCN", "42", "media", "lua", "shared", "Translate", "CN")

# Lowest to highest precedence. B42Trans is special: fill-missing-only.
LAYERS = [
    ("CatLangFor42", os.path.join(SOURCES, "CatLangFor42"), False),
    ("B42Trans_CN", os.path.join(SOURCES, "B42Trans_CN"), True),
    ("CatModLangFor42", os.path.join(SOURCES, "CatModLangFor42"), False),
    ("CodexPatches", os.path.join(SOURCES, "CodexPatches"), False),
    ("UnifiedCarts-CN", os.path.join(SOURCES, "UnifiedCarts-CN"), False),
]

CJK_SPACE = re.compile(r"(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])")
# Fallback pair matcher for hopelessly malformed input (not expected to trigger).
PAIR_RE = re.compile(r'"((?:[^"\\]|\\.)*)"\s*:\s*"((?:[^"\\]|\\.)*)"')

# Keys that describe/annotate the JSON file rather than translate game text.
# Examples: "$schema" (JSON-schema pointer), "___note_to_translators",
# "_comment", and section labels such as "_AM_ItemName_comment_0".
METADATA_KEYS = {"$schema", "___note_to_translators", "_comment"}
METADATA_KEY_RE = re.compile(r"(?:^|_)comment(?:_\d+)?$", re.IGNORECASE)


def is_metadata_key(key: str) -> bool:
    if key in METADATA_KEYS or key.startswith("$"):
        return True
    # Only treat underscore-prefixed comment keys as annotations; keep any
    # legitimate translation key that merely contains an underscore.
    return key.startswith("_") and bool(METADATA_KEY_RE.search(key))


def strip_trailing_commas(text: str) -> str:
    """Remove commas directly before } or ] while respecting JSON strings."""
    out: list[str] = []
    i = 0
    n = len(text)
    in_string = False
    escaped = False
    while i < n:
        ch = text[i]
        if in_string:
            out.append(ch)
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            i += 1
            continue
        if ch == '"':
            in_string = True
            out.append(ch)
            i += 1
            continue
        if ch == ",":
            j = i + 1
            while j < n and text[j] in " \t\r\n":
                j += 1
            if j < n and text[j] in "}]":
                i += 1  # drop the trailing comma only
                continue
        out.append(ch)
        i += 1
    return "".join(out)


def read_text(path: str) -> str:
    with open(path, "r", encoding="utf-8-sig") as fh:
        return fh.read()


def parse_lenient(path: str) -> tuple[dict[str, str], str]:
    """Parse JSON, tolerating trailing commas. Returns (data, mode)."""
    text = read_text(path)
    try:
        data = json.loads(text)
        return data, "strict"
    except json.JSONDecodeError:
        pass
    cleaned = strip_trailing_commas(text)
    try:
        data = json.loads(cleaned)
        return data, "trailing-comma"
    except json.JSONDecodeError:
        pass
    # Last resort: recover quoted key/value pairs.
    data = {}
    for key, value in PAIR_RE.findall(cleaned):
        try:
            data[json.loads('"' + key + '"')] = json.loads('"' + value + '"')
        except json.JSONDecodeError:
            continue
    return data, "regex-fallback"


def normalize(value: str) -> str:
    value = zhconv.convert(value, "zh-cn")
    return CJK_SPACE.sub("", value)


def cn_files(base: str) -> list[str]:
    found = []
    for path in glob.glob(os.path.join(base, "**", "*.json"), recursive=True):
        norm = path.replace(os.sep, "/")
        if "/Translate/CN/" in norm:
            found.append(path)
    return sorted(found)


def main() -> int:
    merged: dict[str, dict[str, str]] = {}
    source_counts: Counter[str] = Counter()
    parse_modes: Counter[str] = Counter()
    values_seen = 0
    values_overwritten = 0
    values_filled = 0
    b42_skipped = 0
    source_dup_keys = 0
    metadata_skipped: Counter[str] = Counter()

    for layer_name, base, fill_missing_only in LAYERS:
        paths = cn_files(base)
        source_counts[layer_name] = len(paths)
        for path in paths:
            data, mode = parse_lenient(path)
            parse_modes[mode] += 1
            if not isinstance(data, dict):
                print(f"SKIP non-object: {path}", file=sys.stderr)
                continue

            # Detect duplicate keys in the raw object. Strict files cannot have
            # duplicates; lenient files are re-read with a pair hook.
            if mode != "strict":
                try:
                    with open(path, "r", encoding="utf-8-sig") as fh:
                        raw = fh.read()
                    pairs = json.loads(
                        strip_trailing_commas(raw),
                        object_pairs_hook=lambda p: p,
                    )
                    keys = [k for k, _ in pairs]
                    duplicate_count = len(keys) - len(set(keys))
                    if duplicate_count:
                        source_dup_keys += duplicate_count
                except Exception:
                    pass

            filename = os.path.basename(path)
            bucket = merged.setdefault(filename, {})
            for key, value in data.items():
                if not isinstance(key, str):
                    continue
                if is_metadata_key(key):
                    metadata_skipped[key] += 1
                    continue
                if not isinstance(value, str):
                    value = str(value)
                values_seen += 1
                if key in bucket:
                    if fill_missing_only:
                        b42_skipped += 1
                        continue
                    values_overwritten += 1
                else:
                    values_filled += 1
                bucket[key] = normalize(value)

    os.makedirs(OUT, exist_ok=True)
    total_keys = 0
    for filename in sorted(merged):
        if os.path.basename(filename) != filename:
            raise SystemExit(f"unsafe filename: {filename!r}")
        bucket = merged[filename]
        total_keys += len(bucket)
        out_path = os.path.join(OUT, filename)
        with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(bucket, fh, ensure_ascii=False, indent=2, sort_keys=True)
            fh.write("\n")

    print("source file counts:")
    for name, _base, _fill in LAYERS:
        print(f"  {name}: {source_counts[name]}")
    print(f"  total: {sum(source_counts.values())}")
    print(f"parse modes: {dict(parse_modes)}")
    print(f"source duplicate keys (lenient layers): {source_dup_keys}")
    print(f"output files: {len(merged)}")
    print(f"output keys: {total_keys}")
    print(f"values processed: {values_seen}")
    print(f"values filled: {values_filled}")
    print(f"values overwritten by higher precedence: {values_overwritten}")
    print(f"B42Trans keys skipped (already present): {b42_skipped}")
    print(f"metadata/non-translation keys skipped: {sum(metadata_skipped.values())}")
    for key, count in sorted(metadata_skipped.items()):
        print(f"  {key}: {count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
