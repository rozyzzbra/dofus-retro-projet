-- Frigost : Capitaine Ardier, bateau Baie de Cania <-> ile de Frigost (comme Dofus 3).
-- Genere par C:\DofusLocal\creations\donjons\frigost\generer_cartes.py : ne pas modifier a la main.
-- Trois quais : Baie de Cania, Champs de glace (Frigost I), Mont Torrideau (Frigost II).
local CANIA = {map = 9866, pnj = 341, arrivee = 327}
local CHAMPS = {map = 16000, pnj = 428, arrivee = 399}
local TORRIDEAU = {map = 16016, pnj = 428, arrivee = 399}
local PRIX = 500
local Q_ALLER, Q_RETOUR = 10210, 10211
local R_CHAMPS, R_CANIA, R_TORRIDEAU = 103110, 103111, 103112
local DESTINATIONS = {[R_CHAMPS] = CHAMPS, [R_CANIA] = CANIA, [R_TORRIDEAU] = TORRIDEAU}

local npc = Npc(1610, 9045)
npc.colors = {2899536, 14935011, 7039851}

---@param p Player
---@param answer number
function npc:onTalk(p, answer)
    local ici = p:mapID()
    if answer == 0 then
        local reponses = {}
        if p:kamas() >= PRIX then
            for _, r in ipairs({R_CHAMPS, R_TORRIDEAU, R_CANIA}) do
                if DESTINATIONS[r].map ~= ici then table.insert(reponses, r) end
            end
        end
        p:ask(ici == CANIA.map and Q_ALLER or Q_RETOUR, reponses)
    elseif DESTINATIONS[answer] then
        local dest = DESTINATIONS[answer]
        if dest.map ~= ici and p:modKamas(-PRIX) then
            p:sendAction(-1, 2, "2")
            p:teleport(dest.map, dest.arrivee)
        end
        p:endDialog()
    end
end

RegisterNPCDef(npc)

for _, lieu in ipairs({CANIA, CHAMPS, TORRIDEAU}) do
    local m = MAPS[lieu.map]
    if m then m.npcs[1610] = {lieu.pnj, 1} end
end
