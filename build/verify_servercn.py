#!/usr/bin/env python3
"""Verify the generated ServerCN output. Read-only."""
from __future__ import annotations

import glob
import json
import os
import re
import sys

import zhconv

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOD = os.path.join(ROOT, "mods", "ServerCN")
OUT = os.path.join(MOD, "42", "media", "lua", "shared", "Translate", "CN")

CJK_SPACE = re.compile(r"(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])")
METADATA_KEYS = {"$schema", "___note_to_translators", "_comment"}
METADATA_KEY_RE = re.compile(r"(?:^|_)comment(?:_\d+)?$", re.IGNORECASE)


def is_metadata_key(key: str) -> bool:
    if key in METADATA_KEYS or key.startswith("$"):
        return True
    return key.startswith("_") and bool(METADATA_KEY_RE.search(key))


TRAD_ONLY = {
    ch
    for ch in (
        "們個這說時間開關車輛裡麼為與將從對應發現過來後還進電腦網路資訊檔案設定"
        "學習國語體臺灣萬與專業東車馬長門問聞間陽陰陸隊際隨險雙難離雜雞雲電"
        "頭題顏風飛飯飲養館駐驗體髮鬥魚鳥麥黃點黨齊齒龍龜"
    )
    if zhconv.convert(ch, "zh-cn") != ch
}

failures: list[str] = []


def fail(msg: str) -> None:
    failures.append(msg)
    print(f"FAIL: {msg}")


