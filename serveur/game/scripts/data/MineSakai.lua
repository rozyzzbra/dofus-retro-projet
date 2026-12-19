-- Donjon "Mine de Sakai" : 5 salles (cartes d'Abrak 32385-32389, branchees par creations/donjons/sakai-abrak/donjon.py).
-- Genere par C:\DofusLocal\creations\donjons\sakai\generer.py (ne pas modifier a la main).
-- Entree : PNJ "Contremaitre de Sakai" (vend la clef) ; carte 32384 case 149
-- Pour annuler : retirer la ligne requireReload("data/MineSakai") de Data.lua.
require("./data/Dungeons")

local salles = {
    [32385] = {cell = 264, group = {{4100, {1, 2, 3, 4, 5}}, {4101, {1, 2, 3, 4, 5}}, {4102, {1, 2, 3, 4, 5}}, {4103, {1, 2, 3, 4, 5}}, {4100, {1, 2, 3, 4, 5}}, {4101, {1, 2, 3, 4, 5}}, {4102, {1, 2, 3, 4, 5}}, {4103, {1, 2, 3, 4, 5}}}, winDest = {32386, 439}}, -- Premiere salle
    [32386] = {cell = 454, group = {{4104, {1, 2, 3, 4, 5}}, {4105, {1, 2, 3, 4, 5}}, {4100, {1, 2, 3, 4, 5}}, {4101, {1, 2, 3, 4, 5}}, {4106, {1, 2, 3, 4, 5}}, {4104, {1, 2, 3, 4, 5}}, {4105, {1, 2, 3, 4, 5}}, {4100, {1, 2, 3, 4, 5}}}, winDest = {32387, 416}}, -- Deuxieme salle
    [32387] = {cell = 265, group = {{4103, {1, 2, 3, 4, 5}}, {4104, {1, 2, 3, 4, 5}}, {4105, {1, 2, 3, 4, 5}}, {4100, {1, 2, 3, 4, 5}}, {4102, {1, 2, 3, 4, 5}}, {4106, {1, 2, 3, 4, 5}}, {4103, {1, 2, 3, 4, 5}}, {4104, {1, 2, 3, 4, 5}}}, winDest = {32388, 454}}, -- Troisieme salle
    [32388] = {cell = 409, group = {{4100, {1, 2, 3, 4, 5}}, {4101, {1, 2, 3, 4, 5}}, {4102, {1, 2, 3, 4, 5}}, {4103, {1, 2, 3, 4, 5}}, {4104, {1, 2, 3, 4, 5}}, {4105, {1, 2, 3, 4, 5}}, {4106, {1, 2, 3, 4, 5}}, {4100, {1, 2, 3, 4, 5}}}, winDest = {32389, 265}}, -- Quatrieme salle
    [32389] = {cell = 211, group = {{4107, {1, 2, 3, 4, 5}}, {4100, {1, 2, 3, 4, 5}}, {4101, {1, 2, 3, 4, 5}}, {4102, {1, 2, 3, 4, 5}}, {4103, {1, 2, 3, 4, 5}}, {4104, {1, 2, 3, 4, 5}}, {4105, {1, 2, 3, 4, 5}}, {4100, {1, 2, 3, 4, 5}}}, winDest = {32384, 135}}, -- Antre du Grolloum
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

MineSakaiDungeon = Dungeon(20500, 10280, 6602, 103180, {32385, 414})

local npc = Npc(1630, 30)
npc.sales = {
    {item = 20500}
}

---@param p Player
---@param answer number
function npc:onTalk(p, answer)
    if answer == 0 and p:getItem(20500, 1) and p:consumeItem(20500, 1) then
        p:endDialog()
        p:teleport(32385, 414)
        return
    end
    MineSakaiDungeon:onTalkToGateKeeper(p, answer)
end

RegisterNPCDef(npc)

local entree = MAPS[32384]
if entree then
    entree.npcs[1630] = {149, 1}
end
