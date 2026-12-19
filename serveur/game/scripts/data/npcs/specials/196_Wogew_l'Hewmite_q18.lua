local npc = Npc(196, 9047)
--TODO: Faire les dialogs quand quête fini & quand on a la quête avec seulement l'item "sang de wabbit gm" et pas l'analyse de sang ça met le dialog 988
--TODO: La quête est répétable
local questID = 18
---@param p Player
---@param answer number
function npc:onTalk(p, answer)
	if answer == 0 then
	 if QUESTS[questID] and QUESTS[questID]:finishedBy(p) then  p:endDialog()
        elseif QUESTS[questID] and QUESTS[questID]:ongoingFor(p) then p:ask(986)
        else p:ask(985, {685})
		end
    elseif answer == 685 then
		if QUESTS[questID] then QUESTS[questID]:startFor(p, self.id) end
		p:ask(986)
    end
end

RegisterNPCDef(npc)
