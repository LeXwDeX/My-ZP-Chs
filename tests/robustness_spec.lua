-- ServerCN robustness layer unit spec. Lua 5.1, no external libraries.
-- Run from the project root: /usr/bin/lua5.1 tests/robustness_spec.lua

local script = (arg and arg[0]) or "tests/robustness_spec.lua"
local testDir = string.match(script, "^(.*)[/\\][^/\\]+$") or "."
local root = testDir .. "/.."
package.path = root .. "/mods/ServerCN/42/media/lua/shared/?.lua;"
    .. root .. "/mods/ServerCN/42/media/lua/client/?.lua;"
    .. root .. "/mods/ServerCN/42/media/lua/server/?.lua;"
    .. package.path

local realPrint = print
local captured = {}
print = function(...)
    local parts = {}
    for index = 1, select("#", ...) do
        parts[#parts + 1] = tostring(select(index, ...))
    end
    captured[#captured + 1] = table.concat(parts, "\t")
end

local NOW = 1000
_G.getTimestampMs = function() return NOW end
_G.Events = {
    OnTest = {
        Add = function(self, fn) self.fn = fn end,
    },
}

local R = require "ServerCN/Robust/init"

local failures = 0
local checks = 0

local function check(condition, message)
    checks = checks + 1
    if not condition then
        failures = failures + 1
        realPrint("FAIL: " .. message)
    end
end

local function equal(actual, expected, message)
    check(actual == expected, message .. " (got " .. tostring(actual)
        .. ", want " .. tostring(expected) .. ")")
end

local function contains(list, value)
    for index = 1, #list do
        if list[index] == value then return true end
    end
    return false
end

-- safe: failures are returned, not thrown; successes preserve return values.
local ok, err = R.safe("safe.fail", function() error("boom") end)
check(ok == false, "safe() must return false on failure")
check(type(err) == "string" and string.find(err, "boom", 1, true) ~= nil,
    "safe() must return the error value")
local ok2, a, b = R.safe("safe.ok", function() return 1, 2 end)
check(ok2 == true, "safe() must return true on success")
equal(a, 1, "safe() must preserve first return value")
equal(b, 2, "safe() must preserve second return value")

local probeOwner = { callback = function() end, values = {} }
check(R.hasFunction(probeOwner, "callback") == true, "hasFunction must detect functions")
check(R.hasTable(probeOwner, "values") == true, "hasTable must detect tables")
check(R.hasFunction(probeOwner, "missing") == false, "hasFunction must reject missing members")
local loaded = R.safeRequire("safe.require", "ServerCN/Robust/Core")
check(type(loaded) == "table", "safeRequire must load an existing module")
local missing, requireErr = R.safeRequire("safe.require.fail", "ServerCN/Robust/DoesNotExist")
check(missing == nil, "safeRequire must return nil for a missing module")
check(type(requireErr) == "string", "safeRequire must return the require error")

-- warnOnce: one line per key, even when called repeatedly.
local logsBefore = R.logCount()
local messagesBefore = #captured
check(R.warnOnce("warn.once", "hello once") == true, "warnOnce first call must emit")
check(R.warnOnce("warn.once", "hello once") == false, "warnOnce duplicate must be suppressed")
equal(R.logCount(), logsBefore + 1, "warnOnce must increment log count once")
equal(#captured, messagesBefore + 1, "warnOnce must print exactly once")
check(string.find(captured[#captured], "hello once", 1, true) ~= nil,
    "warnOnce message must reach print")

-- hookOnce: duplicate prevention and return-value passthrough.
local event = { Add = function(self, fn) self.fn = fn end }
check(R.hookOnce(event, "hook.dupe", function() return "hooked" end) == true,
    "hookOnce first install must succeed")
check(R.hookOnce(event, "hook.dupe", function() return "ignored" end) == false,
    "hookOnce duplicate key must be rejected")
equal(event.fn(), "hooked", "hookOnce must preserve callback return value")

local eventByName = _G.Events.OnTest
check(R.hookOnce("OnTest", "hook.by.name", function() return 5 end) == true,
    "hookOnce must resolve an Events member name")
equal(eventByName.fn(), 5, "hookOnce string event must preserve return value")

local errorEvent = { Add = function(self, fn) self.fn = fn end }
check(R.hookOnce(errorEvent, "hook.error", function() error("hook boom") end) == true,
    "hookOnce error callback must install")
local hookLogs = R.logCount()
local hookResult = errorEvent.fn()
check(hookResult == nil, "hookOnce must isolate callback errors")
equal(R.logCount(), hookLogs + 1, "hookOnce must log the first callback error once")

-- wrapOnce: preserves original return values and isolates wrapper errors.
local owner = {
    total = function(a, b) return a + b, "sum" end,
}
local wrapped = R.wrapOnce(owner, "total", "wrap.total", function(original)
    return function(a, b)
        local value, tag = original(a, b)
        return value * 2, tag
    end
end)
check(wrapped == true, "wrapOnce first install must succeed")
local total, tag = owner.total(2, 3)
equal(total, 10, "wrapOnce must preserve transformed return value")
equal(tag, "sum", "wrapOnce must preserve additional return values")
check(R.wrapOnce(owner, "total", "wrap.total", function(original) return original end) == false,
    "wrapOnce duplicate key must be rejected")

local failingOwner = { value = function() return "original" end }
check(R.wrapOnce(failingOwner, "value", "wrap.error", function()
    return function() error("wrapper boom") end
end) == true, "wrapOnce error wrapper must install")
local wrapLogs = R.logCount()
local wrappedResult = failingOwner.value()
check(wrappedResult == nil, "wrapOnce must isolate wrapper errors")
equal(R.logCount(), wrapLogs + 1, "wrapOnce must log the first wrapper error once")

-- memo: caches, invalidates, clears, caches nil, and stays bounded.
local memoOwner = {}
local produced = 0
local function producer()
    produced = produced + 1
    return "v" .. produced
end
equal(R.memo(memoOwner, "key", producer), "v1", "memo must cache the first value")
equal(R.memo(memoOwner, "key", producer), "v1", "memo must return the cached value")
equal(produced, 1, "memo must not call the producer twice")
check(R.invalidate(memoOwner, "key") == true, "invalidate must remove an existing entry")
check(R.invalidate(memoOwner, "key") == false, "invalidate must report a missing entry")
equal(R.memo(memoOwner, "key", producer), "v2", "memo must recompute after invalidation")
equal(produced, 2, "memo must call the producer after invalidation")
equal(R.clear(memoOwner), 1, "clear must report removed entries")
equal(R.memo(memoOwner, "key", producer), "v3", "memo must recompute after clear")

local nilOwner = {}
local nilCalls = 0
local function nilProducer()
    nilCalls = nilCalls + 1
    return nil
end
equal(R.memo(nilOwner, "nil", nilProducer), nil, "memo must support nil results")
equal(R.memo(nilOwner, "nil", nilProducer), nil, "memo must return cached nil")
equal(nilCalls, 1, "memo must cache nil without recomputing")

local oldLimit = R.config.maxCacheEntries
R.config.maxCacheEntries = 2
local boundedOwner = {}
local boundedCalls = 0
local function boundedProducer()
    boundedCalls = boundedCalls + 1
    return boundedCalls
end
R.memo(boundedOwner, "a", boundedProducer)
R.memo(boundedOwner, "b", boundedProducer)
R.memo(boundedOwner, "c", boundedProducer)
R.memo(boundedOwner, "a", boundedProducer)
check(boundedCalls > 3, "memo must evict old entries when over the limit")
R.config.maxCacheEntries = oldLimit

-- throttle: suppresses repeated calls and uses a fallback clock if needed.
local throttled = 0
local function tick()
    throttled = throttled + 1
end
NOW = 1000
check(R.throttle("throttle.key", 1000, tick) == true, "throttle first call must run")
check(R.throttle("throttle.key", 1000, tick) == false, "throttle second call must be suppressed")
NOW = NOW + 999
check(R.throttle("throttle.key", 1000, tick) == false, "throttle must suppress before interval")
NOW = NOW + 1
check(R.throttle("throttle.key", 1000, tick) == true, "throttle must run after interval")
equal(throttled, 2, "throttle must run exactly twice")
check(R.throttle("throttle.error", 0, function() error("throttle boom") end) == true,
    "throttle must isolate callback errors")
_G.getTimestampMs = nil
check(R.throttle("throttle.fallback", 0, tick) == true,
    "throttle must use the fallback clock when getTimestampMs is absent")

-- text: token classification and safe formatting.
local allowed, invalid = R.text.tokens("A %1 B %% C %9 D %d %s %f %0 %10 %123 %")
equal(#allowed, 3, "text.tokens must report three allowed tokens")
check(contains(allowed, "%1"), "text.tokens must allow %1")
check(contains(allowed, "%%"), "text.tokens must allow %%")
check(contains(allowed, "%9"), "text.tokens must allow %9")
check(contains(invalid, "%d"), "text.tokens must reject %d")
check(contains(invalid, "%s"), "text.tokens must reject %s")
check(contains(invalid, "%f"), "text.tokens must reject %f")
check(contains(invalid, "%0"), "text.tokens must reject %0")
check(contains(invalid, "%10"), "text.tokens must reject the full %10 token")
check(contains(invalid, "%123"), "text.tokens must reject the full %123 token")
check(contains(invalid, "%"), "text.tokens must reject a trailing percent")

local allowed10, invalid10 = R.text.tokens("%10")
equal(#allowed10, 0, "text.tokens must not allow %1 inside %10")
check(contains(invalid10, "%10"), "text.tokens must report %10 as one invalid token")
local allowed0, invalid0 = R.text.tokens("%0")
equal(#allowed0, 0, "text.tokens must not allow %0")
check(contains(invalid0, "%0"), "text.tokens must report %0 as invalid")
local allowed123, invalid123 = R.text.tokens("%123")
equal(#allowed123, 0, "text.tokens must not allow any digit inside %123")
check(contains(invalid123, "%123"), "text.tokens must report %123 as one invalid token")
local allowed1, invalid1 = R.text.tokens("%1")
equal(#allowed1, 1, "text.tokens must allow the single token %1")
check(contains(allowed1, "%1"), "text.tokens must classify %1 as allowed")
equal(#invalid1, 0, "text.tokens must not mark %1 invalid")
local allowed9, invalid9 = R.text.tokens("%9")
equal(#allowed9, 1, "text.tokens must allow the single token %9")
check(contains(allowed9, "%9"), "text.tokens must classify %9 as allowed")
equal(#invalid9, 0, "text.tokens must not mark %9 invalid")
local allowedPct, invalidPct = R.text.tokens("%%")
equal(#allowedPct, 1, "text.tokens must allow the single token %%")
check(contains(allowedPct, "%%"), "text.tokens must classify %% as allowed")
equal(#invalidPct, 0, "text.tokens must not mark %% invalid")
equal(R.text.safeFormat("%s %s", "a", "b"), "a b", "text.safeFormat must format valid input")
local formatOk, formatResult = pcall(R.text.safeFormat, "%d", "not-a-number")
check(formatOk == true, "text.safeFormat must not throw on a bad format")
check(type(formatResult) == "string", "text.safeFormat must return a string fallback")
equal(R.text.safeFormat("%1", "x"), "%1", "text.safeFormat must fall back for PZ placeholders")
local typeOk, typeResult = pcall(R.text.safeFormat, nil)
check(typeOk == true, "text.safeFormat must not throw on a non-string")
equal(typeResult, "", "text.safeFormat must return an empty fallback for non-strings")

-- diag: once semantics, failure isolation, and snapshot copies.
local diagCalls = 0
check(R.diag.once("diag.once", function() diagCalls = diagCalls + 1; return true end) == true,
    "diag.once first call must run")
check(R.diag.once("diag.once", function() diagCalls = diagCalls + 1 end) == false,
    "diag.once second call must be suppressed")
equal(diagCalls, 1, "diag.once must run exactly once")
local snapshotBefore = R.diag.snapshot()
local diagLogs = R.logCount()
check(R.diag.once("diag.error", function() error("diag boom") end) == false,
    "diag.once must report a failure")
local snapshotAfter = R.diag.snapshot()
equal(snapshotAfter.count, snapshotBefore.count + 1, "diag.once must count the failure")
check(snapshotAfter.entries["diag.error"] ~= nil
    and snapshotAfter.entries["diag.error"].ok == false,
    "diag.once must record the failure entry")
equal(R.logCount(), diagLogs + 1, "diag.once must log the first failure once")
snapshotAfter.entries["diag.once"].ok = false
local snapshotCopy = R.diag.snapshot()
check(snapshotCopy.entries["diag.once"].ok == true,
    "diag.snapshot must return detached entry copies")

-- summary
print = realPrint
realPrint(string.format("Robustness spec: %d checks, %d failures", checks, failures))
if failures == 0 then
    realPrint("PASS: robustness_spec")
else
    realPrint("FAIL: robustness_spec")
end
os.exit(failures == 0 and 0 or 1)
