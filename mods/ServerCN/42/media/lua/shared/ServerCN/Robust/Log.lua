-- ServerCN public robustness layer: bounded one-shot diagnostics and ASCII logs.
-- No output is produced at module load time.

local R = require "ServerCN/Robust/Core"

local state = R.state
if type(state.logKeys) ~= "table" then state.logKeys = {} end
if type(state.logCount) ~= "number" then state.logCount = 0 end

-- Convert any value to a single ASCII-safe log line fragment.
local function ascii(value)
    local ok, text = pcall(tostring, value)
    if not ok then text = "<tostring failed>" end
    text = string.gsub(text, "[\r\n\t]", " ")
    text = string.gsub(text, "[^\32-\126]", "?")
    return text
end

local function emit(level, key, message)
    local line = "[ServerCN][Robust][" .. level .. "]"
    if key ~= nil then
        local label = ascii(key)
        if label ~= "" then line = line .. " " .. label end
    end
    line = line .. ": " .. ascii(message)
    local ok = pcall(print, line)
    if ok then
        state.logCount = state.logCount + 1
    end
    return ok
end

local function once(kind, key, message)
    if key == nil then key = "<nil>" end
    local bucket = state.logKeys[kind]
    if type(bucket) ~= "table" then
        bucket = {}
        state.logKeys[kind] = bucket
    end
    if bucket[key] == true then return false end
    bucket[key] = true
    emit(kind, key, message)
    return true
end

-- Emit a warning at most once for a key. Returns true when this call emitted.
function R.warnOnce(key, message)
    return once("WARN", key, message)
end

-- Emit an error at most once for a key. Returns true when this call emitted.
function R.errorOnce(key, message)
    return once("ERROR", key, message)
end

-- Emit a debug line only when debug logging is enabled.
function R.debug(message)
    if not R.config.debug then return false end
    return emit("DEBUG", nil, message)
end

-- Number of lines actually written by this layer.
function R.logCount()
    return state.logCount
end

return R
