local npc = Npc(710, 1297)

local prendrePeki = 2580

---@param p Player
---@param answer number
function npc:onTalk(p, answer)
    if answer == 0 then
        p:ask(2944, {prendrePeki})
    elseif answer == prendrePeki then
        local groupe = p:heroes()
        table.insert(groupe, p)
        for _, j in ipairs(groupe) do
            j:endDialog()
            j:addItem(6978)
            j:teleport(8467, 241)
        end
    end
end

RegisterNPCDef(npc)
