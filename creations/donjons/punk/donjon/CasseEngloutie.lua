-- Abrak : donjon "La Casse Engloutie" (niveau 150-200) : 4 salles + Pepe Rouillard.
-- Genere par C:\DofusLocal\creations\donjons\punk\donjon\generer.py (ne pas modifier a la main).
-- Salles reprises des egouts de Bonta (salles 4, 5, 6, 7 et 8, que les raccourcis Abrak ne visitent plus).
-- Entree : PNJ "Gardien de la Casse" au zaap d'Astrub (il vend la clef). Pour annuler : retirer la ligne
-- requireReload("data/CasseEngloutie") de Data.lua.
require("./data/Dungeons")

local RIVETEUR, BIDOUILLEUR, ROUILLARD, MOUSSE, CRABE, PIQUEUR = 3950, 3951, 3952, 3953, 3954, 3955

local salles = {
    [10203] = {cell = 300, group = {{RIVETEUR, {1, 2, 3, 4, 5}}, {RIVETEUR, {1, 2, 3, 4, 5}}, {BIDOUILLEUR, {1, 2, 3, 4, 5}}, {CRABE, {1, 2, 3, 4, 5}}, {MOUSSE, {1, 2, 3, 4, 5}}}, winDest = {10204, 383}},
    [10204] = {cell = 182, group = {{RIVETEUR, {1, 2, 3, 4, 5}}, {PIQUEUR, {1, 2, 3, 4, 5}}, {BIDOUILLEUR, {1, 2, 3, 4, 5}}, {BIDOUILLEUR, {1, 2, 3, 4, 5}}, {CRABE, {1, 2, 3, 4, 5}}, {MOUSSE, {1, 2, 3, 4, 5}}}, winDest = {10205, 375}},
    [10205] = {cell = 412, group = {{RIVETEUR, {1, 2, 3, 4, 5}}, {PIQUEUR, {1, 2, 3, 4, 5}}, {BIDOUILLEUR, {1, 2, 3, 4, 5}}, {BIDOUILLEUR, {1, 2, 3, 4, 5}}, {CRABE, {1, 2, 3, 4, 5}}, {CRABE, {1, 2, 3, 4, 5}}, {MOUSSE, {1, 2, 3, 4, 5}}}, winDest = {10210, 410}},
    [10210] = {cell = 370, group = {{RIVETEUR, {1, 2, 3, 4, 5}}, {RIVETEUR, {1, 2, 3, 4, 5}}, {PIQUEUR, {1, 2, 3, 4, 5}}, {BIDOUILLEUR, {1, 2, 3, 4, 5}}, {BIDOUILLEUR, {1, 2, 3, 4, 5}}, {CRABE, {1, 2, 3, 4, 5}}, {CRABE, {1, 2, 3, 4, 5}}, {MOUSSE, {1, 2, 3, 4, 5}}}, winDest = {10211, 415}},
    [10211] = {cell = 226, group = {{ROUILLARD, {5}}, {RIVETEUR, {1, 2, 3, 4, 5}}, {PIQUEUR, {1, 2, 3, 4, 5}}, {BIDOUILLEUR, {1, 2, 3, 4, 5}}, {CRABE, {1, 2, 3, 4, 5}}, {MOUSSE, {1, 2, 3, 4, 5}}}, winDest = {10213, 452}},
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

CasseEngloutieDungeon = Dungeon(20400, 10200, 6602, 103100, {10203, 332})

local npc = Npc(1600, 9153)
npc.sales = {
    {item = 20400}
}

---@param p Player
---@param answer number
function npc:onTalk(p, answer)
    -- Avec une clef : on la prend et on teleporte tout de suite (pas besoin de choisir la reponse)
    if answer == 0 and p:getItem(20400, 1) and p:consumeItem(20400, 1) then
        p:endDialog()
        p:teleport(10203, 332)
        return
    end
    CasseEngloutieDungeon:onTalkToGateKeeper(p, answer)
end

RegisterNPCDef(npc)

local zaap = MAPS[7411]
if zaap then
    zaap.npcs[1600] = {392, 1}
end
