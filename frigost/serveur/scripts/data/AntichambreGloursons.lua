-- Frigost : donjon "Antichambre des Gloursons" (niveau 190) : 5 salles de Gloursons + le Glourseleste.
-- Genere par C:\DofusLocal\creations\donjons\frigost\glours\generer.py (ne pas modifier a la main).
-- Entree : PNJ "Gardien de la Ruche" sur la carte 16018 (Mont Torrideau, -63,-75), il vend la clef.
-- Apres le Glourseleste : retour sur la carte d'entree.
-- Pour annuler : retirer la ligne requireReload("data/AntichambreGloursons") de Data.lua.
require("./data/Dungeons")

local salles = {
    [16020] = {cell = 206, group = {{2861, {1, 2, 3, 4, 5}}, {2862, {1, 2, 3, 4, 5}}, {2863, {1, 2, 3, 4, 5}}, {2987, {1, 2, 3, 4, 5}}}, winDest = {16021, 293}}, -- Premiere salle
    [16021] = {cell = 223, group = {{2861, {1, 2, 3, 4, 5}}, {2862, {1, 2, 3, 4, 5}}, {2863, {1, 2, 3, 4, 5}}, {2988, {1, 2, 3, 4, 5}}, {2989, {1, 2, 3, 4, 5}}}, winDest = {16022, 243}}, -- Deuxieme salle
    [16022] = {cell = 236, group = {{2862, {1, 2, 3, 4, 5}}, {2863, {1, 2, 3, 4, 5}}, {2987, {1, 2, 3, 4, 5}}, {2988, {1, 2, 3, 4, 5}}, {2989, {1, 2, 3, 4, 5}}}, winDest = {16023, 257}}, -- Troisieme salle
    [16023] = {cell = 208, group = {{2861, {1, 2, 3, 4, 5}}, {2862, {1, 2, 3, 4, 5}}, {2863, {1, 2, 3, 4, 5}}, {2987, {1, 2, 3, 4, 5}}, {2988, {1, 2, 3, 4, 5}}, {2989, {1, 2, 3, 4, 5}}}, winDest = {16024, 183}}, -- Quatrieme salle
    [16024] = {cell = 395, group = {{2861, {1, 2, 3, 4, 5}}, {2861, {1, 2, 3, 4, 5}}, {2863, {1, 2, 3, 4, 5}}, {2987, {1, 2, 3, 4, 5}}, {2988, {1, 2, 3, 4, 5}}, {2989, {1, 2, 3, 4, 5}}}, winDest = {16025, 292}}, -- Cinquieme salle
    [16025] = {cell = 137, group = {{2864, {1, 2, 3, 4, 5}}, {2861, {1, 2, 3, 4, 5}}, {2862, {1, 2, 3, 4, 5}}, {2863, {1, 2, 3, 4, 5}}, {2987, {1, 2, 3, 4, 5}}, {2989, {1, 2, 3, 4, 5}}}, winDest = {16018, 152}}, -- Chambre du Glourseleste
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

AntichambreGloursonsDungeon = Dungeon(11181, 10220, 6602, 103120, {16020, 177})

local npc = Npc(1611, 30)
npc.sales = {
    {item = 11181}
}

---@param p Player
---@param answer number
function npc:onTalk(p, answer)
    -- Avec une clef : on la prend et on teleporte tout de suite
    if answer == 0 and p:getItem(11181, 1) and p:consumeItem(11181, 1) then
        p:endDialog()
        p:teleport(16020, 177)
        return
    end
    AntichambreGloursonsDungeon:onTalkToGateKeeper(p, answer)
end

RegisterNPCDef(npc)

local entree = MAPS[16018]
if entree then
    entree.npcs[1611] = {137, 1}
end
