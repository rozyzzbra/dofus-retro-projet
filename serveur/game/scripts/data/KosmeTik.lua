-- PNJ de test "Kosme Tik" (1501) : donne 24 cosmetiques Abrak pour valider l'affichage porte.
-- Genere par creations/extraction/abrak-skins/kosme-tik/kosme.py. Annuler : retirer requireReload("data/KosmeTik") de Data.lua.
local npc = Npc(1501, 9013)

---@param p Player
---@param answer number
function npc:onTalk(p, answer)
    if answer == 0 then
        p:ask(91500, {191500, 191501})
    elseif answer == 191500 then
        p:addItem(43748, 1)
        p:addItem(43934, 1)
        p:addItem(44277, 1)
        p:addItem(43609, 1)
        p:addItem(43747, 1)
        p:addItem(43957, 1)
        p:addItem(44641, 1)
        p:addItem(18660, 1)
        p:addItem(18692, 1)
        p:addItem(18694, 1)
        p:addItem(18695, 1)
        p:addItem(18696, 1)
        p:addItem(18698, 1)
        p:addItem(18699, 1)
        p:addItem(18701, 1)
        p:addItem(18702, 1)
        p:addItem(18703, 1)
        p:addItem(18709, 1)
        p:addItem(18711, 1)
        p:addItem(18712, 1)
        p:addItem(18715, 1)
        p:addItem(18718, 1)
        p:ask(91501, {191501})
    else
        p:endDialog()
    end
end

RegisterNPCDef(npc)

local depart = MAPS[7411]
if depart then
    depart.npcs[1501] = {309, 1}
end
