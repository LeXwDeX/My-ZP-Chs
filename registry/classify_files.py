#!/usr/bin/env python3
"""Classify the 209 merged translation files into stable game domains."""
from __future__ import annotations

import csv
import json
import os
import re
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "mods", "ServerCN", "42", "media", "lua", "shared", "Translate", "CN")
REPORTS = os.path.join(ROOT, "reports")
os.makedirs(REPORTS, exist_ok=True)

SYSTEM = {"language.json", "Mod.json", "Credits.json", "Credits_Translator.json",
          "SurvivorNames.json", "DeadMansDossier.json", "WolfBondHygieneAttraction.json"}
MEDIA = {"DynamicRadio.json", "RadioData.json", "Recorded_Media.json",
         "Print_Media.json", "Print_Text.json", "GameSound.json"}
SHELL = {"UI.json", "UI_EN.json", "UI_CMRB.json", "PZTrainer_UI.json"}
HUD = {"IG_UI.json", "IG_UI_EN.json", "IGUI.json", "UH1BHuey_IG_UI.json",
       "Moodles.json", "ForgedByCombat.json"}
TOOLTIP = {"Tooltip.json", "Tooltip_EN.json", "SurvivalGuide.json", "Compendium.json",
           "GarageWorksSafeRemoval.json"}
SANDBOX_PREFIX = ("Sandbox",)
ITEM_PREFIX = ("ItemName", "Moveables", "Fluids", "Items", "AnimalName",
               "CisternsName", "PZKMZ_ItemName")
CRAFT_PREFIX = ("Recipes", "RecipeGroups", "EvolvedRecipeName", "MultiStageBuild",
                "Farming", "PZKMZ_Recipes")
ENTITY = {"Entity.json", "Attributes.json", "BodyParts.json", "MakeUp.json"}
MAP_PREFIX = ("MapLabel", "Stash", "Challenge", "Anywhere", "SZ_", "VaultTec")


def classify(fn: str, keys: int) -> str:
    if fn in SYSTEM:
        return "system_meta"
    if fn in MEDIA:
        return "ui_media"
    if fn in SHELL:
        return "ui_shell"
    if fn in HUD or fn.startswith("IG_UI") or fn.startswith("Moodles"):
        return "ui_hud"
    if fn.startswith("ContextMenu") or fn == "TransferMessages.json":
        return "ui_actions"
    if fn in TOOLTIP or fn.startswith("Tooltip"):
        return "ui_tooltip"
    if fn.startswith(SANDBOX_PREFIX):
        return "ui_sandbox"
    if fn.startswith(ITEM_PREFIX) and not fn.startswith("PZKMZ_Tooltip"):
        return "content_items"
    if fn.startswith(CRAFT_PREFIX):
        return "content_craft"
    if fn in ENTITY:
        return "content_entities"
    if fn.startswith(MAP_PREFIX) or fn.endswith(", KY.json") or " - SPO" in fn:
        return "world_map"
    # Most map-only translation files contain only a name/description pair.
    if keys <= 2 and not fn.startswith("UI") and not fn.startswith("Sandbox"):
        return "world_map"
    return "uncategorized"


def main() -> int:
    rows = []
    for fn in sorted(os.listdir(OUT)):
        if not fn.endswith(".json"):
            continue
        path = os.path.join(OUT, fn)
        try:
            data = json.load(open(path, encoding="utf-8"))
        except Exception:
            data = {}
        keys = len(data) if isinstance(data, dict) else 0
        rows.append((classify(fn, keys), fn, keys, os.path.getsize(path)))
    rows.sort(key=lambda x: (x[0], -x[2], x[1]))
    with open(os.path.join(REPORTS, "file_taxonomy.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["domain_id", "file", "keys", "bytes"])
        w.writerows(rows)
    by = defaultdict(lambda: [0, 0, 0])
    for domain, _fn, keys, size in rows:
        by[domain][0] += 1
        by[domain][1] += keys
        by[domain][2] += size
    with open(os.path.join(REPORTS, "domain_summary.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["domain_id", "files", "keys", "bytes"])
        for d, (f, k, b) in sorted(by.items()):
            w.writerow([d, f, k, b])
    print(f"files={len(rows)} keys={sum(x[2] for x in rows)} bytes={sum(x[3] for x in rows)}")
    for d, (f, k, b) in sorted(by.items()):
        print(f"{d}: files={f} keys={k} bytes={b}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
