-- ServerCN public robustness layer: protected calls and feature detection.
-- Every function here returns normally instead of throwing.

local R = require "ServerCN/Robust/Core"
require "ServerCN/Robust/Log"

local function pack(...)
    return { n = select("#", ...), ... }
end

local function safeText(value)
    local ok, text = pcall(tostring, value)
    if ok then return text end
    return "?"
end

local function logKey(kind, label)
    return kind .. ":" .. safeText(label)
end

-- Call fn(...) under pcall. Returns true plus all results, or false plus the error.
-- The first failure for a label is recorded exactly once.
function R.safe(label, fn, ...)
    if type(fn) ~= "function" then
        local message = "target is not a function"
        R.errorOnce(logKey("safe", label), message)
        return false, message
    end
    local results = pack(pcall(fn, ...))
    if results[1] then
        return true, unpack(results, 2, results.n)
    end
    local err = results[2]
    R.errorOnce(logKey("safe", label), err)
    return false, err
end

-- require(path) protected by pcall. Returns module on success or nil plus error.
function R.safeRequire(label, path)
    if type(path) ~= "string" or path == "" then
        local message = "require path is not a string"
        R.errorOnce(logKey("require", label or path), message)
        return nil, message
    end
    local ok, module = pcall(require, path)
    if ok then
        return module
    end
    R.errorOnce(logKey("require", label or path), module)
    return nil, module
end

local function probe(owner, name, expected)
    if owner == nil or name == nil then return false end
    local ok, value = pcall(function() return owner[name] end)
    if not ok then
        R.errorOnce(logKey("probe", name), value)
        return false
    end
    return type(value) == expected
end

-- Feature detection helpers. Missing or unreadable members return false.
function R.hasFunction(owner, name)
    return probe(owner, name, "function")
end

function R.hasTable(owner, name)
    return probe(owner, name, "table")
end

return R
