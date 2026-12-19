-- Lainu Prof (Abrak PNJ 1452) : classeur de cartes, recycleur, quete "Un jour je serai le meilleur collectionneur".
-- Genere par C:\DofusLocal\creations\objets\cartes-paquets\lainu.py (ne pas modifier a la main).
-- Pour annuler : retirer la ligne requireReload("data/CartesLainu") de Data.lua.
local CLASSEUR = 12805

local npc = Npc(1452, 9041)

local TOUTES = {191401, 191402, 191403, 191408, 191404, 191409, 191405, 191406, 191407}

---@param p Player
---@param answer number
function npc:onTalk(p, answer)
    if answer == 0 or answer == 191400 then
        p:ask(91400, TOUTES)
    elseif answer == 191401 then
        p:ask(91402, {191400, 191407})
    elseif answer == 191402 then
        p:ask(91403, {191400, 191407})
    elseif answer == 191403 then
        p:ask(91404, {191400, 191404, 191407})
    elseif answer == 191408 then
        p:ask(91408, {191400, 191409, 191407})
    elseif answer == 191409 then
        p:cartesMachine(855)
    elseif answer == 191404 then
        p:cartesMachine(854)
    elseif answer == 191406 then
        if not p:getItem(CLASSEUR, 1) then p:addItem(CLASSEUR, 1) end
        p:ask(91401, {191400, 191407})
    elseif answer == 191405 then
        local n = p:cartesQuete()
        if n > 0 then p:ask(91405, {191400, 191407})
        elseif n == 0 then p:ask(91406, {191400, 191407})
        else p:ask(91407, {191407}) end
    else
        p:endDialog()
    end
end

RegisterNPCDef(npc)

local depart = MAPS[3414]
if depart then
    depart.npcs[1452] = {239, 1}
end
