#!/usr/bin/env python3
"""Build the static ServerCN_MenuFont mod.

Reads only from sources/fonts/ and the already-generated ServerCN translation
output. Writes only mods/ServerCN_MenuFont/. No network, no Lua, no runtime
dependencies. The output is deterministic: identical inputs produce identical
file bytes.
"""
from __future__ import annotations

import argparse
import filecmp
import hashlib
import json
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES_FONTS = ROOT / "sources" / "fonts"
BASE_FONT_DIR = SOURCES_FONTS / "base"
SERVERCN_CN = (
    ROOT
    / "mods"
    / "ServerCN"
    / "42"
    / "media"
    / "lua"
    / "shared"
    / "Translate"
    / "CN"
)

MOD = ROOT / "mods" / "ServerCN_MenuFont"
OUT_42 = MOD / "42"
OUT_MEDIA = OUT_42 / "media"
OUT_FONTS = OUT_MEDIA / "fonts"
OUT_CN = OUT_FONTS / "CN"
OUT_TRANSLATE = OUT_MEDIA / "lua" / "shared" / "Translate" / "CN"
OUT_README = MOD / "README.md"
OUT_MOD_INFO = OUT_42 / "mod.info"

STAGING = MOD / ".build_tmp"
STAGING_42 = STAGING / "42"
STAGING_README = STAGING / "README.md"
OLD_42 = MOD / ".old_42"
OLD_README = MOD / ".old_README.md"

MOD_ID = "ServerCN_MenuFont"
MOD_VERSION = "0.1.0"
EXPECTED_FONT_FILE_COUNT = 310
TEXT_FILES = (
    "UI.json",
    "IG_UI.json",
    "ContextMenu.json",
    "Sandbox.json",
    "Moodles.json",
    "Tooltip.json",
    "TransferMessages.json",
)
BASE_FONT_FILES = ("zomboidCode.fnt", "zomboidCode_0.png")
NEW_MAIN_FONT = "zomboidLargeCatLang.fnt"

MOD_INFO = """name=ServerCN 汉化菜单与字体（初级）
id=ServerCN_MenuFont
description=Personal-use initial Simplified Chinese menu/UI text and self-contained CN fonts for Project Zomboid Build 42. Static only; no Lua; not the full ServerCN pack.
modversion=0.1.0
"""

README = """# ServerCN 汉化菜单与字体（初级）

- Mod ID: `ServerCN_MenuFont`
- Version: `0.1.0`
- Language: Simplified Chinese (zh-CN)
- Scope: static menu/UI text and self-contained CN fonts
- Dependencies: none
- Lua: none
- Workshop: not published
- Server deployment: not included

This is a personal-use initial static MOD for Project Zomboid Build 42.
It provides only menu, HUD, context-menu, sandbox, moodle, tooltip and item
transfer text plus Chinese fonts. It is not the full ServerCN pack.

## Contents

- `42/media/fonts/CN/`: 310 font files, including `fonts.txt`
- `42/media/fonts/zomboidCode.fnt` and `zomboidCode_0.png`: bundled code font
- `42/media/lua/shared/Translate/CN/`: seven static JSON translation files

## Font mapping

`MainMenu1` and `MainMenu2` use the existing `zomboidLargeCatLang.fnt`. The
missing `mainfont`/`mainfont2` references are not fabricated and no other font
is renamed to impersonate them. `Code` uses the bundled `zomboidCode.fnt` and
`zomboidCode_0.png`.

## Build and verify

```bash
/home/suntao/.venvs/cn-merge/bin/python build/build_menu_font.py
/home/suntao/.venvs/cn-merge/bin/python build/verify_menu_font.py
```

The build is offline and deterministic. It writes only this MOD directory.
"""

FONT_BLOCK_RE = re.compile(
    r"(?ms)^(?P<header>font[ \t]+(?P<name>[A-Za-z0-9_]+)[ \t]*\r?\n\{[ \t]*\r?\n)"
    r"(?P<body>.*?)"
    r"(?P<footer>^\})"
)
REF_LINE_RE = re.compile(
    r"^(?P<indent>[ \t]*)(?P<key>fnt|img)[ \t]*=[ \t]*(?P<file>[^,\s]+)[ \t]*,?[ \t]*$"
)
SOURCE_DIR_MARKERS = (
    "catlangfor42",
    "b42trans",
    "catmodlangfor42",
    "codexpatches",
    "unifiedcarts",
)
SOURCE_DIR_NAMES = {
    "CatLangFor42",
    "CatLang",
    "B42Trans_CN",
    "B42Trans",
    "CatModLangFor42",
    "CatModLang",
    "CodexPatches",
    "Codex",
    "UnifiedCarts-CN",
    "UnifiedCarts",
}


