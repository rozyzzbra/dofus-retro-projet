-- Frigost : Capitaine Ardier, bateau Baie de Cania <-> ile de Frigost (comme Dofus 3).
-- Genere par C:\DofusLocal\creations\donjons\frigost\generer_cartes.py : ne pas modifier a la main.
-- Quatre quais : Baie de Cania, Champs de glace (Frigost I), Mont Torrideau et Crocs de verre (Frigost II).
local CANIA = {map = 9866, pnj = 341, arrivee = 327}
local CHAMPS = {map = 16000, pnj = 370, arrivee = 341}
local TORRIDEAU = {map = 16016, pnj = 325, arrivee = 296}
local CROCS = {map = 16026, pnj = 368, arrivee = 353}
local PORT = {map = 16019, pnj = 309, arrivee = 280}
local PRIX = 500
local Q_ALLER, Q_RETOUR = 10210, 10211
local R_CHAMPS, R_CANIA, R_TORRIDEAU, R_CROCS, R_PORT = 103110, 103111, 103112, 103113, 103114
local DESTINATIONS = {[R_CHAMPS] = CHAMPS, [R_CANIA] = CANIA, [R_TORRIDEAU] = TORRIDEAU, [R_CROCS] = CROCS, [R_PORT] = PORT}

local npc = Npc(1610, 9045)
npc.colors = {2899536, 14935011, 7039851}

---@param p Player
---@param answer number
function npc:onTalk(p, answer)
    local ici = p:mapID()
    if answer == 0 then
        local reponses = {}
        if p:kamas() >= PRIX then
            for _, r in ipairs({R_PORT, R_CHAMPS, R_TORRIDEAU, R_CROCS, R_CANIA}) do
                if DESTINATIONS[r].map ~= ici then table.insert(reponses, r) end
            end
        end
        p:ask(ici == CANIA.map and Q_ALLER or Q_RETOUR, reponses)
    elseif DESTINATIONS[answer] then
        local dest = DESTINATIONS[answer]
        if dest.map ~= ici and p:modKamas(-PRIX) then
            p:teleport(dest.map, dest.arrivee)
        end
        p:endDialog()
    end
end

RegisterNPCDef(npc)

for _, lieu in ipairs({CANIA, PORT, CHAMPS, TORRIDEAU, CROCS}) do
    local m = MAPS[lieu.map]
    if m then m.npcs[1610] = {lieu.pnj, 1} end
end