def main() -> int:
    paths = sorted(glob.glob(os.path.join(OUT, "*.json")))
    total_keys = 0
    total_bytes = 0
    cjk_space_values = 0
    non_idempotent = 0
    non_idempotent_samples: list[tuple[str, str]] = []
    trad_hits: dict[str, int] = {}
    trad_values = 0
    schema_keys = 0
    metadata_keys = 0
    metadata_samples: list[str] = []

    for path in paths:
        name = os.path.basename(path)
        total_bytes += os.path.getsize(path)
        with open(path, "rb") as fh:
            raw = fh.read()
        if raw.startswith(b"\xef\xbb\xbf"):
            fail(f"BOM present: {name}")
        if not raw.endswith(b"\n"):
            fail(f"missing final newline: {name}")
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            fail(f"not UTF-8: {name}: {exc}")
            continue
        try:
            pairs = json.loads(text, object_pairs_hook=lambda p: p)
        except json.JSONDecodeError as exc:
            fail(f"invalid JSON: {name}: {exc}")
            continue
        keys = [k for k, _ in pairs]
        if len(keys) != len(set(keys)):
            fail(f"duplicate keys: {name}")
        if keys != sorted(keys):
            fail(f"keys not sorted: {name}")
        data = dict(pairs)
        total_keys += len(data)
        for key, value in data.items():
            if not isinstance(value, str):
                fail(f"non-string value in {name}: {key!r}")
                continue
            if key == "$schema":
                schema_keys += 1
            if is_metadata_key(key):
                metadata_keys += 1
                if len(metadata_samples) < 10:
                    metadata_samples.append(f"{name}:{key}")
            if CJK_SPACE.search(value):
                cjk_space_values += 1
            converted = zhconv.convert(value, "zh-cn")
            if converted != value:
                non_idempotent += 1
                if len(non_idempotent_samples) < 10:
                    non_idempotent_samples.append((f"{name}:{key}", value))
            hits = [ch for ch in value if ch in TRAD_ONLY]
            if hits:
                trad_values += 1
                for ch in hits:
                    trad_hits[ch] = trad_hits.get(ch, 0) + 1

    # Required spot checks: one per required category.
    spot = [
        ("ItemName.json", "Base.GlassChampagne"),
        ("UI.json", "HighlightStreet"),
        ("IG_UI.json", "Amperage_BaseAlwaysOn"),
        ("Recipes.json", ".45"),
        ("Sandbox.json", "AdultAnimationPlayback"),
    ]
    print("\nSpot checks:")
    for filename, key in spot:
        path = os.path.join(OUT, filename)
        data = json.load(open(path, encoding="utf-8"))
        if key not in data:
            fail(f"spot-check key missing: {filename}:{key}")
            continue
        print(f"  {filename} :: {key} = {data[key]}")

    # Precedence evidence: find a key where a higher layer overrides CatLang.
    evidence = None
    for src_layer in ("sources/UnifiedCarts-CN", "sources/CodexPatches"):
        for src in sorted(glob.glob(os.path.join(ROOT, src_layer, "**", "*.json"), recursive=True)):
            if "/Translate/CN/" not in src.replace(os.sep, "/"):
                continue
            fname = os.path.basename(src)
            try:
                overlay = json.load(open(src, encoding="utf-8-sig"))
            except json.JSONDecodeError:
                continue
            base_path = os.path.join(ROOT, "sources", "CatLangFor42", "Translate", "CN", fname)
            if not os.path.exists(base_path):
                continue
            base = json.load(open(base_path, encoding="utf-8-sig"))
            out = json.load(open(os.path.join(OUT, fname), encoding="utf-8"))
            for key, value in overlay.items():
                if key in base and base[key] != value and out.get(key) == zhconv.convert(value, "zh-cn"):
                    evidence = (src, fname, key, base[key], value, out[key])
                    break
            if evidence:
                break
        if evidence:
            break
    if evidence:
        print("\nPrecedence evidence:")
        print(f"  overlay: {evidence[0]}")
        print(f"  {evidence[1]} :: {evidence[2]}")
        print(f"  CatLang: {evidence[3]!r} -> output: {evidence[5]!r}")
    else:
        print("\nPrecedence evidence: no conflicting key found for automated sample (not a failure)")

    # Directory / filename leakage checks.
    dirs = sorted(
        os.path.relpath(p, MOD)
        for p in glob.glob(os.path.join(MOD, "**"), recursive=True)
        if os.path.isdir(p) and os.path.abspath(p) != os.path.abspath(MOD)
    )
    expected_dirs = {
        "42",
        "42/media",
        "42/media/lua",
        "42/media/lua/shared",
        "42/media/lua/shared/Translate",
        "42/media/lua/shared/Translate/CN",
        "42/media/lua/shared/ServerCN",
        "42/media/lua/shared/ServerCN/Robust",
    }
    if set(dirs) != expected_dirs:
        unexpected = [
            d for d in sorted(set(dirs) - expected_dirs)
            if d not in {"42/media/fonts"} and not d.startswith("42/media/fonts/")
        ]
        if unexpected:
            fail(f"unexpected output directories: {unexpected}")
    leaked = [d for d in dirs if re.search(r"(CatLang|CatModLang|B42Trans|CodexPatches|UnifiedCarts)", d)]
    if leaked:
        fail(f"source names leaked as directories: {leaked}")
    extra_files = [
        os.path.relpath(p, MOD)
        for p in glob.glob(os.path.join(MOD, "**", "*"), recursive=True)
        if os.path.isfile(p)
        and not p.endswith(".json")
        and os.path.basename(p) not in {"README.md", "mod.info"}
        and "/Translate/CN/" not in p.replace(os.sep, "/")
        and "/media/fonts/" not in p.replace(os.sep, "/")
        and not (
            p.endswith(".lua")
            and os.path.relpath(p, MOD).startswith("42/media/lua/shared/ServerCN/Robust/")
        )
    ]
    if extra_files:
        fail(f"unexpected non-text files: {extra_files}")

    print("\nCounts:")
    print(f"  output JSON files: {len(paths)}")
    print(f"  total translation keys: {total_keys}")
    print(f"  total output size: {total_bytes} bytes ({total_bytes / 1024 / 1024:.2f} MiB)")
    print(f"  '$schema' metadata keys carried through: {schema_keys}")
    print(f"  metadata/non-translation keys carried through: {metadata_keys}")
    for sample in metadata_samples:
        print(f"    sample: {sample}")
    print(f"  values with CJK-internal whitespace remaining: {cjk_space_values}")
    print(f"  values changed by a second zhconv pass: {non_idempotent}")
    for sample in non_idempotent_samples:
        print(f"    sample: {sample[0]} = {sample[1]!r}")
    print(f"  values containing traditional-only characters: {trad_values}")
    if trad_hits:
        print(f"  traditional-only character hits: {dict(sorted(trad_hits.items(), key=lambda kv: -kv[1]))}")
    print(f"  output directories: {len(dirs)} (expected {len(expected_dirs)})")

    if cjk_space_values:
        fail("CJK-internal whitespace remains")
    if trad_values:
        fail("traditional-only characters remain in sample")
    if non_idempotent:
        fail("normalization is not idempotent for some values")
    if metadata_keys:
        fail("metadata/non-translation keys emitted in output")

    print("\nRESULT:", "PASS" if not failures else f"FAIL ({len(failures)} issues)")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