class BuildError(Exception):
    """Actionable build/validation failure."""


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise BuildError(f"not valid UTF-8: {path}: {exc}") from exc
    except OSError as exc:
        raise BuildError(f"cannot read {path}: {exc}") from exc


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    try:
        with path.open("rb") as fh:
            for chunk in iter(lambda: fh.read(1024 * 1024), b""):
                digest.update(chunk)
    except OSError as exc:
        raise BuildError(f"cannot hash {path}: {exc}") from exc
    return digest.hexdigest()


def font_source_files() -> list[Path]:
    """Return exactly the 310 files under sources/fonts, excluding base/."""
    if not SOURCES_FONTS.is_dir():
        raise BuildError(f"missing font source directory: {SOURCES_FONTS}")
    files: list[Path] = []
    for path in sorted(SOURCES_FONTS.rglob("*")):
        if not path.is_file():
            continue
        try:
            path.relative_to(BASE_FONT_DIR)
        except ValueError:
            files.append(path)
    if len(files) != EXPECTED_FONT_FILE_COUNT:
        raise BuildError(
            f"expected {EXPECTED_FONT_FILE_COUNT} font source files under "
            f"{SOURCES_FONTS} (excluding base/), found {len(files)}"
        )
    if SOURCES_FONTS / "fonts.txt" not in files:
        raise BuildError(f"missing source font configuration: {SOURCES_FONTS / 'fonts.txt'}")
    for name in BASE_FONT_FILES:
        if not (BASE_FONT_DIR / name).is_file():
            raise BuildError(f"missing base font file: {BASE_FONT_DIR / name}")
    return files


def split_line_ending(line: str) -> tuple[str, str]:
    if line.endswith("\r\n"):
        return line[:-2], "\r\n"
    if line.endswith("\n"):
        return line[:-1], "\n"
    return line, ""


def ref_from_line(content: str) -> tuple[str, str] | None:
    match = REF_LINE_RE.fullmatch(content)
    if not match:
        return None
    return match.group("key"), match.group("file")


def font_blocks(text: str) -> list[dict[str, object]]:
    blocks: list[dict[str, object]] = []
    for match in FONT_BLOCK_RE.finditer(text):
        refs: list[tuple[str, str]] = []
        for line in match.group("body").splitlines(keepends=True):
            content, _ending = split_line_ending(line)
            ref = ref_from_line(content)
            if ref:
                refs.append(ref)
        blocks.append({"name": match.group("name"), "refs": refs})
    return blocks


def patch_fonts_txt(text: str) -> str:
    """Patch only MainMenu1/MainMenu2; leave every other mapping untouched."""
    replacements = {
        "MainMenu1": ("mainfont.fnt", "mainfont_0.png"),
        "MainMenu2": ("mainfont2.fnt", "mainfont2_0.png"),
    }
    seen: set[str] = set()

    def replace_block(match: re.Match[str]) -> str:
        name = match.group("name")
        if name not in replacements:
            return match.group(0)
        if name in seen:
            raise BuildError(f"duplicate font block in fonts.txt: {name}")
        seen.add(name)
        old_fnt, old_img = replacements[name]
        fnt_ok = False
        lines: list[str] = []
        for line in match.group("body").splitlines(keepends=True):
            content, ending = split_line_ending(line)
            ref = ref_from_line(content)
            if ref:
                key, filename = ref
                if key == "fnt":
                    if filename == old_fnt:
                        content = content.replace(old_fnt, NEW_MAIN_FONT, 1)
                        fnt_ok = True
                    elif filename == NEW_MAIN_FONT:
                        fnt_ok = True
                    else:
                        raise BuildError(
                            f"{name}: unexpected fnt reference {filename!r}; "
                            f"expected {old_fnt!r} or {NEW_MAIN_FONT!r}"
                        )
                elif key == "img" and filename == old_img:
                    # Drop only the known-missing mainfont image line.
                    continue
            lines.append(content + ending)
        if not fnt_ok:
            raise BuildError(
                f"{name}: missing expected fnt reference {old_fnt!r} in fonts.txt"
            )
        return match.group("header") + "".join(lines) + match.group("footer")

    patched = FONT_BLOCK_RE.sub(replace_block, text)
    missing = sorted(set(replacements) - seen)
    if missing:
        raise BuildError(f"missing font block(s) in fonts.txt: {', '.join(missing)}")
    for block in font_blocks(patched):
        for _key, filename in block["refs"]:  # type: ignore[index]
            if "mainfont" in filename.lower():
                raise BuildError(
                    f"unresolved mainfont reference remains in {block['name']}: {filename}"
                )
    return patched


