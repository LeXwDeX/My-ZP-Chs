#!/usr/bin/env python3
"""Read-only placeholder audit for ServerCN translation values.

PZ translations use %1..%9 and %% for literal percent. Java-style %d/%s/%f
tokens in a translation value are suspicious: they often mean an old or
mismatched translation and can cause repeated console errors / LongTick.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "mods", "ServerCN", "42", "media", "lua", "shared", "Translate", "CN")
REPORT = os.path.join(ROOT, "reports", "placeholder_audit.csv")

# %1..%9 and %% are allowed. Anything else after % is reported.
TOKEN = re.compile(r"(?<!%)%(?!%)([0-9]+|[A-Za-z])")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--strict", action="store_true", help="return non-zero if suspicious tokens exist")
    args = parser.parse_args()

    rows = []
    tokens = Counter()
    for name in sorted(os.listdir(OUT)):
        if not name.endswith(".json"):
            continue
        path = os.path.join(OUT, name)
        try:
            data = json.load(open(path, encoding="utf-8"))
        except Exception as exc:
            print(f"JSON ERROR {name}: {exc}", file=sys.stderr)
            continue
        for key, value in data.items():
            if not isinstance(value, str):
                continue
            found = []
            for m in TOKEN.finditer(value):
                token = m.group(0)
                num = m.group(1)
                if num and num.isdigit() and 1 <= int(num) <= 9:
                    continue
                found.append(token)
                tokens[token] += 1
            if found:
                rows.append((name, key, " ".join(sorted(set(found))), len(found), value[:240]))

    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["file", "key", "bad_tokens", "count", "value_sample"])
        w.writerows(rows)

    print(f"files scanned: {len([x for x in os.listdir(OUT) if x.endswith('.json')])}")
    print(f"rows with suspicious tokens: {len(rows)}")
    for token, count in tokens.most_common():
        print(f"  {token}: {count}")
    print(f"report: {REPORT}")
    if args.strict and rows:
        print("STRICT: FAIL", file=sys.stderr)
        return 1
    print("STRICT: PASS" if not rows else "REPORT: issues found")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
