local npcId = 886

local qs371 = QuestStep(371, 3847)
local q198 = Quest(198, {qs371})

qs371.objectives = q198:SequentialObjectives({
    KillMonsterSingleFightObjective(808, 1001, 1), -- Milimilou
    TalkWithQuestObjective(809, npcId),
})
qs371.rewardFn = QuestBasicReward(0, 0)