def expected_output_files() -> set[str]:
    files = {
        "README.md",
        "42/mod.info",
        "42/media/fonts/zomboidCode.fnt",
        "42/media/fonts/zomboidCode_0.png",
    }
    for path in font_source_files():
        rel = path.relative_to(SOURCES_FONTS).as_posix()
        files.add(f"42/media/fonts/CN/{rel}")
    for name in TEXT_FILES:
        files.add(f"42/media/lua/shared/Translate/CN/{name}")
    return files


def expected_output_dirs() -> set[str]:
    dirs: set[str] = set()
    for rel in expected_output_files():
        parent = Path(rel).parent
        while parent.as_posix() not in (".", ""):
            dirs.add(parent.as_posix())
            parent = parent.parent
    return dirs


def scan_tree(root: Path) -> tuple[set[str], set[str]]:
    if not root.is_dir():
        raise BuildError(f"output directory does not exist: {root}")
    files: set[str] = set()
    dirs: set[str] = set()
    for path in root.rglob("*"):
        rel = path.relative_to(root).as_posix()
        if path.is_dir():
            dirs.add(rel)
        elif path.is_file():
            files.add(rel)
        else:
            raise BuildError(f"unsupported filesystem entry in output: {path}")
    return files, dirs


def check_source_name_leaks(paths: set[str]) -> None:
    leaks: list[str] = []
    for rel in sorted(paths):
        parts = Path(rel).parts
        for part in parts[:-1]:
            if part in SOURCE_DIR_NAMES:
                leaks.append(rel)
                break
        lowered = rel.lower()
        if any(marker in lowered for marker in SOURCE_DIR_MARKERS):
            leaks.append(rel)
    if leaks:
        raise BuildError(f"source package names leaked into output paths: {sorted(set(leaks))[:10]}")


def validate_font_references(root: Path) -> None:
    fonts_txt = root / "42" / "media" / "fonts" / "CN" / "fonts.txt"
    if not fonts_txt.is_file():
        raise BuildError(f"missing output fonts.txt: {fonts_txt}")
    blocks = font_blocks(read_text(fonts_txt))
    by_name: dict[str, dict[str, object]] = {}
    for block in blocks:
        name = str(block["name"])
        if name in by_name:
            raise BuildError(f"duplicate font block in output fonts.txt: {name}")
        by_name[name] = block

    for required in ("Code", "MainMenu1", "MainMenu2"):
        if required not in by_name:
            raise BuildError(f"required font block missing from fonts.txt: {required}")

    cn_dir = root / "42" / "media" / "fonts" / "CN"
    fonts_dir = root / "42" / "media" / "fonts"
    unresolved: list[str] = []
    for block in blocks:
        name = str(block["name"])
        for key, filename in block["refs"]:  # type: ignore[index]
            if "mainfont" in filename.lower():
                raise BuildError(f"mainfont reference remains in {name}: {filename}")
            if not (cn_dir / filename).is_file() and not (fonts_dir / filename).is_file():
                unresolved.append(f"{name}.{key}={filename}")
    if unresolved:
        raise BuildError(f"unresolved font fnt/img references: {unresolved}")

    def has_ref(name: str, key: str, filename: str) -> bool:
        refs = by_name[name]["refs"]
        return (key, filename) in refs  # type: ignore[operator]

    for name in ("MainMenu1", "MainMenu2"):
        if not has_ref(name, "fnt", NEW_MAIN_FONT):
            raise BuildError(f"{name} does not use {NEW_MAIN_FONT}")
        if any(key == "img" for key, _filename in by_name[name]["refs"]):  # type: ignore[index]
            raise BuildError(f"{name} still has an img reference")
    if not has_ref("Code", "fnt", "zomboidCode.fnt"):
        raise BuildError("Code does not use zomboidCode.fnt")
    if not has_ref("Code", "img", "zomboidCode_0.png"):
        raise BuildError("Code does not use zomboidCode_0.png")


