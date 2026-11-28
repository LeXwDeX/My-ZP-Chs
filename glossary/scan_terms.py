#!/usr/bin/env python3
"""Read-only term/variant and source-conflict report for ServerCN."""
from __future__ import annotations

import csv
import fnmatch
import json
import os
import re
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "mods", "ServerCN", "42", "media", "lua", "shared", "Translate", "CN")
SOURCES = os.path.join(ROOT, "sources")
REPORTS = os.path.join(ROOT, "reports")
os.makedirs(REPORTS, exist_ok=True)

CONCEPTS = [
    # id, preferred, variant, scope, action
    ("zombie", "僵尸", "丧尸", "global", "replace"),
    ("unhappy", "忧郁", "抑郁", "Moodles_Unhappy*|Unhappiness*", "replace"),
    ("depression", "抑郁", "忧郁", "Depression*|PillsAntiDep*|Antidepressant*", "replace"),
    ("trait", "特质", "特性", "global", "replace"),
]

CJK = re.compile(r"[\u3400-\u9fff]")


def scope_match(key: str, scope: str) -> bool:
    if scope == "global":
        return True
    return any(fnmatch.fnmatchcase(key, p.strip()) for p in scope.split("|") if p.strip())


def iter_json(base: str):
    for dirpath, _dirs, files in os.walk(base):
        if "/Translate/CN" not in dirpath.replace(os.sep, "/"):
            continue
        for fn in sorted(files):
            if fn.endswith(".json"):
                yield fn, os.path.join(dirpath, fn)


def load_json(path: str):
    text = open(path, "r", encoding="utf-8-sig").read()
    try:
        data = json.loads(text)
    except Exception:
        data = json.loads(re.sub(r",\s*([}\]])", r"\1", text))
    return data if isinstance(data, dict) else {}


def main() -> int:
    # 1. Variant scan over the merged output.
    rows = []
    totals = Counter()
    for fn, path in iter_json(OUT):
        data = load_json(path)
        for key, value in data.items():
            if not isinstance(value, str):
                continue
            for cid, preferred, variant, scope, action in CONCEPTS:
                if not scope_match(key, scope):
                    continue
                n = value.count(variant)
                if n:
                    rows.append((fn, key, cid, variant, n, value[:200]))
                    totals[(cid, variant)] += n
    with open(os.path.join(REPORTS, "term_scan.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["file", "key", "concept_id", "variant", "count", "value_sample"])
        w.writerows(rows)

    # 2. Source conflict scan: same output filename + key, different Chinese values.
    by_key = defaultdict(dict)
    layer_for_path = {}
    for layer in sorted(os.listdir(SOURCES)):
        base = os.path.join(SOURCES, layer)
        if not os.path.isdir(base) or layer == "fonts":
            continue
        for fn, path in iter_json(base):
            try:
                data = load_json(path)
            except Exception:
                continue
            for key, value in data.items():
                if isinstance(value, str):
                    by_key[(fn, key)][layer] = value
    conflicts = []
    for (fn, key), values in by_key.items():
        unique = set(values.values())
        if len(unique) > 1:
            conflicts.append((fn, key, len(values), len(unique), " | ".join(f"{k}={v[:120]}" for k, v in sorted(values.items()))))
    conflicts.sort(key=lambda x: (x[3], x[2]), reverse=True)
    with open(os.path.join(REPORTS, "key_conflicts.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["file", "key", "source_layers", "distinct_values", "values"])
        w.writerows(conflicts[:2000])

    print("Variant scan:")
    for (cid, variant), n in sorted(totals.items()):
        print(f"  {cid}: {variant} = {n}")
    print(f"  rows: {len(rows)} -> reports/term_scan.csv")
    print("Source conflicts:")
    print(f"  keys with differing values: {len(conflicts)}")
    print(f"  sample rows written: {min(len(conflicts), 2000)} -> reports/key_conflicts.csv")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
