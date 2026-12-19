-- Abrak : PNJ acheteur d'Astrub. Clic droit > Echanger, pose les objets (en masse),
-- il propose des kamas (prix de l'objet / 10, au moins 1 kama chacun). Logique dans NpcExchange.java.
local npc = Npc(193, 9041)

---@param p Player
---@param answer number
function npc:onTalk(p, answer)
    p:endDialog()
end

RegisterNPCDef(npc)