def validate_font_bytes(root: Path) -> None:
    output_cn = root / "42" / "media" / "fonts" / "CN"
    output_fonts = root / "42" / "media" / "fonts"
    patched_fonts_txt = patch_fonts_txt(read_text(SOURCES_FONTS / "fonts.txt")).encode("utf-8")
    for source in font_source_files():
        rel = source.relative_to(SOURCES_FONTS)
        target = output_cn / rel
        if not target.is_file():
            raise BuildError(f"missing copied font file: {target}")
        if rel.as_posix() == "fonts.txt":
            if target.read_bytes() != patched_fonts_txt:
                raise BuildError("output fonts.txt is not the expected patched content")
        elif not filecmp.cmp(source, target, shallow=False):
            raise BuildError(f"font file differs from source: {target}")
    for name in BASE_FONT_FILES:
        source = BASE_FONT_DIR / name
        target = output_fonts / name
        if not target.is_file():
            raise BuildError(f"missing base font copy: {target}")
        if not filecmp.cmp(source, target, shallow=False):
            raise BuildError(f"base font differs from source: {target}")


def validate_text_json(root: Path) -> None:
    source_dir = SERVERCN_CN
    output_dir = root / "42" / "media" / "lua" / "shared" / "Translate" / "CN"
    for name in TEXT_FILES:
        source = source_dir / name
        target = output_dir / name
        if not source.is_file():
            raise BuildError(f"missing ServerCN input JSON: {source}")
        if not target.is_file():
            raise BuildError(f"missing output JSON: {target}")
        source_bytes = source.read_bytes()
        target_bytes = target.read_bytes()
        if target_bytes != source_bytes:
            raise BuildError(f"JSON is not byte-identical to ServerCN output: {name}")
        if target_bytes.startswith(b"\xef\xbb\xbf"):
            raise BuildError(f"JSON has a UTF-8 BOM: {name}")
        try:
            text = target_bytes.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise BuildError(f"JSON is not valid UTF-8: {name}: {exc}") from exc
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise BuildError(f"invalid JSON: {name}: {exc}") from exc
        if not isinstance(data, dict):
            raise BuildError(f"JSON top level is not an object: {name}")
        pairs = json.loads(text, object_pairs_hook=lambda items: items)
        keys = [key for key, _value in pairs]
        if len(keys) != len(set(keys)):
            raise BuildError(f"duplicate JSON keys: {name}")
        if keys != sorted(keys):
            raise BuildError(f"JSON keys are not sorted: {name}")
        for key, value in data.items():
            if not isinstance(key, str) or not isinstance(value, str):
                raise BuildError(f"non-string JSON key/value in {name}: {key!r}")


def validate_mod_info(root: Path) -> None:
    path = root / "42" / "mod.info"
    if not path.is_file():
        raise BuildError(f"missing mod.info: {path}")
    raw = path.read_bytes()
    expected = MOD_INFO.encode("utf-8")
    if raw != expected:
        raise BuildError("mod.info content is not the expected exact content")
    text = raw.decode("utf-8")
    values: dict[str, str] = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        if "=" not in line:
            raise BuildError(f"malformed mod.info line: {line!r}")
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip()
    if values.get("id") != MOD_ID:
        raise BuildError(f"mod.info id is not {MOD_ID}")
    if values.get("modversion") != MOD_VERSION:
        raise BuildError(f"mod.info modversion is not {MOD_VERSION}")
    if not values.get("name") or not values.get("description"):
        raise BuildError("mod.info is missing name or description")


def validate_readme(root: Path) -> None:
    path = root / "README.md"
    if not path.is_file():
        raise BuildError(f"missing README.md: {path}")
    if path.read_bytes() != README.encode("utf-8"):
        raise BuildError("README.md content is not the expected generated content")


def validate_output(root: Path = MOD) -> None:
    files, dirs = scan_tree(root)
    expected_files = expected_output_files()
    expected_dirs = expected_output_dirs()

    missing_files = sorted(expected_files - files)
    extra_files = sorted(files - expected_files)
    missing_dirs = sorted(expected_dirs - dirs)
    extra_dirs = sorted(dirs - expected_dirs)
    if missing_files:
        raise BuildError(f"missing output files: {missing_files[:10]}")
    if extra_files:
        raise BuildError(f"unexpected output files: {extra_files[:10]}")
    if missing_dirs:
        raise BuildError(f"missing output directories: {missing_dirs[:10]}")
    if extra_dirs:
        raise BuildError(f"unexpected output directories: {extra_dirs[:10]}")

    lua_files = sorted(rel for rel in files if rel.lower().endswith(".lua"))
    if lua_files:
        raise BuildError(f"Lua files are not allowed in this MOD: {lua_files[:10]}")
    check_source_name_leaks(files | dirs)
    validate_font_references(root)
    validate_font_bytes(root)
    validate_text_json(root)
    validate_mod_info(root)
    validate_readme(root)


