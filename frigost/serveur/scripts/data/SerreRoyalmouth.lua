-- Frigost : donjon "Serre du Royalmouth" (niveau 120) : 4 salles de Boufmouths + Royalmouth, puis la sortie.
-- Genere par C:\DofusLocal\creations\donjons\frigost\royalmouth\generer.py (ne pas modifier a la main).
-- Entree : PNJ "Gardien de la Serre" sur la carte 16002 (Champs de glace, -84,-49), il vend la clef.
-- Pour annuler : retirer la ligne requireReload("data/SerreRoyalmouth") de Data.lua.
require("./data/Dungeons")

local salles = {
    [16010] = {cell = 222, group = {{2850, {1, 2, 3, 4, 5}}, {2851, {1, 2, 3, 4, 5}}, {2852, {1, 2, 3, 4, 5}}, {2853, {1, 2, 3, 4, 5}}}, winDest = {16011, 208}}, -- Première salle
    [16011] = {cell = 313, group = {{2850, {1, 2, 3, 4, 5}}, {2850, {1, 2, 3, 4, 5}}, {2851, {1, 2, 3, 4, 5}}, {2852, {1, 2, 3, 4, 5}}, {2853, {1, 2, 3, 4, 5}}}, winDest = {16012, 284}}, -- Deuxième salle
    [16012] = {cell = 292, group = {{2850, {1, 2, 3, 4, 5}}, {2851, {1, 2, 3, 4, 5}}, {2852, {1, 2, 3, 4, 5}}, {2853, {1, 2, 3, 4, 5}}, {2853, {1, 2, 3, 4, 5}}}, winDest = {16013, 351}}, -- Troisième salle
    [16013] = {cell = 222, group = {{2850, {1, 2, 3, 4, 5}}, {2851, {1, 2, 3, 4, 5}}, {2851, {1, 2, 3, 4, 5}}, {2852, {1, 2, 3, 4, 5}}, {2852, {1, 2, 3, 4, 5}}, {2853, {1, 2, 3, 4, 5}}}, winDest = {16014, 397}}, -- Quatrième salle
    [16014] = {cell = 195, group = {{2854, {1, 2, 3, 4, 5}}, {2850, {1, 2, 3, 4, 5}}, {2851, {1, 2, 3, 4, 5}}, {2852, {1, 2, 3, 4, 5}}, {2853, {1, 2, 3, 4, 5}}}, winDest = {16015, 397}}, -- Salle du Royalmouth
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

SerreRoyalmouthDungeon = Dungeon(11174, 10201, 6602, 103101, {16010, 211})

local npc = Npc(1601, 30)
npc.sales = {
    {item = 11174}
}

---@param p Player
---@param answer number
function npc:onTalk(p, answer)
    -- Avec une clef : on la prend et on teleporte tout de suite
    if answer == 0 and p:getItem(11174, 1) and p:consumeItem(11174, 1) then
        p:endDialog()
        p:teleport(16010, 211)
        return
    end
    SerreRoyalmouthDungeon:onTalkToGateKeeper(p, answer)
end

RegisterNPCDef(npc)

local entree = MAPS[16002]
if entree then
    entree.npcs[1601] = {352, 1}
end
