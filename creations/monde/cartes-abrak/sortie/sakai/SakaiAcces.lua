-- sakai : passeur John Loque, bateau entre Madrestam et ponton de Sakaï (dialogues d'Abrak).
-- Genere par C:\DofusLocal\creations\monde\cartes-abrak\generer.py : ne pas modifier a la main.
local CONTINENT = {map = 9467, pnj = 240, arrivee = 254}
local ILE = {map = 32366, pnj = 265, arrivee = 249}

local npc = Npc(1641, 9045)
npc.colors = {3368601, 15658734, 3355443}

---@param p Player
---@param answer number
function npc:onTalk(p, answer)
    local surIle = p:mapID() == ILE.map
    if answer == 0 then
        if surIle then p:ask(32296, {32297}) else p:ask(32290, {32291}) end
    elseif answer == 32291 then
        p:ask(32292, {32293})
    elseif answer == 32293 then
        p:ask(32294, {32295})
    elseif answer == 32295 then
        p:teleport(ILE.map, ILE.arrivee)
        p:endDialog()
    elseif answer == 32297 then
        p:teleport(CONTINENT.map, CONTINENT.arrivee)
        p:endDialog()
    end
end

RegisterNPCDef(npc)

for _, lieu in ipairs({CONTINENT, ILE}) do
    local m = MAPS[lieu.map]
    if m then m.npcs[1641] = {lieu.pnj, 1} end
end

local m32384 = MAPS[32384]
if m32384 then m32384.npcs[1630] = {149, 1} end
