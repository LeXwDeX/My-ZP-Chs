# ServerCN Robustness Layer

The robustness layer is the public runtime foundation shared by ServerCN and any
future ServerCN-owned Lua code. It is independent of translation data and of
third-party MODs: it relies only on feature-detected Project Zomboid base APIs.

Location:

```text
mods/ServerCN/42/media/lua/shared/ServerCN/Robust/
  Core.lua
  Log.lua
  Safe.lua
  Hooks.lua
  Cache.lua
  Throttle.lua
  Text.lua
  Diag.lua
  init.lua
```

Namespace: `ServerCN.Robust` (usually `local R = require "ServerCN/Robust/init"`).
Modules can also be required individually.

## Absorbed patterns

Only general resilience patterns were absorbed. No source code, globals, or
business logic was copied.

| Source | Absorbed pattern | Our module |
|---|---|---|
| `Codex_XFDynamicRecordGuard` | Feature detection, install-once guard, safe fallback, one-time migration | `Safe.lua`, `Core.lua`, `Hooks.lua` |
| `PinyinSafeCompat` | Protected `require`, one-shot warnings, weak/bounded caches, idempotent wrappers, no repeated parsing on hot paths | `Safe.lua`, `Log.lua`, `Cache.lua`, `Hooks.lua` |
| `InventoryTransferPerformance` | Loaded/idempotence guard, fail-open behavior, merged refresh path, statistics counters | `Core.lua`, `Safe.lua`, `Diag.lua`, `Throttle.lua` |
| `CatLangVersion_Flx` | Dynamic metadata reads, protected external calls, ASCII-only diagnostics | `Safe.lua`, `Log.lua` |
| `MapStreets_Flx` / `ISUsersList_Flx` | Save originals, wrap with `pcall`, disable on missing API instead of crashing, log once | `Hooks.lua`, `Safe.lua`, `Log.lua` |
| `SuQingRecipeInputGuard` | One-time startup validation, explicit failure reporting, no source-data mutation | `Diag.lua`, `Safe.lua` |

## Public API

### Core

| API | Result |
|---|---|
| `R.version` | Layer version string |
| `R.config` | Runtime configuration table (`debug`, cache/throttle limits) |
| `R.state` | Shared installation/log/diagnostic state |
| `R.isInstalled(key)` | `true` when a key was already claimed |
| `R.markInstalled(key)` | Claims a key once; `true` only on the first claim |

### Log

| API | Result |
|---|---|
| `R.warnOnce(key, msg)` | Emits one ASCII warning per key; `true` only when emitted |
| `R.errorOnce(key, msg)` | Emits one ASCII error per key; `true` only when emitted |
| `R.debug(msg)` | Emits only when `R.config.debug` is true |
| `R.logCount()` | Number of lines actually written |

Log lines are ASCII-only. Non-ASCII bytes are replaced with `?`; embedded
newlines/tabs are collapsed to spaces.

### Safe

| API | Result |
|---|---|
| `R.safe(label, fn, ...)` | `true, ...results` or `false, err`; never throws |
| `R.safeRequire(label, path)` | Loaded module, or `nil, err`; never throws |
| `R.hasFunction(owner, name)` | Feature-detection boolean |
| `R.hasTable(owner, name)` | Feature-detection boolean |

The first failure for a label is recorded through `errorOnce`.

### Hooks

| API | Result |
|---|---|
| `R.hookOnce(event, key, fn)` | `true` when installed; duplicate/failed installs return `false` |
| `R.wrapOnce(owner, name, key, factory)` | `true` when installed; factory receives the original function |

Hooks are idempotent by key. Callback/wrapper errors are isolated and logged
once. Successful return values pass through unchanged. A failed install releases
the key so a later retry is possible.

### Cache

