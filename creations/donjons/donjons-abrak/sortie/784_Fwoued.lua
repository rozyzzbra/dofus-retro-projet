local npc = Npc(784, 50)

npc.colors = {3248109, 16724531, 16773874}
npc.accessories = {0, 8285, 8281, 0, 0}

-- Abrak : une seule clef (44649, faite par le Bricoleur avec les deux anciennes), plus de labyrinthe.
-- Le trousseau donne la Clef du Dragon Cochon (44649) : c'est elle qu'on y prend (avant : 7511, la clef du labyrinthe du Minotoror).
local keyId = 44649
local keyChainKeyId = 44649
local enterDungeonDest = {8541, 336}

---@param p Player
---@return boolean
local function hasEntryKey(p)
    return p:getItem(keyId) or hasKeyChainFor(p, keyChainKeyId)
end

---@param p Player
local function enterDungeon(p)
    if useKeyChainFor(p, keyChainKeyId) or p:consumeItem(keyId, 1) then
        p:teleport(enterDungeonDest[1], enterDungeonDest[2])
    end
    p:endDialog()
end

---@param p Player
---@param answer number
local function dungeonInfoDialog(p, answer)
    if answer == 2850 then p:ask(3218, {2851})
    elseif answer == 2851 then p:ask(3219, {2857})
    elseif answer == 2857 then p:ask(3224, {2858})
    elseif answer == 2858 then p:ask(3225, {2859})
    elseif answer == 2859 then p:ask(3226, {2860})
    elseif answer == 2860 then p:ask(3227, {2861})
    elseif answer == 2861 then p:ask(3228)
    end
end

---@param p Player
---@param answer number
local function talkMapFinalRoom(p, answer)
    if answer == 0 then
        p:ask(3231, {2855})
    elseif answer == 2855 then
        p:teleport(9397, 90)
        p:endDialog()
    end
end

---@param p Player
---@param answer number
local function talkMapDungeonEntrance(p, answer)
    if answer == 0 then
        p:ask(3223, hasEntryKey(p) and {2856} or {2855})
    elseif answer == 2856 then
        enterDungeon(p)
    elseif answer == 2855 then
        p:teleport(9397, 90)
        p:endDialog()
    end
end

---@param p Player
---@param answer number
local function talkMapSlabsRoom(p, answer)
    if answer == 0 then
        p:ask(3221, {2854})
    elseif answer == 2854 then
        p:ask(3222, {2855})
    elseif answer == 2855 then
        p:teleport(9397, 90)
        p:endDialog()
    end
end

---@param p Player
---@param answer number
local function talkMapMazeEntrance(p, answer)
    if answer == 0 then
        local responses = {}

        if hasEntryKey(p) then
            table.insert(responses, 2847)
        end
        table.insert(responses, 2845)
        table.insert(responses, 2849)
        p:ask(3216, responses)
    elseif answer == 2847 then
        enterDungeon(p)
    elseif answer == 2845 then
        p:ask(3214)
    elseif answer == 2849 then
        p:ask(3217, {2850})
    else
        dungeonInfoDialog(p, answer)
    end
end

---@param p Player
---@param answer number
local function talkInsideMaze(p, answer)
    JLogF("Called onTalk for inside maze map {}", p:mapID())
    if answer == 0 then
        p:ask(3221, {2855, 2852})
    elseif answer == 2855 then
        p:teleport(9397, 90)
        p:endDialog()
    elseif answer == 2852 then
        p:ask(3217, {2850})
    else
        dungeonInfoDialog(p, answer)
    end
end

local onTalkMaps = {
    [9989] = talkMapFinalRoom,
    [9395] = talkMapDungeonEntrance,
    [9396] = talkMapSlabsRoom,
    [9397] = talkMapMazeEntrance
}

for i = 9371, 9394 do
    onTalkMaps[i] = talkInsideMaze
end

function npc:onTalk(p, answer)
    if onTalkMaps[p:mapID()] then
        onTalkMaps[p:mapID()](p, answer)
    end

end

RegisterNPCDef(npc)
