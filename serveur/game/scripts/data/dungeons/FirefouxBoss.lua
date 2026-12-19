-- Firefoux : boss fixes (Touchparak, Peki Peki) : genere depuis game.sql (mobgroups_fix + endfight_action)
local mapInfos = {}
mapInfos[8279] = {groupCell = 314, group = {
    {582, {1, 2, 3, 4, 5}},
}, winDest = {8338,88}} -- la porte (dalle + levier) n'existe plus : battre Touchparak fait passer
mapInfos[8349] = {groupCell = 112, group = { -- salle du boss comme Abrak (avant : 8357, la salle de sortie)
    {605, {5}},
}, winDest = {8357,268}}

-- Acces au Peki Peki : chaque personnage donne SES 4 premiers Firefact (heros compris).
local reliques = {7373, 7374, 7375, 7376}
local salleReliques, salleBoss, caseBoss = 10151, 8349, 268

---@param p Player
---@return string|nil etoiles des Firefact manquants, nil s'il a tout
function firefouxManque(p)
    local manque = {}
    for i, id in ipairs(reliques) do
        if not p:getItem(id) then table.insert(manque, "Firefact " .. string.rep("*", i)) end
    end
    if #manque == 0 then return nil end
    return table.concat(manque, " + ")
end

local function entrer(p)
    for _, id in ipairs(reliques) do
        if not p:consumeItem(id, 1) then return end
    end
    p:endDialog()
    p:teleport(salleBoss, caseBoss)
end

--- Fait entrer le personnage, et ceux de ses heros presents qui ont aussi leurs 4 Firefact.
---@param p Player
function firefouxEntrer(p)
    if p:mapID() ~= salleReliques then return end
    local manque = firefouxManque(p)
    if manque then
        p:message("Il te manque : " .. manque .. ".")
        return
    end
    local heros = p:heroes() -- avant le teleport : ceux qui sont sur la meme carte
    entrer(p)
    for _, h in ipairs(heros) do
        local m = firefouxManque(h)
        if m then
            h:endDialog()
            p:message(h:name() .. " reste dehors, il lui manque : " .. m .. ".")
        else
            entrer(h)
        end
    end
end

--- Soleil de la salle des reliques : meme regle. Petit delai : les heros finissent leur pas avant.
function firefouxPasserAuBoss(p)
    World:delayForMs(500, function() firefouxEntrer(p) end)
end

for k, v in pairs(mapInfos) do
    local map = MAPS[k]
    if map then
        if v.winDest then map.onFightEnd[PVMFightType] = fightEndTeleportWinnerPlayer(v.winDest[1], v.winDest[2]) end
        map.staticGroups = {{v.groupCell, v.group}}
    end
end
