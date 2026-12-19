-- Donjon "Antre d'Hell Mina" (comme Abrak) : 5 salles 32440-32444, boss Hell Mina (10224).
-- Genere par C:\DofusLocal\creations\donjons\hell-mina\generer.py (ne pas modifier a la main).
-- Entree : gardien (PNJ 1650) carte 348 case 239, Clef de l'Antre d'Hell Mina (43754) ou trousseau.
-- Pour annuler : retirer la ligne requireReload("data/HellMina") de Data.lua.
require("./data/Dungeons")

local salles = {
    [32440] = {cell = 216, group = {{207, {1, 2, 3, 4, 5}}, {207, {1, 2, 3, 4, 5}}, {150, {1, 2, 3, 4, 5}}, {150, {1, 2, 3, 4, 5}}, {74, {1, 2, 3, 4, 5}}, {74, {1, 2, 3, 4, 5}}, {53, {1, 2, 3, 4, 5}}, {53, {1, 2, 3, 4, 5}}}, winDest = {32441, 206}},
    [32441] = {cell = 386, group = {{150, {1, 2, 3, 4, 5}}, {207, {1, 2, 3, 4, 5}}, {876, {1, 2, 3, 4, 5}}, {876, {1, 2, 3, 4, 5}}, {74, {1, 2, 3, 4, 5}}, {53, {1, 2, 3, 4, 5}}, {110, {1, 2, 3, 4, 5}}, {110, {1, 2, 3, 4, 5}}}, winDest = {32442, 354}},
    [32442] = {cell = 83, group = {{54, {1, 2, 3, 4, 5}}, {54, {1, 2, 3, 4, 5}}, {110, {1, 2, 3, 4, 5}}, {110, {1, 2, 3, 4, 5}}, {291, {1, 2, 3, 4, 5}}, {291, {1, 2, 3, 4, 5}}, {259, {1, 2, 3, 4, 5}}, {259, {1, 2, 3, 4, 5}}}, winDest = {32443, 415}},
    [32443] = {cell = 77, group = {{249, {1, 2, 3, 4, 5}}, {249, {1, 2, 3, 4, 5}}, {291, {1, 2, 3, 4, 5}}, {291, {1, 2, 3, 4, 5}}, {259, {1, 2, 3, 4, 5}}, {259, {1, 2, 3, 4, 5}}, {876, {1, 2, 3, 4, 5}}, {150, {1, 2, 3, 4, 5}}}, winDest = {32444, 110}},
    [32444] = {cell = 398, group = {{10224, {1, 2, 3, 4, 5}}, {249, {1, 2, 3, 4, 5}}, {249, {1, 2, 3, 4, 5}}, {249, {1, 2, 3, 4, 5}}, {291, {1, 2, 3, 4, 5}}, {291, {1, 2, 3, 4, 5}}, {259, {1, 2, 3, 4, 5}}, {259, {1, 2, 3, 4, 5}}}, winDest = {348, 225}},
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

HellMinaDungeon = Dungeon(43754, 31448, 6602, 31449, {32440, 251})

local npc = Npc(1650, 30)
npc.sales = {
    {item = 43754}
}

---@param p Player
---@param answer number
function npc:onTalk(p, answer)
    HellMinaDungeon:onTalkToGateKeeper(p, answer)
end

RegisterNPCDef(npc)

local entree = MAPS[348]
if entree then
    entree.npcs[1650] = {239, 1}
end
