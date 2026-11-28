#!/usr/bin/env python3
"""Verify the generated ServerCN_MenuFont output.

Read-only with respect to the final output. It reuses the build module's
validators so build and verification cannot disagree about layout, font
references, byte identity, or metadata. By default it also renders two dry-run
builds and compares their deterministic manifest with the current output.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

# Importing the build module must not leave __pycache__ in build/.
sys.dont_write_bytecode = True
BUILD_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BUILD_DIR))
import build_menu_font as bmf  # noqa: E402

MANIFEST_RE = re.compile(r"^manifest sha256: ([0-9a-f]{64})$", re.MULTILINE)


def run_dry_build() -> tuple[str, str]:
    command = [sys.executable, str(Path(bmf.__file__)), "--dry-run"]
    result = subprocess.run(
        command,
        cwd=str(bmf.ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode != 0:
        raise RuntimeError(
            "dry-run build failed:\n"
            f"  command: {' '.join(command)}\n"
            f"  stdout: {result.stdout.strip()}\n"
            f"  stderr: {result.stderr.strip()}"
        )
    match = MANIFEST_RE.search(result.stdout)
    if not match:
        raise RuntimeError(
            "dry-run build did not print a manifest hash:\n" + result.stdout.strip()
        )
    return match.group(1), result.stdout


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify the ServerCN_MenuFont mod.")
    parser.add_argument(
        "--no-determinism",
        action="store_true",
        help="skip the two dry-run builds used for the determinism check",
    )
    args = parser.parse_args(argv)

    failures: list[str] = []

    def fail(message: str) -> None:
        failures.append(message)
        print(f"FAIL: {message}")

    print(f"Checking MOD: {bmf.MOD}")
    try:
        bmf.validate_output(bmf.MOD)
    except bmf.BuildError as exc:
        fail(str(exc))
    except Exception as exc:  # defensive: never hide an unexpected verifier failure
        fail(f"unexpected validation error: {exc}")

    try:
        manifest_hash, file_count, total_bytes = bmf.compute_manifest(bmf.MOD)
    except Exception as exc:
        fail(f"cannot compute output manifest: {exc}")
        manifest_hash, file_count, total_bytes = "", 0, 0

    files, dirs = bmf.scan_tree(bmf.MOD) if bmf.MOD.is_dir() else (set(), set())
    json_files = sorted(rel for rel in files if rel.endswith(".json"))
    font_cn_files = sorted(
        rel for rel in files if rel.startswith("42/media/fonts/CN/")
    )
    base_font_files = sorted(
        rel
        for rel in files
        if rel in {
            "42/media/fonts/zomboidCode.fnt",
            "42/media/fonts/zomboidCode_0.png",
        }
    )
    lua_files = sorted(rel for rel in files if rel.lower().endswith(".lua"))

    print("\nCounts:")
    print(f"  output files: {file_count}")
    print(f"  output directories: {len(dirs)}")
    print(f"  output bytes: {total_bytes} ({total_bytes / 1024 / 1024:.2f} MiB)")
    print(f"  source font files in CN/: {len(font_cn_files)} (expected 310)")
    print(f"  bundled base font files: {len(base_font_files)} (expected 2)")
    print(f"  translation JSON files: {len(json_files)} (expected 7)")
    print(f"  Lua files: {len(lua_files)} (expected 0)")
    print(f"  current manifest sha256: {manifest_hash}")

    if len(font_cn_files) != 310:
        fail(f"CN font file count is {len(font_cn_files)}, expected 310")
    if len(base_font_files) != 2:
        fail(f"bundled base font file count is {len(base_font_files)}, expected 2")
    if len(json_files) != 7:
        fail(f"translation JSON file count is {len(json_files)}, expected 7")
    if lua_files:
        fail(f"Lua files are present: {lua_files[:10]}")

    # Show the exact seven expected JSON files and their byte sizes.
    try:
        expected_json = {
            f"42/media/lua/shared/Translate/CN/{name}" for name in bmf.TEXT_FILES
        }
        unexpected_json = sorted(set(json_files) - expected_json)
        missing_json = sorted(expected_json - set(json_files))
        if missing_json:
            fail(f"missing expected JSON files: {missing_json}")
        if unexpected_json:
            fail(f"unexpected JSON files: {unexpected_json}")
        print("\nTranslation JSON:")
        for rel in sorted(expected_json & set(json_files)):
            size = (bmf.MOD / rel).stat().st_size
            identical = (bmf.MOD / rel).read_bytes() == (
                bmf.SERVERCN_CN / Path(rel).name
            ).read_bytes()
            print(f"  {Path(rel).name}: {size} bytes, byte-identical={identical}")
            if not identical:
                fail(f"JSON differs from ServerCN output: {Path(rel).name}")
    except Exception as exc:
        fail(f"JSON summary failed: {exc}")

    # Font reference summary, so the exact patched mapping is visible.
    try:
        fonts_txt = bmf.MOD / "42" / "media" / "fonts" / "CN" / "fonts.txt"
        blocks = bmf.font_blocks(bmf.read_text(fonts_txt))
        refs = {
            str(block["name"]): dict(block["refs"])  # type: ignore[arg-type]
            for block in blocks
        }
        print("\nFont mapping spot checks:")
        for name in ("MainMenu1", "MainMenu2", "Code"):
            print(f"  {name}: {refs.get(name)}")
        if refs.get("MainMenu1", {}).get("fnt") != bmf.NEW_MAIN_FONT:
            fail("MainMenu1 does not use the patched main-menu font")
        if refs.get("MainMenu2", {}).get("fnt") != bmf.NEW_MAIN_FONT:
            fail("MainMenu2 does not use the patched main-menu font")
        if "img" in refs.get("MainMenu1", {}) or "img" in refs.get("MainMenu2", {}):
            fail("MainMenu1/MainMenu2 still contain img references")
        if refs.get("Code") != {
            "fnt": "zomboidCode.fnt",
            "img": "zomboidCode_0.png",
        }:
            fail(f"Code font mapping is not the bundled code pair: {refs.get('Code')}")
        if any("mainfont" in str(value).lower() for ref in refs.values() for value in ref.values()):
            fail("a mainfont reference remains in fonts.txt")
    except Exception as exc:
        fail(f"font mapping summary failed: {exc}")

    # Determinism: two independent dry-run renders must equal each other and
    # the current published output.
    if not args.no_determinism:
        try:
            print("\nDeterminism (two dry-run builds):")
            hashes: list[str] = []
            for index in (1, 2):
                digest, _stdout = run_dry_build()
                hashes.append(digest)
                print(f"  dry-run {index} manifest sha256: {digest}")
            print(f"  current output manifest sha256: {manifest_hash}")
            if len(set(hashes)) != 1:
                fail(f"two builds produced different manifests: {hashes}")
            elif hashes[0] != manifest_hash:
                fail(
                    "published output manifest differs from a fresh build: "
                    f"{manifest_hash} != {hashes[0]}"
                )
            else:
                print("  determinism: PASS")
        except Exception as exc:
            fail(f"determinism check failed: {exc}")

    print("\nRESULT:", "PASS" if not failures else f"FAIL ({len(failures)} issues)")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
