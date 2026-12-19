local npc = Npc(941, 11)

npc.gender = 1
npc.colors = {1754595, 16600321, 11664131}
npc.accessories = {0, 8848, 0, 0, 0}

local dungeonKeyId = 8917
local enterDungeonDest = {10814, 436}

---@param p Player
---@param answer number
function npc:onTalk(p, answer)
    local hasDungeonKey = p:getItem(dungeonKeyId)
    local hasKeyChain = hasKeyChainFor(p, dungeonKeyId)
    if p:mapID() == 10722 then
        local showKeyResponse = 6634
        local showKeyResponse2 = 6620

        if answer == 0 then
            local responses = {}
            if hasDungeonKey then
                table.insert(responses, showKeyResponse)
            end
            if hasKeyChain then
                table.insert(responses, showKeyResponse2)
            end
            p:ask(4190, responses)
        elseif answer == showKeyResponse or answer == showKeyResponse2 then
            local paid
            if answer == showKeyResponse then paid = p:consumeItem(dungeonKeyId, 1)
            else paid = useKeyChainFor(p, dungeonKeyId) end
            if paid then p:teleport(enterDungeonDest[1], enterDungeonDest[2]) end
            p:endDialog()
        end
    elseif p:mapID() == 11234 then
        -- La clef est deja prise a l'entree
        local showKeyResponse = 3669
        if answer == 0 then
            p:ask(4191, {showKeyResponse})
        elseif answer == showKeyResponse then
            p:addItem(8971)
            p:addItem(8671)
            p:teleport(10722, 329)
            p:endDialog()
        else
            p:endDialog()
        end
    end
end

RegisterNPCDef(npc)
