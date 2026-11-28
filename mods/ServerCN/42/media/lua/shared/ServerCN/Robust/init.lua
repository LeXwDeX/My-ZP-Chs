-- ServerCN public robustness layer: module assembly only.
-- No events are registered, no data is scanned, and no output is produced here.

local R = require "ServerCN/Robust/Core"
local Safe = require "ServerCN/Robust/Safe"

local modules = {
    "Log",
    "Hooks",
    "Cache",
    "Throttle",
    "Text",
    "Diag",
}

for index = 1, #modules do
    local name = modules[index]
    Safe.safeRequire("Robust/" .. name, "ServerCN/Robust/" .. name)
end

return R
