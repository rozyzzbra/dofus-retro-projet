-- Donjon "Mine de Sakai" : 5 salles.
-- Genere par C:\DofusLocal\creations\donjons\sakai\generer.py (ne pas modifier a la main).
-- Entree : PNJ "Contremaitre de Sakai" (vend la clef) ; carte 32384 case 149
-- Pour annuler : retirer la ligne requireReload("data/MineSakai") de Data.lua.
require("./data/Dungeons")

local salles = {
    [16040] = {cell = 167, group = {{4100, {1, 2, 3, 4, 5}}, {4101, {1, 2, 3, 4, 5}}, {4102, {1, 2, 3, 4, 5}}, {4103, {1, 2, 3, 4, 5}}, {4100, {1, 2, 3, 4, 5}}, {4101, {1, 2, 3, 4, 5}}, {4102, {1, 2, 3, 4, 5}}, {4103, {1, 2, 3, 4, 5}}}, winDest = {16041, 110}}, -- Premiere salle
    [16041] = {cell = 126, group = {{4104, {1, 2, 3, 4, 5}}, {4105, {1, 2, 3, 4, 5}}, {4100, {1, 2, 3, 4, 5}}, {4101, {1, 2, 3, 4, 5}}, {4106, {1, 2, 3, 4, 5}}, {4104, {1, 2, 3, 4, 5}}, {4105, {1, 2, 3, 4, 5}}, {4100, {1, 2, 3, 4, 5}}}, winDest = {16042, 136}}, -- Deuxieme salle
    [16042] = {cell = 137, group = {{4103, {1, 2, 3, 4, 5}}, {4104, {1, 2, 3, 4, 5}}, {4105, {1, 2, 3, 4, 5}}, {4100, {1, 2, 3, 4, 5}}, {4102, {1, 2, 3, 4, 5}}, {4106, {1, 2, 3, 4, 5}}, {4103, {1, 2, 3, 4, 5}}, {4104, {1, 2, 3, 4, 5}}}, winDest = {16043, 292}}, -- Troisieme salle
    [16043] = {cell = 122, group = {{4100, {1, 2, 3, 4, 5}}, {4101, {1, 2, 3, 4, 5}}, {4102, {1, 2, 3, 4, 5}}, {4103, {1, 2, 3, 4, 5}}, {4104, {1, 2, 3, 4, 5}}, {4105, {1, 2, 3, 4, 5}}, {4106, {1, 2, 3, 4, 5}}, {4100, {1, 2, 3, 4, 5}}}, winDest = {16044, 224}}, -- Quatrieme salle
    [16044] = {cell = 223, group = {{4107, {1, 2, 3, 4, 5}}, {4100, {1, 2, 3, 4, 5}}, {4101, {1, 2, 3, 4, 5}}, {4102, {1, 2, 3, 4, 5}}, {4103, {1, 2, 3, 4, 5}}, {4104, {1, 2, 3, 4, 5}}, {4105, {1, 2, 3, 4, 5}}, {4100, {1, 2, 3, 4, 5}}}, winDest = {32384, 135}}, -- Antre du Grolloum
}

for mapId, s in pairs(salles) do
    local map = MAPS[mapId]
    if map then
        map.onFightEnd[PVMFightType] = fightEndTeleportWinnerPlayer(s.winDest[1], s.winDest[2])
        map.staticGroups = {
            {s.cell, s.group}
        }
    end
end

MineSakaiDungeon = Dungeon(20500, 10280, 6602, 103180, {16040, 152})

local npc = Npc(1630, 30)
npc.sales = {
    {item = 20500}
}

---@param p Player
---@param answer number
function npc:onTalk(p, answer)
    if answer == 0 and p:getItem(20500, 1) and p:consumeItem(20500, 1) then
        p:endDialog()
        p:teleport(16040, 152)
        return
    end
    MineSakaiDungeon:onTalkToGateKeeper(p, answer)
end

RegisterNPCDef(npc)

local entree = MAPS[32384]
if entree then
    entree.npcs[1630] = {149, 1}
end