| API | Result |
|---|---|
| `R.memo(owner, key, producer)` | Cached value, or producer result; `nil` results are cached too |
| `R.invalidate(owner, key)` | `true` when an entry was removed |
| `R.clear(owner)` | Number of entries removed; `clear(nil)` clears all caches |

Table owners are held through a weak-key table. Every owner store has a hard
entry limit (`R.config.maxCacheEntries`) and evicts oldest entries first.
Invalidation leaves lazy queue tombstones that are compacted, so repeated
invalidate/reinsert cycles stay bounded. A failing producer is logged once and
is not cached.

### Throttle

| API | Result |
|---|---|
| `R.throttle(key, ms, fn, ...)` | `true` when `fn` ran, `false` when suppressed |

Uses `getTimestampMs()` when available. If it is absent or returns a non-number,
the layer uses a monotonic fallback (`os.clock`, then `os.time`). No tick
callback is registered; callers invoke `throttle` explicitly.

### Text

| API | Result |
|---|---|
| `R.text.tokens(value)` | `allowed, invalid` token lists, in source order |
| `R.text.safeFormat(fmt, ...)` | Formatted string, or the original format on failure |

Allowed PZ placeholder tokens are `%1` through `%9` and `%%`. A digit run
after `%` is valid only when it is exactly one digit in `1`..`9`: `%0`, `%10`,
`%11`, `%99`, and `%123` are invalid and are reported as the whole `%...`
token. A trailing `%` and non-digit tokens such as `%s`/`%d` are also invalid.
`safeFormat` uses `pcall(string.format, ...)` and never throws; non-string
formats return an empty string.

### Diag

| API | Result |
|---|---|
| `R.diag.once(key, fn)` | Runs `fn` at most once per key; `true` on success |
| `R.diag.snapshot()` | Detached `{ count, failures, entries }` copy |

A failing diagnostic is recorded once, logged once, and does not throw.

### init

`init.lua` loads and assembles the modules. It performs no scanning, no
diagnostic work, no event registration, and emits no output.

## Performance invariants

1. Loading builds tables and functions only. No data scan, no event hook, no
   output at module load.
2. No implicit per-frame registration. Throttling is explicit and caller-driven.
3. Hot paths use table lookups and cheap feature checks. No repeated `require`,
   no full-table scans.
4. Cache growth is bounded and table-owner caches are weak-keyed.
5. Repeated failures emit at most one log line per key.
6. Hook/wrapper installation is idempotent by key; failed installs do not
   consume the key.
7. All external calls that may fail are protected. Failures are reported once,
   never silently swallowed, and never propagate into the game loop.
8. Wrappers preserve successful return values.
9. Only `ServerCN` and `ServerCN.Robust` are created as globals.
10. Lua 5.1 / Kahlua syntax only: no `goto`, no `//`, no bitwise operators, no
    Lua 5.2+ features.

## Verification

```bash
cd /home/suntao/projects/ServerCN

# Syntax check every new Lua file
for f in mods/ServerCN/42/media/lua/shared/ServerCN/Robust/*.lua; do
  /usr/bin/luac -p "$f" || exit 1
done
/usr/bin/luac -p tests/robustness_spec.lua

# Unit spec (Lua 5.1, no external libraries)
/usr/bin/lua5.1 tests/robustness_spec.lua

# Project static verifier (also accepts the Robust Lua subtree)
/home/suntao/.venvs/cn-merge/bin/python build/verify_servercn.py

# Static boundary checks
rg -n "OnTick" mods/ServerCN/42/media/lua/shared/ServerCN/Robust
rg -n "print\\s*\\(" mods/ServerCN/42/media/lua/shared/ServerCN/Robust
rg -n "CatLang|B42Trans|CatModLang|Codex|UnifiedCart" \
  mods/ServerCN/42/media/lua/shared/ServerCN/Robust
```

The second and third `rg` commands should return no matches. The first should
return no matches: the layer never registers a tick callback. The spec prints a
`PASS`/`FAIL` summary and exits nonzero on failure.
