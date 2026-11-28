-- ServerCN public robustness layer: explicit, time-based call throttling.
-- This module never registers a tick callback; callers invoke throttle directly.

local R = require "ServerCN/Robust/Core"
require "ServerCN/Robust/Log"
require "ServerCN/Robust/Safe"

local function safeText(value)
    local ok, text = pcall(tostring, value)
    if ok then return text end
    return "?"
end

local last = {}
local tracked = 0

local function limit()
    local value = tonumber(R.config.maxThrottleEntries) or 256
    value = math.floor(value)
    if value < 1 then value = 1 end
    return value
end

local function clock()
    local stamp = rawget(_G, "getTimestampMs")
    if type(stamp) == "function" then
        local ok, value = pcall(stamp)
        if ok and type(value) == "number" then return value end
        R.warnOnce("throttle.clock", "getTimestampMs unavailable; using monotonic clock")
    end

    local osTable = rawget(_G, "os")
    if type(osTable) == "table" and type(osTable.clock) == "function" then
        local ok, value = pcall(osTable.clock)
        if ok and type(value) == "number" then return value * 1000 end
    end
    if type(osTable) == "table" and type(osTable.time) == "function" then
        local ok, value = pcall(osTable.time)
        if ok and type(value) == "number" then return value * 1000 end
    end
    R.warnOnce("throttle.clock.missing", "no usable clock; using zero")
    return 0
end

local function remember(key, now)
    if last[key] == nil then
        tracked = tracked + 1
        if tracked > limit() then
            last = {}
            tracked = 1
        end
    end
    last[key] = now
end

-- Run fn(...) only when interval milliseconds have elapsed for key.
-- Returns true when the call ran, false when it was suppressed.
function R.throttle(key, ms, fn, ...)
    local interval = tonumber(ms) or 0
    if interval < 0 then interval = 0 end
    local slot = safeText(key)
    local now = clock()
    local previous = last[slot]
    if previous ~= nil and now >= previous and now - previous < interval then
        return false
    end
    remember(slot, now)
    if type(fn) ~= "function" then
        R.errorOnce("throttle:" .. slot, "target is not a function")
        return false
    end
    R.safe("throttle:" .. slot, fn, ...)
    return true
end

return R
