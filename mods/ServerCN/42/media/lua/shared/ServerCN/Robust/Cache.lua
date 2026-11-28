-- ServerCN public robustness layer: bounded memo caches with invalidation.
-- Table owners are weakly keyed; every owner store has a hard entry limit.

local R = require "ServerCN/Robust/Core"
require "ServerCN/Robust/Log"

local function safeText(value)
    local ok, text = pcall(tostring, value)
    if ok then return text end
    R.warnOnce("cache.tostring.failed", "tostring failed; using placeholder key")
    return "?"
end

local tableStores = setmetatable({}, { __mode = "k" })
local flatStore = {
    values = {}, has = {}, token = {}, seq = 0, count = 0,
    queue = {}, queueTokens = {}, head = 1,
}

local function newStore()
    return {
        values = {}, has = {}, token = {}, seq = 0, count = 0,
        queue = {}, queueTokens = {}, head = 1,
    }
end

local function limit()
    local value = tonumber(R.config.maxCacheEntries) or 256
    value = math.floor(value)
    if value < 1 then value = 1 end
    return value
end

local function compact(store)
    local length = #store.queue
    if length <= 1024 then return end
    if length <= store.count * 4 then return end
    local queue = {}
    local queueTokens = {}
    for i = store.head, length do
        local key = store.queue[i]
        local token = store.queueTokens[i]
        if store.has[key] == true and store.token[key] == token then
            queue[#queue + 1] = key
            queueTokens[#queueTokens + 1] = token
        end
    end
    store.queue = queue
    store.queueTokens = queueTokens
    store.head = 1
end

local function remember(store, key)
    if store.has[key] == true then return end
    store.seq = store.seq + 1
    local token = store.seq
    store.token[key] = token
    store.has[key] = true
    store.count = store.count + 1
    local position = #store.queue + 1
    store.queue[position] = key
    store.queueTokens[position] = token
end

local function evict(store)
    local max = limit()
    while store.count > max and store.head <= #store.queue do
        local key = store.queue[store.head]
        local token = store.queueTokens[store.head]
        store.head = store.head + 1
        if store.has[key] == true and store.token[key] == token then
            store.has[key] = nil
            store.values[key] = nil
            store.token[key] = nil
            store.count = store.count - 1
        end
    end
    compact(store)
end

local function storeFor(owner)
    if type(owner) == "table" then
        local store = tableStores[owner]
        if not store then
            store = newStore()
            tableStores[owner] = store
        end
        return store, true
    end
    return flatStore, false
end

local function cacheKey(owner, key, tableOwner)
    if tableOwner then
        if key == nil then return "<nil>" end
        return key
    end
    return safeText(owner) .. "\0" .. safeText(key)
end

-- Return the cached value, or call producer once and cache its result.
-- A failing producer is logged once and returns nil; nil results are cached too.
function R.memo(owner, key, producer)
    local store, tableOwner = storeFor(owner)
    local slot = cacheKey(owner, key, tableOwner)
    if store.has[slot] == true then
        return store.values[slot]
    end
    if type(producer) ~= "function" then
        R.errorOnce("memo:" .. safeText(key), "producer is not a function")
        return nil
    end
    local ok, value = pcall(producer)
    if not ok then
        R.errorOnce("memo:" .. safeText(key), value)
        return nil
    end
    store.values[slot] = value
    remember(store, slot)
    evict(store)
    return value
end

-- Remove one cached entry. Returns true when an entry was present.
function R.invalidate(owner, key)
    local store, tableOwner = storeFor(owner)
    local slot = cacheKey(owner, key, tableOwner)
    if store.has[slot] ~= true then return false end
    store.has[slot] = nil
    store.values[slot] = nil
    store.token[slot] = nil
    store.count = store.count - 1
    return true
end

-- Remove all entries for one owner. clear(nil) removes every cache.
function R.clear(owner)
    if owner == nil then
        local removed = flatStore.count
        flatStore = newStore()
        local owners = {}
        for ownerKey in pairs(tableStores) do
            owners[#owners + 1] = ownerKey
        end
        for index = 1, #owners do
            local store = tableStores[owners[index]]
            if store then removed = removed + store.count end
            tableStores[owners[index]] = nil
        end
        return removed
    end

    local store, tableOwner = storeFor(owner)
    if tableOwner then
        local removed = store.count
        tableStores[owner] = nil
        return removed
    end

    local prefix = safeText(owner) .. "\0"
    local removed = 0
    local doomed = {}
    for slot in pairs(store.has) do
        if type(slot) == "string" and string.sub(slot, 1, #prefix) == prefix then
            doomed[#doomed + 1] = slot
        end
    end
    for i = 1, #doomed do
        store.has[doomed[i]] = nil
        store.values[doomed[i]] = nil
        store.token[doomed[i]] = nil
        removed = removed + 1
    end
    store.count = store.count - removed
    return removed
end

return R
