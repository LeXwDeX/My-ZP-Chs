# ServerCN 简体中文合并 — implementation brief

## Goal

Build ONE text-only Project Zomboid Build 42 localization mod named `ServerCN` by merging the
existing Chinese localization sources in this workspace. Personal use. No live-server changes.

## Working directory

`/home/suntao/projects/ZombieProject/cn-merge`

## Inputs

Only read from `sources/`. Do not modify `sources/`.

- `sources/CatLangFor42/Translate/CN/*.json` — base game
- `sources/B42Trans_CN/Translate/CN/*.json` — base game, malformed JSON in some files
- `sources/CatModLangFor42/Translate/CN/*.json` — mod translations
- `sources/CodexPatches/**/Translate/CN/*.json` — targeted patches
- `sources/UnifiedCarts-CN/**/Translate/CN/*.json` — targeted patch

## Output

Create:

```text
ServerCN/
  README.md
  42/
    mod.info
    media/
      lua/
        shared/
          Translate/
            CN/
              .json files
```

`42/mod.info`:

```ini
name=ServerCN 简体中文合并
id=ServerCN
description=Merged Simplified Chinese translations for the server mod set. Personal use.
modversion=1.0.0
```

Text-only. Do NOT copy fonts, textures, maps, or Lua code.

## Merge rules

Merge by output JSON filename. For duplicate keys in the same filename, use this precedence
(lowest to highest):

1. `CatLangFor42`
2. `B42Trans_CN` — **fill missing keys only**, never overwrite a key already present
3. `CatModLangFor42`
4. `CodexPatches`
5. `UnifiedCarts-CN`

Rationale: `B42Trans_CN` has malformed JSON and spaced Chinese glyphs; it is useful only as a
fallback. Later specific patches should win.

B42Trans JSON may contain trailing commas. Parse leniently by removing trailing commas before
`}`/`]` and, if needed, fall back to a quoted key/value regex. Never accept invalid JSON in the
output.

## Simplified Chinese normalization

Use the existing venv:

`/home/suntao/.venvs/cn-merge/bin/python`

It has `zhconv` installed. For every **translation value** (never keys):

1. Convert to Simplified Chinese: `zhconv.convert(value, "zh-cn")`.
2. Remove whitespace inserted between two CJK characters:
   regex `(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])` → empty string.
3. Do not alter placeholders, BBCode/XML-like tags, `%1`, `\n`, or ASCII punctuation.

Do not merge `.txt` files unless present; all current sources are JSON.

## Performance constraints

- Static JSON only. No Lua, no per-frame code, no runtime translation layer.
- Build once offline; the game should only read the generated files.
- Deduplicate keys. Keep one JSON object per filename.
- Sort keys for deterministic output.
- Write UTF-8, no BOM, 2-space indent.
- Avoid loading all source files into memory more than once; build a per-filename dict then write once.
- Do not create one giant JSON; keep the original filename categories.

## Verification (must run and report)

1. All output `.json` files parse with Python `json.load`.
2. Report: source file counts, output file count, total key count, total output size.
3. Confirm no output file has duplicate/overwritten source keys unresolved.
4. Spot-check at least 5 known keys from different categories (ItemName, UI, IG_UI, Recipes,
   Sandbox) and print their Chinese values.
5. Confirm no `CatLangFor42`/`CatModLangFor42`/`B42Trans` filenames leak as directories.
6. Confirm the output contains no obvious traditional-only forms in a small sample; `zhconv`
   should handle it.
7. Create `ServerCN/README.md` documenting sources, precedence, that it is text-only, and that
   fonts/base assets are not included.

Do not restart or modify the live Project Zomboid server. Do not add the mod to `MyZombie.ini`.

When done, leave a concise report with exact paths and counts.
