-- Donjon "Aquadome de Merkator" : 5 salles.
-- Genere par C:\DofusLocal\creations\donjons\merkator\generer.py (ne pas modifier a la main).
-- Entree : PNJ "Scaphandrier de l'Aquadome" (vend la clef) ; carte 29705 case 240
-- Pour annuler : retirer la ligne requireReload("data/AquadomeMerkator") de Data.lua.
require("./data/Dungeons")

local salles = {
    [16200] = {cell = 693, group = {{3535, {1, 2, 3, 4, 5}}, {3538, {1, 2, 3, 4, 5}}, {3542, {1, 2, 3, 4, 5}}, {3543, {1, 2, 3, 4, 5}}, {3535, {1, 2, 3, 4, 5}}, {3538, {1, 2, 3, 4, 5}}, {3542, {1, 2, 3, 4, 5}}, {3543, {1, 2, 3, 4, 5}}}, winDest = {16201, 503}}, -- Premiere salle
    [16201] = {cell = 306, group = {{3538, {1, 2, 3, 4, 5}}, {3542, {1, 2, 3, 4, 5}}, {3543, {1, 2, 3, 4, 5}}, {3544, {1, 2, 3, 4, 5}}, {3535, {1, 2, 3, 4, 5}}, {3538, {1, 2, 3, 4, 5}}, {3542, {1, 2, 3, 4, 5}}, {3543, {1, 2, 3, 4, 5}}}, winDest = {16202, 643}}, -- Deuxieme salle
    [16202] = {cell = 691, group = {{3535, {1, 2, 3, 4, 5}}, {3542, {1, 2, 3, 4, 5}}, {3543, {1, 2, 3, 4, 5}}, {3544, {1, 2, 3, 4, 5}}, {3538, {1, 2, 3, 4, 5}}, {3544, {1, 2, 3, 4, 5}}, {3535, {1, 2, 3, 4, 5}}, {3542, {1, 2, 3, 4, 5}}}, winDest = {16203, 729}}, -- Troisieme salle
    [16203] = {cell = 533, group = {{3535, {1, 2, 3, 4, 5}}, {3538, {1, 2, 3, 4, 5}}, {3542, {1, 2, 3, 4, 5}}, {3543, {1, 2, 3, 4, 5}}, {3544, {1, 2, 3, 4, 5}}, {3535, {1, 2, 3, 4, 5}}, {3538, {1, 2, 3, 4, 5}}, {3535, {1, 2, 3, 4, 5}}}, winDest = {16204, 695}}, -- Quatrieme salle
    [16204] = {cell = 453, group = {{3534, {1, 2, 3, 4, 5}}, {3535, {1, 2, 3, 4, 5}}, {3538, {1, 2, 3, 4, 5}}, {3542, {1, 2, 3, 4, 5}}, {3543, {1, 2, 3, 4, 5}}, {3544, {1, 2, 3, 4, 5}}, {3535, {1, 2, 3, 4, 5}}, {3538, {1, 2, 3, 4, 5}}}, winDest = {29705, 254}}, -- Antre de Merkator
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

AquadomeMerkatorDungeon = Dungeon(14870, 10270, 6602, 103170, {16200, 514})

local npc = Npc(1620, 30)
npc.sales = {
    {item = 14870}
}

---@param p Player
---@param answer number
function npc:onTalk(p, answer)
    if answer == 0 and p:getItem(14870, 1) and p:consumeItem(14870, 1) then
        p:endDialog()
        p:teleport(16200, 514)
        return
    end
    AquadomeMerkatorDungeon:onTalkToGateKeeper(p, answer)
end

RegisterNPCDef(npc)

local entree = MAPS[29705]
if entree then
    entree.npcs[1620] = {240, 1}
end
