-- ServerCN public robustness layer: namespace, version, configuration, state.
-- Lua 5.1 / Kahlua compatible. This file only creates tables.

local ServerCN = rawget(_G, "ServerCN")
if type(ServerCN) ~= "table" then
    ServerCN = {}
    _G.ServerCN = ServerCN
end

local R = ServerCN.Robust
if type(R) ~= "table" then
    R = {}
    ServerCN.Robust = R
end

if type(R.version) ~= "string" then
    R.version = "0.1.0"
end

if type(R.config) ~= "table" then
    R.config = {}
end
if R.config.debug == nil then R.config.debug = false end
if R.config.maxCacheEntries == nil then R.config.maxCacheEntries = 256 end
if R.config.maxThrottleEntries == nil then R.config.maxThrottleEntries = 256 end

if type(R.state) ~= "table" then
    R.state = {}
end
if type(R.state.installed) ~= "table" then R.state.installed = {} end
if type(R.state.logKeys) ~= "table" then R.state.logKeys = {} end
if type(R.state.logCount) ~= "number" then R.state.logCount = 0 end
if type(R.state.diag) ~= "table" then R.state.diag = {} end

local installed = R.state.installed

-- Return true when the installation key has already been claimed.
function R.isInstalled(key)
    if key == nil then return false end
    return installed[key] == true
end

-- Claim an installation key exactly once. Returns true only for the first claim.
function R.markInstalled(key)
    if key == nil then return false end
    if installed[key] == true then return false end
    installed[key] = true
    return true
end

return R