def compute_manifest(root: Path = MOD) -> tuple[str, int, int]:
    files, _dirs = scan_tree(root)
    lines: list[str] = []
    total_bytes = 0
    for rel in sorted(files):
        path = root / rel
        total_bytes += path.stat().st_size
        lines.append(f"{sha256_file(path)}  {rel}\n")
    joined = "".join(lines).encode("utf-8")
    return hashlib.sha256(joined).hexdigest(), len(files), total_bytes


def write_bytes(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        path.write_bytes(data)
    except OSError as exc:
        raise BuildError(f"cannot write {path}: {exc}") from exc


def copy_bytes(source: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        shutil.copyfile(source, target)
    except OSError as exc:
        raise BuildError(f"cannot copy {source} -> {target}: {exc}") from exc


def render(staging: Path) -> None:
    if staging.exists():
        shutil.rmtree(staging)
    staging_42 = staging / "42"
    output_cn = staging_42 / "media" / "fonts" / "CN"
    output_fonts = staging_42 / "media" / "fonts"
    output_translate = staging_42 / "media" / "lua" / "shared" / "Translate" / "CN"

    for source in font_source_files():
        rel = source.relative_to(SOURCES_FONTS)
        if rel.as_posix() == "fonts.txt":
            patched = patch_fonts_txt(read_text(source))
            write_bytes(output_cn / rel, patched.encode("utf-8"))
        else:
            copy_bytes(source, output_cn / rel)

    for name in BASE_FONT_FILES:
        copy_bytes(BASE_FONT_DIR / name, output_fonts / name)

    for name in TEXT_FILES:
        source = SERVERCN_CN / name
        if not source.is_file():
            raise BuildError(f"missing ServerCN input JSON: {source}")
        copy_bytes(source, output_translate / name)

    write_bytes(staging_42 / "mod.info", MOD_INFO.encode("utf-8"))
    write_bytes(staging / "README.md", README.encode("utf-8"))


def recover_stale_output() -> None:
    """Undo a previously interrupted publish before starting a new build."""
    if not OUT_42.exists() and OLD_42.exists():
        os.replace(OLD_42, OUT_42)
    if not OUT_README.exists() and OLD_README.exists():
        os.replace(OLD_README, OUT_README)
    for path in (STAGING, OLD_42, OLD_README):
        if path.is_dir() and not path.is_symlink():
            shutil.rmtree(path)
        elif path.exists() or path.is_symlink():
            path.unlink()


def publish(staging: Path) -> None:
    """Move the validated staging tree into place, keeping the old tree until done."""
    moved_old_42 = False
    moved_old_readme = False
    try:
        if OUT_42.exists():
            os.replace(OUT_42, OLD_42)
            moved_old_42 = True
        if OUT_README.exists():
            os.replace(OUT_README, OLD_README)
            moved_old_readme = True
        os.replace(staging / "42", OUT_42)
        os.replace(staging / "README.md", OUT_README)
    except OSError as exc:
        # Best-effort rollback; a failed build must not leave a half-new tree.
        if OUT_42.exists() and moved_old_42 and OLD_42.exists():
            shutil.rmtree(OUT_42)
            os.replace(OLD_42, OUT_42)
        if OUT_README.exists() and moved_old_readme and OLD_README.exists():
            OUT_README.unlink()
            os.replace(OLD_README, OUT_README)
        raise BuildError(f"cannot publish output: {exc}") from exc
    if OLD_42.exists():
        shutil.rmtree(OLD_42)
    if OLD_README.exists():
        OLD_README.unlink()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the static ServerCN_MenuFont mod.")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="render and validate in a temporary staging tree, then discard it",
    )
    args = parser.parse_args(argv)

    try:
        MOD.mkdir(parents=True, exist_ok=True)
        recover_stale_output()
        render(STAGING)
        validate_output(STAGING)
        manifest_hash, file_count, total_bytes = compute_manifest(STAGING)
        print(f"source font files: {EXPECTED_FONT_FILE_COUNT}")
        print(f"text files: {len(TEXT_FILES)}")
        print(f"output files: {file_count}")
        print(f"output bytes: {total_bytes}")
        print(f"manifest sha256: {manifest_hash}")
        if args.dry_run:
            print(f"dry-run: not published ({MOD})")
        else:
            publish(STAGING)
            print(f"output written: {MOD}")
        return 0
    except BuildError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"ERROR: filesystem operation failed: {exc}", file=sys.stderr)
        return 1
    finally:
        # publish() moves both children away on success; dry-run/failure leaves
        # only this private staging directory to clean up.
        if STAGING.exists():
            shutil.rmtree(STAGING, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
