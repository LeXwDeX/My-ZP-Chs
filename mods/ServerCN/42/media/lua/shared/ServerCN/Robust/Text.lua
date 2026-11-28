-- ServerCN public robustness layer: placeholder token inspection and safe formatting.
-- All functions return normally for any input.

local R = require "ServerCN/Robust/Core"
require "ServerCN/Robust/Log"

if type(R.text) ~= "table" then R.text = {} end

-- Scan a value for percent-style tokens. Supported tokens are %1..%9 and %%.
-- Everything else after a percent sign is reported as invalid.
local function scan(value)
    local allowed = {}
    local invalid = {}
    if type(value) ~= "string" then return allowed, invalid end

    local index = 1
    local length = #value
    while index <= length do
        local position = string.find(value, "%", index, true)
        if not position then break end
        local nextChar = string.sub(value, position + 1, position + 1)
        if nextChar == "%" then
            allowed[#allowed + 1] = "%%"
            index = position + 2
        elseif nextChar >= "0" and nextChar <= "9" then
            -- A digit run is valid only when it is exactly one digit in 1..9.
            local last = position + 1
            while last < length do
                local char = string.sub(value, last + 1, last + 1)
                if char < "0" or char > "9" then break end
                last = last + 1
            end
            local digits = string.sub(value, position + 1, last)
            if last == position + 1 and digits ~= "0" then
                allowed[#allowed + 1] = "%" .. digits
            else
                invalid[#invalid + 1] = "%" .. digits
            end
            index = last + 1
        elseif nextChar == "" then
            invalid[#invalid + 1] = "%"
            index = position + 1
        else
            invalid[#invalid + 1] = "%" .. nextChar
            index = position + 2
        end
    end
    return allowed, invalid
end

-- Return two lists: allowed tokens and invalid tokens, in source order.
function R.text.tokens(value)
    return scan(value)
end

local function textOf(value)
    local ok, text = pcall(tostring, value)
    if ok then return text end
    R.warnOnce("text.tostring.failed", "tostring failed; using empty string")
    return ""
end

-- Safely call string.format. A format failure returns the original format
-- string (or an empty string when the input is not a string).
function R.text.safeFormat(fmt, ...)
    if type(fmt) ~= "string" then
        R.warnOnce("text.safeFormat.type", "format is not a string")
        return ""
    end

    local ok, result = pcall(string.format, fmt, ...)
    if not ok then
        R.warnOnce("text.safeFormat.failed", "format call failed; returning original format")
        return fmt
    end
    return textOf(result)
end

return R
