local npc = Npc(1166, 1278)

-- Textes : client, dofus.LangPeki. Regle d'acces : data/dungeons/FirefouxBoss.lua
local donnerReliques = 191420

---@param p Player
---@param answer number
function npc:onTalk(p, answer)
    if answer == 0 then
        local manque = firefouxManque(p)
        if manque then
            p:ask(91421, {}, manque)
        else
            p:ask(91420, {donnerReliques})
        end
    elseif answer == donnerReliques then
        firefouxEntrer(p)
    end
end

RegisterNPCDef(npc)
