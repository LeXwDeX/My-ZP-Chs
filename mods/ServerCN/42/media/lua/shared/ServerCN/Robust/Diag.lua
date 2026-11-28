-- ServerCN public robustness layer: one-shot diagnostics and snapshot reporting.
-- Diagnostics run only when the caller invokes them.

local R = require "ServerCN/Robust/Core"
require "ServerCN/Robust/Log"

local state = R.state
if type(state.diag) ~= "table" then state.diag = {} end
local diag = state.diag
if type(R.diag) ~= "table" then R.diag = {} end
if type(diag.ran) ~= "table" then diag.ran = {} end
if type(diag.entries) ~= "table" then diag.entries = {} end
if type(diag.count) ~= "number" then diag.count = 0 end
if type(diag.failures) ~= "number" then diag.failures = 0 end

local function ascii(value)
    local ok, text = pcall(tostring, value)
    if not ok then text = "<tostring failed>" end
    text = string.gsub(text, "[\r\n\t]", " ")
    text = string.gsub(text, "[^\32-\126]", "?")
    return text
end

local function safeText(value)
    local ok, text = pcall(tostring, value)
    if ok then return text end
    return "?"
end

local function fail(key, reason)
    diag.count = diag.count + 1
    diag.failures = diag.failures + 1
    diag.entries[key] = { ok = false, error = ascii(reason) }
    R.errorOnce("diag:" .. safeText(key), reason)
    return false
end

-- Run fn at most once per key. A failure is recorded and logged once.
function R.diag.once(key, fn)
    if key == nil then key = "<nil>" end
    if diag.ran[key] == true then return false end
    diag.ran[key] = true

    if type(fn) ~= "function" then
        return fail(key, "target is not a function")
    end

    local ok, result = pcall(fn)
    if not ok then
        return fail(key, result)
    end

    diag.count = diag.count + 1
    diag.entries[key] = { ok = true }
    return true
end

-- Return a detached copy of the diagnostic counters and entries.
function R.diag.snapshot()
    local entries = {}
    for key, entry in pairs(diag.entries) do
        entries[key] = { ok = entry.ok == true, error = entry.error }
    end
    return {
        count = diag.count,
        failures = diag.failures,
        entries = entries,
    }
end

return R
