-- vulkania : passeur Capitaine Brasier, bateau entre la Baie de Cania et Port de Vulkania.
-- Genere par C:\DofusLocal\creations\monde\cartes-abrak\generer.py : ne pas modifier a la main.
local CONTINENT = {map = 9866, pnj = 226, arrivee = 241}
local ILE = {map = 32000, pnj = 239, arrivee = 254}
local PRIX = 500
local Q_ALLER, Q_RETOUR = 10340, 10341
local R_ALLER, R_RETOUR = 103400, 103401

local npc = Npc(1640, 9045)
npc.colors = {9124393, 16753920, 3355443}

---@param p Player
---@param answer number
function npc:onTalk(p, answer)
    local surIle = p:mapID() == ILE.map
    if answer == 0 then
        local reponses = {}
        if p:kamas() >= PRIX then table.insert(reponses, surIle and R_RETOUR or R_ALLER) end
        p:ask(surIle and Q_RETOUR or Q_ALLER, reponses)
    elseif answer == R_ALLER or answer == R_RETOUR then
        local dest = (answer == R_ALLER) and ILE or CONTINENT
        if p:modKamas(-PRIX) then p:teleport(dest.map, dest.arrivee) end
        p:endDialog()
    end
end

RegisterNPCDef(npc)

for _, lieu in ipairs({CONTINENT, ILE}) do
    local m = MAPS[lieu.map]
    if m then m.npcs[1640] = {lieu.pnj, 1} end
end
