-- ServerCN public robustness layer: idempotent event hooks and function wrappers.
-- Installation happens only when the caller asks; nothing is registered at load.

local R = require "ServerCN/Robust/Core"
require "ServerCN/Robust/Log"
require "ServerCN/Robust/Safe"

local function pack(...)
    return { n = select("#", ...), ... }
end

local function safeText(value)
    local ok, text = pcall(tostring, value)
    if ok then return text end
    return "?"
end

local function release(key)
    R.state.installed[key] = nil
end

local function resolveEvent(event)
    if type(event) == "string" then
        local events = rawget(_G, "Events")
        if type(events) ~= "table" then return nil end
        local ok, value = pcall(function() return events[event] end)
        if ok then return value end
        return nil
    end
    return event
end

-- Wrap a callback so its errors never reach the event dispatcher. Successful
-- return values are passed through unchanged.
local function guardCallback(key, fn)
    return function(...)
        local results = pack(pcall(fn, ...))
        if results[1] then
            return unpack(results, 2, results.n)
        end
        R.errorOnce("hook:" .. safeText(key), results[2])
    end
end

-- Register an event callback once per key.
-- event may be an event table with Add() or an Events table member name.
function R.hookOnce(event, key, fn)
    if type(fn) ~= "function" then
        R.errorOnce("hook:" .. safeText(key), "callback is not a function")
        return false
    end
    if key == nil then key = safeText(fn) end
    if not R.markInstalled(key) then return false end

    local target = resolveEvent(event)
    if type(target) ~= "table" or not R.hasFunction(target, "Add") then
        release(key)
        R.errorOnce("hook:" .. safeText(key), "event Add() is unavailable")
        return false
    end

    local ok, err = pcall(target.Add, target, guardCallback(key, fn))
    if not ok then
        release(key)
        R.errorOnce("hook:" .. safeText(key), err)
        return false
    end
    return true
end

-- Replace owner[name] once per key using factory(original).
-- The installed wrapper isolates errors and preserves all successful return values.
function R.wrapOnce(owner, name, key, factory)
    if owner == nil or name == nil then
        R.errorOnce("wrap:" .. safeText(key), "owner or member name is missing")
        return false
    end
    if key == nil then key = safeText(name) end
    if type(factory) ~= "function" then
        R.errorOnce("wrap:" .. safeText(key), "factory is not a function")
        return false
    end
    if not R.markInstalled(key) then return false end

    local readOk, original = pcall(function() return owner[name] end)
    if not readOk then
        release(key)
        R.errorOnce("wrap:" .. safeText(key), original)
        return false
    end
    if type(original) ~= "function" then
        release(key)
        R.errorOnce("wrap:" .. safeText(key), "original member is not a function")
        return false
    end

    local factoryOk, replacement = pcall(factory, original)
    if not factoryOk then
        release(key)
        R.errorOnce("wrap:" .. safeText(key), replacement)
        return false
    end
    if type(replacement) ~= "function" then
        release(key)
        R.errorOnce("wrap:" .. safeText(key), "factory did not return a function")
        return false
    end

    local function guarded(...)
        local results = pack(pcall(replacement, ...))
        if results[1] then
            return unpack(results, 2, results.n)
        end
        R.errorOnce("wrap:" .. safeText(key), results[2])
    end

    local writeOk, writeErr = pcall(function() owner[name] = guarded end)
    if not writeOk then
        release(key)
        R.errorOnce("wrap:" .. safeText(key), writeErr)
        return false
    end
    return true
end

return R
