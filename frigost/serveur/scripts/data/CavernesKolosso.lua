-- Frigost : donjon "Cavernes du Kolosso" (niveau 190) : 4 salles de monstres des cavernes + le Kolosso et le Professeur Xa.
-- Genere par C:\DofusLocal\creations\donjons\frigost\kolosso\generer.py (ne pas modifier a la main).
-- Entree : PNJ "Gardien des Cavernes" sur la carte 16028 (Crocs de verre, -61,-69), il vend la clef.
-- Apres le Kolosso : retour sur la carte d'entree.
-- Pour annuler : retirer la ligne requireReload("data/CavernesKolosso") de Data.lua.
require("./data/Dungeons")

local salles = {
    [16030] = {cell = 125, group = {{2865, {1, 2, 3, 4, 5}}, {2866, {1, 2, 3, 4, 5}}, {2867, {1, 2, 3, 4, 5}}, {2868, {1, 2, 3, 4, 5}}}, winDest = {16031, 78}}, -- Premiere salle
    [16031] = {cell = 66, group = {{2869, {1, 2, 3, 4, 5}}, {2870, {1, 2, 3, 4, 5}}, {2865, {1, 2, 3, 4, 5}}, {2866, {1, 2, 3, 4, 5}}, {2867, {1, 2, 3, 4, 5}}}, winDest = {16032, 161}}, -- Deuxieme salle
    [16032] = {cell = 223, group = {{2868, {1, 2, 3, 4, 5}}, {2869, {1, 2, 3, 4, 5}}, {2870, {1, 2, 3, 4, 5}}, {2865, {1, 2, 3, 4, 5}}, {2866, {1, 2, 3, 4, 5}}}, winDest = {16033, 119}}, -- Troisieme salle
    [16033] = {cell = 284, group = {{2867, {1, 2, 3, 4, 5}}, {2868, {1, 2, 3, 4, 5}}, {2869, {1, 2, 3, 4, 5}}, {2870, {1, 2, 3, 4, 5}}, {2865, {1, 2, 3, 4, 5}}, {2866, {1, 2, 3, 4, 5}}}, winDest = {16034, 148}}, -- Quatrieme salle
    [16034] = {cell = 241, group = {{2871, {1, 2, 3, 4, 5}}, {2872, {1, 2, 3, 4, 5}}, {2867, {1, 2, 3, 4, 5}}, {2868, {1, 2, 3, 4, 5}}, {2869, {1, 2, 3, 4, 5}}, {2870, {1, 2, 3, 4, 5}}}, winDest = {16028, 124}}, -- Cinquieme salle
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

CavernesKolossoDungeon = Dungeon(11180, 10230, 6602, 103130, {16030, 236})

local npc = Npc(1612, 30)
npc.sales = {
    {item = 11180}
}

---@param p Player
---@param answer number
function npc:onTalk(p, answer)
    -- Avec une clef : on la prend et on teleporte tout de suite
    if answer == 0 and p:getItem(11180, 1) and p:consumeItem(11180, 1) then
        p:endDialog()
        p:teleport(16030, 236)
        return
    end
    CavernesKolossoDungeon:onTalkToGateKeeper(p, answer)
end

RegisterNPCDef(npc)

local entree = MAPS[16028]
if entree then
    entree.npcs[1612] = {109, 1}
end
